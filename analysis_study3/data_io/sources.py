"""Lectores de las fuentes de metadatos: REDCap, tabla de estado, Estudio 2.

Cada lector devuelve un DataFrame indexado por ID canónico (HOLOA_002, STRATO_001).
"""
import re

import pandas as pd

import config

_CANON_RE = re.compile(r"^(HOLOA|STRATO)_(\d{3})$")


def canonical_from_parts(project: str, number: int) -> str:
    return f"{project}_{number:03d}"


def canonical_from_redcap(rid: int) -> str:
    """1002 -> HOLOA_002, 2001 -> STRATO_001."""
    for project, offset in config.PROJECT_OFFSETS_REDCAP.items():
        if offset < rid < offset + 1000:
            return canonical_from_parts(project, rid - offset)
    raise ValueError(f"ID REDCap fuera de rango conocido: {rid}")


def canonical_from_study2(sid: int) -> str:
    """2 -> HOLOA_002, 2001 -> STRATO_001."""
    if 0 < sid < 1000:
        return canonical_from_parts("HOLOA", sid)
    if 2000 < sid < 3000:
        return canonical_from_parts("STRATO", sid - 2000)
    raise ValueError(f"ID del Estudio 2 fuera de rango conocido: {sid}")


def parse_results_folder(name: str) -> tuple[str, bool] | None:
    """'HOLOA_144_mirror' -> ('HOLOA_144', True). None si no es carpeta de sujeto."""
    is_mirror = name.endswith(config.MIRROR_SUFFIX)
    base = name[: -len(config.MIRROR_SUFFIX)] if is_mirror else name
    if not _CANON_RE.match(base):
        return None
    return base, is_mirror


def load_redcap() -> tuple[pd.DataFrame, str]:
    """Fila basal (inicio_arm_1) por paciente. Devuelve (df, encoding usado)."""
    raw = None
    used = None
    for enc in ("utf-8-sig", "latin-1"):
        try:
            raw = pd.read_csv(config.REDCAP_CSV, sep=";", encoding=enc, dtype=str)
            used = enc
            break
        except UnicodeDecodeError as exc:
            print(f"  [REDCap] encoding {enc} falló: {exc}")
    if raw is None:
        raise RuntimeError(f"No se pudo leer {config.REDCAP_CSV} con ningún encoding")

    base = raw[raw["redcap_event_name"] == config.REDCAP_BASELINE_EVENT].copy()
    dup = base["id_paciente"][base["id_paciente"].duplicated()]
    if not dup.empty:
        raise ValueError(f"REDCap: IDs duplicados en evento basal: {sorted(dup)}")

    base["subject"] = base["id_paciente"].astype(int).map(canonical_from_redcap)
    num = lambda s: pd.to_numeric(s, errors="coerce").astype("Int64")
    out = pd.DataFrame({
        "subject": base["subject"],
        "redcap_id": base["id_paciente"].astype(int),
        "redcap_sexo": num(base["sexo"]),
        "redcap_grupo": num(base["grupo"]),
        "redcap_extremidad1": num(base["extremidad1"]),
        "redcap_extremidad2": num(base["extremidad2"]),
        "redcap_extremidad": num(base["extremidad"]),
        "redcap_included": num(base["included"]),
    })
    return out.set_index("subject"), used


def load_status(path=config.STATUS_XLSX) -> pd.DataFrame:
    st = pd.read_excel(path, sheet_name=config.STATUS_SHEET)
    st = st[st["ID"].notna()].copy()
    st["subject"] = st["ID"].astype(int).map(canonical_from_redcap)
    if st["subject"].duplicated().any():
        raise ValueError(f"{path}: IDs duplicados {sorted(st.loc[st['subject'].duplicated(), 'subject'])}")
    out = pd.DataFrame({
        "subject": st["subject"],
        "status_sex": pd.to_numeric(st["Sex (1=M, 2=F)"], errors="coerce").astype("Int64"),
        "status_group": pd.to_numeric(
            st["Group (1=Conservative, 2=Arthroplasty)"], errors="coerce").astype("Int64"),
        "oa_side": st["OA Side"].astype("string").str.strip().str.upper(),
    })
    return out.set_index("subject")


def load_study2() -> pd.DataFrame:
    """Particiones (k-means, Ward) + disponibilidad de variables clave del Estudio 2."""
    part = pd.read_csv(config.STUDY2_PARTITIONS_CSV)
    part["subject"] = part["subject_id"].astype(int).map(canonical_from_study2)

    data = pd.read_excel(config.STUDY2_DATA_XLSX)
    data["subject"] = data[config.STUDY2_ID_COL].astype(int).map(canonical_from_study2)

    missing_in_data = sorted(set(part["subject"]) - set(data["subject"]))
    missing_in_part = sorted(set(data["subject"]) - set(part["subject"]))
    if missing_in_data or missing_in_part:
        raise ValueError(
            "Estudio 2: particiones y datos no coinciden. "
            f"Sin datos: {missing_in_data}; sin partición: {missing_in_part}")

    delta_cols = [(f"3_ a{v}", f"1_ a{v}") for v in config.KINEMATIC_VARS]
    absent = [c for pair in delta_cols for c in pair if c not in data.columns]
    if absent:
        raise ValueError(f"Estudio 2: columnas cinemáticas ausentes: {absent}")
    data["s2_has_all_deltas"] = data[[c for pair in delta_cols for c in pair]].notna().all(axis=1)
    data["s2_delta_PTILT"] = data["3_ aPTILTM"] - data["1_ aPTILTM"]

    keep = data[["subject", "GroupName", "velocity mean", "peso", "PAIN", "FU", "RI",
                 "extremidad", "k_l1", "s2_has_all_deltas", "s2_delta_PTILT"]].rename(columns={
        "GroupName": "s2_group", "velocity mean": "s2_velocity", "peso": "s2_mass",
        "PAIN": "s2_womac_pain", "FU": "s2_womac_function", "RI": "s2_womac_stiffness",
        "extremidad": "s2_extremidad", "k_l1": "s2_kl",
    })
    out = part[["subject", "cluster_kmeans", "cluster_ward"]].merge(keep, on="subject")
    out["in_study2"] = True
    return out.set_index("subject")
