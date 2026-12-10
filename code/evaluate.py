"""Report section 8: the test/ vs train/ table (handout, "Compare test/ with train/").

Usage (from the code/ folder):
    uv run evaluate.py ../train                  train/ side only: 10 x 5-fold CV
    uv run evaluate.py ../train --test ../test   + test/ values and distance in SD
                                                 (ONLY after the pipeline is frozen)

The test/ side uses the saved models in models/ as they are (no refit), exactly like
predict.py. Results are written to code/results/:
    train_repeated_cv_folds.csv   one row per fold (50 rows) and model
    comparison_table.csv          the handout table
"""

import sys
from pathlib import Path

import pandas as pd

from bark.clean_felled import clean_felled
from bark.evaluation import (
    comparison_table,
    repeated_cv_biomass,
    repeated_cv_infestation,
    summarise,
    test_biomass_rmse,
    test_infestation_metrics,
)
from bark.models_io import (
    BIOMASS_MODEL_PATH,
    INFESTATION_MODEL_PATH,
    SIZE_ESTIMATORS_PATH,
    load_estimators,
)
from bark.prepare import prepare_inspected

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def train_side(train: Path) -> tuple[dict, pd.DataFrame]:
    size_models = load_estimators(SIZE_ESTIMATORS_PATH)
    felled = clean_felled(pd.read_csv(train / "felled_trees.csv"))
    inspected = prepare_inspected(pd.read_csv(train / "inspected_trees.csv"), size_models)

    biomass_folds = repeated_cv_biomass(felled)
    infestation_folds = repeated_cv_infestation(inspected)
    folds = biomass_folds.merge(infestation_folds, on="fold")
    summary = {
        "Biomass RMSE (kg)": summarise(folds["rmse_kg"]),
        "AUC": summarise(folds["auc"]),
        "Log-loss": summarise(folds["log_loss"]),
    }
    return summary, folds


def test_side(test: Path) -> tuple[dict, dict]:
    size_models = load_estimators(SIZE_ESTIMATORS_PATH)
    felled = clean_felled(pd.read_csv(test / "felled_trees.csv"))
    inspected = prepare_inspected(pd.read_csv(test / "inspected_trees.csv"), size_models)

    biomass = test_biomass_rmse(felled, load_estimators(BIOMASS_MODEL_PATH))
    infestation = test_infestation_metrics(inspected, load_estimators(INFESTATION_MODEL_PATH))
    values = {
        "Biomass RMSE (kg)": biomass["rmse_kg"],
        "AUC": infestation["auc"],
        "Log-loss": infestation["log_loss"],
    }
    details = {"biomass_n_trees": biomass["n_trees"], **{f"inspected_{k}": v for k, v in infestation.items()}}
    return values, details


def main(argv: list[str]) -> None:
    if len(argv) == 1:
        train, test = Path(argv[0]), None
    elif len(argv) == 3 and argv[1] == "--test":
        train, test = Path(argv[0]), Path(argv[2])
    else:
        sys.exit("usage: uv run evaluate.py <train folder> [--test <test folder>]")

    RESULTS_DIR.mkdir(exist_ok=True)
    summary, folds = train_side(train)
    folds.to_csv(RESULTS_DIR / "train_repeated_cv_folds.csv", index=False)

    test_values = None
    if test is not None:
        test_values, details = test_side(test)
        print("test/ details:", details)

    table = comparison_table(summary, test_values)
    table.to_csv(RESULTS_DIR / "comparison_table.csv", index=False)
    with pd.option_context("display.float_format", "{:.4f}".format, "display.width", 120):
        print(table.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1:])
