"""National drought series for every Arab League member, Western Sahara and Iran.

The 1-degree grid misses countries smaller than a grid cell (Qatar, Bahrain, Palestine)
and gives others only one or two cells. Here the same indices are computed from inputs
averaged over each country's own borders (Earth Engine, 5 km), so every country gets a
series. Needs data/validation/country_monthly.csv (notebooks/02_validation_export.ipynb).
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
from mena_drought import indices  # noqa: E402
from mena_drought.credit import save_figure  # noqa: E402

VAL, TAB, FIG = ROOT / "data" / "validation", ROOT / "outputs" / "tables", ROOT / "outputs" / "figures"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
ORDER = ["Mauritania", "Western Sahara", "Morocco", "Algeria", "Tunisia", "Libya", "Egypt", "Sudan", "Djibouti", "Somalia", "Comoros",
         "Lebanon", "Palestine", "Jordan", "Syria", "Iraq", "Kuwait", "Saudi Arabia", "Bahrain", "Qatar",
         "United Arab Emirates", "Oman", "Yemen", "Iran"]


def load() -> pd.DataFrame:
    c = pd.read_csv(VAL / "country_monthly.csv", parse_dates=["date"])
    cols = ["ndvi_veg", "ndvi_crop", "ndvi_all", "rainfall", "tc_pr", "pet", "aet", "soil", "pdsi", "tmax_c"]
    # countries made of several polygons: area-weighted mean of the parts
    c = c.dropna(subset=["area_km2"])
    w = c.area_km2
    agg = c[cols].mul(w, axis=0).groupby([c.country_na, c.date]).sum(min_count=1)
    wsum = c[cols].notna().mul(w, axis=0).groupby([c.country_na, c.date]).sum()
    df = (agg / wsum.replace(0, np.nan)).reset_index().rename(columns={"country_na": "country"})
    df["date"] = df.date.dt.to_period("M").dt.to_timestamp()
    # the indices module works per "cell"; here a cell is a country
    codes = {n: i for i, n in enumerate(sorted(df.country.unique()))}
    df["cell_id"] = df.country.map(codes)
    df["month"], df["year"] = df.date.dt.month, df.date.dt.year
    # cropland NDVI where a country has enough cropland pixels, otherwise vegetated, otherwise all land
    df["ndvi"] = df.ndvi_crop.fillna(df.ndvi_veg).fillna(df.ndvi_all)
    df["vpd"] = np.nan
    return df.sort_values(["cell_id", "date"]).reset_index(drop=True)


GROUPS = [("Maghreb", "Libya"), ("Nile and Horn", "Comoros"), ("Levant", "Syria"), ("Gulf and Mesopotamia", "Yemen"),
          ("", "Iran")]


def plot(t=None, yr=None):
    """Heat map of annual SPEI-12 per country, grouped by region, with the 2001-2024 trend alongside."""
    from matplotlib.colors import BoundaryNorm
    from mena_drought.grid_maps import INK, MUTED, style
    style()
    t = pd.read_csv(TAB / "country_series_summary.csv", index_col=0) if t is None else t
    yr = pd.read_csv(TAB / "country_spei12_by_year.csv", index_col=0) if yr is None else yr
    names = {"United Arab Emirates": "UAE", "Western Sahara": "Western Sahara"}
    fig = plt.figure(figsize=(12.5, 8.6))
    ax = fig.add_axes([0.17, 0.1, 0.63, 0.8])
    tx = fig.add_axes([0.815, 0.1, 0.11, 0.8], sharey=ax)
    cmap = plt.get_cmap("BrBG")
    norm = BoundaryNorm(np.arange(-2.25, 2.26, 0.5), cmap.N)
    n, m = yr.shape
    for i in range(n):
        for j in range(m):
            v = yr.values[i, j]
            if np.isfinite(v):
                ax.add_patch(plt.Rectangle((j + 0.04, i + 0.06), 0.92, 0.88, color=cmap(norm(v)), lw=0))
    ax.set_xlim(0, m); ax.set_ylim(n, 0)
    ax.set_yticks(np.arange(n) + 0.5); ax.set_yticklabels([names.get(c, c) for c in yr.index], fontsize=9.5)
    ax.set_xticks(np.arange(0, m, 2) + 0.5); ax.set_xticklabels([str(c) for c in yr.columns[::2]], fontsize=9)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    rows = list(yr.index)
    for label, last in GROUPS:
        if last in rows:
            k = rows.index(last) + 1
            if k < n:
                ax.axhline(k, color="white", lw=4)
    # region labels at the left margin
    start = 0
    for label, last in GROUPS:
        if last not in rows:
            continue
        k = rows.index(last) + 1
        if label:
            fig.text(0.012, 0.9 - 0.8 * (start + k) / 2 / n, label, fontsize=9, color=MUTED, va="center",
                     rotation=0, fontweight="semibold")
        start = k
    # trend column
    tr = t.reindex(yr.index)
    for i, (c, r) in enumerate(tr.iterrows()):
        v, p = r.spei12_trend_per_decade, r.trend_p
        col = "#8c510a" if v < 0 else "#01665e"
        tx.barh(i + 0.5, v, height=0.62, color=col, alpha=1.0 if p < 0.05 else 0.3)
        tx.text(v + (0.06 if v >= 0 else -0.06), i + 0.5, f"{v:+.2f}{' *' if p < 0.05 else ''}", va="center",
                ha="left" if v >= 0 else "right", fontsize=8, color=INK if p < 0.05 else MUTED)
    tx.axvline(0, color="#c9c3b8", lw=0.8)
    tx.set_xlim(-2.4, 2.0)
    tx.set_title("trend per decade", fontsize=9, color=MUTED, loc="left")
    tx.tick_params(left=False, labelleft=False, labelsize=8)
    tx.spines[["top", "right", "left"]].set_visible(False)
    cax = fig.add_axes([0.30, 0.035, 0.38, 0.018])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal",
                      ticks=[-2, -1, 0, 1, 2])
    cb.outline.set_visible(False); cb.ax.tick_params(length=0, labelsize=8.5)
    cb.set_label("December SPEI-12, the water balance of each calendar year (brown: drier than the 2001–2020 normal)", fontsize=9)
    fig.text(0.012, 0.965, "Twenty-four years of drought, country by country", fontsize=15, fontweight="semibold",
             color=INK)
    fig.text(0.012, 0.935, "Inputs averaged over each country's borders at 5 km (CHIRPS, TerraClimate). "
             "* trend significant at p < 0.05 (Mann–Kendall); faded bars are not significant.", fontsize=9, color=MUTED)
    save_figure(fig, FIG / "country_spei_all.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    df = indices.add_detrended_vci(indices.add_indices(load()))
    rows = []
    for c, g in df.groupby("country"):
        a = g[g.month == 12].groupby("year").spei_12.mean().dropna()   # calendar-year water balance, no overlap
        rows.append({"country": c, "spei12_trend_per_decade": round(theilslopes(a.values, a.index)[0] * 10, 2),
                     "trend_p": round(kendalltau(a.index, a.values).pvalue, 3),
                     "drought_months_2001_2024": int((g.spei_12 <= -1).sum()),
                     "worst_year": int(a.idxmin()),
                     "vegetation_drought_share": round((g.vci_dt < 0.35).mean(), 2),
                     "mean_rain_mm_yr": round(g.groupby("year").rainfall.sum().mean())})
    t = pd.DataFrame(rows).set_index("country").reindex([c for c in ORDER if c in set(df.country)])
    t.to_csv(TAB / "country_series_summary.csv")
    yr = df[df.month == 12].groupby(["country", "year"]).spei_12.mean().unstack().reindex(t.index)
    yr.round(2).to_csv(TAB / "country_spei12_by_year.csv")
    plot(t, yr)
    print(t.to_string())


if __name__ == "__main__":
    plot() if "--plot" in sys.argv else main()
