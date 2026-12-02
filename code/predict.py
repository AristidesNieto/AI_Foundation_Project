"""Entry point of the project: felling list and check list for one district file (J4).

Usage (from the code/ folder):
    uv run predict.py <district file> <facts file>
    e.g. uv run predict.py ../test/district_trees.csv ../facts.yaml

Writes felling_list.csv and check_list.csv into the code/ folder (next to this script).
Every number comes from the facts file; the models are only loaded, never refitted
(fit_models.py fits them on train/).

Pipeline:
    Task 1  prepare_district   clean + estimate missing sizes + site fallback
    Task 2  predict_biomass    -> biomass_kg,  V = biomass_kg * price_per_kg
    Task 3  predict_p_model    -> p_model
    Task 4  compute_p_prior    -> p_prior (sample share -> district share)
            compute_p          -> p (bore-dust update; = p_prior if not checked)
    Task 5  decide_fell        -> fell (rule + at most K)
            check_values       -> check_list.csv (top M unchecked trees)

Rows are never dropped: the office needs one row per district tree. If a value is still
missing after cleaning, the script stops with an error instead of writing a wrong list
(log 2026-12-02 "predict.py: never drop rows, stop on missing values").
"""

import sys
from pathlib import Path

import pandas as pd
import yaml

from bark.bayes import compute_p, compute_p_prior
from bark.biomass import predict_biomass
from bark.decide import check_list, check_values, decide_fell
from bark.infestation import predict_p_model
from bark.models_io import (
    BIOMASS_MODEL_PATH,
    INFESTATION_MODEL_PATH,
    SIZE_ESTIMATORS_PATH,
    load_estimators,
)
from bark.prepare import FELLING_LIST_CLEAN_COLUMNS, prepare_district

OUTPUT_DIR = Path(__file__).resolve().parent

FELLING_LIST_COLUMNS = FELLING_LIST_CLEAN_COLUMNS + [
    "biomass_kg", "V", "p_model", "p_prior", "p", "fell",
]


def run(district_raw: pd.DataFrame, facts: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Whole pipeline on a raw district DataFrame. Returns (felling_list, check_list)."""
    # Task 1
    district = prepare_district(district_raw, load_estimators(SIZE_ESTIMATORS_PATH))

    # Task 2
    district["biomass_kg"] = predict_biomass(district, load_estimators(BIOMASS_MODEL_PATH))
    district["V"] = district["biomass_kg"] * facts["price_per_kg"]

    # Task 3
    infestation = load_estimators(INFESTATION_MODEL_PATH)
    district["p_model"] = predict_p_model(district, infestation)

    # Task 4
    district["p_prior"] = compute_p_prior(
        district["p_model"], infestation["sample_share"], facts["district_share"])
    district["p"] = compute_p(
        district["p_prior"], district["bore_dust"],
        facts["bore_dust"]["sensitivity"], facts["bore_dust"]["specificity"])

    # Task 5
    district["fell"] = decide_fell(district["p"], district["V"], facts)
    values = check_values(district["p"], district["V"], district["bore_dust"], facts)
    checks = check_list(values, district["tree_id"], facts["M"])

    felling = district[FELLING_LIST_COLUMNS].reset_index(drop=True)
    return felling, checks


def check_output(felling: pd.DataFrame, checks: pd.DataFrame, n_input: int, M: int) -> None:
    """Stop if a cell is empty or a row went missing (handout: every cell holds a value)."""
    empty = felling.isna().sum()
    if empty.any():
        raise ValueError(f"felling_list has empty cells: {empty[empty > 0].to_dict()}")
    if len(felling) != n_input:
        raise ValueError(f"felling_list has {len(felling)} rows, input has {n_input}")
    if checks.isna().any().any():
        raise ValueError("check_list has empty cells")
    if len(checks) < M:
        print(f"warning: only {len(checks)} unchecked trees, fewer than M = {M}")


def main(district_path: str, facts_path: str) -> None:
    with open(facts_path) as fh:
        facts = yaml.safe_load(fh)
    raw = pd.read_csv(district_path)

    duplicates = raw["tree_id"].duplicated().sum()
    if duplicates:
        print(f"warning: {duplicates} duplicate tree_id values; all rows are kept")

    felling, checks = run(raw, facts)
    check_output(felling, checks, len(raw), int(facts["M"]))

    # Default float formatting of pandas writes the full precision (no rounding).
    felling.to_csv(OUTPUT_DIR / "felling_list.csv", index=False)
    checks.to_csv(OUTPUT_DIR / "check_list.csv", index=False)
    print(f"felling_list.csv: {len(felling)} trees, {int(felling['fell'].sum())} to fell")
    print(f"check_list.csv: {len(checks)} trees to check")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: uv run predict.py <district file> <facts file>")
    main(sys.argv[1], sys.argv[2])
