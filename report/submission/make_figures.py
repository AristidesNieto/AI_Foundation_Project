"""Figures of the submitted report, drawn at their printed size.

The report rule (handout): text in figures at least 10 pt. The figures in code/figures/ were made
for the screen and are scaled down in the PDF, so their text ends up at 5-6 pt. This script redraws
the figures used in the 8 pages at the exact width they are printed at, with 10 pt text, as vector
PDF. It only reads train/ through bark.prepare and never changes code/ or the saved models.

Run from the repository root:
    cd code && uv run python ../report/submission/make_figures.py
"""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import roc_curve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code" / "src"))
sys.path.insert(0, str(ROOT / "code"))

from bark import biomass, infestation, models_io, prepare  # noqa: E402
from bark.clean_felled import clean_felled  # noqa: E402
from bark.decide import break_even  # noqa: E402
import predict  # noqa: E402  (code/predict.py, imported for run())

TRAIN = ROOT / "train"
OUT = Path(__file__).resolve().parent / "figures"

# LaTeX \textwidth with A4 and 2 cm margins = 17 cm
TEXT_W = 17 / 2.54

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 10,
    "axes.labelsize": 10,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "font.family": "serif",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
})

HEALTHY, INFESTED = "#2a9d4b", "#d62728"


def load_train():
    size = models_io.load_estimators(models_io.SIZE_ESTIMATORS_PATH)
    felled_models = models_io.load_estimators(models_io.FELLED_ESTIMATORS_PATH)
    raw = {n: pd.read_csv(TRAIN / f"{n}_trees.csv") for n in ("felled", "inspected", "district")}
    clean = {
        "felled": prepare.prepare_felled(raw["felled"], felled_models),
        "inspected": prepare.prepare_inspected(raw["inspected"], size),
        "district": prepare.prepare_district(raw["district"], size),
    }
    return raw, clean


def fig_eda(inspected: pd.DataFrame) -> None:
    """Section 2: map of inspected trees + properties of healthy vs infested trees."""
    df = inspected.dropna(subset=["infested"])
    healthy, infested = df[df.infested == 0], df[df.infested == 1]

    fig = plt.figure(figsize=(TEXT_W, 3.3))
    grid = fig.add_gridspec(2, 4, width_ratios=[2.1, 1, 1, 1], wspace=0.6, hspace=0.5)

    ax = fig.add_subplot(grid[:, 0])
    ax.scatter(healthy.east / 1000, healthy.north / 1000, s=4, c=HEALTHY, label="healthy (H)")
    ax.scatter(infested.east / 1000, infested.north / 1000, s=4, c=INFESTED, label="infested (I)")
    ax.set_xlabel("east (LV95, km)")
    ax.set_xticks([2644.5, 2645.5, 2646.5])
    ax.set_ylabel("north (LV95, km)")
    ax.set_aspect("equal")
    ax.ticklabel_format(useOffset=False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1, frameon=False, columnspacing=0.8,
              markerscale=3, handletextpad=0.2)

    panels = [
        ("diameter_cm", "diameter (cm)"),
        ("height_m", "height (m)"),
        ("altitude_m", "altitude (m)"),
        ("spruce_share", "spruce (%)"),
        ("water_deficit_mm", "water def. (mm)"),
    ]
    for k, (col, label) in enumerate(panels):
        ax = fig.add_subplot(grid[k // 3, 1 + k % 3])
        box = ax.boxplot([healthy[col], infested[col]], widths=0.6, patch_artist=True,
                         flierprops={"markersize": 2}, medianprops={"color": "black"})
        for patch, colour in zip(box["boxes"], (HEALTHY, INFESTED)):
            patch.set_facecolor(colour)
            patch.set_alpha(0.6)
        ax.set_xticks([1, 2], ["H", "I"])
        ax.set_title(label)

    ax = fig.add_subplot(grid[1, 3])
    share = df.groupby("aspect")["infested"].mean().reindex(["N", "E", "S", "W"])
    ax.bar(share.index, share.values, color="grey")
    ax.set_title("share infested")
    ax.set_xlabel("aspect")
    ax.set_ylim(0, 0.6)

    fig.savefig(OUT / "eda_inspected.pdf")
    plt.close(fig)


def fig_raw_units(raw_felled: pd.DataFrame) -> None:
    """Section 3: raw felled biomass against diameter; crew B in mm forms a second cloud."""
    fig, ax = plt.subplots(figsize=(0.55 * TEXT_W, 2.0))
    crew_b = raw_felled.crew.astype(str).str.strip().str.upper() == "B"
    ax.scatter(raw_felled.diameter_cm[~crew_b], raw_felled.biomass_kg[~crew_b], s=4,
               c="#1f77b4", label="crews A, C, D")
    ax.scatter(raw_felled.diameter_cm[crew_b], raw_felled.biomass_kg[crew_b], s=4,
               c="#ff7f0e", label="crew B")
    ax.axvline(100, color="grey", ls="--", lw=0.8)
    ax.set_xlabel("diameter as recorded (“cm”)")
    ax.set_ylabel("biomass (kg)")
    ax.legend(frameon=False, markerscale=3, loc="upper left", bbox_to_anchor=(0.28, 1.0))
    fig.savefig(OUT / "raw_units_felled.pdf")
    plt.close(fig)


def fig_biomass(raw_felled: pd.DataFrame, district: pd.DataFrame) -> None:
    """Section 4: residuals raw vs log model (felled), RF vs power law (district)."""
    felled = biomass.observed_rows(clean_felled(raw_felled))
    y = felled["biomass_kg"]
    size = biomass.SIZE_COLUMNS
    cols = size + ["altitude_m"]
    raw_model = biomass.make_raw_model().fit(felled[size], y)
    log_model = biomass.make_log_model().fit(felled[size], y)
    chosen = biomass.make_log_model(["altitude_m"]).fit(felled[cols], y)
    rf = RandomForestRegressor(n_estimators=500, min_samples_leaf=3, random_state=42).fit(felled[cols], y)

    fig, axes = plt.subplots(1, 3, figsize=(TEXT_W, 2.45),
                             gridspec_kw={"width_ratios": [1, 1, 1.25], "wspace": 0.55})
    pred_raw = raw_model.predict(felled[size])
    ax = axes[0]
    ax.scatter(pred_raw, y - pred_raw, s=3, c="#1f77b4")
    ax.axhline(0, color="black", lw=0.8)
    ax.set(title="raw linear model", xlabel="predicted (kg)", ylabel="residual (kg)")

    pred_log = log_model.predict(felled[size])
    ax = axes[1]
    ax.scatter(pred_log, np.log(y) - np.log(pred_log), s=3, c="#1f77b4")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xscale("log")
    ax.set(title="linear on logarithms", xlabel="predicted (kg, log scale)", ylabel="residual of log(kg)")

    ax = axes[2]
    d = district.diameter_cm
    ax.scatter(d, rf.predict(district[cols]) / 1000, s=2, c="#1f77b4", label="random\nforest")
    ax.scatter(d, chosen.predict(district[cols]) / 1000, s=2, c="#ff7f0e", label="power\nlaw")
    largest = felled.diameter_cm.max()
    ax.axvline(largest, color="grey", ls="--", lw=0.8)
    ax.text(largest - 1.5, 2.6, "largest\nfelled", ha="right", va="center")
    ax.set(title="district trees", xlabel="diameter (cm)", ylabel="predicted biomass (t)")
    ax.legend(frameon=False, markerscale=4, loc="upper left", handletextpad=0.1, borderaxespad=0,
              labelspacing=0.3)
    fig.savefig(OUT / "biomass.pdf")
    plt.close(fig)


def fig_infestation(inspected: pd.DataFrame) -> None:
    """Section 5: ROC of all models and calibration (cross-validated p, same folds)."""
    data = infestation.training_rows(inspected)
    X, y = data[infestation.ALL_FEATURES], data["infested"].astype(int)
    probs = {
        "baseline": np.full(len(y), y.mean()),
        "logistic": infestation.cv_probabilities(infestation.make_logistic(), X, y),
        "kNN (k = 30)": infestation.cv_probabilities(infestation.make_knn(), X, y),
        "logistic + kNN": infestation.cv_probabilities(
            infestation.make_logistic(infestation.KNN_K_FEATURE), X, y),
    }
    colours = {"baseline": "grey", "logistic": "#1f77b4", "kNN (k = 30)": "#2a9d4b",
               "logistic + kNN": "#d62728"}

    fig, axes = plt.subplots(1, 2, figsize=(TEXT_W, 3.0), gridspec_kw={"wspace": 0.3})
    ax = axes[0]
    for name, p in probs.items():
        fpr, tpr, _ = roc_curve(y, p)
        ax.plot(fpr, tpr, color=colours[name], lw=1.5, ls="--" if name == "baseline" else "-", label=name)
    ax.set(xlabel="false positive rate", ylabel="true positive rate", title="ROC", xlim=(0, 1), ylim=(0, 1))
    ax.set_aspect("equal")
    ax.legend(frameon=False, loc="lower right", handlelength=1.2)

    ax = axes[1]
    ax.fill_between([0, 1], [-0.1, 0.9], [0.1, 1.1], color="#ebebeb", lw=0, label="diagonal $\\pm$ 0.1")
    ax.plot([0, 1], [0, 1], color="#888888", lw=0.8)
    for name in ["logistic", "kNN (k = 30)", "logistic + kNN"]:
        t = infestation.calibration_table(y, probs[name])
        t = t[t.n_trees > 0]
        ax.plot(t.mean_p, t.infested_share, color=colours[name], lw=1.5, marker="o", ms=4)
        if name == "logistic + kNN":
            for _, r in t.iterrows():
                ax.annotate(f"{r.n_trees}", (r.mean_p, r.infested_share), textcoords="offset points",
                            xytext=(5, -11), color=colours[name])
    ax.set(xlabel="mean predicted p in bin", ylabel="share infested in bin", title="calibration (5 bins)",
           xlim=(0, 1), ylim=(0, 1))
    ax.set_aspect("equal")
    ax.legend(frameon=False, loc="upper left")
    fig.savefig(OUT / "infestation.pdf")
    plt.close(fig)


def fig_decision(raw_district: pd.DataFrame) -> None:
    """Section 7: decision in the (V, p) plane and map of the felling and check lists."""
    facts = yaml.safe_load(open(ROOT / "facts.yaml"))
    felling, checks = predict.run(raw_district.copy(), facts)
    fell = felling.fell == 1
    check = felling.tree_id.isin(checks.tree_id)

    fig, axes = plt.subplots(1, 2, figsize=(TEXT_W, 3.1), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.3})
    ax = axes[0]
    ax.scatter(felling.V[~fell], felling.p[~fell], s=2, c="#bbbbbb", label="leave")
    ax.scatter(felling.V[fell], felling.p[fell], s=3, c="#d62728", label=f"fell ({fell.sum()})")
    v = np.linspace(felling.V.min(), felling.V.max(), 300)
    ax.plot(v, break_even(v, facts), color="black", lw=1.2, label="break-even $F/(LV+S)$")
    ax.set(xlabel="timber value $V$ (CHF)", ylabel="$p$ after Task 4", ylim=(0, 0.9))
    ax.legend(loc="upper right", markerscale=3, handletextpad=0.2, framealpha=0.95, edgecolor="none")

    ax = axes[1]
    ax.scatter(felling.east / 1000, felling.north / 1000, s=1, c="#d0d0d0")
    ax.scatter(felling.east[fell] / 1000, felling.north[fell] / 1000, s=4, c="#d62728", label="fell")
    ax.scatter(felling.east[check] / 1000, felling.north[check] / 1000, s=18, marker="^", facecolors="none",
               edgecolors="#1f77b4", linewidths=0.9, label=f"check next ({check.sum()})")
    ax.set(xlabel="east (LV95, km)", ylabel="north (LV95, km)")
    ax.set_xticks([2644.5, 2645.5, 2646.5])
    ax.set_aspect("equal")
    ax.ticklabel_format(useOffset=False)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, columnspacing=0.6,
              handletextpad=0.1)
    fig.savefig(OUT / "decision.pdf")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    raw, clean = load_train()
    fig_eda(clean["inspected"])
    fig_raw_units(raw["felled"])
    fig_biomass(raw["felled"], clean["district"])
    fig_infestation(clean["inspected"])
    fig_decision(raw["district"])
    print("written:", sorted(p.name for p in OUT.glob("*.pdf")))


if __name__ == "__main__":
    main()
