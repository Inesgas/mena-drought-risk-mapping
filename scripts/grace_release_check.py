"""Does the water bill change with the current release of the JPL mascons?

The stored record (2002-2024) was exported from Earth Engine. The operational forecast now takes the
whole record from the current release at NASA PO.DAAC (early-warning repository,
data/live/grace_podaac_1deg.parquet, copied to data/). Here the ledger is recomputed with each record,
for the same droughts and without gap filling, so that only the release differs.

Output: outputs/tables/validation_grace_release.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mena_drought import ledger  # noqa: E402

cells = pd.read_csv(ROOT / "data" / "mena_cells.csv")
old = pd.read_parquet(ROOT / "data" / "mena_grace_2002_2024.parquet")
deg = pd.read_parquet(ROOT / "data" / "grace_podaac_1deg.parquet")
new = cells[["cell_id"]].assign(deg_id=cells.cell_id // 100).merge(deg, on="deg_id")
new = new[new.date <= old.date.max()][["cell_id", "date", "tws_cm"]]
new = new[new.date.dt.to_period("M").isin(pd.to_datetime(old.date).dt.to_period("M").unique())]   # the same months

ev = pd.read_csv(ROOT / "outputs" / "tables" / "drought_water_ledger.csv", parse_dates=["start", "end"])
ev = ev[["country", "start", "end", "months", "min_spei12"]]
out = []
for name, g in (("stored export", old), ("current release", new)):
    s = ledger.country_storage(g, cells)
    led = ledger.ledger(s, ev, ledger.trends(s))
    t = ledger.trends(s).set_index("country").trend_km3_per_year
    out.append(led.assign(release=name, trend_km3_per_year=led.country.map(t))
               [["country", "start", "release", "drawdown_beyond_trend_km3", "recovered_after_2y_share", "trend_km3_per_year"]])
t = pd.concat(out).pivot_table(index=["country", "start"], columns="release",
                               values=["drawdown_beyond_trend_km3", "trend_km3_per_year"]).round(1)
t.columns = [f"{a}__{b}" for a, b in t.columns]
t.to_csv(ROOT / "outputs" / "tables" / "validation_grace_release.csv")
print(t.to_string())
