"""Equivalencia MATLAB <-> Python (Fase 1, paso 4 del plan).

Compara las curvas que devuelven las funciones ORIGINALES
plot_all_patients_joint_mechanics_save_data y plot_all_patients_kinematics_save_data
(ejecutadas por validation/matlab_reference_phase1.sh sobre 3 sujetos directos) con las
del port en Python. Si no existe la referencia, el test se omite con un mensaje explícito.

Variable de entorno STUDY3_MATLAB_REF = directorio de salida del script de referencia.
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import scipy.io as sio

import config
from data_io.cohort import load_subject

REF = os.environ.get("STUDY3_MATLAB_REF")
pytestmark = pytest.mark.skipif(
    not REF or not Path(REF, "mean_results").exists(),
    reason="Sin referencia MATLAB: ejecutar validation/matlab_reference_phase1.sh y fijar STUDY3_MATLAB_REF")

# 'contact_force_ap' etc. de MATLAB -> columna del port (ap=x, si=y, ml=z)
AXES = {"ap": "x", "si": "y", "ml": "z"}
TOL = dict(rtol=1e-9, atol=1e-9)


def _py_name(label: str) -> tuple[str, float]:
    """(nombre en el port, factor de escala) para una etiqueta del struct de MATLAB."""
    region = ""
    for suf, r in (("_medial", "med_"), ("_lateral", "lat_")):
        if label.endswith(suf):
            label, region = label[: -len(suf)], r
    kind, ax = label.rsplit("_", 1)
    a = AXES[ax]
    if kind == "contact_force":
        return f"tf_{region}force_{a}", 1.0
    if kind == "reaction_moment":
        return f"tf_{region}moment_{a}", 1.0
    if kind == "cop":
        return f"tf_{region}cop_{a}", 1000.0     # MATLAB reporta COP en mm
    raise KeyError(label)


def _row(table, folder):
    r = table.loc[folder].copy()
    r["results_folder"] = folder
    return r


def _subjects():
    folders = sorted(p.name for p in (Path(REF) / "results").iterdir() if p.is_dir())
    table = pd.read_csv(config.OUTPUT_DIR / "cohort_table.csv").set_index("results_folder")
    return folders, [load_subject(_row(table, f)) for f in folders]


def test_joint_mechanics_curves_match_matlab():
    folders, subs = _subjects()
    mat = sio.loadmat(Path(REF) / "mean_results" / "joint_mechanics" / "joint_mechanics_data.mat",
                      squeeze_me=True, struct_as_record=False)["results"]
    labels = [str(l) for l in np.atleast_1d(mat.labels)]
    assert len(labels) == 27
    for label in labels:
        raw = np.atleast_2d(getattr(mat.raw, label))
        assert raw.shape == (len(subs), config.N_POINTS), (label, raw.shape)
        col, scale = _py_name(label)
        for i, s in enumerate(subs):
            np.testing.assert_allclose(s.jm[col].to_numpy() * scale, raw[i], err_msg=f"{label} {s.subject}", **TOL)


def test_kinematics_curves_match_matlab():
    folders, subs = _subjects()
    mat = sio.loadmat(Path(REF) / "mean_results" / "kinematics" / "group_kinematics_data.mat",
                      squeeze_me=True, struct_as_record=False)["KINgroup"]
    assert int(mat.n_subjects) == len(subs)
    for label in [str(l) for l in np.atleast_1d(mat.labels)]:
        raw = np.atleast_2d(getattr(mat.raw, label))
        for i, s in enumerate(subs):
            np.testing.assert_allclose(s.kin[label].to_numpy(), raw[i], err_msg=f"{label} {s.subject}", **TOL)
