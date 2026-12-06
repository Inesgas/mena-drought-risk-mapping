"""Drought hidden by irrigation: what watered land would look like on rainfall alone.

Vegetation indices are the backbone of drought monitoring, but on irrigated land they report the
water that was delivered, not the drought. This script builds a counterfactual: a model that learns,
on land that receives no water beyond rainfall, how vegetation condition responds to the climate
(rainfall and water-balance anomalies at four time scales, soil moisture, heat, air dryness, season
and the local climate). Applied to land that does receive extra water, it gives the probability that
the land would be in drought if it depended on rain alone. The difference with what satellites see
is the drought that irrigation hides.

Steps
1. Groups of cells. Rain-fed: under 2% irrigated (GFSAD) and evapotranspiration no more than 50 mm a
   year above rainfall (WaPOR). Watered: at least 15% irrigated, or more than 100 mm a year above
   rainfall. Cells in between are kept apart.
2. Counterfactual model trained on rain-fed cells only, checked by spatial cross-validation on 2°
   tiles, so no tile is predicted by a model that saw it.
3. Hidden drought in watered cells during meteorological drought (SPEI-12 <= -1): rain-only drought
   probability minus observed drought. Intervals resample whole 2° tiles, because neighbouring
   cells share their weather. On rain-fed cells the same calculation is a calibration check, and
   the mixed cells give a dose-response check.
   Watered cells whose climate (annual rainfall, aridity) lies outside the 1st-99th percentile of
   the rain-fed cells are flagged: there the model extrapolates, and results are reported both
   with and without them.
4. How the effect changes with the length of the meteorological drought.
5. Two tests of whether hidden drought explains GRACE storage loss (by drought event, and on the
   1° grid), and the effect on a vegetation-based national trigger.

Outputs: outputs/tables/masked_drought_*.csv, outputs/figures/masked_drought.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mena_drought import gapfill, indices  # noqa: E402
from mena_drought.credit import save_figure  # noqa: E402
from mena_drought.grid_maps import INK, MUTED, cell_map, style  # noqa: E402

DATA, FIG, TAB = ROOT / "data", ROOT / "outputs" / "figures", ROOT / "outputs" / "tables"
REF = (2001, 2020)
DROUGHT_VCI = 0.35
FEATURES = ["spei_1", "spei_3", "spei_6", "spei_12", "spi_3", "spi_6", "soil_z", "tmax_z", "vpd_z",
            "msin", "mcos", "phase", "rain_ann", "aridity", "seasonality", "lat"]
SEED = 0


def model():
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.06, max_leaf_nodes=31,
                                          min_samples_leaf=200, random_state=SEED)


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    summary = pd.read_csv(TAB / "cell_summary.csv")
    irr = pd.read_csv(DATA / "validation" / "gfsad.csv")
    s = summary[summary.vegetated].merge(irr, on="cell_id", how="left")
    s["irrigated"] = s.irr_major.fillna(0) + s.irr_minor.fillna(0)
    extra = s.et_beyond_rain_mm.fillna(0)
    s["group"] = np.select([(s.irrigated < 0.02) & (extra <= 50), (s.irrigated >= 0.15) | (extra > 100)],
                           ["rain-fed", "watered"], "mixed")
    grid, _ = gapfill.load_filled_grid(DATA, TAB)
    grid = grid[grid.cell_id.isin(s.cell_id)]
    df = indices.prepare(grid, pd.read_csv(DATA / "mena_cells.csv"))
    df = indices.add_indices(df, REF)
    df = indices.add_detrended_vci(df, REF)
    ref = df[df.year.between(*REF)]
    traits = ref.groupby("cell_id").agg(rain_ann=("rainfall", "mean"), pet_ann=("pet", "mean"))
    traits["aridity"] = traits.rain_ann / traits.pet_ann
    clim = ref.groupby(["cell_id", "month"]).rainfall.mean().unstack()
    traits["seasonality"] = clim.std(axis=1) / clim.mean(axis=1).replace(0, np.nan)
    traits["wet_month"] = clim.idxmax(axis=1)
    df = df.join(traits, on="cell_id").merge(s[["cell_id", "group", "irrigated"]], on="cell_id")
    df["msin"], df["mcos"] = np.sin(2 * np.pi * df.month / 12), np.cos(2 * np.pi * df.month / 12)
    df["phase"] = (df.month - df.wet_month) % 12
    df = df.dropna(subset=["vci_dt", "spei_12", "soil_z"]).copy()
    df["drought"] = (df.vci_dt < DROUGHT_VCI).astype(int)
    df["tile"] = (np.floor(df.lon / 2) * 1000 + np.floor(df.lat / 2)).astype(int)
    df["area_km2"] = (27.8 ** 2) * np.cos(np.radians(df.lat)) * df.land_frac * df.veg_frac
    return df, s


def counterfactual(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rain = df[df.group == "rain-fed"]
    oof = np.full(len(rain), np.nan)
    for k, (a, b) in enumerate(GroupKFold(5).split(rain, groups=rain.tile)):
        fit = rain.iloc[a].sample(min(len(a), 250_000), random_state=k)
        oof[b] = model().fit(fit[FEATURES], fit.drought).predict_proba(rain.iloc[b][FEATURES])[:, 1]
    dry = rain.spei_12 <= -1
    check = {"rain_fed_cells": rain.cell_id.nunique(), "cell_months": len(rain),
             "auc": roc_auc_score(rain.drought, oof), "brier": brier_score_loss(rain.drought, oof),
             "drought_rate": rain.drought.mean(), "observed_in_dry_months": rain.drought[dry].mean(),
             "predicted_in_dry_months": oof[dry.to_numpy()].mean()}
    fit = rain.sample(400_000, random_state=SEED)
    other = df[df.group != "rain-fed"]
    p_other = model().fit(fit[FEATURES], fit.drought).predict_proba(other[FEATURES])[:, 1]
    out = pd.concat([rain.assign(rain_only=oof), other.assign(rain_only=p_other)])
    return out, check


def hidden(per: pd.DataFrame, rng, n=2000) -> tuple[float, float, float]:
    """Cell-weighted hidden share and its 90% interval, resampling whole 2° tiles."""
    est = np.average(per.p - per.o, weights=per.n)
    by_tile = [g for _, g in per.groupby("tile")]
    bs = []
    for _ in range(n):
        s = pd.concat([by_tile[i] for i in rng.integers(0, len(by_tile), len(by_tile))])
        bs.append(np.average(s.p - s.o, weights=s.n))
    lo, hi = np.percentile(bs, [5, 95])
    return est, lo, hi


def analyse(d: pd.DataFrame) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(SEED)
    dry = d[d.spei_12 <= -1]
    by_cell = dry.groupby(["group", "cell_id"]).agg(o=("drought", "mean"), p=("rain_only", "mean"), n=("drought", "size"),
                                                    country=("country", "first"), lon=("lon", "first"), lat=("lat", "first"),
                                                    tile=("tile", "first"), rain_ann=("rain_ann", "first"),
                                                    aridity=("aridity", "first"))
    rf = by_cell.loc["rain-fed"]
    box = {k: (rf[k].quantile(0.01), rf[k].quantile(0.99)) for k in ("rain_ann", "aridity")}
    by_cell["in_support"] = np.logical_and.reduce([by_cell[k].between(*box[k]) for k in box])
    rows = []
    for g in ["rain-fed", "mixed", "watered"]:
        est, lo, hi = hidden(by_cell.loc[g], rng)
        rows.append({"group": g, "cells": len(by_cell.loc[g]), "observed": dry[dry.group == g].drought.mean(),
                     "rain_only": dry[dry.group == g].rain_only.mean(), "hidden": est, "lo90": lo, "hi90": hi})
    ws = by_cell.loc["watered"]
    ws = ws[ws.in_support]
    est, lo, hi = hidden(ws, rng)
    dws = dry[dry.cell_id.isin(ws.index)]
    rows.append({"group": "watered, within training climate", "cells": len(ws), "observed": dws.drought.mean(),
                 "rain_only": dws.rain_only.mean(), "hidden": est, "lo90": lo, "hi90": hi})
    groups = pd.DataFrame(rows)

    w = by_cell.loc["watered"]
    rows = []
    for c, per in w.groupby("country"):
        if len(per) < 5:
            continue
        est, lo, hi = hidden(per, rng)
        share = per.in_support.mean()
        regime = "buffered" if lo > 0 else ("amplified" if hi < 0 else "no clear effect")
        if per.tile.nunique() < 5:
            regime = "too few areas"
        if share < 0.5:
            regime = "outside training climate"
        rows.append({"country": c, "cells": len(per), "tiles": per.tile.nunique(), "in_support": share,
                     "observed": np.average(per.o, weights=per.n),
                     "rain_only": np.average(per.p, weights=per.n), "hidden": est, "lo90": lo, "hi90": hi,
                     "regime": regime})
    countries = pd.DataFrame(rows).sort_values("hidden", ascending=False)

    sup = set(w.index[w.in_support])
    wd = d[d.group == "watered"].sort_values(["cell_id", "date"])
    in_dry = (wd.spei_12 <= -1).to_numpy()
    run = np.zeros(len(wd), int)
    starts = np.r_[True, wd.cell_id.to_numpy()[1:] != wd.cell_id.to_numpy()[:-1]]
    for i in range(len(wd)):
        run[i] = (0 if starts[i] else run[i - 1]) + 1 if in_dry[i] else 0
    wd = wd.assign(run=run)
    wd = wd[wd.run > 0]
    wd["months_into_drought"] = pd.cut(wd.run, [0, 3, 6, 12, 24, 1000], labels=["1-3", "4-6", "7-12", "13-24", "over 24"])
    duration = (wd.groupby("months_into_drought", observed=True)
                .agg(observed=("drought", "mean"), rain_only=("rain_only", "mean"), cell_months=("drought", "size"))
                .assign(hidden=lambda t: t.rain_only - t.observed).reset_index())
    ins = wd[wd.cell_id.isin(sup)].groupby("months_into_drought", observed=True)
    duration["hidden_within_training_climate"] = (ins.rain_only.mean() - ins.drought.mean()).to_numpy()

    cells = w.assign(hidden=w.p - w.o).reset_index()
    cells = cells[cells.n >= 12][["cell_id", "country", "lon", "lat", "n", "o", "p", "hidden", "in_support"]].rename(
        columns={"n": "dry_months", "o": "observed", "p": "rain_only"})
    return {"groups": groups, "countries": countries, "duration": duration, "cells": cells}


def storage_tests(d: pd.DataFrame) -> pd.DataFrame:
    """Does hidden drought explain storage loss? By drought event, and on the 1° grid."""
    d = d.assign(date=pd.to_datetime(d.date))
    ledger = pd.read_csv(TAB / "drought_water_ledger.csv", parse_dates=["start", "end"])
    ev = []
    for _, e in ledger.iterrows():
        g = d[(d.country == e.country) & (d.date >= e.start) & (d.date <= e.end)]
        w = g[g.group == "watered"]
        ev.append({"loss": e.drawdown_beyond_trend_km3, "hidden": (w.area_km2 * (w.rain_only - w.drought)).sum(),
                   "exposure": (g.area_km2 * g.rain_only).sum()})
    ev = pd.DataFrame(ev)
    r_h, p_h = spearmanr(ev.loss, ev.hidden)
    r_e, p_e = spearmanr(ev.loss, ev.exposure)
    # 1° grid: storage change over the next year against hidden drought over the past year, one value per year
    gr = pd.read_parquet(DATA / "mena_grace_2002_2024.parquet")
    gr["date"] = pd.to_datetime(gr.date).dt.to_period("M").dt.to_timestamp()
    gr = gr.assign(parent=gr.cell_id // 100).groupby(["parent", "date"]).tws_cm.mean()
    w = d[d.group == "watered"].assign(parent=lambda t: t.cell_id // 100, h=lambda t: t.area_km2 * (t.rain_only - t.drought))
    p = w.groupby(["parent", "date"]).agg(h=("h", "sum"), a=("area_km2", "sum"))
    p = p.join(d.assign(parent=d.cell_id // 100).groupby(["parent", "date"]).spei_12.mean()).join(gr, how="inner").reset_index()
    p = p.sort_values(["parent", "date"])
    grp = p.groupby("parent")
    p["h12"] = grp.h.transform(lambda s: s.rolling(12, min_periods=9).sum()) / p.a
    p["s12"] = grp.spei_12.transform(lambda s: s.rolling(12, min_periods=9).mean())
    p["d12"] = grp.tws_cm.transform(lambda s: s.shift(-12) - s)
    p = p.dropna(subset=["h12", "s12", "d12"])
    p = p[p.date.dt.month == 12]
    # within-cell partial correlation (both variables demeaned by cell, SPEI partialled out)
    z = p[["h12", "s12", "d12"]] - p.groupby("parent")[["h12", "s12", "d12"]].transform("mean")
    res = lambda y: y - np.polyval(np.polyfit(z.s12, y, 1), z.s12)
    r_g, p_g = spearmanr(res(z.h12), res(z.d12))
    return pd.DataFrame([
        {"test": "drought events: storage loss vs hidden drought", "n": len(ev), "spearman": r_h, "p_value": p_h},
        {"test": "drought events: storage loss vs drought exposure", "n": len(ev), "spearman": r_e, "p_value": p_e},
        {"test": "1-degree cells, yearly: next-year storage change vs hidden drought (SPEI-12 partialled, within cell)",
         "n": len(z), "spearman": r_g, "p_value": p_g}])


def water_bill_test(d: pd.DataFrame) -> pd.DataFrame:
    """Can the storage cost of a drought be forecast when it begins? Leave-one-drought-out test.

    Target: change in storage anomaly (relative to the long-term trend) from the three months before
    onset to months 11-13 after it. Predictors known at onset: storage anomaly before onset, drought
    exposure on rainfall alone in the first three months, and the country's storage trend.
    """
    from sklearn.linear_model import LinearRegression
    d = d.assign(date=pd.to_datetime(d.date))
    led = pd.read_csv(TAB / "drought_water_ledger.csv", parse_dates=["start"])
    st = pd.read_csv(TAB / "country_storage_anomaly.csv", parse_dates=["month"])
    trend = pd.read_csv(TAB / "storage_trends.csv").set_index("country").trend_km3_per_year
    rows = []
    for _, e in led.iterrows():
        s = st[st.country == e.country].set_index("month").km3_anom
        pre = s[(s.index >= e.start - pd.DateOffset(months=3)) & (s.index < e.start)].mean()
        post = s[(s.index >= e.start + pd.DateOffset(months=11)) & (s.index <= e.start + pd.DateOffset(months=13))].mean()
        g = d[(d.country == e.country) & (d.date >= e.start) & (d.date < e.start + pd.DateOffset(months=3))]
        rows.append({"loss12": pre - post, "pre": pre, "exposure": (g.area_km2 * g.rain_only).sum() / 3e3,
                     "trend": trend.get(e.country, np.nan)})
    E = pd.DataFrame(rows).dropna().reset_index(drop=True)
    base = np.mean(np.abs(E.loss12 - [E.drop(i).loss12.mean() for i in E.index]))
    out = [{"predictors": "none (mean of other droughts)", "droughts": len(E), "mae_km3": base, "spearman": np.nan}]
    for cols in (["exposure"], ["pre"], ["exposure", "pre"], ["exposure", "pre", "trend"]):
        pred = np.array([LinearRegression().fit(E.drop(i)[cols], E.drop(i).loss12).predict(E.loc[[i], cols])[0] for i in E.index])
        out.append({"predictors": " + ".join(cols), "droughts": len(E), "mae_km3": np.mean(np.abs(pred - E.loss12)),
                    "spearman": spearmanr(pred, E.loss12)[0]})
    return pd.DataFrame(out)


def trigger_effect(d: pd.DataFrame) -> pd.DataFrame:
    """National drought months (40% of vegetated land) seen by satellites and on rainfall alone."""
    d = d.assign(date=pd.to_datetime(d.date))
    view = np.where(d.group == "watered", d.rain_only, d.drought)
    c = d.assign(o=d.area_km2 * d.drought, r=d.area_km2 * view).groupby(["country", "date"])[["area_km2", "o", "r"]].sum()
    c = c[c.index.get_level_values("date").year >= 2002]
    out = pd.DataFrame({"months_seen": ((c.o / c.area_km2) >= 0.4).groupby("country").sum(),
                        "months_rain_only": ((c.r / c.area_km2) >= 0.4).groupby("country").sum()})
    out["extra_months"] = out.months_rain_only - out.months_seen
    return out.reset_index().sort_values("extra_months", ascending=False)


def figure(res: dict, cells_all: pd.DataFrame):
    style()
    fig = plt.figure(figsize=(13, 5.6))
    ax = fig.add_axes([0.0, 0.2, 0.64, 0.72])
    ax.set_anchor("N")
    cm = plt.get_cmap("BrBG")
    sm = cell_map(ax, res["cells"], "hidden", cm, plt.Normalize(-0.4, 0.4), cells_all,
                  "Drought hidden by irrigation, 2001–2024", labels=["nile_delta", "khuzestan", "tabuk", "qassim", "gezira"])
    cax = fig.add_axes([0.14, 0.27, 0.36, 0.025])
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cb.set_label("rain-only drought probability minus observed drought, in dry months", color=INK)
    a2 = fig.add_axes([0.72, 0.55, 0.27, 0.37])
    c = res["countries"].iloc[::-1]
    col = np.where(c.regime == "buffered", "#2b7a6f", np.where(c.regime == "amplified", "#a3392a",
              np.where(c.regime == "outside training climate", "#d9c48a", "#a7afb9")))
    a2.barh(c.country, c.hidden * 100, color=col)
    a2.errorbar(c.hidden * 100, c.country, xerr=[(c.hidden - c.lo90) * 100, (c.hi90 - c.hidden) * 100], fmt="none", ecolor=INK, lw=0.8)
    a2.axvline(0, color=INK, lw=0.8)
    a2.set_title("Hidden share of drought months, by country", loc="left", color=INK, fontsize=10)
    a2.set_xlabel("percentage points (90% interval, 2° tiles resampled); pale: outside training climate", color=MUTED, fontsize=8)
    a3 = fig.add_axes([0.72, 0.12, 0.27, 0.28])
    du = res["duration"]
    a3.plot(du.months_into_drought.astype(str), du.hidden * 100, marker="o", color="#2b7a6f", label="all watered cells")
    a3.plot(du.months_into_drought.astype(str), du.hidden_within_training_climate * 100, marker="o", color="#2b7a6f",
            ls="--", mfc="white", label="within the training climate")
    a3.legend(frameon=False, fontsize=7.5)
    a3.set_ylim(0, None)
    a3.set_title("The buffer fades as drought lasts", loc="left", color=INK, fontsize=10)
    a3.set_xlabel("months into meteorological drought", color=MUTED)
    a3.set_ylabel("hidden, points", color=MUTED)
    fig.text(0.0, 0.13, "Watered cells (≥15% irrigated, or evapotranspiration over 100 mm a year above rainfall). Counterfactual: model of\n"
             "vegetation drought trained on rain-fed cells only. Green: drought hidden; brown: worse than rain alone.",
             fontsize=8, color=MUTED, va="top")
    save_figure(fig, FIG / "masked_drought.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    df, s = load()
    d, check = counterfactual(df)
    res = analyse(d)
    pd.DataFrame([check]).round(4).to_csv(TAB / "masked_drought_validation.csv", index=False)
    res["groups"].round(4).to_csv(TAB / "masked_drought_by_group.csv", index=False)
    res["countries"].round(4).to_csv(TAB / "masked_drought_by_country.csv", index=False)
    res["duration"].round(4).to_csv(TAB / "masked_drought_by_duration.csv", index=False)
    res["cells"].round(4).to_csv(TAB / "masked_drought_cells.csv", index=False)
    storage_tests(d).round(4).to_csv(TAB / "masked_drought_storage_tests.csv", index=False)
    trigger_effect(d).to_csv(TAB / "masked_drought_trigger.csv", index=False)
    water_bill_test(d).round(3).to_csv(TAB / "masked_drought_water_bill_test.csv", index=False)
    cells_all = pd.read_csv(TAB / "cell_summary.csv")[["lon", "lat", "country"]]
    figure(res, cells_all)
    print(pd.DataFrame([check]).round(3).to_string(index=False))
    print(res["groups"].round(3).to_string(index=False))
    print(res["countries"].round(3).to_string(index=False))
    print(res["duration"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
