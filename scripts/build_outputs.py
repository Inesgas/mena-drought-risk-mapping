"""Every table and figure in outputs/, built from the files in data/.

The inputs in data/ were exported from Google Earth Engine by notebooks/01_earth_engine_export.ipynb.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import kendalltau, theilslopes

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mena_drought import hidden_drought as hd  # noqa: E402
from mena_drought import gapfill, grid as gridgeo, indices, ledger, quality  # noqa: E402
from mena_drought.grid_maps import INK, MUTED, cell_map, style  # noqa: E402
from mena_drought.credit import save_figure  # noqa: E402

DATA, FIG, TAB = ROOT / "data", ROOT / "outputs" / "figures", ROOT / "outputs" / "tables"
REF = (2001, 2020)
style()


def save(fig, name):
    save_figure(fig, FIG / f"{name}.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def map_figure(name, values, column, cmap, norm, title, label, note, cells, ticks=None, ticklabels=None, dots=None,
               labels=None, extend="neither"):
    fig = plt.figure(figsize=(11, 5.4))
    ax = fig.add_axes([0.01, 0.17, 0.98, 0.74])
    sm = cell_map(ax, values, column, cmap, norm, cells, "", dots=dots, labels=labels)
    fig.text(0.012, 0.965, title, fontsize=14, fontweight="semibold", color=INK, va="top")
    cax = fig.add_axes([0.30, 0.095, 0.40, 0.025])
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal", extend=extend)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0, labelsize=8.5)
    cb.set_label(label, fontsize=9, color=INK, labelpad=6)
    cb.ax.xaxis.set_label_position("top")
    if ticks is not None:
        cb.set_ticks(ticks); cb.set_ticklabels(ticklabels)
    fig.text(0.012, 0.02, note, fontsize=8, color=MUTED, va="bottom", wrap=True)
    save(fig, name)


def et_beyond_rain(wapor: pd.DataFrame, grid: pd.DataFrame) -> pd.DataFrame:
    """Mean annual WaPOR actual ET minus CHIRPS rainfall, 2018-2024, per cell.

    WaPOR v3 dekadal layers are mm/day; dekads 1 and 2 are 10 days long, the third runs to month end.
    """
    w = wapor.copy()
    day = w.date.dt.day
    w["days"] = np.where(day < 21, 10, (w.date + pd.offsets.MonthEnd(0)).dt.day - 20)
    w["mm"] = w.aeti_mm_day * w.days
    w = w[w.date.dt.year.between(2018, 2024)]
    et = w.groupby(["cell_id", w.date.dt.year]).mm.sum().groupby("cell_id").mean()
    g = grid.assign(date=pd.to_datetime(grid.date))
    g = g[g.date.dt.year.between(2018, 2024)]
    rain = g.groupby(["cell_id", g.date.dt.year]).rainfall.sum().groupby("cell_id").mean()
    return pd.DataFrame({"wapor_et_mm_yr": et, "rain_mm_yr": rain, "et_beyond_rain_mm": et - rain}).round(1)


def hidden_areas(summary: pd.DataFrame) -> pd.DataFrame:
    """Group significant hidden-drought cells into areas (cells touching at a side or corner) and say
    what the water use suggests. Neighbouring cells share their weather and often their water
    source, so an area, not a cell, is the unit to count.

    water_beyond_rain, from the median WaPOR evapotranspiration minus rainfall of the area's cells:
      strong (over 100 mm a year)  the land uses water that did not fall on it: irrigation or wetland
      some (0-100 mm)              mixed, or irrigated fields that fill only part of each cell
      none (0 or less)             green without extra water: humid land, groundwater-fed natural
                                   vegetation, or noise
    """
    sig = summary[summary.significant == True].copy()
    step = gridgeo.step(summary)
    key = {(int(np.floor(r.lon / step)), int(np.floor(r.lat / step))): r.cell_id for r in sig.itertuples()}
    label, area = {}, 0
    for start in key:
        if key[start] in label:
            continue
        area += 1
        stack = [start]
        while stack:
            i, j = stack.pop()
            if (i, j) not in key or key[(i, j)] in label:
                continue
            label[key[(i, j)]] = area
            stack += [(i + di, j + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1) if di or dj]
    sig["area"] = sig.cell_id.map(label)
    agg = dict(cells=("cell_id", "size"), country=("country", lambda c: c.mode().iloc[0]),
               lon=("lon", "mean"), lat=("lat", "mean"), green_share=("green_share", "median"),
               drought_response=("drought_response", "median"))
    if "et_beyond_rain_mm" in sig:
        agg["et_beyond_rain_mm"] = ("et_beyond_rain_mm", "median")
    out = sig.groupby("area").agg(**agg).sort_values("cells", ascending=False)
    if "et_beyond_rain_mm" in out:
        out["water_beyond_rain"] = np.select([out.et_beyond_rain_mm > 100, out.et_beyond_rain_mm > 0],
                                             ["strong", "some"], "none")
    out.round(2).to_csv(TAB / "hidden_drought_areas.csv")
    return out


def ledger_figure(storage, events, trends, led=None):
    """Small multiples: storage anomaly, its trend, drought spans, and the drawdown of each clear event."""
    show = ["Morocco", "Algeria", "Tunisia", "Libya", "Syria", "Iraq", "Iran", "Saudi Arabia"]
    show = [c for c in show if c in set(storage.country)]
    fig, axes = plt.subplots(4, 2, figsize=(13, 9.2), sharex=True)
    fig.subplots_adjust(hspace=0.42, wspace=0.14)
    clear = None
    if led is not None and "clear_of_noise_2sigma" in led:
        clear = led[led.clear_of_noise_2sigma]
    for ax, c in zip(axes.T.ravel(), show):
        st = storage[storage.country == c].sort_values("month")
        for e in events[events.country == c].itertuples():
            ax.axvspan(e.start, e.end, color="#f0b37e", alpha=0.32, lw=0)
        t_yr = (st.month - st.month.min()).dt.days / 365.25
        slope = trends.set_index("country").trend_km3_per_year.get(c, np.nan)
        b = np.polyfit(t_yr, st.km3_anom, 1)
        ax.plot(st.month, np.polyval(b, t_yr), color="#8c8478", lw=0.9, ls=(0, (4, 3)))
        ax.plot(st.month, st.km3_anom, color="#0b3c5d", lw=1.25, zorder=3)
        if "filled" in st:
            f = st[st.filled]
            ax.scatter(f.month, f.km3_anom, s=7, color="#d1495b", zorder=4, lw=0)
        if clear is not None:
            for k, e in enumerate(clear[clear.country == c].sort_values("lowest_month").itertuples()):
                low = pd.Timestamp(e.lowest_month)
                y = st.set_index("month").km3_anom.rolling(3, center=True).mean().get(low, np.nan)
                dx = -14 if k % 2 == 0 else 14
                km3 = getattr(e, "drawdown_beyond_trend_debiased_km3", e.drawdown_beyond_trend_km3)
                ax.annotate(f"−{km3:.0f} km³", (low, y), (dx, -15), textcoords="offset points",
                            ha="center", fontsize=8, color="#7a2e1f", fontweight="semibold", zorder=5)
        ax.set_title(f"{c}", loc="left", fontsize=11)
        ax.text(1, 1.04, f"trend {slope:+.1f} km³/yr", transform=ax.transAxes, ha="right", fontsize=8.5, color=MUTED)
        ax.axhline(0, color="#c9c3b8", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#eeeae3", lw=0.6)
        ax.margins(y=0.22)
    fig.suptitle("Water stored on land, by country (GRACE/GRACE-FO)", x=0.07, ha="left", y=0.995,
                 fontsize=14, fontweight="semibold", color=INK)
    fig.text(0.07, 0.968, "km³ relative to each calendar month's 2002–2024 mean. Shaded: drought (country SPEI-12 ≤ −1 for "
             "4+ months). Dashed: long-term trend. Red dots: months filled across gaps.\nLabels: drawdown beyond the trend "
             "to the lowest three-month average, corrected for noise, where it exceeds twice its uncertainty.", fontsize=8.5, color=MUTED, ha="left", va="top", linespacing=1.4)
    save(fig, "storage_and_droughts")


def main():
    FIG.mkdir(parents=True, exist_ok=True); TAB.mkdir(parents=True, exist_ok=True)
    grid, qlog = gapfill.load_filled_grid(DATA, TAB)
    cells_all = pd.read_csv(DATA / "mena_cells.csv")
    pd.Series(qlog).to_csv(TAB / "quality_log.csv", header=["count"])
    df = indices.prepare(grid, cells_all)
    df = indices.add_indices(df, REF)
    df = indices.add_detrended_vci(df, REF)

    cells = df.groupby("cell_id")[["lon", "lat", "country", "veg_frac", "crop_frac", "land_frac"]].first().reset_index()
    n_vci = df.groupby("cell_id").vci_dt.count()
    cells["vegetated"] = cells.cell_id.map(n_vci).ge(200) & cells.veg_frac.ge(0.1)
    veg_ids = cells.loc[cells.vegetated, "cell_id"]
    backdrop = cells[["lon", "lat", "country"]]

    # drought frequency and trends
    freq = df.groupby("cell_id").agg(met_drought_share=("spei_3", lambda s: (s <= -1).mean()),
                                     veg_drought_share=("vci_dt", lambda s: (s < 0.2).mean()))
    # December SPEI-12 is the standardised water balance of the calendar year: one value per year and
    # no overlap between years (an annual mean of monthly SPEI-12 shares half its months with the
    # year before, which makes trend tests far too confident)
    ann = df[df.month == 12][["cell_id", "year", "spei_12"]].rename(columns={"spei_12": "spei12"})
    tr = []
    for cid, g in ann.dropna().groupby("cell_id"):
        tr.append((cid, theilslopes(g.spei12, g.year)[0] * 10, kendalltau(g.year, g.spei12).pvalue))
    tr = pd.DataFrame(tr, columns=["cell_id", "spei12_trend_per_decade", "spei12_trend_p"]).set_index("cell_id")
    # field significance: Benjamini-Hochberg across vegetated cells at a 10% false-discovery rate
    pv = tr.spei12_trend_p[tr.index.isin(veg_ids)].sort_values()
    ok = pv.to_numpy() <= 0.10 * np.arange(1, len(pv) + 1) / len(pv)
    cut = pv.to_numpy()[ok].max() if ok.any() else -1
    tr["spei12_trend_fdr"] = tr.index.isin(veg_ids) & (tr.spei12_trend_p <= cut)
    resp = hd.response_time(df, veg_ids, REF)
    green = hd.green_through_drought(df, veg_ids)
    summary = cells.join(freq, on="cell_id").join(tr, on="cell_id").join(resp, on="cell_id").join(green, on="cell_id")
    wapor = DATA / "mena_wapor_2018_2025.parquet"
    if wapor.exists():
        summary = summary.join(et_beyond_rain(pd.read_parquet(wapor), grid), on="cell_id")
    summary.loc[~summary.vegetated, ["veg_drought_share"]] = np.nan
    sig = hd.decoupling(df, veg_ids)
    sig["drought_response"] = sig.green_share_dry - sig.green_share_other
    summary = summary.join(sig[["green_share_other", "drought_response", "log_odds_ratio", "p_value", "significant"]],
                           on="cell_id")
    summary["significant"] = summary.significant.fillna(False).astype(bool)
    summary.round(4).to_csv(TAB / "cell_summary.csv", index=False)
    hidden_areas(summary)
    gpath = DATA / "mena_grace_2002_2024.parquet"
    raw = grid.assign(ndvi=grid.ndvi.mask(grid.ndvi_filled))  # completeness of what was observed, before filling
    comp = quality.completeness(raw[raw.cell_id.isin(cells.cell_id)], cells, pd.read_parquet(gpath) if gpath.exists() else None)
    comp.to_csv(TAB / "data_completeness_by_cell.csv")
    comp.groupby("country").mean(numeric_only=True).drop(columns=["lon", "lat"]).round(3).to_csv(TAB / "data_completeness_by_country.csv")

    veg = summary[summary.vegetated]
    map_figure("hidden_drought_map", veg, "drought_response", "YlGnBu", plt.Normalize(-0.6, 0.05),
               "Where vegetation barely reacts to meteorological drought, 2001–2024",
               "change in the share of green months, dry months against the cell's other months",
               "Dry month: SPEI-6 ≤ −1. Green: detrended VCI ≥ 0.5. Dots: vegetation reacts to drought significantly less than vegetated land in general (odds ratio against the cell's own other months, persistence-adjusted, false-discovery rate 10%). Data: MODIS, CHIRPS, TerraClimate.",
               backdrop, dots=veg[veg.significant == True],
               labels=["nile_delta", "fayoum", "tabuk", "hauran", "caspian", "golestan", "gezira"])
    kcat = plt.matplotlib.colors.ListedColormap(["#f2c14e", "#7fb685", "#2f7f9d", "#22325c"])
    map_figure("response_time_map", veg.assign(kc=veg.k_best.map({1: 0, 3: 1, 6: 2, 12: 3})), "kc", kcat,
               plt.Normalize(-0.5, 3.5), "How long vegetation remembers a dry spell",
               "SPEI period (months) that best tracks NDVI",
               "Best correlation between NDVI anomaly and SPEI-1, -3, -6 or -12, fitted on 2001–2020.", backdrop,
               ticks=[0, 1, 2, 3], ticklabels=["1", "3", "6", "12"])
    map_figure("spei_trend_map", summary, "spei12_trend_per_decade", "BrBG", plt.Normalize(-1.2, 1.2),
               "Change in the climatic water balance, 2001–2024", "SPEI-12 change per decade",
               "Theil–Sen slope of December SPEI-12, the water balance of each calendar year (CHIRPS, TerraClimate). "
               "Dots: vegetated cells with a significant trend (Mann–Kendall, 10% false-discovery rate).",
               backdrop, extend="both", dots=summary.loc[summary.spei12_trend_fdr.fillna(False).astype(bool), ["lon", "lat"]])

    if "et_beyond_rain_mm" in summary:
        map_figure("et_beyond_rain_map", veg, "et_beyond_rain_mm", "RdBu_r", plt.matplotlib.colors.TwoSlopeNorm(0, -400, 600),
                   "Water used beyond local rainfall, 2018–2024", "ET minus rainfall (mm/yr)",
                   "WaPOR v3 actual ET minus CHIRPS rainfall. Red: more water evaporates than falls, so it comes from rivers, reservoirs or aquifers.",
                   backdrop, labels=["nile_delta", "mesopotamia", "khuzestan", "gezira"], extend="both")

    # country drought timeline
    order = ["Morocco", "Algeria", "Tunisia", "Libya", "Egypt", "Syria", "Iraq", "Jordan", "Iran",
             "Saudi Arabia", "Yemen", "Sudan", "Mauritania"]
    d = df[df.cell_id.isin(veg_ids)]
    yr = d.assign(dry=d.vci_dt < 0.35).groupby(["country", "year"]).dry.mean().unstack()
    yr = yr.reindex([c for c in order if c in yr.index])
    yr.round(3).to_csv(TAB / "country_drought_by_year.csv")
    fig, ax = plt.subplots(figsize=(10, 4.2))
    im = ax.imshow(yr.values, aspect="auto", cmap="OrRd", vmin=0, vmax=0.8)
    ax.set_yticks(range(len(yr))); ax.set_yticklabels(yr.index)
    ax.set_xticks(range(0, yr.shape[1], 2)); ax.set_xticklabels(yr.columns[::2])
    ax.set_title("Share of vegetated land in drought (detrended VCI < 0.35), by year", loc="left", fontsize=11)
    fig.colorbar(im, ax=ax, shrink=0.8, pad=0.01).set_label("share of vegetated cells")
    for s in ax.spines.values():
        s.set_visible(False)
    save(fig, "country_drought_timeline")

    # drought water ledger (GRACE/GRACE-FO)
    grace = DATA / "mena_grace_2002_2024.parquet"
    if grace.exists():
        filled = gapfill.load_filled_grace(DATA, TAB, grid, cells)
        storage = ledger.country_storage(filled, cells)
        unfilled = ledger.country_storage(pd.read_parquet(grace), cells)
        w = np.cos(np.radians(df.lat))
        spei = (df.assign(w=w, ws=df.spei_12 * w).groupby(["country", "date"])[["ws", "w"]].sum()
                .pipe(lambda x: (x.ws / x.w).rename("spei_12")).reset_index().rename(columns={"date": "month"}))
        spei = spei[spei.country.isin(set(storage.country))]
        events = ledger.drought_events(spei)
        trends = ledger.trends(storage)
        led = ledger.ledger(storage, events, trends)
        led.to_csv(TAB / "drought_water_ledger.csv", index=False)
        # the same ledger without filling, to show what the filled months change
        led0 = ledger.ledger(unfilled, events, ledger.trends(unfilled))
        cmp = led.merge(led0, on=["country", "start"], how="outer", suffixes=("", "_unfilled"))
        cmp[["country", "start", "end", "filled_share_before", "low_month_filled", "drawdown_beyond_trend_km3",
             "drawdown_beyond_trend_km3_unfilled", "recovered_after_2y_share", "recovered_after_2y_share_unfilled"]
            ].to_csv(TAB / "gapfill_effect_on_ledger.csv", index=False)
        trends.to_csv(TAB / "storage_trends.csv", index=False)
        storage.assign(km3=storage.km3.round(2), km3_anom=storage.km3_anom.round(2)).to_csv(TAB / "country_storage_anomaly.csv", index=False)
        unc = TAB / "validation_ledger_uncertainty.csv"
        ledger_figure(storage, events, trends, pd.read_csv(unc) if unc.exists() else None)
    print("done:", len(cells), "cells,", len(veg_ids), "vegetated")


if __name__ == "__main__":
    main()
