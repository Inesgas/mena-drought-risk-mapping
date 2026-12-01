import pandas as pd

from mena_drought.ledger import drought_events, ledger


def test_events_need_minimum_length():
    m = pd.date_range("2005-01-01", periods=24, freq="MS")
    spei = pd.DataFrame({"country": "X", "month": m, "spei_12": [0] * 5 + [-1.5] * 6 + [0] * 5 + [-1.2] * 2 + [0] * 6})
    ev = drought_events(spei)
    assert len(ev) == 1 and ev.months.iloc[0] == 6


def test_ledger_drawdown_and_recovery():
    m = pd.date_range("2004-01-01", periods=72, freq="MS")
    s = [10.0] * 12 + list(10 - pd.Series(range(9)) * 2) + [-6.0] * 15 + [4.0] * 36
    storage = pd.DataFrame({"country": "X", "month": m, "km3_anom": s[:72]})
    ev = pd.DataFrame({"country": ["X"], "start": [m[12]], "end": [m[20]], "months": [9], "min_spei12": [-1.8]})
    row = ledger(storage, ev).iloc[0]
    assert row.drawdown_km3 == 16.0
    assert 0.5 < row.recovered_after_2y_share < 0.7
