"""Fase 0 — Inventario y reconciliación de la cohorte del Estudio 3.

Salida:
  outputs/cohort_table.csv     una fila por carpeta de resultados + sujetos del
                               Estudio 2 sin carpeta de resultados
  outputs/phase0_summary.txt   el mismo resumen que se imprime por pantalla

Uso (desde analysis_study3/):
  conda run -n study3 python scripts/00_inventory.py
"""
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402
from data_io.inventory import inventory_results  # noqa: E402
from data_io.sources import load_redcap, load_status, load_study2  # noqa: E402


def section(title: str) -> None:
    print(f"\n{'=' * 78}\n{title}\n{'=' * 78}")


def build_cohort() -> pd.DataFrame:
    section("1. Inventario de COMAK/results/")
    inv = inventory_results()
    print(f"  Carpetas de sujeto: {len(inv)}  (directas {(~inv.is_mirror).sum()}, "
          f"mirror {inv.is_mirror.sum()})")
    print(f"  Con IK: {inv.has_ik.sum()} | con COMAK (states >{config.MIN_BYTES_COMAK_STATES} B): "
          f"{inv.has_comak.sum()} | con JM (ForceReporter >{config.MIN_BYTES_JM_FORCES} B): "
          f"{inv.has_jm.sum()}")
    print(f"  Con .vtp de contacto en joint_mechanics/: {(inv.n_contact_vtp > 0).sum()}")

    section("2. Sujetos con carpeta directa Y _mirror")
    dup = inv[inv.subject.duplicated(keep=False)]
    inv["dup_direct_and_mirror"] = inv.subject.isin(dup.subject)
    if dup.empty:
        print("  Ninguno.")
    else:
        print("  [DECISIÓN DE MAYRA] — estos sujetos tienen ambas carpetas:")
        print(dup[["subject", "results_folder", "has_ik", "has_comak", "has_jm"]]
              .to_string(index=False))

    section("3. Fuentes de metadatos")
    redcap, enc = load_redcap()
    print(f"  REDCap: {len(redcap)} pacientes en evento basal (encoding: {enc})")
    status = load_status()
    print(f"  subject_comak_status.xlsx: {len(status)} filas")
    study2 = load_study2()
    print(f"  Estudio 2: {len(study2)} sujetos con partición")

    cohort = (inv.merge(redcap, left_on="subject", right_index=True, how="outer", indicator="_m1")
              .merge(status, left_on="subject", right_index=True, how="left")
              .merge(study2, left_on="subject", right_index=True, how="left"))
    # quedarse con sujetos que tienen carpeta de resultados o pertenecen al Estudio 2
    cohort["in_results"] = cohort["results_folder"].notna()
    cohort["in_study2"] = cohort["in_study2"].fillna(False).astype(bool)
    cohort["in_redcap"] = cohort["_m1"].isin(["both", "right_only"])
    cohort = cohort[cohort.in_results | cohort.in_study2].drop(columns="_m1")

    for col in ("is_mirror", "has_ik", "has_comak", "has_jm", "dup_direct_and_mirror"):
        cohort[col] = cohort[col].fillna(False).astype(bool)

    cohort["sex"] = cohort["redcap_sexo"].map(config.SEX_CODES)
    cohort["group"] = cohort["redcap_grupo"].map(config.GROUP_CODES)
    cohort["mirror_expected"] = cohort["oa_side"].map({"L": True, "R": False})
    return cohort.sort_values(["subject", "results_folder"]).reset_index(drop=True)


def report_discrepancies(c: pd.DataFrame) -> None:
    section("4. Discrepancias")
    r = c[c.in_results]

    no_redcap = r.loc[~r.in_redcap, "results_folder"].tolist()
    print(f"  Carpetas sin match en REDCap ({len(no_redcap)}): {no_redcap or '—'}")

    no_status = r.loc[r.oa_side.isna(), "results_folder"].tolist()
    print(f"  Carpetas sin OA Side en subject_comak_status ({len(no_status)}): {no_status or '—'}")

    bad = r[r.mirror_expected.notna() & (r.mirror_expected != r.is_mirror)]
    print(f"  is_mirror ≠ (OA Side == L) ({len(bad)}):")
    if not bad.empty:
        print(bad[["results_folder", "oa_side", "is_mirror"]].to_string(index=False))

    sx = c[c.redcap_sexo.notna() & c.status_sex.notna() & (c.redcap_sexo != c.status_sex)]
    print(f"  Sexo REDCap ≠ subject_comak_status ({len(sx)}): {sx.subject.tolist() or '—'}")
    gr = c[c.redcap_grupo.notna() & c.status_group.notna() & (c.redcap_grupo != c.status_group)]
    print(f"  Grupo REDCap ≠ subject_comak_status ({len(gr)}): {gr.subject.tolist() or '—'}")

    old = load_status(config.STATUS_XLSX_OLD)
    j = c[["subject", "oa_side"]].drop_duplicates().join(old["oa_side"].rename("oa_old"), on="subject")
    diff = j[j.oa_side.notna() & j.oa_old.notna() & (j.oa_side != j.oa_old)]
    print(f"  OA Side status (raíz) ≠ status (COMAK/python) ({len(diff)}): "
          f"{diff.subject.tolist() or '—'}")

    s2 = c[c.in_study2].drop_duplicates("subject")
    print(f"  Sujetos del Estudio 2 sin carpeta de resultados ({(~s2.in_results).sum()}): "
          f"{s2.loc[~s2.in_results, 'subject'].tolist() or '—'}")
    print(f"  Sexo en Estudio 2: {s2.sex.value_counts(dropna=False).to_dict()}")
    if (s2.sex != "F").any():
        print(f"    ⚠ No-mujeres en Estudio 2: {s2.loc[s2.sex != 'F', 'subject'].tolist()}")

    g = s2[s2.group.notna()]
    map_s2 = {"Conservador": "Conservative", "Artroplastia": "Arthroplasty",
              "Artroplástia": "Arthroplasty"}
    gdiff = g[g.s2_group.map(map_s2) != g.group]
    print(f"  Grupo Estudio 2 ≠ REDCap ({len(gdiff)}): "
          f"{gdiff[['subject', 's2_group', 'group']].values.tolist() or '—'}")

    sm = s2[s2.in_results]
    side_x = pd.crosstab(sm.s2_extremidad, sm.oa_side, dropna=False)
    print("  Crosstab extremidad (xlsx Estudio 2) × OA Side (status), Estudio 2 con resultados:")
    print("    " + side_x.to_string().replace("\n", "\n    "))


def report_crosstabs(c: pd.DataFrame) -> None:
    section("5. Crosstabs")
    # una fila por sujeto; si hay duplicado directo+mirror, cuenta como has_jm si alguno lo tiene
    per_subj = (c.groupby("subject")
                .agg(sex=("sex", "first"), in_results=("in_results", "any"),
                     in_study2=("in_study2", "first"), has_jm=("has_jm", "any"),
                     is_mirror=("is_mirror", "any"),
                     cluster_kmeans=("cluster_kmeans", "first"),
                     cluster_ward=("cluster_ward", "first"))
                .reset_index())
    res = per_subj[per_subj.in_results]

    print("\n  a) Sexo × tiene_JM (todas las carpetas de resultados)")
    print(pd.crosstab(res.sex.fillna("NA"), res.has_jm, margins=True).to_string())

    s2 = per_subj[per_subj.in_study2]
    for method in ("cluster_kmeans", "cluster_ward"):
        print(f"\n  b) {method} × tiene_JM (sujetos del Estudio 2, n={len(s2)})")
        print(pd.crosstab(s2[method], s2.has_jm, margins=True).to_string())

    s2jm = s2[s2.has_jm]
    for method in ("cluster_kmeans", "cluster_ward"):
        print(f"\n  c) {method} × directo/mirror (Estudio 2 con JM, n={len(s2jm)})")
        print(pd.crosstab(s2jm[method], s2jm.is_mirror.map({True: "mirror", False: "directo"}),
                          margins=True).to_string())

    print("\n  d) Fuera del Estudio 2 con JM, por sexo:")
    out = res[~res.in_study2 & res.has_jm]
    print(f"     {out.sex.fillna('NA').value_counts().to_dict()}  → {out.subject.tolist()}")


def main() -> None:
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    buf = io.StringIO()

    class Tee(io.TextIOBase):
        def write(self, s):
            sys.__stdout__.write(s)
            buf.write(s)
            return len(s)

    with redirect_stdout(Tee()):
        cohort = build_cohort()
        report_discrepancies(cohort)
        report_crosstabs(cohort)

        out_csv = config.OUTPUT_DIR / "cohort_table.csv"
        cohort.to_csv(out_csv, index=False)
        section("Resumen")
        print(f"  Filas en cohort_table: {len(cohort)} "
              f"({cohort.in_results.sum()} carpetas de resultados, "
              f"{(~cohort.in_results).sum()} solo Estudio 2)")
        print(f"  Sujetos únicos: {cohort.subject.nunique()}")
        print("  Exclusiones aplicadas en esta fase: ninguna (solo inventario).")
        print(f"  → {out_csv}")

    (config.OUTPUT_DIR / "phase0_summary.txt").write_text(buf.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
