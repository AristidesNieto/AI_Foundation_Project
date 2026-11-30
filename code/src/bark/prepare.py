"""Task 1 end to end: raw DataFrame -> cleaned DataFrame with no missing values (step J2).

One function per file. Each one runs the cleaning rules and then the estimation of
missing values with models fitted on train/ (loaded by the caller with models_io).
Tasks 2-5, the notebooks and predict.py start from these functions, so every step
uses exactly the same cleaned data. Cleaned data are NOT saved as CSV files.

This module never reads files.
"""

import pandas as pd

from bark.clean_district import clean_district
from bark.clean_felled import clean_felled, estimate_missing
from bark.clean_inspected import clean_inspected
from bark.estimate_size import estimate_size, fill_site

# Columns of felling_list.csv that come from Task 1 (handout, "felling_list.csv").
FELLING_LIST_CLEAN_COLUMNS = ["tree_id", "east", "north", "aspect", "diameter_cm", "height_m"]

# Model inputs that must never be missing (tree and site properties + coordinates).
FEATURE_COLUMNS = [
    "east", "north", "altitude_m", "aspect", "spruce_share",
    "water_deficit_mm", "diameter_cm", "height_m",
]


def check_complete(df: pd.DataFrame, columns: list[str], name: str) -> None:
    """Raise a clear error if any of the given columns still has a missing value."""
    missing = df[columns].isna().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        raise ValueError(f"{name}: missing values after cleaning: {missing.to_dict()}")


def prepare_felled(raw: pd.DataFrame, felled_models: dict) -> pd.DataFrame:
    """felled_trees: clean, then estimate diameter/height from biomass (felled estimators)."""
    out = estimate_missing(clean_felled(raw), felled_models)
    check_complete(out, FEATURE_COLUMNS + ["biomass_kg"], "felled")
    return out


def prepare_inspected(raw: pd.DataFrame, size_models: dict) -> pd.DataFrame:
    """inspected_trees: clean, estimate diameter/height, fill the site safety net.

    Rows with an unknown infested label keep NaN in `infested`; Task 3 drops them
    when it fits the model (they cannot be used as training examples).
    """
    out = fill_site(estimate_size(clean_inspected(raw), size_models), size_models)
    check_complete(out, FEATURE_COLUMNS, "inspected")
    return out


def prepare_district(raw: pd.DataFrame, size_models: dict) -> pd.DataFrame:
    """district_trees: clean, estimate diameter/height, fill the site safety net.

    bore_dust stays NaN for trees that were not checked (needed by Tasks 4 and 5).
    """
    out = fill_site(estimate_size(clean_district(raw), size_models), size_models)
    check_complete(out, FEATURE_COLUMNS + ["tree_id"], "district")
    return out
