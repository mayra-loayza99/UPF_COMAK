import numpy as np
import pandas as pd
import pytest
from scipy.interpolate import interp1d

import config
from processing.normalize import body_weight_newtons, cycle_axis, to_cycle


def _df(n=57, seed=0):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(4.2, 5.4, n))
    t[0], t[-1] = 4.2, 5.4
    return pd.DataFrame({"time": t, "y": np.sin(3 * t) + rng.normal(0, .01, n), "z": t ** 2})


def test_axis_is_100_points_0_to_100():
    x = cycle_axis()
    assert len(x) == config.N_POINTS == 100
    assert x[0] == 0 and x[-1] == 100


def test_matches_independent_linear_interpolation():
    df = _df()
    out = to_cycle(df)
    t_norm = (df.time - df.time.iloc[0]) / (df.time.iloc[-1] - df.time.iloc[0]) * 100
    ref = interp1d(t_norm, df.y, kind="linear")(cycle_axis())
    np.testing.assert_allclose(out.y.to_numpy(), ref, rtol=0, atol=1e-12)
    assert out.index.name == "cycle_pct" and "time" not in out.columns


def test_endpoints_are_preserved():
    df = _df()
    out = to_cycle(df)
    assert out.y.iloc[0] == pytest.approx(df.y.iloc[0])
    assert out.y.iloc[-1] == pytest.approx(df.y.iloc[-1])


def test_linear_signal_is_exact():
    t = np.linspace(2.0, 3.0, 31)
    out = to_cycle(pd.DataFrame({"time": t, "y": 7 * (t - 2.0)}))
    np.testing.assert_allclose(out.y.to_numpy(), 7 * cycle_axis() / 100, atol=1e-12)


@pytest.mark.parametrize("bad", [[0, 1, 1, 2], [0, 2, 1, 3], [5.0]])
def test_non_increasing_time_raises(bad):
    with pytest.raises(ValueError):
        to_cycle(pd.DataFrame({"time": bad, "y": np.arange(len(bad), dtype=float)}))


def test_body_weight():
    assert body_weight_newtons(70.0) == pytest.approx(686.7)
    for bad in (0, -3, float("nan")):
        with pytest.raises(ValueError):
            body_weight_newtons(bad)
