"""Does a more flexible model relate spring conditions to harvest losses better?

A nested, leave-one-year-out comparison of ten model families on the inputs of the harvest check
in validate.py: official FAOSTAT wheat and barley yield and production in the rain-fed producers,
2001-2023, at least 15% below trend. In every outer fold the trend, the within-country scaling and
the gap filling use the other years only; hyperparameters, the model family and the input set are
chosen on five inner folds grouped by year. "Selected on inner folds" is the fair estimate of what
choosing the best model is worth.

Writes outputs/tables/validation_harvest_models.csv and outputs/figures/validation_harvest_models.png.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cross_decomposition import PLSRegression
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import ElasticNet, LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, ParameterGrid
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import validate as V  # noqa: E402
from mena_drought.credit import save_figure  # noqa: E402

warnings.filterwarnings("ignore")
TAB, FIG = V.TAB, V.FIG
CORE = ["vci", "spei6", "soil"]
FULL = CORE + ["vci_raw", "spei3", "spei12", "spi3", "pdsi"]
SIGN = {c: 1 for c in FULL}  # wetter or greener means a better harvest


class Reg:
    """A regressor of the harvest departure used as a loss score (minus the predicted departure)."""
    def __init__(self, est):
        self.est = est

    def fit(self, X, anom, loss):
        self.est.fit(X, anom)
        return self

    def score(self, X):
        return -np.ravel(self.est.predict(X))


class Clf:
    """A classifier of loss years; the score is its probability or decision value."""
    def __init__(self, est):
        self.est = est

    def fit(self, X, anom, loss):
        self.est.fit(X, loss)
        return self

    def score(self, X):
        if hasattr(self.est, "predict_proba"):
            return self.est.predict_proba(X)[:, 1]
        return self.est.decision_function(X)


def families(cols):
    mono = [-SIGN[c] for c in cols]  # loss probability falls as conditions improve
    return {
        "Ridge regression": (lambda alpha: Reg(Ridge(alpha=alpha)), {"alpha": [0.3, 3, 30, 300]}),
        "Elastic net": (lambda alpha, l1: Reg(ElasticNet(alpha=alpha, l1_ratio=l1, max_iter=5000)),
                        {"alpha": [0.003, 0.01, 0.03, 0.1], "l1": [0.2, 0.8]}),
        "Partial least squares": (lambda k: Reg(PLSRegression(n_components=min(k, len(cols)), scale=False)), {"k": [1, 2, 3]}),
        "Logistic regression": (lambda C: Clf(LogisticRegression(C=C, class_weight="balanced", max_iter=2000)),
                                {"C": [0.03, 0.1, 0.3, 1, 3]}),
        "Support vector machine": (lambda C, g: Clf(SVC(C=C, gamma=g, class_weight="balanced")),
                                   {"C": [0.3, 1, 3], "g": [0.03, 0.1, 0.3]}),
        "k nearest neighbours": (lambda k: Clf(KNeighborsClassifier(n_neighbors=k, weights="distance")), {"k": [7, 15, 25]}),
        "Random forest": (lambda leaf: Clf(RandomForestClassifier(n_estimators=100, min_samples_leaf=leaf, max_features="sqrt",
                                                                  class_weight="balanced", random_state=0, n_jobs=1)),
                          {"leaf": [3, 8]}),
        "Extra trees": (lambda leaf: Clf(ExtraTreesClassifier(n_estimators=100, min_samples_leaf=leaf, max_features="sqrt",
                                                              class_weight="balanced", random_state=0, n_jobs=1)),
                        {"leaf": [3, 8]}),
        "Gradient boosting": (lambda lr, leaves: Clf(HistGradientBoostingClassifier(learning_rate=lr, max_iter=150, max_leaf_nodes=leaves,
                                                                                    min_samples_leaf=8, l2_regularization=1.0,
                                                                                    class_weight="balanced", random_state=0)),
                              {"lr": [0.03, 0.1], "leaves": [3, 7]}),
        "Gradient boosting, monotone": (lambda lr, leaves: Clf(HistGradientBoostingClassifier(learning_rate=lr, max_iter=150, max_leaf_nodes=leaves,
                                                                                              min_samples_leaf=8, l2_regularization=1.0,
                                                                                              monotonic_cst=mono, class_weight="balanced",
                                                                                              random_state=0)),
                                        {"lr": [0.03, 0.1], "leaves": [3, 7]}),
    }


def _auc(y, s):
    return roc_auc_score(y, s) if 0 < y.sum() < len(y) else np.nan


def inner_best(make, grid, Z, anom, loss, years):
    """Best hyperparameters and their inner cross-validated AUC (folds grouped by year)."""
    folds = list(GroupKFold(n_splits=5).split(Z, groups=years))
    best = (-np.inf, None)
    for params in ParameterGrid(grid):
        s = np.full(len(Z), np.nan)
        for a, b in folds:
            s[b] = make(**params).fit(Z[a], anom[a], loss[a]).score(Z[b])
        auc = _auc(loss, s)
        if auc > best[0]:
            best = (auc, params)
    return best


def auc_ci(y, s, years, n=1000, seed=0):
    """Bootstrap interval for the AUC, resampling whole years."""
    rng = np.random.default_rng(seed)
    uy = np.unique(years)
    idx = {u: np.flatnonzero(years == u) for u in uy}
    vals = []
    for _ in range(n):
        k = np.concatenate([idx[u] for u in rng.choice(uy, len(uy))])
        if y[k].min() != y[k].max():
            vals.append(roc_auc_score(y[k], s[k]))
    return np.percentile(vals, [5, 95])


def evaluate(X, L):
    sets = {"core": CORE, "full": FULL}
    keys = [(f, k) for k in sets for f in families(sets[k])]
    n = len(X)
    scores = {k: np.full(n, np.nan) for k in keys + [("Selected on inner folds", "nested")]}
    loss_out = np.full(n, np.nan)
    chosen = []
    years = X.year.to_numpy()
    for yr in np.sort(np.unique(years)):
        tr, te = years != yr, years == yr
        lab = V.fold_labels(L, X, yr)
        anom, loss = lab.anom.to_numpy(), lab.loss.to_numpy().astype(int)
        loss_out[te] = loss[te]
        inner = {}
        for k, cols in sets.items():
            Z = V.within_country(X, pd.Series(tr, index=X.index), cols).to_numpy()
            for name, (make, grid) in families(cols).items():
                auc, params = inner_best(make, grid, Z[tr], anom[tr], loss[tr], years[tr])
                scores[(name, k)][te] = make(**params).fit(Z[tr], anom[tr], loss[tr]).score(Z[te])
                inner[(name, k)] = auc
        pick = max(inner, key=inner.get)
        chosen.append({"left_out": yr, "family": pick[0], "inputs": pick[1], "inner_auc": inner[pick]})
        scores[("Selected on inner folds", "nested")][te] = scores[pick][te]
    return scores, loss_out.astype(bool), pd.DataFrame(chosen)


def main():
    import pickle
    df = pickle.load(open(sys.argv[1], "rb")) if len(sys.argv) > 1 and sys.argv[1].endswith(".pkl") else V.load()
    X0 = V.spring_inputs(df)
    L = V.harvest_series()
    rows, sel = [], []
    for target, Lt in L.groupby("target"):
        X = Lt[["target", "country", "year"]].drop_duplicates().merge(X0, on=["country", "year"]).reset_index(drop=True)
        sc, loss, ch = evaluate(X, Lt)
        for (name, k), s in sc.items():
            lo, hi = auc_ci(loss, s, X.year.to_numpy())
            rows.append({"target": target, "model": name, "inputs": k, "country_years": len(X), "loss_years": int(loss.sum()),
                         "auc": roc_auc_score(loss, s), "auc_5": lo, "auc_95": hi})
        sel.append(ch.assign(target=target))
        print(target, {f"{n}|{k}": round(roc_auc_score(loss, v), 3) for (n, k), v in sc.items()}, flush=True)
    O = pd.DataFrame(rows)
    O.round(3).to_csv(TAB / "validation_harvest_models.csv", index=False)
    pd.concat(sel).round(3).to_csv(TAB / "validation_harvest_models_selected.csv", index=False)
    plot()


def plot():
    import matplotlib.pyplot as plt
    from mena_drought.grid_maps import INK, MUTED, style
    style()
    O = pd.read_csv(TAB / "validation_harvest_models.csv")
    fam = O[O.inputs != "nested"]
    pref = fam.groupby(["model", "inputs"]).auc.mean().reset_index().sort_values("auc").drop_duplicates("model", keep="last")
    keep = set(zip(pref.model, pref.inputs)) | {("Selected on inner folds", "nested")}
    O = O[[(m, i) in keep for m, i in zip(O.model, O.inputs)]].copy()
    O["label"] = np.where(O.inputs == "nested", O.model, O.model + " (" + O.inputs + ")")
    order = O[O.target == "production"].sort_values("auc").label.tolist()
    yy = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(8.5, 5.6))
    for target, col, mk in (("yield", "#b9b2a5", "o"), ("production", "#1f6f8b", "D")):
        q = O[O.target == target].set_index("label").loc[order]
        ax.hlines(yy, q.auc_5, q.auc_95, color=col, lw=1.2, alpha=0.5)
        ax.scatter(q.auc, yy, color=col, marker=mk, s=46, zorder=3, label=f"{target} loss")
    ax.axvline(0.5, color="#c9c3b8", lw=0.8, ls=(0, (3, 3)))
    ax.set_xlim(0.45, 1.0)
    ax.set_yticks(yy); ax.set_yticklabels(order)
    for t in ax.get_yticklabels():
        if t.get_text() == "Selected on inner folds":
            t.set_fontweight("semibold")
    ax.set_title("Spring conditions and harvest losses: ten model families", loc="left", fontsize=12)
    ax.set_xlabel("ROC AUC, each year left out (lines: 90% interval)", color=INK)
    ax.text(0, -0.17, "Wheat and barley, USDA estimates, nine rain-fed countries, 2001–2023. Core: detrended VCI, "
            "SPEI-6, soil moisture.\nFull: plus raw VCI, SPEI-3, SPEI-12, SPI-3, PDSI. Settings, family and inputs chosen on training years only.",
            transform=ax.transAxes, fontsize=8, color=MUTED)
    ax.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax.spines[["top", "right"]].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#eeeae3", lw=0.6); ax.set_axisbelow(True)
    save_figure(fig, FIG / "validation_harvest_models.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plot() if "--plot" in sys.argv else main()
