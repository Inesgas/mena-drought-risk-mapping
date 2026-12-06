"""Benchmark gap-filling methods for NDVI and GRACE, and record the choice.

Writes outputs/tables/gapfill_ndvi_benchmark.csv, gapfill_grace_benchmark.csv, gapfill_choice.csv
and outputs/figures/gapfill_benchmark.png.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mena_drought import gapfill, indices, quality  # noqa: E402
from mena_drought.credit import save_figure  # noqa: E402

DATA, TAB, FIG = ROOT / "data", ROOT / "outputs/tables", ROOT / "outputs/figures"


def main():
    grid, _ = quality.load_grid(DATA)
    grid["date"] = pd.to_datetime(grid.date)
    cells = pd.read_csv(DATA / "mena_cells.csv")
    cells = cells[cells.country.isin(indices.MENA)]
    veg = gapfill.vegetated_ids(cells)
    # On a fine grid the benchmark runs on a random set of whole 1-degree blocks (16 cells each), so
    # every sampled cell keeps its neighbours and the slower imputers finish in reasonable time
    if len(veg) > 1500:
        blocks = pd.Series(veg.to_numpy() // 100).drop_duplicates().sample(n=90, random_state=1)
        veg = veg[(veg // 100).isin(set(blocks))]

    nd = gapfill.ndvi_benchmark(grid, cells, veg)
    nd.to_csv(TAB / "gapfill_ndvi_benchmark.csv", index=False)
    ndm = nd.groupby("method")[["filled", "rmse", "mae", "bias", "r", "dry_month_agreement"]].mean().sort_values("rmse")
    print(ndm.round(4))

    # storage is benchmarked where it is filled: on the 1-degree grid (GRACE mascons are ~3 degrees)
    coarse = DATA / "grid_1deg" if (DATA / "grid_1deg" / "mena_cells.csv").exists() else DATA
    grid1, _ = quality.load_grid(coarse)
    grid1["date"] = pd.to_datetime(grid1.date)
    cells1 = pd.read_csv(coarse / "mena_cells.csv")
    cells1 = cells1[cells1.country.isin(indices.MENA)]
    raw = pd.read_parquet(coarse / "mena_grace_2002_2024.parquet")
    gr, gc = gapfill.grace_benchmark(raw, grid1, cells1)
    # best method for short gaps and for long ones, then the combination of the two
    by = gr.groupby(["test", "method"]).rmse_cm.mean()
    short, long_ = by["single months"].idxmin(), by["11-month block"].idxmin()
    if short != long_:
        h2, hc = gapfill.grace_benchmark(raw, grid1, cells1, methods=[f"hybrid:{short}+{long_}"])
        gr, gc = pd.concat([gr, h2]), pd.concat([gc, hc])
    gr.to_csv(TAB / "gapfill_grace_benchmark.csv", index=False)
    gc.to_csv(TAB / "gapfill_grace_error_by_country.csv", index=False)
    grm = gr.groupby(["test", "method"])[["rmse_cm", "bias_cm", "r", "country_rmse_km3"]].mean().round(3)
    print(grm)

    best_ndvi = ndm.index[0]
    best_causal = ndm[ndm.index.isin(gapfill.CAUSAL)].index[0]
    blk = grm.groupby(level="method").rmse_cm.mean().sort_values()  # both kinds of gap count equally
    best_grace = blk.index[0]
    pd.DataFrame([
        dict(variable="ndvi", use="monitoring (risk-mapping)", method=best_ndvi, rmse=ndm.loc[best_ndvi, "rmse"]),
        dict(variable="ndvi", use="forecasting (same month or earlier only)", method=best_causal, rmse=ndm.loc[best_causal, "rmse"]),
        dict(variable="grace", use="all", method=best_grace, rmse=blk.loc[best_grace]),
    ]).to_csv(TAB / "gapfill_choice.csv", index=False)

    plot()


NAMES = {
    "linear": "Linear interpolation", "climatology": "Seasonal average", "anomaly_interp": "Interpolated anomaly",
    "neighbours": "Neighbouring cells", "whittaker": "Whittaker smoother", "knn": "KNN imputer",
    "mice": "MICE (Bayesian ridge)", "missforest": "missForest (random trees)", "dineof": "DINEOF (EOF)",
    "boosted": "Boosted trees", "stacked": "Stacked ensemble", "harmonic": "Trend + seasonal cycle",
    "harmonic_climate": "Trend + season + climate", "ssa": "SSA on EOFs", "eof_climate": "EOFs + climate regression",
    "ssa_climate": "EOFs: climate + SSA", "ar": "Autoregressive prediction",
    "wb_bridge": "Water-balance bridge", "wb_ssa_mean": "Bridge + EOF/SSA average",
}


def label(m, used=None):
    if m.startswith("hybrid:"):
        if m == used:
            return "Hybrid used here"
        short = {"linear": "interpolation", "ar": "AR", "ssa_climate": "climate + SSA", "ssa": "SSA",
                 "wb_bridge": "bridge", "wb_ssa_mean": "bridge/SSA average",
                 "mice": "MICE", "eof_climate": "EOF regression", "boosted": "boosted trees"}
        a, b = m.split(":")[1].split("+")
        return f"Hybrid: {short.get(a, a)} + {short.get(b, b)}"
    return NAMES.get(m, m)


def plot():
    """Benchmark figure from the saved tables, best method in each panel highlighted."""
    from mena_drought.grid_maps import INK, MUTED, style
    style()
    nd = pd.read_csv(TAB / "gapfill_ndvi_benchmark.csv").groupby("method").rmse.agg(["mean", "std"])
    gr = pd.read_csv(TAB / "gapfill_grace_benchmark.csv").groupby(["test", "method"]).rmse_cm.agg(["mean", "std"])
    panels = [("NDVI · one- and two-month gaps", nd, "RMSE on hidden values (NDVI)"),
              ("GRACE · single missing months", gr.loc["single months"], "RMSE (cm of water)"),
              ("GRACE · 11-month gap", gr.loc["11-month block"], "RMSE (cm of water)")]
    used = pd.read_csv(TAB / "gapfill_choice.csv").set_index("variable").method.get("grace")
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 6.2), gridspec_kw={"wspace": 0.8})
    for ax, (title, t, xl) in zip(axes, panels):
        t = t.sort_values("mean", ascending=False)
        best = t["mean"].idxmin()
        colors = ["#1f6f8b" if m == best else "#b9c6cc" for m in t.index]
        ax.barh([label(m, used) for m in t.index], t["mean"], xerr=t["std"], color=colors,
                error_kw=dict(ecolor="#7d8a90", lw=0.8, capsize=2))
        for y, (m, v) in enumerate(t["mean"].items()):
            ax.text(v + t["std"].fillna(0).iloc[y] + t["mean"].max() * 0.02, y, f"{v:.3f}" if v < 0.1 else f"{v:.2f}",
                    va="center", fontsize=8, color=INK if m == best else MUTED,
                    fontweight="semibold" if m == best else "normal")
        ax.set_title(title, loc="left", fontsize=11.5)
        ax.set_xlabel(xl, color=MUTED)
        ax.set_xlim(0, t["mean"].max() * 1.3)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="#e6e2da", lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("Which gap-filling method gives back hidden values best?", x=0.01, ha="left", y=1.02,
                 fontsize=14, fontweight="semibold", color=INK)
    fig.text(0.01, -0.04, "Observed values were hidden in the shapes real gaps take (NDVI: winter singles and pairs, "
             "5 repeats; GRACE: whole months across the region, 5 draws and 5 positions of an 11-month block) "
             "and each method was asked to give them back. Bars: mean; lines: spread across repeats. Hybrid used here: "
             "the water-balance bridge for gaps of one or two months, its average with the EOF-climate-SSA "
             "reconstruction for longer ones.",
             fontsize=8, color=MUTED, ha="left", wrap=True)
    save_figure(fig, FIG / "gapfill_benchmark.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def selection_check():
    """Does picking the winner flatter its score? Each repeat (NDVI) or gap position (GRACE) is held
    out in turn, the method is chosen on the others and scored on the held-out one. Compared with
    the score of the method chosen on everything. Writes outputs/tables/gapfill_selection_check.csv."""
    rows = []
    n = pd.read_csv(TAB / "gapfill_ndvi_benchmark.csv")
    tests = [("NDVI", "realistic gaps", n.pivot_table(index="repeat", columns="method", values="rmse"))]
    g = pd.read_csv(TAB / "gapfill_grace_benchmark.csv")
    tests += [("GRACE", t, q.pivot_table(index="label", columns="method", values="rmse_cm")) for t, q in g.groupby("test")]
    for var, test, P in tests:
        picks = [P.drop(i).mean().idxmin() for i in P.index]
        rows.append({"variable": var, "test": test, "held_out_sets": len(P), "chosen_on_all": P.mean().idxmin(),
                     "rmse_chosen_on_all": P.mean().min(),
                     "rmse_chosen_on_others": float(np.mean([P.loc[i, k] for i, k in zip(P.index, picks)])),
                     "same_choice_every_time": len(set(picks)) == 1,
                     "wins_by_set": "; ".join(f"{k} {v}" for k, v in P.idxmin(axis=1).value_counts().items())})
    out = pd.DataFrame(rows)
    out.round(4).to_csv(TAB / "gapfill_selection_check.csv", index=False)
    return out


if __name__ == "__main__":
    if "--plot" in sys.argv:
        plot()
    elif "--check" in sys.argv:
        print(selection_check().to_string(index=False))
    else:
        main(); selection_check()
