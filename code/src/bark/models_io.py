"""Save and load fitted models. Owner: Aristides (step A7, part 3).

This is the only place in the package that writes model files.
The cleaning modules never touch the disk.
"""

from pathlib import Path

import joblib

# Default location of the saved felled-trees estimators (handout: hand in the saved models).
FELLED_ESTIMATORS_PATH = Path(__file__).resolve().parents[2] / "models" / "felled_estimators.joblib"

# Size estimators for trees without biomass (inspected, district), see estimate_size.py.
SIZE_ESTIMATORS_PATH = Path(__file__).resolve().parents[2] / "models" / "size_estimators.joblib"

# Task 2: biomass model (bark.biomass.fit_biomass_model).
BIOMASS_MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "biomass_model.joblib"

# Task 3: infestation model (bark.infestation.fit_infestation_model), with the sample share.
INFESTATION_MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "infestation_model.joblib"


def save_estimators(models: dict, path: Path = FELLED_ESTIMATORS_PATH) -> None:
    """Write a fitted model (or dict of models) to a joblib file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(models, path)


def load_estimators(path: Path = FELLED_ESTIMATORS_PATH) -> dict:
    """Read a fitted model (or dict of models) back from a joblib file."""
    return joblib.load(path)
