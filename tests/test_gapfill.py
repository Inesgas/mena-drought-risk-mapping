import numpy as np
import pandas as pd

from mena_drought import gapfill


def _grace(missing):
    idx = pd.date_range("2002-04-01", "2024-09-01", freq="MS")
    t = np.arange(len(idx))
    rows = []
    for cid in (1, 2):
        v = 0.05 * t + 3 * np.sin(2 * np.pi * t / 12) + cid
        rows += [dict(cell_id=cid, date=d, tws_cm=x) for d, x in zip(idx, v) if d not in missing]
    return pd.DataFrame(rows), idx


def test_filled_values_are_flagged_and_observed_values_untouched():
    gap = set(pd.date_range("2010-01-01", "2010-02-01", freq="MS"))
    raw, idx = _grace(gap)
    w = gapfill.grace_monthly(raw)
    f = gapfill.fill_grace_wide(w, "linear", None)
    assert f.notna().all().all()
    pd.testing.assert_frame_equal(f[w.notna()].dropna(how="all"), w.dropna(how="all"))


def test_harmonic_recovers_a_long_gap_in_a_seasonal_series():
    gap = set(pd.date_range("2017-07-01", "2018-05-01", freq="MS"))
    raw, idx = _grace(gap)
    w = gapfill.grace_monthly(raw)
    lin = gapfill.fill_grace_wide(w, "linear", None)
    har = gapfill.fill_grace_wide(w, "harmonic", None)
    rows = w.index.isin(list(gap))
    t = np.arange(len(w))[rows]
    truth = 0.05 * t + 3 * np.sin(2 * np.pi * t / 12) + 1
    assert np.abs(har.iloc[rows, 0] - truth).max() < 0.5
    assert np.abs(lin.iloc[rows, 0] - truth).max() > 1.0


def test_ssa_fills_a_gap_in_a_seasonal_series():
    from mena_drought import imputers
    t = np.arange(240)
    x = 2 * np.sin(2 * np.pi * t / 12) + 0.01 * t
    y = x.copy()
    y[100:111] = np.nan
    f = imputers.ssa_fill(y)
    assert np.abs(f[100:111] - x[100:111]).max() < 0.3


def test_dineof_recovers_a_low_rank_field():
    from mena_drought import imputers
    rng = np.random.default_rng(0)
    A = rng.normal(size=(120, 3)) @ rng.normal(size=(3, 40))
    B = A.copy()
    miss = rng.random(A.shape) < 0.05
    B[miss] = np.nan
    F = imputers.dineof(B)
    assert np.sqrt(np.mean((F[miss] - A[miss]) ** 2)) < 0.1 * A.std()
