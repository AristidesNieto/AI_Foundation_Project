# Which spruces should be felled? (AIFo HS2026 mini-project)

Aristides Nieto, Caspar Wolthekker. Report: `report.pdf` (11 pages).

## Run

From this folder (needs `uv`):

    uv run predict.py <district file> <facts file>
    e.g. uv run predict.py ../test/district_trees.csv ../facts.yaml

Writes `felling_list.csv` and `check_list.csv` into this folder. All numbers are read from the facts
file; the saved models in `models/` are only loaded, never refitted.

## Contents

| Path | What |
|---|---|
| `predict.py` | Entry point: cleaning, biomass and V, p_model, p_prior, p, felling list, check list |
| `fit_models.py` | Fits every saved model on train/: `uv run fit_models.py ../train` |
| `evaluate.py` | test/ vs train/ comparison of the report (section 8) |
| `src/bark/` | Cleaning, estimation, models, Bayes correction and decision code |
| `models/` | Saved models (fitted on train/ only) |
| `pyproject.toml`, `uv.lock` | Dependencies |
| `notebooks/`, `figures/`, `results/` | Exploration, figures and the numbers behind the report |
