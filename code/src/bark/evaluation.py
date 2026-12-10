"""Report section 8: compare test/ with train/ (handout, "Compare test/ with train/").

Three numbers, for the CHOSEN models only (the ones fit_models.py saves):
    biomass RMSE in kg   (Task 2, power law + altitude)
    AUC and log-loss     (Task 3, logistic regression + kNN neighbour share)

train/: the 5-fold cross-validation is repeated 10 times with a new random split each
time (10 x 5 = 50 folds). We report mean and standard deviation (SD) over the 50 folds.
The SD says how much the number moves just because of which trees end up in the test
fold; it is the yardstick for "is the test/ value surprising?".

test/: each number is computed once, with the models saved from train/ (no refit).
Distance in SD = (test value - train mean) / train SD. More than about 2 needs an
explanation; more than 3 may point to a bug.

Splitters:
    biomass   RepeatedKFold(5 folds, 10 repeats)            regression target
    infested  RepeatedStratifiedKFold(5 folds, 10 repeats)  same as RepeatedKFold, but each
              fold keeps the infested share (0.425); this is the repeated version of the
              StratifiedKFold used in Task 3, so the numbers are comparable to C13.

This module never reads files.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, mean_squared_error, roc_auc_score
from sklearn.model_selection import RepeatedKFold, RepeatedStratifiedKFold

from bark.biomass import SITE_COLUMNS_CHOSEN, SIZE_COLUMNS, make_log_model, observed_rows
from bark.infestation import ALL_FEATURES, KNN_K_FEATURE, make_logistic, training_rows

SEED = 42
N_SPLITS = 5
N_REPEATS = 10

BIOMASS_COLUMNS = SIZE_COLUMNS + SITE_COLUMNS_CHOSEN


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def repeated_cv_biomass(cleaned_felled: pd.DataFrame) -> pd.DataFrame:
    """Biomass RMSE (kg) per fold, 50 folds. Input: clean_felled() output (before estimation).

    Same data as the chosen model: felled trees with diameter and height measured.
    In every fold a fresh copy of the chosen model is fitted on 4/5 of the trees and
    predicts the other 1/5 (exp back-transform -> kg).
    """
    data = observed_rows(cleaned_felled)
    X, y = data[BIOMASS_COLUMNS], data["biomass_kg"]
    splitter = RepeatedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=SEED)
    rows = []
    for i, (fit_idx, test_idx) in enumerate(splitter.split(X)):
        model = make_log_model(SITE_COLUMNS_CHOSEN).fit(X.iloc[fit_idx], y.iloc[fit_idx])
        rows.append({"fold": i, "rmse_kg": rmse(y.iloc[test_idx], model.predict(X.iloc[test_idx]))})
    return pd.DataFrame(rows)


def repeated_cv_infestation(prepared_inspected: pd.DataFrame) -> pd.DataFrame:
    """AUC and log-loss per fold, 50 folds. Input: prepare_inspected() output.

    The kNN feature is inside the pipeline, so in each fold the neighbours are only the
    trees of the 4 fitting folds (no leak into the test fold).
    """
    data = training_rows(prepared_inspected)
    X, y = data[ALL_FEATURES], data["infested"].astype(int)
    splitter = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=SEED)
    rows = []
    for i, (fit_idx, test_idx) in enumerate(splitter.split(X, y)):
        model = make_logistic(KNN_K_FEATURE).fit(X.iloc[fit_idx], y.iloc[fit_idx])
        p = model.predict_proba(X.iloc[test_idx])[:, 1]
        rows.append({
            "fold": i,
            "auc": roc_auc_score(y.iloc[test_idx], p),
            "log_loss": log_loss(y.iloc[test_idx], p, labels=[0, 1]),
        })
    return pd.DataFrame(rows)


def test_biomass_rmse(cleaned_felled_test: pd.DataFrame, biomass_model) -> dict:
    """Biomass RMSE (kg) on test/ felled trees, saved model, computed once.

    Main number: trees with diameter and height measured (same population as the
    train/ CV, so the two numbers are comparable).
    """
    data = observed_rows(cleaned_felled_test)
    pred = biomass_model.predict(data[BIOMASS_COLUMNS])
    return {"rmse_kg": rmse(data["biomass_kg"], pred), "n_trees": int(len(data))}


def test_infestation_metrics(prepared_inspected_test: pd.DataFrame, bundle: dict) -> dict:
    """AUC and log-loss on test/ inspected trees, saved model (neighbours = train/ trees)."""
    data = training_rows(prepared_inspected_test)
    y = data["infested"].astype(int)
    p = bundle["model"].predict_proba(data[ALL_FEATURES])[:, 1]
    return {
        "auc": roc_auc_score(y, p),
        "log_loss": log_loss(y, p, labels=[0, 1]),
        "n_trees": int(len(data)),
        "infested_share": float(y.mean()),
    }


def summarise(per_fold: pd.Series) -> dict:
    """Mean and SD over the folds (SD with ddof=1: sample SD of the 50 values)."""
    return {"mean": float(per_fold.mean()), "sd": float(per_fold.std(ddof=1)), "n_folds": int(len(per_fold))}


def comparison_table(train_summary: dict, test_values: dict | None = None) -> pd.DataFrame:
    """Handout table: number, train mean, train SD, test value, distance in SD.

    train_summary: {"Biomass RMSE (kg)": summarise(...), "AUC": ..., "Log-loss": ...}
    test_values:   {"Biomass RMSE (kg)": float, ...} or None (train side only).
    """
    rows = []
    for name, s in train_summary.items():
        row = {"number": name, "train_mean": s["mean"], "train_sd": s["sd"], "n_folds": s["n_folds"]}
        if test_values is not None:
            row["test"] = test_values[name]
            row["distance_sd"] = (test_values[name] - s["mean"]) / s["sd"]
        rows.append(row)
    return pd.DataFrame(rows)
