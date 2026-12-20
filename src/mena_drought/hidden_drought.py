"""Hidden drought: months when the climate is dry but crops stay green.

In rain-fed land, vegetation follows the climatic water balance with a lag. Where a cell
stays green through a meteorological drought, the water came from somewhere else -
irrigation from rivers, reservoirs or aquifers. The share of dry months in which that
happens is a simple, transparent signal of drought being absorbed by water storage.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def response_time(df: pd.DataFrame, cell_ids, years=(2001, 2020), scales=(1, 3, 6, 12)) -> pd.DataFrame:
    """SPEI accumulation period that best tracks each cell's NDVI anomaly, and the correlation reached."""
    ref = df[df.cell_id.isin(cell_ids) & df.year.between(*years)]
    rows = []
    for cid, g in ref.groupby("cell_id"):
        r = {k: g[["ndvi_z", f"spei_{k}"]].corr().iloc[0, 1] for k in scales}
        r = {k: v for k, v in r.items() if not np.isnan(v)}
        if not r:
            continue
        k = max(r, key=r.get)
        rows.append((cid, k, r[k]))
    return pd.DataFrame(rows, columns=["cell_id", "k_best", "r_best"]).set_index("cell_id")


def green_through_drought(df: pd.DataFrame, cell_ids, spei_col="spei_6", dry=-1.0, green=0.5,
                          vci_col="vci_dt", min_dry_months=12) -> pd.DataFrame:
    """Share of meteorological-drought months (SPEI <= dry) in which vegetation stayed green (VCI >= green)."""
    d = df[df.cell_id.isin(cell_ids) & (df[spei_col] <= dry) & df[vci_col].notna()]
    out = d.groupby("cell_id").agg(dry_months=(vci_col, "size"),
                                   green_share=(vci_col, lambda s: (s >= green).mean()))
    out.loc[out.dry_months < min_dry_months, "green_share"] = np.nan
    return out


def significance(df: pd.DataFrame, shares: pd.DataFrame, spei_col="spei_6", dry=-1.0, green=0.5,
                 vci_col="vci_dt", fdr=0.10) -> pd.DataFrame:
    """Is a cell's green-through-drought share higher than chance?

    Null hypothesis: in dry months the cell is green as often as vegetated land in general is in
    dry months (the regional rate). One-sided binomial test, with the number of dry months shrunk
    for month-to-month autocorrelation (n_eff = n (1 - r1) / (1 + r1)), then Benjamini-Hochberg
    across cells at the given false-discovery rate.
    """
    from scipy.stats import binom

    d = df[df.cell_id.isin(shares.index) & (df[spei_col] <= dry) & df[vci_col].notna()].sort_values(["cell_id", "date"])
    base = (d[vci_col] >= green).mean()
    rows = []
    for cid, g in d.groupby("cell_id"):
        x = (g[vci_col] >= green).astype(float).to_numpy()
        n = len(x)
        r1 = np.corrcoef(x[:-1], x[1:])[0, 1] if n > 3 and x.std() > 0 else 0.0
        r1 = 0.0 if np.isnan(r1) else max(r1, 0.0)
        n_eff = max(n * (1 - r1) / (1 + r1), 1.0)
        k_eff = x.mean() * n_eff
        p = binom.sf(np.ceil(k_eff) - 1, round(n_eff), base) if n >= 12 else np.nan
        rows.append((cid, n, round(n_eff, 1), p))
    t = pd.DataFrame(rows, columns=["cell_id", "dry_months", "dry_months_effective", "p_value"]).set_index("cell_id")
    ok = t.p_value.notna()
    p_sorted = t.loc[ok, "p_value"].sort_values()
    m = len(p_sorted)
    thresh = fdr * np.arange(1, m + 1) / m
    passed = p_sorted.values <= thresh
    cut = p_sorted.values[passed].max() if passed.any() else -1
    t["significant"] = ok & (t.p_value <= cut)
    t.attrs["regional_dry_month_green_rate"] = base
    return t


def decoupling(df: pd.DataFrame, cell_ids, spei_col="spei_6", dry=-1.0, green=0.5, vci_col="vci_dt",
               fdr=0.10, min_dry_months=12) -> pd.DataFrame:
    """Does a cell's vegetation react to drought less than vegetated land in general?

    Each cell is compared with itself: the odds of being green in dry months (SPEI <= dry) against the
    odds in its other months. A cell that is green more often in every kind of month has both odds
    raised, so its general greenness cancels out; only the response to drought remains. The regional
    reference is the median of these odds ratios across the cells tested. One-sided test that a cell's
    log odds ratio exceeds the reference, with its variance inflated for month-to-month persistence
    ((1 + r1) / (1 - r1), r1 the lag-1 autocorrelation of the green indicator), then Benjamini-Hochberg
    across cells at the given false-discovery rate. Counts get 0.5 added (Haldane) so that cells green
    in every dry month keep a finite ratio.
    """
    from scipy.stats import norm

    d = df[df.cell_id.isin(cell_ids) & df[spei_col].notna() & df[vci_col].notna()].sort_values(["cell_id", "date"])
    rows = []
    for cid, g in d.groupby("cell_id"):
        dm = (g[spei_col] <= dry).to_numpy(); gr = (g[vci_col] >= green).to_numpy().astype(float)
        if dm.sum() < min_dry_months or (~dm).sum() < min_dry_months:
            continue
        a, b = gr[dm].sum() + .5, (1 - gr[dm]).sum() + .5
        c, e = gr[~dm].sum() + .5, (1 - gr[~dm]).sum() + .5
        r1 = np.corrcoef(gr[:-1], gr[1:])[0, 1] if gr.std() > 0 else 0.0
        r1 = 0.0 if np.isnan(r1) else min(max(r1, 0.0), 0.95)
        var = (1 / a + 1 / b + 1 / c + 1 / e) * (1 + r1) / (1 - r1)
        rows.append((cid, int(dm.sum()), round(float(gr[dm].mean()), 4), round(float(gr[~dm].mean()), 4),
                     float(np.log(a * e / (b * c))), float(np.sqrt(var))))
    t = pd.DataFrame(rows, columns=["cell_id", "dry_months", "green_share_dry", "green_share_other",
                                    "log_odds_ratio", "se"]).set_index("cell_id")
    ref = float(t.log_odds_ratio.median())
    t["p_value"] = norm.sf((t.log_odds_ratio - ref) / t.se)
    p_sorted = t.p_value.sort_values(); m = len(p_sorted)
    passed = p_sorted.values <= fdr * np.arange(1, m + 1) / m
    cut = p_sorted.values[passed].max() if passed.any() else -1
    t["significant"] = t.p_value <= cut
    t.attrs["regional_odds_ratio"] = float(np.exp(ref))
    return t

