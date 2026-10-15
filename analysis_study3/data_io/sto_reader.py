"""Lector de .sto/.mot de OpenSim sin la API de OpenSim."""
from pathlib import Path

import pandas as pd


def read_sto(path: Path | str) -> tuple[pd.DataFrame, dict]:
    """Devuelve (DataFrame con todas las columnas, header como dict).

    Valida nRows/nColumns del header contra lo leído: un archivo truncado falla aquí en
    lugar de producir curvas silenciosamente cortas.
    """
    path = Path(path)
    lines = path.read_text().splitlines()
    try:
        end = next(i for i, l in enumerate(lines) if l.strip() == "endheader")
    except StopIteration:
        raise ValueError(f"{path}: no hay línea 'endheader'") from None

    header: dict[str, str] = {"title": lines[0].strip()}
    for l in lines[1:end]:
        if "=" in l:
            k, v = l.split("=", 1)
            header[k.strip()] = v.strip()

    df = pd.read_csv(path, sep="\t", skiprows=end + 1)
    if "nRows" in header and int(header["nRows"]) != len(df):
        raise ValueError(f"{path}: header nRows={header['nRows']} pero se leyeron {len(df)}")
    if "nColumns" in header and int(header["nColumns"]) != df.shape[1]:
        raise ValueError(f"{path}: header nColumns={header['nColumns']} pero hay {df.shape[1]}")
    if "time" not in df.columns:
        raise ValueError(f"{path}: no hay columna 'time'")
    return df, header
