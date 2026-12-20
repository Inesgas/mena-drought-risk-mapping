import numpy as np
import pandas as pd

from mena_drought.hidden_drought import green_through_drought, response_time


def test_irrigated_cell_scores_higher_than_rainfed():
    rng = np.random.default_rng(1)
    n = 240
    spei = rng.normal(0, 1, n)
    rainfed = pd.DataFrame({"cell_id": 0, "spei_6": spei, "vci_dt": np.clip(0.5 + 0.2 * spei, 0, 1)})
    irrigated = pd.DataFrame({"cell_id": 1, "spei_6": spei, "vci_dt": np.clip(0.7 + rng.normal(0, .05, n), 0, 1)})
    out = green_through_drought(pd.concat([rainfed, irrigated]), [0, 1])
    assert out.loc[1, "green_share"] > 0.9
    assert out.loc[0, "green_share"] < 0.2


def test_response_time_picks_the_scale_that_drives_ndvi():
    rng = np.random.default_rng(2)
    n = 240
    d = pd.DataFrame({"cell_id": 0, "year": np.repeat(np.arange(2001, 2021), 12)})
    for k in (1, 3, 6, 12):
        d[f"spei_{k}"] = rng.normal(0, 1, n)
    d["ndvi_z"] = d.spei_6 + rng.normal(0, .3, n)
    assert response_time(d, [0]).loc[0, "k_best"] == 6


def test_decoupling_flags_response_to_drought_not_general_greenness():
    from mena_drought.hidden_drought import decoupling
    rng = np.random.default_rng(3)
    n, cells = 288, []
    for cid in range(40):
        spei = rng.normal(0, 1, n)
        if cid == 0:      # irrigated: green whatever the weather
            vci = np.clip(0.6 + rng.normal(0, .1, n), 0, 1)
        elif cid == 1:    # often green, but browns in drought like everyone else
            vci = np.clip(0.75 + 0.25 * spei + rng.normal(0, .05, n), 0, 1)
        else:             # rain-fed: follows the water balance
            vci = np.clip(0.5 + 0.25 * spei + rng.normal(0, .05, n), 0, 1)
        cells.append(pd.DataFrame({"cell_id": cid, "date": pd.date_range("2001-01-01", periods=n, freq="MS"),
                                   "spei_6": spei, "vci_dt": vci}))
    t = decoupling(pd.concat(cells), range(40))
    assert t.loc[0, "significant"]
    assert not t.loc[1, "significant"]
