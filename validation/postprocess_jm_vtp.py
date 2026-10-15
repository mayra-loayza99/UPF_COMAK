"""Comprobaciones y limpieza tras run_jm_vtp_one.m (ver ese archivo para el motivo).

Para una carpeta de resultados:
  1. ForceReporter nuevo existe y pesa > 1 KB.
  2. Hay .vtp de contacto en joint_mechanics/.
  3. El ForceReporter nuevo coincide numericamente con el respaldo
     (joint_mechanics_backup_no_vtp/): mismas columnas y filas, diferencia relativa <= TOL.
  4. Si todo OK, borra los .vtp que NO son de contacto.
Si falla 1-3: restaura el ForceReporter del respaldo (el JM borra el original antes de correr),
deja los .vtp tal cual y sale con codigo 1.

Uso: python postprocess_jm_vtp.py <carpeta> [--results-dir DIR]
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TOL = 1e-6
MIN_BYTES = 1000
DEFAULT_RESULTS = Path(r"D:\mayra\Descargas\UPF_COMAK\COMAK\results")


def read_sto(path: Path) -> pd.DataFrame:
    lines = path.read_text().splitlines()
    end = next(i for i, l in enumerate(lines) if l.strip() == "endheader")
    return pd.read_csv(path, sep="\t", skiprows=end + 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS)
    a = ap.parse_args()

    jm = a.results_dir / a.folder / "joint_mechanics"
    bak_dir = a.results_dir / a.folder / "joint_mechanics_backup_no_vtp"
    forces = sorted(jm.glob("walking_*_ForceReporter_forces.sto"))
    baks = sorted(bak_dir.glob("walking_*_ForceReporter_forces.sto"))

    def fail(msg: str) -> int:
        print(f"FAIL {a.folder}: {msg}")
        if baks and not (forces and forces[0].stat().st_size >= MIN_BYTES):
            dst = jm / baks[0].name
            shutil.copyfile(baks[0], dst)
            print(f"  ForceReporter original RESTAURADO desde {baks[0]}")
        return 1

    if len(baks) != 1:
        return fail(f"se esperaba 1 respaldo, hay {len(baks)}")
    if len(forces) != 1 or forces[0].stat().st_size < MIN_BYTES:
        return fail("ForceReporter nuevo ausente o < 1 KB")

    names = os.listdir(jm)
    contact = [n for n in names if n.endswith(".vtp") and "_contact_" in n]
    other = [n for n in names if n.endswith(".vtp") and "_contact_" not in n]
    if not contact:
        return fail("no hay .vtp de contacto")

    old, new = read_sto(baks[0]), read_sto(forces[0])
    if list(old.columns) != list(new.columns) or len(old) != len(new):
        return fail(f"forma distinta: {old.shape} vs {new.shape}")
    scale = float(np.abs(old.to_numpy()).max()) or 1.0
    max_rel = float(np.abs(old.to_numpy() - new.to_numpy()).max()) / scale
    if max_rel > TOL:
        return fail(f"ForceReporter difiere del respaldo (max_rel={max_rel:.2e} > {TOL})")

    for n in other:
        os.remove(jm / n)
    meshes = sorted({n.split("_contact_")[1].split("_dynamic")[0] for n in contact})
    print(f"OK {a.folder}: contact_vtp={len(contact)} {meshes}, borrados no-contacto={len(other)}, "
          f"max_rel_diff_vs_respaldo={max_rel:.2e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
