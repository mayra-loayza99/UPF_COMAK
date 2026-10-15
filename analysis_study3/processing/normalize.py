"""Normalización temporal al ciclo 0–100 % y a peso corporal.

Replica la lógica de plot_all_patients_*_save_data.m:
    t_norm = (t - t(1)) / (t(end) - t(1)) * 100
    fit(t_norm, y, fittype('linearinterp')); feval(fit, linspace(0, 100, 100))
"""
import numpy as np
import pandas as pd

import config


def cycle_axis(n: int = config.N_POINTS) -> np.ndarray:
    return np.linspace(0.0, 100.0, n)


def to_cycle(df: pd.DataFrame, n: int = config.N_POINTS) -> pd.DataFrame:
    """Remuestrea todas las columnas (salvo time) a n puntos del ciclo; índice = % ciclo."""
    t = df["time"].to_numpy(dtype=float)
    if len(t) < 2 or not np.all(np.diff(t) > 0):
        raise ValueError("time no es estrictamente creciente (o < 2 muestras)")
    t_norm = (t - t[0]) / (t[-1] - t[0]) * 100.0
    x = cycle_axis(n)
    cols = [c for c in df.columns if c != "time"]
    out = {c: np.interp(x, t_norm, df[c].to_numpy(dtype=float)) for c in cols}
    return pd.DataFrame(out, index=pd.Index(x, name="cycle_pct"))


def body_weight_newtons(mass_kg: float) -> float:
    if not np.isfinite(mass_kg) or mass_kg <= 0:
        raise ValueError(f"masa inválida: {mass_kg}")
    return mass_kg * config.GRAVITY
