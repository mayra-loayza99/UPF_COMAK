"""Fase 1 — carga y normalización de curvas COMAK de todos los sujetos con JM.

Entrada : outputs/cohort_table.csv (Fase 0)
Salida  : outputs/curves_jm_long.csv.gz    curvas JM (fuerzas en BW, resto SI), 100 pts
          outputs/curves_kin_long.csv.gz   cinemática secundaria TF/PF (grados / m), 100 pts
          outputs/subjects_phase1.csv      una fila por sujeto cargado (masa, QC de carga)
          outputs/load_errors.csv          sujetos que fallaron al cargar y por qué

Uso (desde analysis_study3/):
  python scripts/01_load.py [--exclude outputs/jm_vtp_todo.txt]
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402
from data_io.cohort import Cohort  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exclude", type=Path, help="archivo con carpetas a omitir (una por línea)")
    a = ap.parse_args()

    table = pd.read_csv(config.OUTPUT_DIR / "cohort_table.csv")
    todo = table[table.in_results & table.has_jm].copy()
    print(f"Carpetas con JM en cohort_table: {len(todo)}")
    excluded = []
    if a.exclude:
        ex = set(a.exclude.read_text().split())
        excluded = sorted(ex & set(todo.results_folder))
        todo = todo[~todo.results_folder.isin(ex)]
        print(f"Omitidas por --exclude: {len(excluded)}")

    cohort, errors = Cohort.from_table(todo)
    st = cohort.subject_table()
    st["mass_diff_vs_study2_kg"] = st["mass_model_kg"] - pd.to_numeric(st["s2_mass"], errors="coerce")

    cohort.to_long("jm").to_csv(config.OUTPUT_DIR / "curves_jm_long.csv.gz", index=False)
    cohort.to_long("kin").to_csv(config.OUTPUT_DIR / "curves_kin_long.csv.gz", index=False)
    st.to_csv(config.OUTPUT_DIR / "subjects_phase1.csv", index=False)
    errors.to_csv(config.OUTPUT_DIR / "load_errors.csv", index=False)

    print(f"\nCargados: {len(cohort)} | con error: {len(errors)} | omitidos: {len(excluded)}")
    if len(errors):
        print(errors.to_string(index=False))
    print(f"\nMasa del modelo: {st.mass_model_kg.describe()[['min','mean','max']].round(1).to_dict()}")
    big = st[st.mass_diff_vs_study2_kg.abs() > 5]
    print(f"|masa modelo − masa Estudio 2| > 5 kg: {big[['subject','mass_model_kg','s2_mass']].values.tolist() or '—'}")
    bad_conv = st[~(st.lat_minus_med_cop_z_mm > 0)]
    print(f"Convención medial/lateral violada (COP_z lat − med ≤ 0 o NaN): "
          f"{bad_conv[['subject','is_mirror','lat_minus_med_cop_z_mm']].values.tolist() or '—'}")
    unstable = st[(st.peak_tf_force_bw > 6) | (st.peak_tf_force_bw < 1)]
    print(f"Pico de fuerza TF total fuera de [1, 6] BW: {len(unstable)} sujetos")
    print(unstable[["subject", "is_mirror", "peak_tf_force_bw", "peak_tf_med_force_bw",
                    "peak_tf_lat_force_bw"]].round(1).to_string(index=False))
    print(f"Frames sin contacto (COP = -1000): TF medial>0: {(st.n_no_contact_frames_tf_med>0).sum()} "
          f"sujetos, TF lateral>0: {(st.n_no_contact_frames_tf_lat>0).sum()} sujetos")
    print(f"Frames JM por sujeto: {sorted(st.n_frames_jm.unique())}")
    print(f"  Exclusiones aplicadas: ninguna (solo carga). → {config.OUTPUT_DIR}")
    return 1 if len(errors) else 0


if __name__ == "__main__":
    sys.exit(main())
