"""Report figures for the inspected and district trees (step C9, Task 1).

Usage (from the code/ folder):
    uv run notebooks/01_c9_figures.py

Uses the same cleaning as predict.py (bark.prepare), on train/ only.
Writes the PNG files into code/figures/.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from bark.models_io import SIZE_ESTIMATORS_PATH, load_estimators
from bark.prepare import prepare_district, prepare_inspected

CODE = Path(__file__).resolve().parents[1]
TRAIN = CODE.parent / "train"
FIGURES = CODE / "figures"
plt.rcParams.update({"font.size": 11})

NUMERIC = ["east", "north", "altitude_m", "spruce_share", "water_deficit_mm", "diameter_cm", "height_m"]
PROPERTIES = ["diameter_cm", "height_m", "altitude_m", "spruce_share", "water_deficit_mm"]

size_models = load_estimators(SIZE_ESTIMATORS_PATH)
raw_inspected = pd.read_csv(TRAIN / "inspected_trees.csv")
raw_district = pd.read_csv(TRAIN / "district_trees.csv")
inspected = prepare_inspected(raw_inspected, size_models)
district = prepare_district(raw_district, size_models)
infested = inspected["infested"] == 1

# Figure: raw diameter by crew (evidence of the mm problem), both files.
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, (name, raw) in zip(axes, [("inspected", raw_inspected), ("district", raw_district)]):
    crews = sorted(raw["crew"].dropna().unique())
    ax.boxplot([raw.loc[raw["crew"] == c, "diameter_cm"].dropna() for c in crews], tick_labels=crews)
    ax.set_yscale("log")
    ax.axhline(100, color="red", linestyle="--", linewidth=1)
    ax.set_title(f"{name}_trees.csv (raw)")
    ax.set_xlabel("crew")
axes[0].set_ylabel("diameter_cm as recorded (log scale)")
fig.tight_layout()
fig.savefig(FIGURES / "inspected_district_diameter_by_crew_raw.png", dpi=200)
plt.close(fig)

# Figure: map of inspected trees coloured by infested.
fig, ax = plt.subplots(figsize=(6, 5.5))
ax.scatter(inspected.loc[~infested, "east"], inspected.loc[~infested, "north"], s=12, c="tab:green",
           label=f"healthy (n = {(~infested).sum()})")
ax.scatter(inspected.loc[infested, "east"], inspected.loc[infested, "north"], s=12, c="tab:red",
           label=f"infested (n = {infested.sum()})")
ax.set_xlabel("east (LV95, m)")
ax.set_ylabel("north (LV95, m)")
ax.legend(loc="lower left")
ax.ticklabel_format(useOffset=False, style="plain")
fig.tight_layout()
fig.savefig(FIGURES / "inspected_map_infested.png", dpi=200)
plt.close(fig)

# Figure: correlation matrix of the numeric columns of inspected (with infested as 0/1).
corr = inspected[NUMERIC + ["infested"]].corr()
fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
ax.set_yticks(range(len(corr)), corr.columns)
for r in range(len(corr)):
    for c in range(len(corr)):
        ax.text(c, r, f"{corr.values[r, c]:.2f}", ha="center", va="center", fontsize=10)
fig.colorbar(im, ax=ax, label="Pearson correlation")
fig.tight_layout()
fig.savefig(FIGURES / "inspected_correlation.png", dpi=200)
plt.close(fig)

# Figure: tree and site properties for infested vs healthy trees.
fig, axes = plt.subplots(1, len(PROPERTIES) + 1, figsize=(14, 3.8))
for ax, col in zip(axes, PROPERTIES):
    ax.boxplot([inspected.loc[~infested, col], inspected.loc[infested, col]],
               tick_labels=["healthy", "infested"])
    ax.set_title(col)
share = inspected.groupby("aspect")["infested"].mean().reindex(["N", "E", "S", "W"])
axes[-1].bar(share.index, share.values, color="tab:gray")
axes[-1].set_title("aspect")
axes[-1].set_ylabel("share infested")
fig.tight_layout()
fig.savefig(FIGURES / "inspected_properties_by_infested.png", dpi=200)
plt.close(fig)

# Figure: histograms of numeric columns after cleaning, inspected vs district.
fig, axes = plt.subplots(2, 4, figsize=(14, 6))
for ax, col in zip(axes.ravel(), NUMERIC):
    bins = np.histogram_bin_edges(district[col], bins=25)
    ax.hist(district[col], bins=bins, density=True, alpha=0.5, label="district")
    ax.hist(inspected[col], bins=bins, density=True, alpha=0.5, label="inspected")
    ax.set_title(col)
    ax.ticklabel_format(useOffset=False, style="plain", axis="x")
    ax.tick_params(axis="x", labelrotation=30)
axes[0, 0].legend()
axes.ravel()[-1].axis("off")
fig.tight_layout()
fig.savefig(FIGURES / "inspected_district_histograms_clean.png", dpi=200)
plt.close(fig)

print("figures written to", FIGURES)
