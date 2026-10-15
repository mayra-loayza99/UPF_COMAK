"""Inventario de COMAK/results/: qué etapas del pipeline existen por carpeta."""
import os
from pathlib import Path

import pandas as pd

import config
from data_io.sources import parse_results_folder


def _size(path: Path) -> int:
    return path.stat().st_size if path.is_file() else 0


def _first(folder: Path, suffix: str) -> Path | None:
    """Único archivo walking_*<suffix> en folder; error si hay más de uno."""
    if not folder.is_dir():
        return None
    hits = [folder / n for n in os.listdir(folder) if n.startswith("walking_") and n.endswith(suffix)
            and not n.startswith("walking_settle")]
    if len(hits) > 1:
        raise ValueError(f"{folder}: más de un archivo *{suffix}: {[h.name for h in hits]}")
    return hits[0] if hits else None


def inventory_folder(folder: Path) -> dict:
    ik_dir = folder / "comak_inverse_kinematics"
    comak_dir = folder / "comak"
    jm_dir = folder / "joint_mechanics"

    ik = _first(ik_dir, "_ik.mot")
    states = _first(comak_dir, "_states.sto")
    jm = _first(jm_dir, "_ForceReporter_forces.sto")

    n_vtp = n_contact_vtp = 0
    if jm_dir.is_dir():
        with os.scandir(jm_dir) as it:
            for e in it:
                if e.name.endswith(".vtp"):
                    n_vtp += 1
                    if "_contact_" in e.name:
                        n_contact_vtp += 1

    row = {
        "ik_bytes": _size(ik) if ik else 0,
        "comak_states_bytes": _size(states) if states else 0,
        "jm_forces_bytes": _size(jm) if jm else 0,
        "n_jm_vtp": n_vtp,
        "n_contact_vtp": n_contact_vtp,
        "extra_dirs": ";".join(sorted(
            d for d in os.listdir(folder)
            if (folder / d).is_dir() and d not in
            {"comak", "comak_inverse_kinematics", "joint_mechanics", "graphics"})),
    }
    for kind in ("activation", "force", "kinematics", "values"):
        row[f"comak_{kind}"] = _first(comak_dir, f"_{kind}.sto") is not None

    row["has_ik"] = row["ik_bytes"] >= config.MIN_BYTES_IK
    row["has_comak"] = row["comak_states_bytes"] >= config.MIN_BYTES_COMAK_STATES
    row["has_jm"] = row["jm_forces_bytes"] >= config.MIN_BYTES_JM_FORCES
    return row


def inventory_results() -> pd.DataFrame:
    rows, skipped = [], []
    for name in sorted(os.listdir(config.RESULTS_DIR)):
        folder = config.RESULTS_DIR / name
        if not folder.is_dir():
            continue
        parsed = parse_results_folder(name)
        if parsed is None:
            skipped.append(name)
            continue
        subject, is_mirror = parsed
        rows.append({"subject": subject, "results_folder": name, "is_mirror": is_mirror,
                     **inventory_folder(folder)})
    if skipped:
        print(f"  [inventario] carpetas ignoradas (nombre no reconocido): {skipped}")
    return pd.DataFrame(rows)
