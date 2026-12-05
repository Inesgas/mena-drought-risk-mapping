"""How much do the main results depend on choices I made?

Varies the reference period, the drought and green thresholds and the drought-event
definition, and reports how stable the hidden-drought ranking and the ledger are.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mena_drought import hidden_drought as hd  # noqa: E402
from mena_drought import gapfill, indices, ledger  # noqa: E402

DATA, TAB = ROOT / "data", ROOT / "outputs" / "tables"


def main():
    grid, qlog = gapfill.load_filled_grid(DATA, TAB)
    cells_all = pd.read_csv(DATA / "mena_cells.csv")
    base = pd.read_csv(TAB / "cell_summary.csv").set_index("cell_id")
    veg = base.index[base.vegetated]
    top = set(base.green_share.nlargest(30).index)
    rows = []
    # every index is computed cell by cell, so the hidden-drought tests need only the vegetated cells
    gv = grid[grid.cell_id.isin(veg)]

    def compare(label, gs):
        m = pd.concat([base.green_share, gs], axis=1, keys=["a", "b"]).loc[veg].dropna()
        rows.append({"test": label, "cells": len(m), "spearman_vs_main": round(m.corr(method="spearman").iloc[0, 1], 3),
                     "top30_kept": len(top & set(m.b.nlargest(30).index))})

    for ref in ((2001, 2015), (2006, 2024)):
        df = indices.add_detrended_vci(indices.add_indices(indices.prepare(gv, cells_all), ref), ref)
        compare(f"reference period {ref[0]}-{ref[1]}", hd.green_through_drought(df, veg).green_share)
        del df
    df = indices.add_detrended_vci(indices.add_indices(indices.prepare(gv, cells_all)))
    for dry, green in ((-0.8, 0.5), (-1.3, 0.5), (-1.0, 0.4), (-1.0, 0.6)):
        compare(f"dry SPEI-6 <= {dry}, green VCI >= {green}",
                hd.green_through_drought(df, veg, dry=dry, green=green, min_dry_months=8).green_share)
    compare("SPEI-12 instead of SPEI-6", hd.green_through_drought(df, veg, spei_col="spei_12").green_share)
    compare("raw VCI instead of detrended", hd.green_through_drought(df, veg, vci_col="vci").green_share)
    # remove each cell's linear SPEI-6 trend per calendar month, so opposite trends in climate
    # (drying) and vegetation (greening) cannot create the pattern on their own
    def detrend(g):
        ok = g.spei_6.notna()
        if ok.sum() < 10:
            return g.spei_6
        b = np.polyfit(g.year[ok], g.spei_6[ok], 1)
        return g.spei_6 - (np.polyval(b, g.year) - np.polyval(b, g.year[ok]).mean())
    df["spei_6_dt"] = df.groupby(["cell_id", "month"], group_keys=False).apply(detrend)
    compare("SPEI-6 with its trend removed", hd.green_through_drought(df, veg, spei_col="spei_6_dt").green_share)
    pd.DataFrame(rows).to_csv(TAB / "sensitivity_hidden_drought.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    del df, gv

    # national SPEI-12 needs every land cell
    df = indices.add_indices(indices.prepare(grid, cells_all))[["cell_id", "date", "lon", "lat", "country",
                                                                 "land_frac", "spei_12"]]

    # ledger: does the event definition change the headline numbers?
    cells = df.groupby("cell_id")[["lon", "lat", "country", "land_frac"]].first().reset_index()
    storage = ledger.country_storage(gapfill.load_filled_grace(DATA, TAB, grid, cells), cells)
    trends = ledger.trends(storage)
    w = np.cos(np.radians(df.lat))
    spei = (df.assign(w=w, ws=df.spei_12 * w).groupby(["country", "date"])[["ws", "w"]].sum()
            .pipe(lambda x: (x.ws / x.w).rename("spei_12")).reset_index().rename(columns={"date": "month"}))
    spei = spei[spei.country.isin(set(storage.country))]
    out = []
    for thr in (-0.8, -1.0, -1.2):
        for mm in (3, 4, 6):
            led = ledger.ledger(storage, ledger.drought_events(spei, thr, mm), trends)
            for c, y in (("Iraq", 2008), ("Syria", 2008), ("Iraq", 2021), ("Iran", 2021), ("Morocco", 2019), ("Algeria", 2020)):
                hit = led[(led.country == c) & (pd.to_datetime(led.start).dt.year.between(y - 1, y))]
                out.append({"threshold": thr, "min_months": mm, "event": f"{c} {y}",
                            "drawdown_beyond_trend_km3": hit.drawdown_beyond_trend_km3.max() if len(hit) else np.nan})
    out = pd.DataFrame(out).pivot_table(index="event", columns=["threshold", "min_months"], values="drawdown_beyond_trend_km3")
    out.round(1).to_csv(TAB / "sensitivity_ledger.csv")
    print(out.round(1).to_string())


if __name__ == "__main__":
    main()
