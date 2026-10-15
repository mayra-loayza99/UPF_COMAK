"""SubjectResults / Cohort: curvas normalizadas por sujeto a partir de COMAK/results/.

Las curvas se leen por nombre de columna (no por índice como el MATLAB) y por carpeta
(el MATLAB deriva el ID con subdir(end-2:end), que falla en carpetas *_mirror y las
salta con un `continue`).
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

import config
from data_io.sto_reader import read_sto
from processing.normalize import body_weight_newtons, to_cycle

_XYZ = ("x", "y", "z")


def jm_variable_map() -> dict[str, str]:
    """nombre corto -> columna del ForceReporter, para TF (tibia) y PF (rótula)."""
    m: dict[str, str] = {}
    for tag, prefix in (("tf", config.TF_CONTACT_PREFIX), ("pf", config.PF_CONTACT_PREFIX)):
        for a in _XYZ:
            m[f"{tag}_force_{a}"] = f"{prefix}.total.contact_force_{a}"
            m[f"{tag}_moment_{a}"] = f"{prefix}.total.contact_moment_{a}"
            m[f"{tag}_cop_{a}"] = f"{prefix}.total.center_of_pressure_{a}"
        m[f"{tag}_area"] = f"{prefix}.total.contact_area"
        m[f"{tag}_mean_pressure"] = f"{prefix}.total.mean_pressure"
        m[f"{tag}_max_pressure"] = f"{prefix}.total.max_pressure"
    p = config.TF_CONTACT_PREFIX
    for name, r in (("med", config.TF_REGION_MEDIAL), ("lat", config.TF_REGION_LATERAL)):
        for a in _XYZ:
            m[f"tf_{name}_force_{a}"] = f"{p}.regional.contact_force_{r}_{a}"
            m[f"tf_{name}_moment_{a}"] = f"{p}.regional.contact_moment_{r}_{a}"
            m[f"tf_{name}_cop_{a}"] = f"{p}.regional.center_of_pressure_{r}_{a}"
        m[f"tf_{name}_area"] = f"{p}.regional.contact_area_{r}"
        m[f"tf_{name}_mean_pressure"] = f"{p}.regional.mean_pressure_{r}"
        m[f"tf_{name}_max_pressure"] = f"{p}.regional.max_pressure_{r}"
    return m


def model_mass_kg(osim_path: Path) -> float:
    """Masa total del modelo escalado (suma de masas de los cuerpos)."""
    bodies = [float(b.find("mass").text) for b in ET.parse(osim_path).getroot().iter("Body")
              if b.find("mass") is not None]
    if not bodies:
        raise ValueError(f"{osim_path}: no se encontraron cuerpos con masa")
    return float(sum(bodies))


@dataclass
class SubjectResults:
    subject: str
    folder: str
    is_mirror: bool
    mass_kg: float                      # masa simulada (modelo escalado) -> BW
    meta: dict = field(default_factory=dict)
    jm: pd.DataFrame | None = None      # variables JM (unidades SI), índice = % ciclo
    kin: pd.DataFrame | None = None     # coordenadas de *_values.sto (grados / m)
    qc: dict = field(default_factory=dict)

    @property
    def bw_newtons(self) -> float:
        return body_weight_newtons(self.mass_kg)

    def force_bw(self, col: str) -> pd.Series:
        """Columna de fuerza (N) normalizada a peso corporal."""
        return self.jm[col] / self.bw_newtons


def _single(folder: Path, suffix: str) -> Path:
    hits = [p for p in folder.glob(f"walking_*{suffix}") if "settle" not in p.name]
    if len(hits) != 1:
        raise FileNotFoundError(f"{folder}: se esperaba 1 archivo *{suffix}, hay {len(hits)}")
    return hits[0]


def load_subject(row: pd.Series, results_dir: Path = config.RESULTS_DIR,
                 with_kinematics: bool = True) -> SubjectResults:
    folder = results_dir / row.results_folder
    mass = model_mass_kg(folder / "comak_inverse_kinematics" / "ik_constrained_model.osim")

    meta = {k: row.get(k) for k in ("sex", "group", "oa_side", "cluster_kmeans", "cluster_ward",
                                    "s2_mass", "s2_velocity", "s2_delta_PTILT",
                                    "s2_womac_pain", "s2_womac_function", "s2_womac_stiffness")}
    sr = SubjectResults(subject=row.subject, folder=row.results_folder,
                        is_mirror=bool(row.is_mirror), mass_kg=mass, meta=meta)

    # --- Joint Mechanics ---
    jm_raw, _ = read_sto(_single(folder / "joint_mechanics", "_ForceReporter_forces.sto"))
    vmap = jm_variable_map()
    missing = [c for c in vmap.values() if c not in jm_raw.columns]
    if missing:
        raise KeyError(f"{row.results_folder}: faltan columnas en ForceReporter: {missing[:5]}")
    cop_cols = [c for k, c in vmap.items() if "_cop_" in k]
    sr.qc["n_frames_jm"] = len(jm_raw)
    sr.qc["n_no_contact_frames_tf_med"] = int(
        (jm_raw[vmap["tf_med_cop_z"]] == config.NO_CONTACT_SENTINEL).sum())
    sr.qc["n_no_contact_frames_tf_lat"] = int(
        (jm_raw[vmap["tf_lat_cop_z"]] == config.NO_CONTACT_SENTINEL).sum())
    sr.qc["n_sentinel_cop_values"] = int((jm_raw[cop_cols] == config.NO_CONTACT_SENTINEL).sum().sum())
    # Pico de fuerza (en BW) sobre los frames originales, antes de normalizar: se�ala
    # soluciones num�ricamente inestables (el criterio de la Fase 3 es > 6 BW o < 1 BW).
    bw = body_weight_newtons(mass)
    for tag, cols in (("tf", [vmap[f"tf_force_{a}"] for a in _XYZ]),
                      ("tf_med", [vmap[f"tf_med_force_{a}"] for a in _XYZ]),
                      ("tf_lat", [vmap[f"tf_lat_force_{a}"] for a in _XYZ]),
                      ("pf", [vmap[f"pf_force_{a}"] for a in _XYZ])):
        mag = np.sqrt((jm_raw[cols] ** 2).sum(axis=1))
        sr.qc[f"peak_{tag}_force_bw"] = float(mag.max() / bw)
    cyc = to_cycle(jm_raw[["time"] + list(vmap.values())])
    sr.jm = cyc.rename(columns={v: k for k, v in vmap.items()})

    # Convención medial/lateral: en el modelo derecho z crece hacia lateral, así que el COP
    # medial debe quedar a menor z que el lateral cuando ambos tienen contacto.
    both = ((jm_raw[vmap["tf_med_cop_z"]] != config.NO_CONTACT_SENTINEL)
            & (jm_raw[vmap["tf_lat_cop_z"]] != config.NO_CONTACT_SENTINEL))
    if both.any():
        dz = (jm_raw.loc[both, vmap["tf_lat_cop_z"]] - jm_raw.loc[both, vmap["tf_med_cop_z"]]).mean()
        sr.qc["lat_minus_med_cop_z_mm"] = float(dz * 1000.0)
    else:
        sr.qc["lat_minus_med_cop_z_mm"] = float("nan")

    # --- Cinemática (values.sto) ---
    if with_kinematics:
        vals, _ = read_sto(_single(folder / "comak", "_values.sto"))
        absent = [c for c in config.KINEMATIC_COORDS if c not in vals.columns]
        if absent:
            raise KeyError(f"{row.results_folder}: faltan coordenadas {absent}")
        sr.kin = to_cycle(vals[["time"] + config.KINEMATIC_COORDS])
    return sr


class Cohort:
    def __init__(self, subjects: list[SubjectResults]):
        self.subjects = subjects

    def __len__(self) -> int:
        return len(self.subjects)

    @classmethod
    def from_table(cls, table: pd.DataFrame, **kw) -> tuple["Cohort", pd.DataFrame]:
        """Carga cada fila de la tabla. Devuelve (Cohort, DataFrame de errores de carga)."""
        subs, errors = [], []
        for _, row in table.iterrows():
            try:
                subs.append(load_subject(row, **kw))
            except Exception as exc:   # se registra y se reporta; nunca se traga
                errors.append({"subject": row.subject, "folder": row.results_folder,
                               "error": f"{type(exc).__name__}: {exc}"})
        return cls(subs), pd.DataFrame(errors, columns=["subject", "folder", "error"])

    def to_long(self, source: str = "jm", bw_normalize_forces: bool = True) -> pd.DataFrame:
        """DataFrame largo: subject, cycle_pct, variable, value (+ metadatos)."""
        frames = []
        for s in self.subjects:
            curves = getattr(s, source)
            if curves is None:
                continue
            curves = curves.copy()
            if source == "jm" and bw_normalize_forces:
                for c in [c for c in curves.columns if "_force_" in c]:
                    curves[c] = curves[c] / s.bw_newtons
            long = curves.reset_index().melt(id_vars="cycle_pct", var_name="variable",
                                             value_name="value")
            long.insert(0, "subject", s.subject)
            frames.append(long)
        return pd.concat(frames, ignore_index=True)

    def subject_table(self) -> pd.DataFrame:
        rows = []
        for s in self.subjects:
            rows.append({"subject": s.subject, "folder": s.folder, "is_mirror": s.is_mirror,
                         "mass_model_kg": s.mass_kg, **{k: v for k, v in s.meta.items()},
                         **s.qc})
        return pd.DataFrame(rows)
