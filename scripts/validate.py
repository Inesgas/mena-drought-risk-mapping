"""Independent checks: crop yields, a second climate dataset, an irrigation map and GRACE uncertainty.

Needs the validation exports in data/validation/ (see notebooks/02_validation_export.ipynb).
Writes outputs/tables/validation_*.csv and outputs/figures/validation_*.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, theilslopes
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mena_drought import hidden_drought as hd  # noqa: E402
from mena_drought import gapfill, grid, indices, ledger  # noqa: E402
from mena_drought.credit import save_figure  # noqa: E402

DATA, VAL, TAB, FIG = ROOT / "data", ROOT / "data" / "validation", ROOT / "outputs" / "tables", ROOT / "outputs" / "figures"
FAO_NAMES = {"Iran (Islamic Republic of)": "Iran", "Syrian Arab Republic": "Syria"}
RAINFED = ["Morocco", "Algeria", "Tunisia", "Libya", "Syria", "Iraq", "Iran", "Jordan", "Lebanon"]
from mena_drought.grid_maps import style  # noqa: E402
style()


def load():
    grid, qlog = gapfill.load_filled_grid(DATA, TAB)
    cells = pd.read_csv(DATA / "mena_cells.csv")
    df = indices.add_detrended_vci(indices.add_indices(indices.prepare(grid, cells)))
    return df


def yields(df):
    """Do the drought indices explain national wheat and barley yield anomalies, 2001-2023?"""
    fao = pd.read_csv(VAL / "faostat_wheat_barley.csv")
    fao = fao[(fao.Element == "Yield") & (fao.Flag == "A")].copy()  # official figures only; estimates and imputations dropped
    fao["country"] = fao.Area.replace(FAO_NAMES)
    fao = fao[fao.country.isin(set(df.country))]
    out = []
    for (c, item), g in fao.groupby(["country", "Item"]):
        g = g.sort_values("Year").set_index("Year").Value.loc[2001:2023]
        if len(g) < 15 or g.min() <= 0:
            continue
        t = g.index.values.astype(float); b = np.polyfit(t, np.log(g.values), 1)
        anom = np.log(g.values) - np.polyval(b, t)  # log anomaly ~ fractional departure from trend
        out.append(pd.DataFrame({"country": c, "item": item, "year": g.index, "yield_anom": anom}))
    y = pd.concat(out)
    # growing-season conditions on cropland cells: winter cereals, February-April
    crop = df[df.crop_frac > 0.02].copy()
    crop["w"] = crop.crop_frac
    season = crop[crop.month.isin([2, 3, 4])]
    def wmean(col):
        s = season.dropna(subset=[col])
        return (s[col] * s.w).groupby([s.country, s.year]).sum() / s.w.groupby([s.country, s.year]).sum()
    april = crop[crop.month == 4]
    def wmean_apr(col):
        s = april.dropna(subset=[col])
        return (s[col] * s.w).groupby([s.country, s.year]).sum() / s.w.groupby([s.country, s.year]).sum()
    X = pd.DataFrame({"VCI (detrended), Feb-Apr": wmean("vci_dt"), "VCI (raw), Feb-Apr": wmean("vci"),
                      "SPEI-3, April": wmean_apr("spei_3"), "SPEI-6, April": wmean_apr("spei_6"),
                      "SPEI-12, April": wmean_apr("spei_12"), "SPI-3, April": wmean_apr("spi_3"),
                      "PDSI, Feb-Apr": wmean("pdsi"), "Soil moisture, Feb-Apr": wmean("soil_z")})
    X.index.names = ["country", "year"]
    m = y.join(X, on=["country", "year"]).dropna()
    rows = []
    for name in X.columns:
        for grp, q in (("rain-fed countries", m[m.country.isin(RAINFED)]), ("Egypt and Saudi Arabia (irrigated)", m[m.country.isin(["Egypt", "Saudi Arabia"])])):
            if len(q) < 20:
                continue
            loss = (q.yield_anom < -0.15).astype(int)  # at least ~15% below trend
            rows.append({"index": name, "group": grp, "country_years": len(q), "spearman_with_yield": round(spearmanr(q[name], q.yield_anom)[0], 2),
                         "auc_for_loss_years": round(roc_auc_score(loss, -q[name]), 2) if 0 < loss.sum() < len(q) else np.nan,
                         "loss_years": int(loss.sum())})
    res = pd.DataFrame(rows)
    res.to_csv(TAB / "validation_yields.csv", index=False)
    per = []
    for c, q in m[m.country.isin(RAINFED)].groupby("country"):
        if len(q) >= 15:
            per.append({"country": c, "n": len(q), "spearman_vci_dt": round(spearmanr(q["VCI (detrended), Feb-Apr"], q.yield_anom)[0], 2),
                        "spearman_spei6": round(spearmanr(q["SPEI-6, April"], q.yield_anom)[0], 2)})
    pd.DataFrame(per).to_csv(TAB / "validation_yields_by_country.csv", index=False)
    # figure: every country-year, binned medians, and the fit by country
    from mena_drought.grid_maps import INK, MUTED
    r = m[m.country.isin(RAINFED)].copy()
    r["pct"] = 100 * (np.exp(r.yield_anom) - 1)
    rho = spearmanr(r["VCI (detrended), Feb-Apr"], r.yield_anom)[0]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1.6, 1], "wspace": 0.35})
    ax.scatter(r["VCI (detrended), Feb-Apr"], r.pct.clip(-80, 120), s=16, color="#9fb7c4", alpha=0.7, lw=0)
    bins = np.linspace(0, 1, 9)
    r["bin"] = pd.cut(r["VCI (detrended), Feb-Apr"], bins)
    g = r.groupby("bin", observed=True).pct
    mid = [(i.left + i.right) / 2 for i in g.median().index]
    ax.fill_between(mid, g.quantile(0.25), g.quantile(0.75), color="#1f6f8b", alpha=0.18, lw=0)
    ax.plot(mid, g.median(), "-o", color="#1f6f8b", lw=2.2, ms=5)
    ax.axhline(0, color="#c9c3b8", lw=0.8)
    ax.set_xlabel("cropland VCI, detrended, February–April", color=INK)
    ax.set_ylabel("wheat and barley yield, % from trend", color=INK)
    ax.set_title(f"Greener springs, better harvests (Spearman ρ = {rho:.2f})", loc="left", fontsize=12)
    ax.text(0.01, 0.98, f"{len(r)} official country-years, 7 rain-fed countries, 2001–2023\nline: median by VCI band; "
            "band: middle half", transform=ax.transAxes, va="top", fontsize=8.5, color=MUTED)
    ax.set_ylim(-85, 125)
    pc = pd.DataFrame(per).sort_values("spearman_vci_dt")
    bx.barh(pc.country, pc.spearman_vci_dt, color=["#1f6f8b" if v >= 0.4 else "#b9c6cc" for v in pc.spearman_vci_dt])
    for y, v in enumerate(pc.spearman_vci_dt):
        bx.text(v + 0.015, y, f"{v:.2f}", va="center", fontsize=8.5, color=INK)
    bx.set_xlim(0, 1)
    bx.set_title("Fit by country", loc="left", fontsize=12)
    bx.set_xlabel("Spearman ρ, VCI vs yield", color=INK)
    for x in (ax, bx):
        x.spines[["top", "right"]].set_visible(False)
        x.grid(axis="x" if x is bx else "y", color="#eeeae3", lw=0.6)
        x.set_axisbelow(True)
    bx.tick_params(axis="y", length=0)
    save_figure(fig, FIG / "validation_yields.png", dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)
    return res


LOSS = np.log(0.85)  # at least 15% below trend


def harvest_series(source: str = "usda"):
    """Wheat and barley figures for the rain-fed producers, 2001-2023, as log values.

    source="usda" (the main record): USDA Production, Supply and Distribution estimates, complete for
    every country and year. source="fao": FAOSTAT figures flagged official (A) only, kept as an
    independent check. Yield is kept per crop; production is the sum of the two crops, so it also
    counts fields that were sown but never harvested. A series needs at least 15 years."""
    if source == "usda":
        u = pd.read_csv(VAL / "usda_psd_wheat_barley.csv")
        u = u[u.country.isin(RAINFED) & u.market_year.between(2001, 2023)]
        u = u[(u.production_1000t > 0) & (u.area_harvested_1000ha > 0)]
        y = pd.DataFrame({"target": "yield", "country": u.country, "series": u.crop, "year": u.market_year,
                          "logv": np.log(u.production_1000t / u.area_harvested_1000ha)})
        p = u.groupby(["country", "market_year"]).agg(v=("production_1000t", "sum"), n=("crop", "size")).reset_index()
        p = p[p.n == 2]
        pr = pd.DataFrame({"target": "production", "country": p.country, "series": "wheat+barley", "year": p.market_year,
                           "logv": np.log(p.v)})
        L = pd.concat([y, pr], ignore_index=True)
    else:
        fao = pd.read_csv(VAL / "faostat_wheat_barley.csv").assign(country=lambda x: x.Area.replace(FAO_NAMES))
        fao = fao[fao.country.isin(RAINFED) & fao.Year.between(2001, 2023)]
        y = fao[(fao.Element == "Yield") & (fao.Flag == "A") & (fao.Value > 0)]
        p = fao[fao.Element == "Production"].groupby(["country", "Year"]).agg(
            v=("Value", "sum"), ok=("Flag", lambda f: (f == "A").all() and len(f) == 2))
        p = p[p.ok & (p.v > 0)].reset_index()
        L = pd.concat([pd.DataFrame({"target": "yield", "country": y.country, "series": y.Item, "year": y.Year, "logv": np.log(y.Value)}),
                       pd.DataFrame({"target": "production", "country": p.country, "series": "wheat+barley", "year": p.Year,
                                     "logv": np.log(p.v)})], ignore_index=True)
    return L[L.groupby(["target", "country", "series"]).year.transform("size") >= 15].reset_index(drop=True)


def departures(L, train_years=None):
    """Country-year departures from each series' log-linear trend, fitted on the training years only
    (all years when none are given), averaged over the series of a country."""
    rows = []
    for _, g in L.groupby(["target", "country", "series"]):
        fit = g if train_years is None else g[g.year.isin(train_years)]
        b = np.polyfit(fit.year, fit.logv, 1)
        rows.append(g.assign(anom=g.logv - np.polyval(b, g.year)))
    r = pd.concat(rows).groupby(["target", "country", "year"]).anom.mean().reset_index()
    return r.assign(loss=r.anom <= LOSS)


def fold_labels(L, X, yr):
    D = departures(L[L.target.isin(X.target.unique())], train_years=set(L.year.unique()) - {yr})
    return X[["target", "country", "year"]].merge(D, on=["target", "country", "year"], how="left")


def within_country(X, train, cols):
    """Each input against its own country's mean and spread in the training years; a missing value
    becomes the country's training mean."""
    Z = X[cols].copy()
    for c in cols:
        g = X[train].groupby("country")[c]
        Z[c] = (X[c] - X.country.map(g.mean())) / X.country.map(g.std()).replace(0, np.nan)
    return Z.fillna(0)


def spring_inputs(df):
    """Spring conditions on cropland cells (cropland share above 2%, weighted by it): detrended and raw
    VCI, soil moisture and PDSI over February-April, SPEI and SPI at the end of April."""
    crop = df[df.crop_frac > 0.02].assign(w=lambda x: x.crop_frac)

    def wmean(s, col):
        s = s.dropna(subset=[col])
        return (s[col] * s.w).groupby([s.country, s.year]).sum() / s.w.groupby([s.country, s.year]).sum()
    spring, april = crop[crop.month.isin([2, 3, 4])], crop[crop.month == 4]
    X = pd.DataFrame({"vci": wmean(spring, "vci_dt"), "spei6": wmean(april, "spei_6"), "soil": wmean(spring, "soil_z"),
                      "vci_raw": wmean(spring, "vci"), "spei3": wmean(april, "spei_3"), "spei12": wmean(april, "spei_12"),
                      "spi3": wmean(april, "spi_3"), "pdsi": wmean(spring, "pdsi")})
    X.index.names = ["country", "year"]
    X["crop_cells"] = crop.groupby("country").cell_id.nunique().reindex(X.index.get_level_values(0)).to_numpy()
    return X.reset_index()


def auc_range(loss, score, groups, draws=2000, seed=1):
    """5th and 95th percentiles of the AUC when whole groups (years) are drawn with replacement."""
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({"loss": np.asarray(loss, bool), "s": np.asarray(score, float), "g": np.asarray(groups)})
    parts = {g: x for g, x in d.groupby("g")}
    keys = np.array(list(parts)); out = []
    for _ in range(draws):
        b = pd.concat([parts[k] for k in rng.choice(keys, len(keys))])
        if b.loss.nunique() == 2:
            out.append(roc_auc_score(b.loss, b.s))
    return np.round(np.percentile(out, [5, 95]), 2) if out else (np.nan, np.nan)


def harvest_losses(df):
    """Do spring conditions separate harvest-loss years (at least 15% below trend) from the rest?

    Three spring inputs on cropland (detrended VCI and soil moisture over February-April, SPEI-6 at
    the end of April), each expressed against its own country's record, combined in a ridge
    regression. Each year is left out in turn, and the trend that defines a loss, the scaling, the gap
    filling and the penalty are all fitted on the other years. Scored against yield and against
    production, which also reflects harvested area. The 90% ranges of the AUC resample whole years
    (all countries of a year together, as one regional drought hits several at once) for the pooled
    score, and years within the country for each country."""
    from sklearn.linear_model import RidgeCV
    X0 = spring_inputs(df)
    cols = ["vci", "spei6", "soil"]
    L = harvest_series()
    rows, per = [], []
    for target, Lt in L.groupby("target"):
        m = Lt[["target", "country", "year"]].drop_duplicates().merge(X0, on=["country", "year"]).reset_index(drop=True)
        score, anom, loss = (pd.Series(np.nan, index=m.index) for _ in range(3))
        for yr in np.sort(m.year.unique()):
            tr, te = m.year != yr, m.year == yr
            lab = fold_labels(Lt, m, yr)
            Z = within_country(m, tr, cols)
            score[te] = -RidgeCV(alphas=np.logspace(-1, 3, 20)).fit(Z[tr], lab.anom[tr]).predict(Z[te])
            anom[te], loss[te] = lab.anom[te], lab.loss[te].astype(float)
        loss = loss.astype(bool)
        ok, every = m.vci.notna(), pd.Series(True, index=m.index)
        for name, s, k in (("VCI (detrended), Feb-Apr", -m.vci, ok), ("VCI + SPEI-6 + soil moisture", score, every)):
            lo, hi = auc_range(loss[k], s[k], m.year[k])
            rows.append({"target": target, "inputs": name, "country_years": int(k.sum()), "loss_years": int(loss[k].sum()),
                         "auc": round(roc_auc_score(loss[k], s[k]), 3), "auc_90pct_low": lo, "auc_90pct_high": hi,
                         "spearman": round(spearmanr(-s[k], anom[k])[0], 2)})
        for c, g in m.assign(s=score, loss=loss).groupby("country"):
            lo, hi = auc_range(g.loss, g.s, g.year) if g.loss.nunique() > 1 else (np.nan, np.nan)
            per.append({"target": target, "country": c, "cropland_cells": int(g.crop_cells.iloc[0]), "years": len(g),
                        "loss_years": int(g.loss.sum()), "auc": round(roc_auc_score(g.loss, g.s), 2) if g.loss.nunique() > 1 else np.nan,
                        "auc_90pct_low": lo, "auc_90pct_high": hi})
    # the same check on the official FAOSTAT record
    for target, Lt in harvest_series("fao").groupby("target"):
        m = Lt[["target", "country", "year"]].drop_duplicates().merge(X0, on=["country", "year"]).reset_index(drop=True)
        score, anom, loss = (pd.Series(np.nan, index=m.index) for _ in range(3))
        for yr in np.sort(m.year.unique()):
            tr, te = m.year != yr, m.year == yr
            lab = fold_labels(Lt, m, yr)
            Z = within_country(m, tr, cols)
            score[te] = -RidgeCV(alphas=np.logspace(-1, 3, 20)).fit(Z[tr], lab.anom[tr]).predict(Z[te])
            anom[te], loss[te] = lab.anom[te], lab.loss[te].astype(float)
        lo, hi = auc_range(loss.astype(bool), score, m.year)
        rows.append({"target": target, "inputs": "VCI + SPEI-6 + soil moisture, FAOSTAT official", "country_years": len(m),
                     "loss_years": int(loss.sum()), "auc": round(roc_auc_score(loss.astype(bool), score), 3),
                     "auc_90pct_low": lo, "auc_90pct_high": hi,
                     "spearman": round(spearmanr(-score, anom)[0], 2)})
    res, per = pd.DataFrame(rows), pd.DataFrame(per)
    res.to_csv(TAB / "validation_harvest.csv", index=False)
    per.to_csv(TAB / "validation_harvest_by_country.csv", index=False)

    from mena_drought.grid_maps import INK, MUTED
    pv = per.pivot(index="country", columns="target", values="auc").sort_values("production")
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    yy = np.arange(len(pv))
    ax.hlines(yy, pv["yield"], pv["production"], color="#c9c3b8", lw=2)
    ax.scatter(pv["yield"], yy, color="#b9b2a5", s=45, label="yield loss", zorder=3)
    ax.scatter(pv["production"], yy, color="#1f6f8b", s=60, label="production loss", zorder=3)
    ax.axvline(0.5, color="#c9c3b8", lw=0.8, ls=(0, (3, 3)))
    ax.set_yticks(yy); ax.set_yticklabels(pv.index)
    ax.set_xlim(0.1, 1.02)
    a = res.set_index(["target", "inputs"]).auc
    ax.set_title("Spring conditions and harvest losses", loc="left", fontsize=12)
    ax.set_xlabel("ROC AUC, each year left out (0.5 = no better than chance)", color=INK)
    ax.text(0.0, -0.24, f"All countries together: production {a[('production', 'VCI + SPEI-6 + soil moisture')]:.2f}, "
            f"yield {a[('yield', 'VCI + SPEI-6 + soil moisture')]:.2f}. Wheat and barley, USDA estimates, 2001–2023.",
            transform=ax.transAxes, fontsize=8, color=MUTED)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#eeeae3", lw=0.6); ax.set_axisbelow(True)
    save_figure(fig, FIG / "validation_harvest.png", dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)
    return res


def era5(df):
    """Repeat the SPEI-based results with ERA5-Land instead of CHIRPS + TerraClimate."""
    e = pd.read_parquet(VAL / "era5land.parquet")
    e["date"] = pd.to_datetime(e.date)
    e["date"] = e.date.dt.to_period("M").dt.to_timestamp()
    d = df.merge(e, on=["cell_id", "date"], how="left")
    # Hargreaves reference ET from ERA5-Land temperatures and extraterrestrial radiation
    lat = np.radians(d.lat); doy = d.date.dt.dayofyear + 14
    dr = 1 + 0.033 * np.cos(2 * np.pi * doy / 365); dec = 0.409 * np.sin(2 * np.pi * doy / 365 - 1.39)
    ws = np.arccos(np.clip(-np.tan(lat) * np.tan(dec), -1, 1))
    ra = 24 * 60 / np.pi * 0.082 * dr * (ws * np.sin(lat) * np.sin(dec) + np.cos(lat) * np.cos(dec) * np.sin(ws)) * 0.408
    days = d.date.dt.days_in_month
    d["e_pet"] = 0.0023 * ra * (d.e_t + 17.8) * np.sqrt((d.e_tmax - d.e_tmin).clip(lower=0)) * days
    d["e_cwb"] = d.e_pr - d.e_pet
    g = d.groupby("cell_id", sort=False)
    for k in (6, 12):
        d[f"e_cwb_{k}"] = g.e_cwb.transform(lambda s: s.rolling(k, min_periods=k).sum())
        d[f"e_spei_{k}"] = indices.standardise(d, f"e_cwb_{k}", (2001, 2020))
    summ = pd.read_csv(TAB / "cell_summary.csv").set_index("cell_id")
    veg = summ.index[summ.vegetated]
    agree = d[["spei_12", "e_spei_12"]].corr(method="spearman").iloc[0, 1]
    agree_veg = d[d.cell_id.isin(veg)][["spei_12", "e_spei_12"]].corr(method="spearman").iloc[0, 1]
    for col in ("rainfall", "e_pr"):
        d[col + "_12"] = g[col].transform(lambda s: s.rolling(12, min_periods=12).sum())
        d["z_" + col] = indices.standardise(d, col + "_12", (2001, 2020))
    rain_agree = d[["z_rainfall", "z_e_pr"]].corr(method="spearman").iloc[0, 1]
    gs = hd.green_through_drought(d, veg, spei_col="e_spei_6").green_share
    m = pd.concat([summ.green_share, gs], axis=1, keys=["main", "era5"]).loc[veg].dropna()
    ann = d[d.date.dt.month == 12][["cell_id", "year", "e_spei_12"]]   # as in the main trend: December SPEI-12
    sl = ann.dropna().groupby("cell_id").apply(lambda q: theilslopes(q.e_spei_12, q.year)[0] * 10)
    tr = pd.concat([summ.spei12_trend_per_decade, sl], axis=1, keys=["main", "era5"]).dropna()
    trv = tr.loc[tr.index.isin(veg)]
    res = pd.DataFrame([{"check": "monthly SPEI-12, CHIRPS+TerraClimate vs ERA5-Land (Spearman, all cell-months)", "value": round(agree, 2)},
                        {"check": "same, vegetated cells only", "value": round(agree_veg, 2)},
                        {"check": "12-month rainfall anomaly, CHIRPS vs ERA5-Land (Spearman, all cell-months)", "value": round(rain_agree, 2)},
                        {"check": "SPEI-12 trend sign agreement, vegetated cells", "value": round((np.sign(trv.main) == np.sign(trv.era5)).mean(), 2)},
                        {"check": "SPEI-12 trend per cell, sign agreement", "value": round((np.sign(tr.main) == np.sign(tr.era5)).mean(), 2)},
                        {"check": "SPEI-12 trend per cell (Spearman)", "value": round(tr.corr(method="spearman").iloc[0, 1], 2)},
                        {"check": "green-through-drought share, ERA5-Land dry months vs main (Spearman)", "value": round(m.corr(method="spearman").iloc[0, 1], 2)},
                        {"check": "top-30 hidden-drought cells shared", "value": len(set(m.main.nlargest(30).index) & set(m.era5.nlargest(30).index))}])
    res.to_csv(TAB / "validation_era5land.csv", index=False)
    return res


def irrigation():
    """Is the hidden-drought share higher where an independent map (GFSAD1000, 2010) shows irrigation?"""
    irr = pd.read_csv(VAL / "gfsad.csv").set_index("cell_id")
    s = pd.read_csv(TAB / "cell_summary.csv").set_index("cell_id")
    v = s[s.vegetated].join(irr)
    v["irrigated_share_of_cropland"] = (v.irr_major + v.irr_minor) / v.cropland.where(v.cropland > 0.02)
    rows = []
    for col in ("green_share", "et_beyond_rain_mm"):
        q = v.dropna(subset=[col, "irrigated_share_of_cropland"])
        rows.append({"layer": col, "cells": len(q), "spearman_with_irrigated_share": round(spearmanr(q[col], q.irrigated_share_of_cropland)[0], 2),
                     "median_irrigated_share_top_tercile": round(q[q[col] >= q[col].quantile(2 / 3)].irrigated_share_of_cropland.median(), 2),
                     "median_irrigated_share_bottom_tercile": round(q[q[col] <= q[col].quantile(1 / 3)].irrigated_share_of_cropland.median(), 2)})
    res = pd.DataFrame(rows)
    res.to_csv(TAB / "validation_irrigation.csv", index=False)
    return res


def grace(df):
    """Ledger with error bars and with the CSR, GFZ and JPL spherical-harmonic solutions."""
    cells = df.groupby("cell_id")[["lon", "lat", "country", "land_frac"]].first().reset_index()
    u = pd.read_parquet(VAL / "grace_uncertainty.parquet")
    sh = pd.read_parquet(VAL / "grace_sh.parquet")
    # the spherical-harmonic LAND grids come in metres in Earth Engine; the mascons in cm
    for col in ("lwe_thickness_csr", "lwe_thickness_gfz", "lwe_thickness_jpl"):
        sh[col] = sh[col] * 100
    area = grid.area_km2(cells.set_index("cell_id"))
    u["month"] = u.date.dt.to_period("M").dt.to_timestamp()
    u = u.dropna().merge(cells[["cell_id", "country"]], on="cell_id")
    u["sig_km3"] = u.uncertainty / 1e5 * u.cell_id.map(area)
    # Errors are fully correlated inside one ~3-degree mascon and independent between mascons:
    # sum within 3x3-degree blocks, then add the blocks in quadrature.
    u = u.merge(cells[["cell_id", "lon", "lat"]], on="cell_id")
    u["block"] = (np.floor(u.lon / 3)).astype(int).astype(str) + "_" + (np.floor(u.lat / 3)).astype(int).astype(str)
    blk = u.groupby(["country", "month", "block"]).sig_km3.sum()
    sig = np.sqrt((blk ** 2).groupby(["country", "month"]).sum()).groupby("country").median().rename("monthly_1sigma_km3")
    led = pd.read_csv(TAB / "drought_water_ledger.csv")
    # measurement error on two months, plus the gap-filling error (from the benchmark) where the
    # low point or the months before the drought had to be filled
    fe = pd.read_csv(TAB / "gapfill_grace_error_by_country.csv")
    fe = fe[(fe.test == "11-month block") & (fe.method == gapfill.choice(TAB)["grace"])].set_index("country").rmse_km3
    # the benchmark error of the chosen method is flattered by the choice itself; scale it by the
    # error found when the method is chosen without the gap it is scored on (gapfill_selection_check)
    chk = pd.read_csv(TAB / "gapfill_selection_check.csv").set_index(["variable", "test"]).loc[("GRACE", "11-month block")]
    fe = fe * (chk.rmse_chosen_on_others / chk.rmse_chosen_on_all)
    fill_err = led.country.map(fe).fillna(0)
    led["fill_1sigma_km3"] = (fill_err * np.sqrt(led.low_month_filled.astype(float) + led.filled_share_before ** 2)).round(1)
    # Noise in the estimator itself: the mean of the months before minus the lowest three-month
    # average found in the search window. Simulated with independent monthly errors of the
    # country's size; the mean is the bias that choosing the lowest value adds, the spread its error.
    rng = np.random.default_rng(0)
    bias, spread = [], []
    for e in led.itertuples():
        z = rng.standard_normal((4000, int(e.months_before) + int(e.months_searched) + 2))
        before = z[:, :int(e.months_before)].mean(axis=1)
        dur = z[:, int(e.months_before):]
        ma3 = (dur[:, :-2] + dur[:, 1:-1] + dur[:, 2:]) / 3
        est = before - ma3.min(axis=1)
        bias.append(est.mean()); spread.append(est.std())
    s_c = led.country.map(sig)
    led["selection_bias_km3"] = (np.array(bias) * s_c).round(1)
    led["drawdown_beyond_trend_debiased_km3"] = (led.drawdown_beyond_trend_km3 - led.selection_bias_km3).round(1)
    led["drawdown_1sigma_km3"] = np.sqrt((np.array(spread) * s_c) ** 2 + led.fill_1sigma_km3 ** 2).round(1)
    led["clear_of_noise_2sigma"] = led.drawdown_beyond_trend_debiased_km3 > 2 * led.drawdown_1sigma_km3
    led.to_csv(TAB / "validation_ledger_uncertainty.csv", index=False)
    trends = []
    main = ledger.trends(ledger.country_storage(pd.read_parquet(DATA / "mena_grace_2002_2024.parquet").pipe(lambda x: x[x.date < "2017-01-01"]), cells))
    trends.append(main.set_index("country").trend_km3_per_year.rename("JPL mascon"))
    for col, name in (("lwe_thickness_csr", "CSR"), ("lwe_thickness_gfz", "GFZ"), ("lwe_thickness_jpl", "JPL SH")):
        x = sh[["cell_id", "date", col]].rename(columns={col: "tws_cm"})
        trends.append(ledger.trends(ledger.country_storage(x, cells)).set_index("country").trend_km3_per_year.rename(name))
    tr = pd.concat(trends, axis=1).join(sig).round(2)
    tr.to_csv(TAB / "validation_grace_solutions.csv")
    return tr


def main():
    df = load()
    print(yields(df).to_string(index=False))
    print(harvest_losses(df).to_string(index=False))
    print(era5(df).to_string(index=False))
    print(irrigation().to_string(index=False))
    print(grace(df).to_string())


if __name__ == "__main__":
    main()
