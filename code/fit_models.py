"""Fit every saved model on train/ and write it to code/models/.

Usage (from the code/ folder):
    uv run fit_models.py ../train

The handout asks for "the code that fits your models" next to predict.py.
predict.py never refits; it only loads what this script saves.
Tasks 2 and 3 add their model fits here (biomass_model, infestation_model).
"""

import sys
from pathlib import Path

import pandas as pd

from bark.clean_district import clean_district
from bark.clean_felled import clean_felled, fit_estimators
from bark.clean_inspected import clean_inspected
from bark.estimate_size import fit_size_estimators
from bark.models_io import FELLED_ESTIMATORS_PATH, SIZE_ESTIMATORS_PATH, save_estimators


def main(train_dir: str) -> None:
    train = Path(train_dir)
    felled = clean_felled(pd.read_csv(train / "felled_trees.csv"))
    inspected = clean_inspected(pd.read_csv(train / "inspected_trees.csv"))
    district = clean_district(pd.read_csv(train / "district_trees.csv"))

    # Task 1: estimators for missing diameter / height.
    save_estimators(fit_estimators(felled), FELLED_ESTIMATORS_PATH)
    save_estimators(fit_size_estimators([felled, inspected, district]), SIZE_ESTIMATORS_PATH)
    print(f"saved {FELLED_ESTIMATORS_PATH.name}, {SIZE_ESTIMATORS_PATH.name}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: uv run fit_models.py <train folder>")
    main(sys.argv[1])
