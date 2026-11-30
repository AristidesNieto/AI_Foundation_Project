"""Task 2: predict biomass_kg (and so the timber value V). Owner: Aristides (A9-A14).

Chosen model (A14, see CLAUDE.md log 2026-11-30): the power law with altitude,
    log(biomass) = w0 + w1 * log(diameter) + w2 * log(height) + w3 * altitude
i.e. biomass = exp(w0) * d^w1 * h^w2 * exp(w3 * altitude), fitted by least squares on
the logarithm. Predictions are transformed back with exp (handout: RMSE in kg).

Fitted only on felled trees whose diameter AND height were observed: the missing ones
were estimated from biomass itself (clean_felled.estimate_missing), so using them here
would put the target into the inputs.

This module never reads files.
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

SIZE_COLUMNS = ["diameter_cm", "height_m"]
SITE_COLUMNS_CHOSEN = ["altitude_m"]


def make_log_model(site_columns: list[str] | None = None) -> TransformedTargetRegressor:
    """Linear model on the logarithms (power law), optionally with site columns as-is.

    Input: a DataFrame with SIZE_COLUMNS (+ site_columns). Target: biomass in kg.
    The target is log-transformed for fitting; predict() returns kg (exp applied).
    """
    site_columns = site_columns or []
    features = ColumnTransformer(
        [("log_size", FunctionTransformer(np.log), SIZE_COLUMNS)]
        + ([("site", "passthrough", site_columns)] if site_columns else []),
    )
    regression = Pipeline([("features", features), ("linear", LinearRegression())])
    return TransformedTargetRegressor(regressor=regression, func=np.log, inverse_func=np.exp)


def make_raw_model() -> Pipeline:
    """Linear model on the raw values: biomass = w0 + w1 * diameter + w2 * height."""
    features = ColumnTransformer([("size", "passthrough", SIZE_COLUMNS)])
    return Pipeline([("features", features), ("linear", LinearRegression())])


def observed_rows(felled: pd.DataFrame) -> pd.DataFrame:
    """Felled trees with diameter and height both measured (not estimated)."""
    return felled.dropna(subset=SIZE_COLUMNS + ["biomass_kg"])


def fit_biomass_model(cleaned_felled: pd.DataFrame):
    """Fit the chosen model on train/ felled trees (output of clean_felled, BEFORE estimation)."""
    data = observed_rows(cleaned_felled)
    columns = SIZE_COLUMNS + SITE_COLUMNS_CHOSEN
    return make_log_model(SITE_COLUMNS_CHOSEN).fit(data[columns], data["biomass_kg"])


def predict_biomass(df: pd.DataFrame, model) -> pd.Series:
    """Biomass in kg per row of a cleaned DataFrame (no NaN in the model columns)."""
    columns = SIZE_COLUMNS + SITE_COLUMNS_CHOSEN
    return pd.Series(model.predict(df[columns]), index=df.index, name="biomass_kg")
