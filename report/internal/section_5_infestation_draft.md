# 5 Infestation probability `p_model` (Task 3)

Draft written by Claude for Caspar, 2026-12-01. Code: `code/src/bark/infestation.py`;
notebook: `code/notebooks/03_infestation_caspar.ipynb`; model: `code/models/infestation_model.joblib`
(fitted by `code/fit_models.py`). The discussion at the end is still to be written by Caspar.

## Data and evaluation

All 600 inspected `train/` trees have a known label (255 infested, sample share 0.425); they are
cleaned with the same `prepare_inspected()` as in Task 1. Every model is compared with the same
5-fold stratified CV (shuffled, `random_state=42`). Probabilities for the evaluation are
cross-validated (`cross_val_predict(..., method='predict_proba')`), so each tree is predicted by
a model that did not see it. No `class_weight` is used, because Task 4 needs calibrated
probabilities. Baseline: every tree gets the sample share.

## Logistic regression and odds ratios

Features: diameter, height, altitude, spruce share, water deficit (standardized, so the odds
ratio exp(w) is per standard deviation) and aspect (one-hot, reference east).

| Feature | Odds ratio, logistic only | Odds ratio, logistic + kNN share (chosen) |
|---|---|---|
| kNN neighbour share (k = 15) | – | 3.07 |
| height (+1 SD) | 1.46 | 1.46 |
| diameter (+1 SD) | 1.22 | 1.26 |
| altitude (+1 SD) | 1.21 | 1.05 |
| water deficit (+1 SD) | 1.10 | 1.00 |
| spruce share (+1 SD) | 0.98 | 0.95 |
| aspect S vs E | 0.89 | 1.08 |
| aspect W vs E | 1.83 | 1.06 |
| aspect N vs E | 0.35 | 0.46 |

*Table 3: odds ratios exp(w); above 1 raises the risk. Figure: `code/figures/infestation_odds_ratios.png`.*

Bigger trees are more often infested. Diameter and height correlate 0.93 (Section 2), so only
their joint effect can be read, not each odds ratio on its own. North-facing slopes have about
half the odds of east-facing ones, also after the neighbours are added. West aspect and altitude
look risky in the logistic regression alone, but almost lose their effect once the neighbour
share is in the model: they stood for *where* the infested trees are clustered (map, Section 2).
Spruce share and water deficit have no effect.

## kNN on the coordinates

kNN predicts the share of infested trees among the k nearest inspected trees. For k = 3, 5, 10 the
mean CV log-loss is very high (4.03, 2.97, 1.30), because many trees get p = 0 or 1 and a wrong
"certain" prediction is punished hard. The lowest mean log-loss is at **k = 30** (0.583); larger k
smooths too much (k = 100: AUC 0.63). Figure: `code/figures/infestation_knn_k_logloss.png`.

The same idea gives a feature for the logistic regression: the share of infested trees among a
tree's k nearest inspected neighbours. For inspected trees it is computed with
`cross_val_predict`, so a tree is never its own neighbour (with its own label included, the
feature would show infested trees 0.62 vs healthy 0.32 instead of the honest 0.60 vs 0.35). For
district trees all 600 inspected trees are the neighbours; their coordinates and labels are saved
inside the model. The k of the feature is chosen by the mean CV log-loss of the whole model:
**k = 15** (0.5325; k = 20: 0.5334).

## Comparison

| Model | Log-loss (mean ± SD, 5 folds) | AUC | Precision at 0.5 | Recall at 0.5 | TN / FP / FN / TP |
|---|---|---|---|---|---|
| Baseline (sample share) | 0.682 ± 0.000 | 0.500 | 0 | 0 | 345 / 0 / 255 / 0 |
| Logistic regression | 0.639 ± 0.027 | 0.666 | 0.57 | 0.45 | 257 / 88 / 140 / 115 |
| kNN, k = 30 | 0.583 ± 0.028 | 0.763 | 0.63 | 0.73 | 237 / 108 / 69 / 186 |
| **Logistic + kNN share, k = 15** | **0.532 ± 0.034** | **0.801** | **0.71** | 0.68 | 273 / 72 / 81 / 174 |

*Table 4: 5-fold stratified CV on the 600 inspected trees. Figure: `code/figures/infestation_roc.png`.*

The threshold 0.5 is used only for this table. The felling rule (Task 5) multiplies by p, so the
values of the probabilities matter, which is measured by log-loss and calibration.

## Calibration

| Bin | Logistic: n / mean p / share infested | kNN: n / mean p / share | Logistic + kNN: n / mean p / share |
|---|---|---|---|
| 0.0–0.2 | 50 / 0.14 / 0.18 | 53 / 0.13 / 0.13 | 176 / 0.12 / 0.15 |
| 0.2–0.4 | 228 / 0.31 / 0.33 | 179 / 0.28 / 0.21 | 126 / 0.29 / 0.27 |
| 0.4–0.6 | 240 / 0.50 / 0.50 | 162 / 0.49 / 0.44 | 116 / 0.50 / 0.49 |
| 0.6–0.8 | 78 / 0.69 / 0.62 | 168 / 0.67 / 0.64 | 128 / 0.70 / 0.69 |
| 0.8–1.0 | 4 / 0.80 / 0.75 | 38 / 0.85 / 0.84 | 54 / 0.86 / 0.93 |

*Table 5: calibration on cross-validated probabilities. Figure: `code/figures/infestation_calibration.png`.*

All three models stay within 0.1 of the diagonal in every bin. The logistic regression alone puts
almost all trees between 0.2 and 0.6, so it is calibrated but separates poorly. kNN is slightly too
high between 0.2 and 0.6 (would fell a few too many healthy trees). The chosen model is within 0.03
in four bins; in the top bin it is 0.07 too low (says 0.86, 0.93 are infested), which mostly concerns
trees that are felled anyway: of the 131 district trees with `p_model` ≥ 0.8, 122 are felled. The other 9
are cheap trees (V CHF 35–129, p 0.17–0.38 after Task 4, below their break-even); since the model is too
low there, their true p is probably higher, so the felling list is, if anything, a few trees too short
(checked 2026-12-10). No probabilities are adjusted.

## Choice and result

**Chosen: logistic regression with the kNN neighbour share (k = 15)**, fitted on all 600 inspected
trees: lowest log-loss, highest AUC, calibrated. On the `train/` district trees p_model lies
between 0.013 and 0.947 (mean 0.33, median 0.27); no tree gets exactly 0 or 1, because a
logistic regression always outputs a value strictly between 0 and 1. These probabilities hold for
trees like the inspected sample (42.5 % infested); Task 4 corrects them to the district, where only
8.5 % are infested. Figure: `code/figures/infestation_p_model_district.png`.

## Discussion (Caspar: rewrite in your own words)

*Draft (Claude, 2026-12-10):* Where a tree stands says more than what it is: the share of infested
neighbours was the strongest feature (odds ratio 3.07 per SD) and lowered the log-loss from 0.639 to
0.532, while aspect W and altitude lost their effect once location was in the model. We are least sure
about the neighbour feature for district trees far from all 600 inspected trees, and about the top bin,
where the model is 0.07 too low.

### Discussion of Task 3 (Caspar, step C16)

In Task 3 we learned that whether a tree is infested depends both on the tree itself (larger trees
and non-north slopes are riskier) and on its neighbours: the share of infested trees among the 15
nearest inspected trees was the strongest single signal, and combining it with logistic regression
gave the best model (log-loss 0.532, AUC 0.801). Because Tasks 4 and 5 use the probability values
themselves, we chose the model by log-loss and checked its calibration, not only its AUC. The choice
we are least sure of is the neighbour feature for district trees far from any inspected tree: their
"15 nearest neighbours" may not be near at all, so the feature then says little about the tree.
