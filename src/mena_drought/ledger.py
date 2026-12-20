"""Drought water ledger: how much water storage each country drew down during each drought, and how much came back.

GRACE/GRACE-FO mascons are ~3 degrees, so a country total is far more reliable than a single grid cell.
Storage is converted from equivalent water height to volume using each cell's land area.
"""
import numpy as np, pandas as pd

from .grid import area_km2 as _area, step as _step

MIN_SQ_DEG = 10  # GRACE mascons are ~3 degrees; countries smaller than this are below the satellite's footprint


def country_storage(grace: pd.DataFrame, cells: pd.DataFrame) -> pd.DataFrame:
    """grace: cell_id, date, tws_cm (equivalent water height anomaly). Returns country totals in km3."""
    g = grace.dropna(subset=["tws_cm"]).copy()
    g["date"] = pd.to_datetime(g.date)
    g["month"] = g.date.dt.to_period("M").dt.to_timestamp()
    if "tws_filled" not in g:
        g["tws_filled"] = False
    g = g.groupby(["cell_id", "month"], as_index=False).agg(tws_cm=("tws_cm", "mean"), tws_filled=("tws_filled", "max"))
    c = cells.set_index("cell_id")
    g = g[g.cell_id.isin(c.index)]
    area_km2 = _area(c)
    g["km3"] = g.tws_cm / 1e5 * g.cell_id.map(area_km2)  # cm -> km, times km2
    big = c.country.value_counts() * _step(c) ** 2
    big = set(big[big >= MIN_SQ_DEG].index)
    g = g[g.cell_id.map(c.country).isin(big)]
    s = (g.assign(country=g.cell_id.map(c.country)).groupby(["country", "month"])
         .agg(km3=("km3", "sum"), filled=("tws_filled", "max")).reset_index())
    # remove the mean seasonal cycle so that drawdown is measured against a normal year
    s["cal"] = s.month.dt.month
    s["km3_anom"] = s.km3 - s.groupby(["country", "cal"]).km3.transform("mean")
    return s.drop(columns="cal")

def drought_events(spei: pd.DataFrame, threshold=-1.0, min_months=4) -> pd.DataFrame:
    """spei: country, month, spei_12 (area-weighted country mean). Events are runs below the threshold."""
    ev = []
    for c, g in spei.sort_values("month").groupby("country"):
        dry = (g.spei_12 <= threshold).to_numpy(); months = g.month.to_numpy()
        i = 0
        while i < len(dry):
            if dry[i]:
                j = i
                while j + 1 < len(dry) and dry[j + 1]: j += 1
                if j - i + 1 >= min_months:
                    ev.append((c, pd.Timestamp(months[i]), pd.Timestamp(months[j]), j - i + 1, g.spei_12.iloc[i:j + 1].min()))
                i = j + 1
            else:
                i += 1
    return pd.DataFrame(ev, columns=["country", "start", "end", "months", "min_spei12"])

def ledger(storage: pd.DataFrame, events: pd.DataFrame, trend: pd.DataFrame | None = None) -> pd.DataFrame:
    """One row per drought: storage before, the low point, the drawdown, and how much returned two years later.

    The low point is the lowest three-month average, not the lowest single month: picking the
    minimum of noisy monthly values would make every drawdown look larger than it is. What noise
    still adds through that choice is estimated and removed in scripts/validate.py
    (selection_bias_km3), which needs the monthly GRACE uncertainty.

    Where a country's aquifers are in long-term decline, part of any drawdown would have happened anyway.
    drawdown_beyond_trend_km3 removes that background decline (the country's 2002-2024 linear trend),
    so it is the part of the loss that goes with the drought itself.
    """
    slope = {} if trend is None else trend.set_index("country").trend_km3_per_year.to_dict()
    rows = []
    for e in events.itertuples():
        sc = storage[storage.country == e.country].set_index("month").sort_index()
        s = sc.km3_anom
        fl = sc.filled if "filled" in sc else pd.Series(False, index=sc.index)
        before = s[(s.index >= e.start - pd.DateOffset(months=3)) & (s.index < e.start)]
        during = s[(s.index >= e.start) & (s.index <= e.end + pd.DateOffset(months=3))]
        after = s[(s.index > e.end + pd.DateOffset(months=21)) & (s.index <= e.end + pd.DateOffset(months=27))]
        if len(before) < 2 or len(during) < 3:
            continue
        smooth = s.rolling(3, center=True, min_periods=3).mean().reindex(during.index).dropna()
        if smooth.empty:
            continue
        low_t = smooth.idxmin()
        drawdown = before.mean() - smooth.min()
        years_to_low = (low_t - (e.start - pd.DateOffset(months=2))).days / 365.25
        expected_loss = -slope.get(e.country, 0.0) * years_to_low
        beyond = drawdown - expected_loss
        # regained from the same three-month low the drawdown is measured to
        rec = (after.mean() - smooth.min()) / drawdown if len(after) >= 2 and drawdown > 0 else np.nan
        used_before = fl.reindex(before.index)
        rows.append({"country": e.country, "start": e.start.date(), "end": e.end.date(), "months": e.months,
                     "months_before": len(before), "months_searched": len(smooth),
                     "filled_share_before": round(float(used_before.mean()), 2),
                     "low_month_filled": bool(fl.get(low_t, False)),
                     "min_spei12": round(e.min_spei12, 2), "lowest_month": low_t.date(),
                     "drawdown_km3": round(drawdown, 1), "background_decline_km3": round(expected_loss, 1),
                     "drawdown_beyond_trend_km3": round(beyond, 1),
                     "recovered_after_2y_share": round(rec, 2) if not np.isnan(rec) else np.nan})
    return pd.DataFrame(rows)

def trends(storage: pd.DataFrame) -> pd.DataFrame:
    out = []
    for c, g in storage.groupby("country"):
        t = (g.month - pd.Timestamp("2002-01-01")).dt.days / 365.25
        if len(g) < 60: continue
        b = np.polyfit(t, g.km3_anom, 1)[0]
        out.append((c, round(b, 2), len(g)))
    return pd.DataFrame(out, columns=["country", "trend_km3_per_year", "months"])
