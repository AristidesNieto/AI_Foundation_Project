# 8 test/ compared with train/

Draft written by Claude with Aristides and Caspar, 2026-12-10. Source: `code/results/comparison_table.csv`
(`uv run evaluate.py ../train --test ../test`, frozen pipeline, commit fe73c6b) and the CLAUDE.md log
entries "J6 part A" (2026-12-09) and "J6: test/ opened once" (2026-12-10).

## Method

- **train/**: the 5-fold CV of the chosen models repeated 10 times with new random splits (50 folds,
  `random_state=42`). Biomass: `RepeatedKFold` on the 481 felled trees with diameter and height measured.
  AUC and log-loss: `RepeatedStratifiedKFold` on the 600 inspected trees (each fold keeps the infested share
  0.425; the repeated version of the stratified CV of Task 3). Mean and SD over the 50 folds.
- **test/**: the saved models, not refitted, applied once: biomass on the 155 felled `test/` trees with both
  sizes measured (same population rule as train), AUC and log-loss on the 200 inspected `test/` trees.
- Distance in SD = (test − train mean) / train SD.

## Table

| Number | train/: mean ± SD (50 folds) | test/ | Distance in SD |
|---|---|---|---|
| Biomass RMSE | 69.47 ± 10.01 kg | 76.17 kg | +0.67 |
| AUC | 0.8008 ± 0.0364 | 0.8205 | +0.54 |
| Log-loss | 0.5371 ± 0.0416 | 0.5117 | −0.61 |

## Explanation

- All three values are **within one SD** of the train mean, far from the 2 SD that would need an explanation.
  The cross-validation estimate held on new data: no sign of overfitting or of a leak in the CV (for example
  through the neighbour feature).
- The deviations go in **both directions** (biomass slightly worse, infestation slightly better). A real
  problem, such as a cleaning rule that fails on new data, would push one number far out in the bad direction.
- The infested share of the `test/` inspected trees is 0.425, as in `train/`: same sampling design, so the
  correction of Task 4 step 1 applies unchanged.
- The SD describes folds of about 96 felled and 120 inspected trees; the `test/` values come from 155 and 200
  trees, so they are, if anything, less noisy than a single fold.
- `predict.py` ran unchanged on the `test/` district (3,666 trees): no error, no empty cell; `p_prior`, `p` and
  `fell` recomputed from the CSV match exactly. It fells 199 trees (train/ district: 219), expected net saving
  CHF 11,504 (13,194), plan loss CHF 74,325 (75,508), "Leave, infested" 77 % of the loss (75 %), mean `p_prior`
  0.082 (0.0835; district share 0.085), 425 trees thicker than 47.7 cm (425), check values CHF 38.0 → 29.1
  (40.9 → 29.2). The two districts behave almost the same, as expected for two samples of one forest.
- **What the test cannot show:** the thickest measured felled `test/` tree is 47.0 cm (155 trees, max height
  40.6 m), inside the train range. So the `test/` RMSE confirms the power law only where it was fitted; the
  extrapolated V of the 425 district trees thicker than 47.7 cm remains untested (Section 9, point 1).
