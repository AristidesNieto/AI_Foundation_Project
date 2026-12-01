"""Task 3: predict the infestation probability p_model. Owner: Caspar (C10-C15).

Written by Claude for Caspar on 2026-12-01 (Caspar reviews it step by step afterwards).

Models compared in notebook 03_infestation_caspar.ipynb (5-fold stratified CV,
random_state=42, 600 inspected train/ trees):
    baseline   every tree gets the sample share (0.425)
    logistic   logistic regression on standardized tree and site properties
    knn        kNN on the coordinates (east, north) only
    logistic + kNN feature   logistic regression + "share of infested among the
               k nearest inspected trees" as one more feature  <- CHOSEN (C15)

No class_weight anywhere: Task 4 needs calibrated probabilities (handout, Task 3).

The kNN feature and the "never your own neighbour" rule (handout hint):
    - While the model is FITTED (inspected trees), KNNShare.fit_transform computes the
      share with cross_val_predict, so a tree never counts its own label.
    - When the model PREDICTS (district trees, or the test fold in CV), KNNShare.transform
      uses all trees it was fitted on as neighbours.
    sklearn's Pipeline calls fit_transform when fitting and transform when predicting,
    so this works automatically, also inside cross-validation (no leak into the test fold).
    The fitted KNNShare keeps the coordinates and labels of all inspected train/ trees,
    so they are saved with the model (handout: "save their coordinates and labels").

This module never reads files.
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, log_loss, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42

# Tree and site properties used by the logistic regression.
NUMERIC_FEATURES = ["diameter_cm", "height_m", "altitude_m", "spruce_share", "water_deficit_mm"]
CATEGORY_FEATURES = ["aspect"]          # one-hot, reference level E (first in alphabetical order)
COORDINATES = ["east", "north"]          # used only through kNN
ALL_FEATURES = NUMERIC_FEATURES + CATEGORY_FEATURES + COORDINATES

# Chosen in the notebook (C11/C12): lowest mean 5-fold CV log-loss.
KNN_K_ALONE = 30      # kNN on coordinates as a model of its own
KNN_K_FEATURE = 15    # k of the neighbour-share feature inside the logistic regression


def cv_splitter(seed: int = SEED) -> StratifiedKFold:
    """5 folds, shuffled, each with about the same infested share (fixed seed)."""
    return StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)


class KNNShare(BaseEstimator, TransformerMixin):
    """Share of infested trees among the k nearest inspected trees (one output column).

    Input columns: east, north (metres, same unit, so no scaling needed).
    """

    def __init__(self, k: int = KNN_K_FEATURE, seed: int = SEED):
        self.k = k
        self.seed = seed

    def fit(self, X, y):
        # Stores the coordinates and labels of the training trees (the neighbours).
        self.knn_ = KNeighborsClassifier(n_neighbors=self.k).fit(np.asarray(X), np.asarray(y))
        return self

    def transform(self, X):
        # New trees: neighbours = all training trees.
        return self.knn_.predict_proba(np.asarray(X))[:, [1]]

    def fit_transform(self, X, y):
        # Training trees: out-of-fold share, so a tree is never its own neighbour.
        self.fit(X, y)
        share = cross_val_predict(
            KNeighborsClassifier(n_neighbors=self.k), np.asarray(X), np.asarray(y),
            cv=cv_splitter(self.seed), method="predict_proba",
        )
        return share[:, [1]]

    def get_feature_names_out(self, input_features=None):
        return np.array([f"knn_share_k{self.k}"], dtype=object)


def make_logistic(knn_k: int | None = None) -> Pipeline:
    """Logistic regression on standardized features (no class_weight).

    knn_k=None: tree and site properties only (C10).
    knn_k=k:    plus the kNN neighbour share as one more (standardized) feature (C12).
    """
    parts = [
        ("num", StandardScaler(), NUMERIC_FEATURES),
        ("aspect", OneHotEncoder(drop="first", handle_unknown="ignore"), CATEGORY_FEATURES),
    ]
    if knn_k is not None:
        share = Pipeline([("share", KNNShare(k=knn_k)), ("scale", StandardScaler())])
        parts.append(("knn", share, COORDINATES))
    return Pipeline([
        ("features", ColumnTransformer(parts)),
        ("logreg", LogisticRegression(max_iter=1000)),
    ])


def make_knn(k: int = KNN_K_ALONE) -> Pipeline:
    """kNN classifier on the coordinates only (C11). p = share of infested among k neighbours."""
    return Pipeline([
        ("coords", ColumnTransformer([("xy", "passthrough", COORDINATES)])),
        ("knn", KNeighborsClassifier(n_neighbors=k)),
    ])


def training_rows(cleaned_inspected: pd.DataFrame) -> pd.DataFrame:
    """Inspected trees with a known label (rows with an unknown `infested` cannot be used)."""
    return cleaned_inspected.dropna(subset=["infested"])


def cv_probabilities(model, X: pd.DataFrame, y: pd.Series) -> np.ndarray:
    """Cross-validated p for every inspected tree: each tree is predicted by a model
    that did not see it (handout calibration box, step 1)."""
    return cross_val_predict(model, X, y, cv=cv_splitter(), method="predict_proba")[:, 1]


def evaluate(y, p, threshold: float = 0.5) -> dict:
    """Metrics of Task 3 for cross-validated probabilities p.

    log_loss_mean / _sd: mean and SD over the 5 CV folds (handout: "mean log-loss over
    the 5 cross-validation folds"), with the same folds that produced p.
    """
    y = np.asarray(y).astype(int)
    p = np.asarray(p)
    pred = (p >= threshold).astype(int)
    folds = [log_loss(y[test], p[test], labels=[0, 1]) for _, test in cv_splitter().split(p, y)]
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {
        "auc": roc_auc_score(y, p),
        "log_loss_mean": float(np.mean(folds)),
        "log_loss_sd": float(np.std(folds)),
        "precision": precision_score(y, pred, zero_division=0),
        "recall": recall_score(y, pred, zero_division=0),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
        "p_min": float(p.min()), "p_max": float(p.max()),
    }


def calibration_table(y, p, n_bins: int = 5) -> pd.DataFrame:
    """Handout calibration box: bins 0-0.2, ..., 0.8-1; mean p, infested share, tree count."""
    y = np.asarray(y).astype(int)
    p = np.asarray(p)
    bins = np.minimum((p * n_bins).astype(int), n_bins - 1)
    rows = []
    for b in range(n_bins):
        inside = bins == b
        rows.append({
            "bin": f"{b / n_bins:.1f}-{(b + 1) / n_bins:.1f}",
            "n_trees": int(inside.sum()),
            "mean_p": float(p[inside].mean()) if inside.any() else np.nan,
            "infested_share": float(y[inside].mean()) if inside.any() else np.nan,
        })
    table = pd.DataFrame(rows)
    table["gap"] = table["infested_share"] - table["mean_p"]
    return table


def odds_ratios(fitted_logistic: Pipeline) -> pd.Series:
    """exp(w) per feature. Numeric features are standardized: one unit = one SD.
    Aspect: odds relative to aspect E (the dropped reference level)."""
    names = fitted_logistic.named_steps["features"].get_feature_names_out()
    weights = fitted_logistic.named_steps["logreg"].coef_[0]
    return pd.Series(np.exp(weights), index=names, name="odds_ratio")


def fit_infestation_model(cleaned_inspected: pd.DataFrame) -> dict:
    """Fit the chosen model (C15) on all labelled inspected train/ trees.

    Input: output of prepare_inspected() (no NaN in the features).
    Returns a dict saved by fit_models.py:
        model         fitted pipeline (includes the neighbour coordinates and labels)
        sample_share  infested share of the inspected sample (Task 4, Step 1)
        n_trees       number of trees used
    """
    data = training_rows(cleaned_inspected)
    y = data["infested"].astype(int)
    model = make_logistic(KNN_K_FEATURE).fit(data[ALL_FEATURES], y)
    return {"model": model, "sample_share": float(y.mean()), "n_trees": int(len(data))}


def predict_p_model(df: pd.DataFrame, bundle: dict) -> pd.Series:
    """p_model per row of a cleaned DataFrame (district trees). bundle = fit_infestation_model()."""
    p = bundle["model"].predict_proba(df[ALL_FEATURES])[:, 1]
    return pd.Series(p, index=df.index, name="p_model")
