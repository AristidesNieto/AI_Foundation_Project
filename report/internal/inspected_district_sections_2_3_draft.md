# Report draft: sections 2 and 3, inspected and district trees (step C9)

Status: draft in Markdown, same format as `felled_sections_2_3_draft.md`. Based on Caspar's EDA notebook
(`code/notebooks/01_eda_inspected_district_caspar.ipynb`, C1–C8) and the J1 review. Every number comes from
`train/` with the cleaning in `bark.prepare`. Figures are made by `code/notebooks/01_c9_figures.py` and saved in
`code/figures/`.

---

## 2. Exploratory data analysis: inspected and district trees

`train/inspected_trees.csv` has 600 trees: the 11 shared columns plus `infested`. Of these, **255 are infested
and 345 healthy**, so the **sample share is 255 / 600 = 0.425**. `train/district_trees.csv` has 3667 trees: the 11
shared columns plus `bore_dust`. 329 of them had a bore-dust check: dust was found on 58 and not found on 271.
The other 3338 were not checked. No `tree_id` appears twice, within a file or across the three files.

**Categories (after cleaning).**

| | inspected | district |
|---|---|---|
| crew A / B / C / D | 166 / 141 / 152 / 141 | 922 / 924 / 869 / 952 |
| survey batch 1 / 2 / 3 / 4 | 130 / 142 / 160 / 168 | 904 / 914 / 925 / 924 |
| aspect N / E / S / W | 39 / 198 / 217 / 146 | 356 / 1316 / 1295 / 700 |

**Numeric columns (after cleaning and estimation).** No column has a missing value after cleaning.

| Column | inspected mean (SD) | inspected min – median – max | district mean (SD) | district min – median – max |
|---|---|---|---|---|
| altitude_m | 1210.9 (156.9) | 907 – 1222 – 1451 | 1206.3 (148.3) | 905 – 1218 – 1451 |
| spruce_share (%) | 72.7 (18.2) | 35 – 75 – 100 | 73.0 (18.3) | 35 – 75 – 100 |
| water_deficit_mm | 117.2 (20.2) | 67 – 118 – 156 | 115.1 (21.4) | 67 – 116 – 156 |
| diameter_cm | 34.9 (13.9) | 13.1 – 32.4 – 79.2 | 32.4 (12.3) | 12.4 – 30.1 – 79.7 |
| height_m | 27.6 (6.7) | 13.5 – 27.2 – 46.8 | 26.6 (6.3) | 12.6 – 26.4 – 51.8 |

`east` and `north` cover the same square of about 2.5 × 2.5 km in both files (east 2 644 100 – 2 646 598,
north 1 194 101 – 1 196 599). The inspected and district trees have very similar distributions (Figure 5), so
the inspected trees are a fair sample of the district for the tree and site properties. The district reaches
larger heights (up to 51.8 m vs 46.8 m), so Task 3 must extrapolate slightly for the tallest district trees.

![Histograms inspected vs district](../../code/figures/inspected_district_histograms_clean.png)

*Figure 5. Numeric columns after cleaning, inspected (n = 600) and district (n = 3667) trees, as densities.*

**Infested vs healthy.** Figure 6 shows the map of the inspected trees. Infested trees form clusters: one
in the west and centre around north 1 195 200 – 1 196 300, and one in the south-east. The eastern quarter of
the district is mostly healthy. Share infested by quartile of `east`, from west to east: 0.43, 0.57, 0.41, 0.29.
This spatial clustering is why Task 3 tests a kNN feature on the coordinates.

![Map of inspected trees](../../code/figures/inspected_map_infested.png)

*Figure 6. Inspected trees by position (LV95), coloured by infested (red) or healthy (green).*

Figure 7 compares the tree and site properties. **Size is the clearest signal.** Infested trees are larger
(mean diameter 39.1 vs 31.9 cm, mean height 29.6 vs 26.1 m), and the share infested rises from 0.24 in the
smallest diameter quartile to 0.61 in the largest. Altitude has a weak effect: mean 1225 m for infested vs 1200 m
for healthy trees, and the share infested is 0.39 and 0.33 in the two lower quartiles vs 0.51 and 0.47 in the two
upper ones. **Aspect** matters: on north slopes only 0.13 of the trees are infested (5 of 39), against 0.41 (E),
0.41 (S) and 0.55 (W). `spruce_share` and `water_deficit_mm` show no clear difference (means 72.8 vs 72.6 % and
118.1 vs 116.6 mm). This corrects an earlier note in the EDA notebook, which said a higher spruce share means more
infestation.

![Properties by infested](../../code/figures/inspected_properties_by_infested.png)

*Figure 7. Tree and site properties of healthy (n = 345) and infested (n = 255) inspected trees. Right: share
of infested trees per aspect (N n = 39, E 198, S 217, W 146).*

**Correlations (Figure 8).** `infested` correlates most with diameter (0.26) and height (0.26). Diameter and
height are strongly correlated with each other (0.93), so in the logistic regression of Task 3 their odds ratios
cannot be read separately. The site columns are correlated through the terrain: north with altitude (0.63) and
with water deficit (−0.61), east with spruce share (0.47). These correlations are needed to read the odds ratios
in Task 3.

![Correlation matrix](../../code/figures/inspected_correlation.png)

*Figure 8. Pearson correlations of the numeric columns of the inspected trees after cleaning; `infested` as 0/1.*

---

## 3. Data problems and cleaning: inspected and district trees

The same check as for the felled trees was run on every column of both files. All repairs are rules in the
code (`clean_shared`, `clean_inspected`, `clean_district`, `estimate_size`), applied unchanged to `test/`.

| # | Problem | Evidence in the raw data (inspected / district) | Repair |
|---|---|---|---|
| 1 | Crew B diameters in mm | all 141 / 924 crew B diameters above 100 "cm"; crew B median 333 / 308, other crews about 30 (Figure 9) | diameter > 100: ÷ 10 (same rule as problem 2; crew B values are 124–784, all above 100) |
| 2 | Single diameters in mm, other crews | 1 / 9 rows, 174–589; e.g. T759315 (crew C) 589, T698991 (crew D) 427 with height 30.0 m | single diameter > 100: ÷ 10 |
| 3 | Heights in dm | 1 / 10 rows, 179–373 m; e.g. T360431 273 m with diameter 34.7 cm | height > 60 m: ÷ 10 |
| 4 | Height 0 as placeholder | 22 / 114 rows, all crews | 0 → missing, estimated |
| 5 | Impossible small values | heights 1.7–4.0 m on trees of 18–66 cm (0 / 9 rows); diameters 2.8–3.8 cm (1 / 2 rows), e.g. T386836 2.8 cm with height 26.6 m | outside [5, 100] cm or [5, 60] m → missing, estimated |
| 6 | Empty heights | 71 / 375 rows, all crews | estimated |
| 7 | Aspect spellings | south as `S`, `South`, `s ` and `SÜD` (inspected 105 / 45 / 33 / 34, district 645 / 213 / 224 / 213) | mapped to N, E, S, W |
| 8 | `bore_dust` empty | 3338 of 3667 district trees | kept as missing = "not checked" (handout); these trees keep `p_prior` in Task 4 |

For every value rescaled by rules 2 and 3, the height/diameter ratio afterwards lies inside the range of the
felled trees (0.6–1.3), which supports reading them as unit errors.

**Problem 5: the alternative ×10, checked and not adopted (2026-12-10, before the freeze).** The too-small values
look like decimal errors as well: in all 13 `train/` rows (felled 1, inspected 1, district 11), the value × 10
agrees with the tree's other size (e.g. felled T742819: 1.6 → 16.0 cm, our estimate 17.4 cm; district heights
1.7–4.0 → 17–40 m, our estimates 18.8–42.0 m; largest gap one height, 30.0 m by × 10 against 24.9 m
estimated). We simulated a "× 10" rule in memory, refitted the same models and reran the pipeline
(`code/notebooks/pre_freeze_x10_check.py`): **no tree changes its felling decision** (219 felled in both), the
check list holds **the same 60 trees** with the same first 10 (19 change place further down), the net saving
moves from CHF 13,194 to 13,172, and the 10 × 5-fold CV numbers stay within noise (biomass RMSE 69.47 ± 10.01
→ 68.99 ± 12.21 kg; AUC 0.8008 and log-loss 0.5371 unchanged). On the 11 district trees, V moves by at most
CHF 36 (T110772: 683 → 648) and none is felled in either version. We kept one simple rule ("impossible →
missing → estimate from the other size"), because the alternative changes no decision. The cost: on new data
these rows get an estimate within about 0–20 % instead of the probably exact value (see Section 9, point 6).

**Estimation.** Inspected and district trees have no biomass, so missing values are estimated from the other
size measurement with linear models on the logarithms: log(height) from log(diameter), and the reverse. Both
are fitted on the 4154 `train/` trees (all three files) with both values observed (R² 0.87), and saved in
`code/models/size_estimators.joblib`. If both values were missing, the train medians (29.5 cm, 26.1 m) would be
used; this does not happen in `train/`. In total 93 heights and 1 diameter are estimated in inspected, and
498 heights and 2 diameters in district (13.6 % of district heights).

![Diameter by crew, raw](../../code/figures/inspected_district_diameter_by_crew_raw.png)

*Figure 9. Raw diameters by crew (log scale). Crew B is about ten times larger in both files; single values
of other crews above the red line (100) are also in mm.*

**Checked, no problem found (all three files).**
- **Duplicates:** no duplicate `tree_id` within or across files, and no duplicate row, also when `tree_id` is
  ignored.
- **Categories:** `crew` is always A–D, `survey_batch` 1–4, `infested` yes/no, `bore_dust` found / not found /
  empty.
- **Coordinates:** all trees lie in one 2.5 × 2.5 km square, no two trees share a point. For each tree we
  compared altitude, spruce share and water deficit with the median of its 10 nearest trees. The largest gaps
  (38 m altitude, 40 mm water deficit) lie on smooth, sharp gradients in the terrain, not on single wrong rows,
  and the mean gap is the same for every crew and batch. So no crew or batch has shifted coordinates.
- **Site columns:** altitude 905–1451 m, spruce share 35–100 % in steps of 5, water deficit 67–156 mm. There are
  no placeholders and no missing values.
- **After cleaning:** the residuals of height on diameter have the same mean for every crew and batch, so no
  unit problem is left.

**Safety net for new files.** An unknown spelling of a category becomes missing. After estimation, any value
still missing in `aspect` or a site column is replaced by the train mode or median (`fill_site`). This never
fires on `train/`, but it guarantees a value in every cell of `felling_list.csv`.

### Discussion of Task 1 (Caspar, step J3)

The raw files had three kinds of problems: missing values (empty heights and the placeholder 0),
inconsistent labels (aspect and bore-dust spellings) and values that are too large or too small,
mostly diameters in mm and heights in dm. We fixed them with general rules (÷ 10 for wrong units,
impossible values set to missing and estimated from the tree's other size), so the same script works
on new files with the same kinds of problems. The choice we are least sure of is mapping the bore-dust
label "none" to "not found": it could also mean "not checked", and `train/` never contains this label,
so our data cannot tell which is right.
### Discussion of Task 1 as submitted (joint, 2026-12-12)

The submitted discussion (section 3 of `report/submission/`) keeps Caspar's sentences on the problems and the
rules, adds Aristides' part (the two clouds of biomass against diameter: same shape and biomass range, only crew
B's diameters shifted, so a unit error, not wrong trees) and replaces the least-sure choice: "none" never occurs
in `train/` or `test/` (bore_dust is only found / not found / empty in both), so it does not change any result.
"Bore-dust spellings" was dropped from the list of problems for the same reason (Table of problems: the only
bore-dust problem is the empty cell).

**New least-sure choice: the estimated sizes.** Numbers on the `train/` district (cleaning + `predict.run`):
- 500 of 3,667 district trees have an estimated height or diameter: 114 heights 0 + 375 empty heights + 9 impossible heights (< 5 m) + 2 impossible diameters (< 5 cm) = 500 (table of problems, rows 4–6).
- Share with an estimated size by diameter quartile: Q1 9.3 %, Q2 9.5 %, Q3 11.7 %, **Q4 24.0 %**; by crew 11.9–15.0 % (no crew effect).
- On the lists: **67 of the 219 felled trees** (31 %) and **14 of the 60 check-list trees** have an estimated size, against 13.6 % in the district.
- Medians, estimated vs measured: diameter 37.6 vs 29.5 cm, V CHF 149 vs 80, p_model 0.334 vs 0.255.
- Accuracy of the estimate (5-fold CV, shuffled, seed 42, log(height) from log(diameter) on the 4,154 `train/` rows with both sizes): residual SD 0.088 on the log scale, i.e. typically off by about 9 %; median absolute error 1.5 m (mean 1.84 m); in the top diameter quartile 2.0 m (6.1 % of the height).
- Why estimating and not dropping: the handout requires a value in every cell of `felling_list.csv`; the doubt is the accuracy of the estimates, not the decision to estimate.
- Not in the report (for the oral): within the top quartile, estimated trees are still felled more often (27.7 % vs 16.9 %); size explains most of the overrepresentation, not all of it. The estimated height is a typical value for the diameter, not the true one.
