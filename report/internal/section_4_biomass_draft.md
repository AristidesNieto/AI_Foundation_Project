# Report draft: section 4, timber value V (Aristides, step A15)

Status: draft in Markdown, same format as the section 2/3 drafts. Numbers and figures come from
`code/notebooks/02_biomass_aristides.ipynb` (run on `train/` only). Figures are in `code/figures/`.
Suggested for the 8-page limit: Figures 10 and 11 in the report. Figures 12 and 13 are optional
(appendix or cut).

---

## 4. Timber value V

We predict the biomass of every district tree from its measurements and compute
**V = biomass_kg × price_per_kg** (`facts.yaml`). The models are fitted on the felled trees of `train/` and
compared by 5-fold cross-validation (shuffled, fixed seed). Every RMSE is in kg.

**Data used.** We use the 481 of 540 felled trees whose diameter and height were both measured. In the other
59 trees, a missing value was estimated in Task 1 from the biomass itself. Using them would put the target into
the inputs and make the CV error too optimistic.

**Raw values vs logarithms.** We compared two linear models:
- a model on the raw values: biomass = w₀ + w₁·d + w₂·h;
- a model on the logarithms: log(biomass) = w₀ + w₁·log d + w₂·log h. This is the power law
  biomass = a·d^b·h^c.

The residuals of the raw model form a U shape whose spread grows with the prediction (Figure 10, left). The
model even predicts negative biomass, down to about −200 kg, for the smallest trees. The residuals of the
log model form a flat band of constant width (Figure 10, right), so the power law fits. Its exponents, b ≈ 2.1
and c ≈ 0.95, are close to those of the stem volume (∝ d²·h).

![Residuals raw vs log](../../code/figures/biomass_residuals_raw_vs_log.png)

*Figure 10. Residuals of the linear model on raw values (left, kg) and on logarithms (right, log scale),
felled trees (n = 481). Left: a U-shaped pattern. Right: no pattern.*

**Site properties.** Of all the other columns, only altitude shows a pattern in the log-model residuals
(correlation 0.22). Aspect, crew, survey batch, spruce share, water deficit and the coordinates show none
(|r| < 0.08). Adding altitude lowers the CV RMSE from 69.8 to 69.1 kg. This gain is small against the
fold-to-fold SD of about 10 kg, so we compared the two models on the same folds (10 repetitions of 5-fold CV).
Altitude wins in 74 % of the 50 folds. At equal diameter and height, a tree is about 2.3 % heavier per 100 m of
altitude. The district trees cover the same altitude range as the felled trees (905–1451 m vs 908–1451 m), so
this term never extrapolates. Water deficit adds nothing once altitude is in the model, and spruce share and
aspect make the model worse.

| Model (5-fold CV) | Mean RMSE (kg) | SD over folds |
|---|---|---|
| Baseline: mean biomass of the training fold | 350.8 | 18.9 |
| Linear, raw values | 114.7 | 4.8 |
| Linear, logarithms (power law) | 69.8 | 10.5 |
| **Power law + altitude (chosen)** | **69.1** | **10.4** |
| Random forest (d, h, altitude; 500 trees) | 74.2 | 12.4 |

*Table 2. Cross-validated RMSE in kg. Log-model predictions are transformed back with exp before the RMSE.*

The chosen model cuts the baseline error by 80 %. On the log scale it explains 98 % of the variance, with a
residual SD of 0.12, which is a typical error of about ±12 % of a tree's biomass.

**Extrapolation.** The felled trees cover diameters of 12.5–47.7 cm and heights of 12.5–41.8 m. The district
trees reach 79.7 cm and 51.8 m. 425 district trees (11.6 %) lie outside the felled range, 422 of them because
they are thicker than every felled tree (Figure 12). These trees matter most: they hold 38.7 % of the
district's total timber value.

**Random forest vs power law.** Inside the felled range the two models agree (median gap 13 kg). Beyond
47.7 cm they disagree strongly (Figure 11). A random forest can only average biomasses it has seen, so its
prediction stays flat at about 1,400 kg. The power law keeps growing with d²·h, up to 5,729 kg for the
thickest tree. We trust the power law there:
- a 75 cm spruce has about 2.5 times the stem cross-section of a 48 cm spruce, so it cannot weigh the same;
- foresters use the power law for trees of all sizes;
- the random forest is also worse in CV inside the range (74.2 vs 69.1 kg).

![RF vs power law](../../code/figures/biomass_rf_vs_powerlaw_district.png)

*Figure 11. Predicted biomass of the district trees (n = 3667) against diameter. Right of the dashed line
(largest felled diameter) the random forest stays flat, while the power law follows d²·h.*

![Extrapolation range](../../code/figures/biomass_extrapolation_range.png)

*Figure 12 (optional). Diameter and height of the felled trees (blue) and the district trees; orange: district
trees outside the felled range.*

![Residuals against other columns](../../code/figures/biomass_log_residuals_vs_columns.png)

*Figure 13 (optional). Residuals of the log model against the other columns. Only altitude shows a trend.*

**Chosen model and V.**

log(biomass_kg) = −4.716 + 2.036·log(diameter_cm) + 1.086·log(height_m) + 0.000230·altitude_m,

fitted on all 481 measured felled trees and saved in `code/models/biomass_model.joblib`; `predict.py` only
loads it. For the district trees of `train/`, the predicted biomass ranges from 30 to 5,729 kg (median 425 kg).
With a price of CHF 0.20/kg, V ranges from CHF 6 to 1,146 (median CHF 85, total CHF 494,381).

**Discussion.** The biomass follows a power law very closely. Taking logarithms turned a poorly fitting linear
model into one that explains 98 % of the variance, and altitude was the only site property that helped a
little. The choice we are least sure of is the value of the thickest district trees. No felled tree is thicker
than 47.7 cm, so their V is an extrapolation of the power law, and these 11.6 % of the trees hold almost 40 % of
the timber value.


**Discussion as submitted (Aristides, own words, 2026-12-12).** We learned that a model works well when its form
matches how the data really behave, and how to check this: the residuals showed clearly that biomass follows the
stem-volume formula (d²h), so the power law on logarithms was the right choice. For the same reason, a model that
only memorises what it has seen, like the random forest, fails for trees larger than any felled tree. We are least
sure about these large trees: their value is still an estimate that we cannot check, because no felled tree is
thicker than 47.7 cm, so for the 422 thicker district trees, which hold almost 40 % of the timber value, the power
law is an extrapolation.

(Corrected 2026-12-12 in the final review: 425 trees lie outside the felled range, 422 of them because they are thicker than 47.7 cm and 3 because they are thinner than 12.5 cm; the discussion speaks of the thicker trees, so 422. Both groups hold 38.7 % of V.)
