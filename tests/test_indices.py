import numpy as np
import pandas as pd

from mena_drought import indices


def _toy(n_years=24, cells=2, seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2001-01-01", periods=12 * n_years, freq="MS")
    rows = []
    for c in range(cells):
        season = 40 + 30 * np.sin(2 * np.pi * (dates.month - 1) / 12)
        rows.append(pd.DataFrame({
            "cell_id": c, "date": dates, "rainfall": np.clip(season + rng.normal(0, 15, len(dates)), 0, None),
            "pet": 120 + 60 * np.sin(2 * np.pi * (dates.month - 4) / 12), "soil": rng.gamma(2, 20, len(dates)),
            "tmax_c": 30 + rng.normal(0, 2, len(dates)), "vpd": 2 + rng.normal(0, .3, len(dates)),
            "ndvi": 0.3 + 0.1 * np.sin(2 * np.pi * (dates.month - 3) / 12) + rng.normal(0, .03, len(dates)) + 0.002 * (dates.year - 2001),
        }))
    df = pd.concat(rows, ignore_index=True)
    df["month"], df["year"] = df.date.dt.month, df.date.dt.year
    return df


def test_standardised_values_are_centred_in_reference_period():
    df = indices.add_indices(_toy())
    ref = df[df.year <= 2020]
    assert abs(ref.spei_3.mean()) < 0.1
    assert 0.8 < ref.spei_3.std() < 1.2


def test_standardisation_ignores_years_outside_reference():
    df = _toy()
    a = indices.add_indices(df)
    df2 = df.copy()
    df2.loc[df2.year > 2020, "rainfall"] = 0  # wreck the test years
    b = indices.add_indices(df2)
    pd.testing.assert_series_equal(a.loc[a.year <= 2020, "spei_1"], b.loc[b.year <= 2020, "spei_1"])


def test_vci_bounded_and_detrending_removes_greening():
    df = indices.add_detrended_vci(indices.add_indices(_toy()))
    assert df.vci.between(0, 1).all() and df.vci_dt.dropna().between(0, 1).all()
    # with a greening trend, raw VCI drifts upward over time; the detrended version should not
    raw = df.groupby("year").vci.mean()
    dt = df.groupby("year").vci_dt.mean()
    assert raw.loc[2018:2020].mean() - raw.loc[2001:2003].mean() > 0.2
    assert abs(dt.loc[2018:2020].mean() - dt.loc[2001:2003].mean()) < 0.15
