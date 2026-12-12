"""How much of each drought's storage loss was soil moisture, and how much lay deeper.

GRACE measures total water storage: soil moisture, snow, surface water (lakes, reservoirs,
wetlands) and groundwater together, and cannot tell them apart. For every drought in the water
bill, the soil-moisture and snow part is estimated over the same months and in the same way (seasonal
cycle removed, background trend removed, before-drought mean against the three-month average at the
GRACE low point), from two sources:

  ERA5-Land   soil water in four layers to 2.89 m and snow water equivalent, summed over every land
              pixel of the country (data/era5land_country_water_2002_2024.csv)
  TerraClimate root-zone soil moisture over the vegetated cells, which hold nearly all of it

What remains after removing it is groundwater and surface water together. Separating those two
needs reservoir and well records, which are not used here.

Output: outputs/tables/storage_components.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KM_PER_DEG = 111.32


def deseasonalise_detrend(s: pd.Series):
    a = s - s.groupby(s.index.month).transform("mean")
    t = (a.index - a.index[0]).days / 365.25
    return a, np.polyfit(t, a.values, 1)[0]


def loss(series: pd.Series, start, low_t) -> float:
    a, slope = deseasonalise_detrend(series)
    before = a[(a.index >= start - pd.DateOffset(months=3)) & (a.index < start)].mean()
    low = a.rolling(3, center=True, min_periods=3).mean().get(low_t, np.nan)
    years = (low_t - (start - pd.DateOffset(months=2))).days / 365.25
    return (before - low) + slope * years      # drawdown beyond the background trend


era = pd.read_csv(ROOT / "data" / "era5land_country_water_2002_2024.csv", parse_dates=["date"])
era["water"] = era.soil_km3 + era.snow_km3
era = era.set_index("date")

cells = pd.read_csv(ROOT / "data" / "mena_cells.csv")
cells["area_km2"] = (KM_PER_DEG * 0.25) ** 2 * np.cos(np.radians(cells.lat)) * cells.land_frac
g = pd.read_parquet(ROOT / "data" / "mena_monthly_grid_2001_2024.parquet", columns=["cell_id", "date", "soil"])
g["date"] = pd.to_datetime(g.date)
g = g[g.date >= "2002-01-01"].merge(cells[["cell_id", "country", "area_km2"]], on="cell_id")
g["km3"] = g.soil * g.area_km2 * 1e-6
tc = g.groupby(["country", "date"]).km3.sum()

led = pd.read_csv(ROOT / "outputs" / "tables" / "validation_ledger_uncertainty.csv", parse_dates=["start", "end", "lowest_month"])
led = led[led.clear_of_noise_2sigma]
rows = []
for r in led.itertuples():
    total = r.drawdown_beyond_trend_debiased_km3
    e5 = loss(era[era.country == r.country].water, r.start, r.lowest_month)
    t5 = loss(tc.loc[r.country], r.start, r.lowest_month)
    lo, hi = sorted([e5, t5])
    rows.append({"country": r.country, "start": r.start.date(), "end": r.end.date(),
                 "total_storage_loss_km3": round(total, 1),
                 "soil_snow_loss_era5land_km3": round(e5, 1), "soil_loss_terraclimate_km3": round(t5, 1),
                 "deeper_loss_km3_low": round(total - hi, 1), "deeper_loss_km3_high": round(total - lo, 1),
                 "soil_share_era5land": round(e5 / total, 2)})
t = pd.DataFrame(rows)
t.to_csv(ROOT / "outputs" / "tables" / "storage_components.csv", index=False)
print(t.to_string(index=False))
