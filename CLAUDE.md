# CLAUDE.md — Project context (shared by the whole team)

This file is read automatically by Claude Code at the start of every session. Keep it accurate.
Team: **Aristides** and **Caspar**. Course: AIFo HS2026, graded mini-project "Which spruces should be felled?".

All code, comments, docs and commit messages are in **English**.

---

## 1. The project in one paragraph

A forest office has a bark beetle outbreak. We must (a) estimate for every district spruce its
timber value `V` (from biomass) and its infestation probability `p`, (b) correct `p` with Bayes'
rule, (c) decide which trees to fell (at most `K`) and which trees a forester should check next
(`M` bore-dust checks), and (d) deliver a re-runnable script `predict.py` plus a report of at most
12 pages (raised from 8 by the lecturers, see section 4b). The oral exam (15 min) decides our grade, so **both members must understand the whole
pipeline**, not only their part.

Source of truth for the task: `docs/handout.md` (same content as `docs/handout.pdf`).

## 2. Repository layout

```
AI_FoPrjt/
├── CLAUDE.md              this file (team context)
├── README.md              dataset description + setup
├── facts.yaml             office parameters (price, L, S, F, K, M, district_share, bore-dust sensitivity/specificity)
├── train/                 training data (felled_trees, inspected_trees, district_trees .csv)
├── test/                  test data — DO NOT USE until the pipeline is final (see section 4)
├── docs/                  handout (md + pdf)
├── code/                  the deliverable folder (what the office runs)
│   ├── pyproject.toml     dependencies (managed with uv)
│   ├── uv.lock            locked versions — commit it
│   ├── predict.py         entry point: uv run predict.py <district file> <facts file>
│   ├── fit_models.py      refits every saved model on train/: uv run fit_models.py ../train
│   ├── src/bark/          cleaning and model code (importable package "bark");
│   │                      prepare.py = Task 1 end to end (prepare_felled/inspected/district)
│   ├── models/            saved fitted models (handout: hand them in)
│   ├── notebooks/         exploratory analysis (EDA) notebooks
│   └── figures/           plots used in the report
└── report/                README.md; internal/ = full report (all context, for us); submission/ = 12-page report
```

Run commands from inside `code/`. The handout's example call is
`uv run predict.py ../test/district_trees.csv ../facts.yaml`, so paths are relative to `code/`.

## 3. Data — what is in the files

Columns shared by all three CSV files:
`tree_id, crew, survey_batch, east, north, altitude_m, aspect, spruce_share, water_deficit_mm, diameter_cm, height_m`

| File | Extra columns | Used for |
|---|---|---|
| `felled_trees.csv` | `biomass_kg` (target for Task 2) | predicting biomass → `V` |
| `inspected_trees.csv` | `infested` yes/no (target for Task 3) | predicting `p_model`; sample share |
| `district_trees.csv` | `bore_dust` (found / not found / empty) | Task 4 Bayes update; Task 5 decisions |

Units: `east`, `north` in LV95 metres; `altitude_m` m; `spruce_share` %; `water_deficit_mm` mm;
`diameter_cm` cm (at 1.3 m); `height_m` m; `biomass_kg` kg; `aspect` is N/E/S/W.

`facts.yaml` keys: `price_per_kg`, `L`, `S`, `F`, `K`, `M`, `district_share`, `bore_dust.sensitivity`,
`bore_dust.specificity`. Never hard-code these numbers; always read them from `facts.yaml`.

**Known: the data have quality problems** (placeholders, mixed labels, bad coordinates, etc.). We do
not yet know exactly which. Task 1 is where we find out — see section 5. Every problem found must be
backed by evidence from the raw data, and the cleaning must be **rule-based and general**, because
`test/` and `test_exam/` have the same kinds of problems on other trees. No manual fixes.

## 4. Hard rules (non-negotiable)

1. **Do not open or analyse `test/` (or `test_exam/`) until the pipeline is final.** Work only on
   `train/`. Build, compare, choose and fit everything on `train/` (5-fold CV).
2. Fix random seeds everywhere (`random_state=...`), so `predict.py` is reproducible.
3. Write numbers **unrounded** in output files.
4. `predict.py` must read every parameter from `facts.yaml` and must run unchanged on new data
   with the same columns and the same kinds of data problems.
5. Do not use `class_weight='balanced'` anywhere (Task 3 needs calibrated probabilities).
6. Every cell in `felling_list.csv` must have a value. If a value cannot be repaired, use the best
   estimate.
7. Understand every step. AI tools are allowed, but each team member must be able to explain the
   full pipeline in the oral. Record AI use in the report (section 10).
8. **Do not commit or push** without the user's explicit go-ahead. Git is shared, so both members
   check with each other before pushing.

## 4b. Submission and oral exam (official information from the lecturers)

Source: Moodle announcement by Marco Lehmann (oral exam) and the "Updates, clarifications" notes under the
handout on Moodle; saved here on 2026-12-10. **These override the handout where they differ.**

**Dates**
- Hand-in: **Saturday 2026-12-12** (team deadline, see log 2026-12-09).
- Oral exam: 15-minute slot, booked on Moodle, activity "Miniproject Oral Exam Schedule". Booking opens
  Thu 2026-12-10 07:00, closes Tue 2026-12-15 23:59. Slots are during the normal AIFo lecture/exercise hours,
  in the lecture/exercise room. Our oral: Wed 2026-12-16. **Come 5 minutes early** (tight schedule; one team
  in the room at a time, the next waits outside).

**What to submit**
- **One zip file via Moodle** with the code folder **and** the PDF report. Follow handout "What you hand in".
- **Report: at most 12 pages, hard limit** (raised from 8). Optional appendix after it: the examiners do not
  read it and the oral does not use it.
- **Before submitting (required check):** unzip the zip into a new folder next to `test/` and `facts.yaml`
  and run `uv run predict.py ../test/district_trees.csv ../facts.yaml` there. If that works, it works for them.

**How they run our code**
- `uv run predict.py <their held-back data file> <facts file>`, with our `facts.yaml`. The script must take
  their file as input and run exactly as we run it on `test/`.
- It is a sanity check: if the results are as expected, they will not discuss them. If `predict.py` fails or
  the results are outside the expected range, they may ask about possible problems. They will not confront us
  with data or results we have not seen.

**The oral**
- No laptop, no presentation. They project our PDF and ask about our data, pipeline, methods and results;
  they point at figures and numbers in the report and ask us to explain them.
- **Each student gets questions; both must understand the entire pipeline, methods and results.**
- Clear, concise answers, no long detours.
- No Python questions: the code matters less than understanding every step. Be able to explain every method
  (why we used it, how it works) and every result.
- GenAI use is explicitly encouraged for implementation.

**Questions to the lecturers:** Moodle forum, exercise sessions or the online 15' Q&A. No e-mails or Teams
messages.

## 5. Task 1 — Explore and clean (finishing: J1–J3; Tasks 2–5 are in section 5b)

**Deliverables of Task 1:** cleaning code that the script applies to every new file; the cleaned
columns of `felling_list.csv`; report sections 2 (exploratory data analysis) and 3 (data problems
and cleaning). Each task ends with a 2–3 sentence discussion: what we learned and which choices we
are least sure of.

### Work split

Owner = who does the work. Both review the other's steps (step J1).

**Shared (both, at the start)**
- [x] **S1** Agree the column contract (section 3) and the rule for each shared column. Recorded in `code/src/bark/schema.py`. Closed by Aristides 2026-11-30 without a separate approval (see log).
  → **Done:** Fixed the shared, numeric and category columns and the file-specific columns (`biomass_kg`, `infested`, `bore_dust`) in `schema.py`, so both members code against one contract. Closed 2026-11-30 without a separate approval. Why: log "Shared column contract in schema.py", "Task 1 declared complete".

**Aristides — `felled_trees.csv`**
- [x] **A1** Load `train/felled_trees.csv`; row count, dtypes, missing values per column.
  → **Done:** Notebook `01_eda_felled_aristides.ipynb`. 540 rows, 12 columns, types correct; only `height_m` has empty cells (40). No duplicate rows or `tree_id`s.
- [x] **A2** Summary statistics of numeric columns (count, mean, sd, min, median, max, missing).
  → **Done:** Count, mean, SD, min, median, max and missing for every numeric column. Raw diameters reach 465 "cm" and heights include 0: the first signs of the unit and placeholder problems found in A6.
- [x] **A3** Category counts: `aspect`, `crew`, `survey_batch`.
  → **Done:** `crew` (A–D) and `survey_batch` (1–4) are clean. `aspect` writes south in four ways (`S` 92, `South` 40, `s ` 36, `SÜD` 27), which led to the shared aspect rule in S2.
- [x] **A4** Histograms of every numeric column.
  → **Done:** Histograms of every numeric column (`figures/felled_histograms_clean.png`). Biomass is strongly right-skewed (most trees < 500 kg, tail to about 1700 kg), which is the reason for logarithms in Task 2.
- [x] **A5** Scatter plots of `biomass_kg` against `diameter_cm` and against `height_m` (check the power-law shape).
  → **Done:** Biomass against diameter and height, raw and cleaned (`figures/felled_biomass_vs_diameter_raw.png`, `..._clean.png`, `felled_height_vs_diameter_clean.png`). The raw plot shows two separate clouds (crew B in mm); after cleaning one curved power-law cloud.
- [x] **A6** List the problems found in `felled_trees.csv`, with raw-data evidence (row examples).
  → **Done:** Five problems with raw-data evidence: crew B diameters in mm (136 rows), height 0 placeholder (18), empty heights (40), impossible diameter 1.6 cm (T742819, biomass and height point to about 16 cm), aspect spellings. Why: log "Findings in felled_trees.csv (step A6)".
- [x] **A7** Write `clean_felled()` in `code/src/bark/clean_felled.py`; check it on `train/` only.
  → **Done:** `clean_felled()` applies the shared rules. `fit_estimators()` fits two log-log regressions on the fully observed trees (diameter from height + biomass, R² 0.97; height from diameter + biomass, R² 0.90); `estimate_missing()` fills 58 heights and 1 diameter. Saved in `models/felled_estimators.joblib`. Why: log 2026-11-03 "Missing diameters and heights estimated…", "Impossible diameter estimated, not hand-fixed".
- [x] **A8** Write the felled-trees part of report sections 2 and 3. (Draft in `report/internal/felled_sections_2_3_draft.md`; final format waits for the report-tool decision.)
  → **Done:** Felled part of sections 2 and 3: statistics table, 4 figures, the five problems with evidence and repair, Aristides' Task 1 discussion.

**Aristides — shared columns (reviewed with Caspar's files in J1)**
- [x] **S2** Write `clean_shared()` in `code/src/bark/clean_shared.py`: normalise `aspect`, `crew`, `survey_batch`, and any shared-column placeholders found in A6 and C7. Owned by Aristides, reviewed by Caspar.
  → **Done:** `clean_shared.py`: `clean_categories()` (crew/batch spelling), `clean_aspect()` (`ASPECT_MAP` → N/E/S/W), `clean_measurements()` (rule 1: diameter > 100 → ÷ 10, catches all of crew B and single mm rows; rule 2: height > 60 → ÷ 10; rule 3: height 0 → NaN; rule 4: outside [5, 100] cm / [5, 60] m → NaN; the crew-median rule was removed 2026-12-03). Same rules for all three files, idempotent. Why: log 2026-11-24 "Measurement rules moved into clean_shared()", 2026-11-30 "crew and survey_batch normalised…".

**Caspar — `inspected_trees.csv` and `district_trees.csv`**
- [x] **C1** Row counts; count infested vs healthy in `inspected_trees.csv` (this gives the **sample share**).
  → **Done:** Inspected: 600 trees, 255 infested, 345 healthy → **sample share 255/600 = 0.425** (Task 4 needs it). District: 3667 trees. The notebook first printed 0.739 (= yes/no), corrected in J1.
- [x] **C2** Summary statistics of numeric columns for both files; missing values; value counts of `bore_dust` in `district_trees.csv`.
  → **Done:** Numeric summaries of both files. `bore_dust`: found 58, not found 271, empty 3338 (= not checked). Empty heights: 71 inspected, 375 district.
- [x] **C3** Category counts `aspect`, `crew`, `survey_batch` for both files.
  → **Done:** Same aspect spellings as in felled (`South`, `s `, `SÜD`) in both files; `crew` and `survey_batch` clean. Counts after cleaning are in the C9 draft.
- [x] **C4** Map of inspected trees (`east` vs `north`), coloured by `infested`.
  → **Done:** Map `east` vs `north` coloured by infested (report version `figures/inspected_map_infested.png`). Infested trees form clusters (west–centre and south-east); the eastern quarter is mostly healthy. Reason to test a kNN feature in Task 3.
- [x] **C5** Correlation matrix of the numeric columns of `inspected_trees.csv`.
  → **Done:** Correlation matrix (`figures/inspected_correlation.png`). `infested` correlates most with diameter (0.26) and height (0.26); diameter–height 0.93, so their odds ratios in Task 3 cannot be read separately. Site columns are linked through the terrain (north–altitude 0.63, north–water deficit −0.61).
- [x] **C6** Box plots of tree and site properties for infested vs healthy trees.
  → **Done:** Box plots infested vs healthy (`figures/inspected_properties_by_infested.png`). Size is the clearest signal (share infested 0.24 → 0.61 from smallest to largest diameter quartile); north aspect only 13 % infested; altitude weak; spruce share and water deficit no difference.
- [x] **C7** List problems in both files, with raw-data evidence, including any encoding problems in `infested` and `bore_dust`.
  → **Done:** Eight problems with evidence in both files: crew B in mm (141 / 924 rows), single mm diameters (1 / 9), heights in dm (1 / 10), height 0 (22 / 114), impossible small values, empty heights, aspect spellings, empty `bore_dust`. Several were found in the J1 review. Why: log 2026-11-24 "J1 review of Caspar's C1–C9".
- [x] **C8** Write `clean_inspected()` (`code/src/bark/clean_inspected.py`) and `clean_district()` (`code/src/bark/clean_district.py`); check on `train/` only.
  → **Done:** `clean_inspected()`: shared rules + `infested` → 1/0 (unknown → NaN) + `sample_share()`. `clean_district()`: shared rules + `bore_dust` → found / not found / NaN (NaN = not checked, needed by Tasks 4–5). Missing sizes filled by `estimate_size.py` (log-log, R² 0.87, both missing → train medians; `models/size_estimators.joblib`), replacing the row-order-dependent `interpolate()`. Why: log 2026-11-24 "clean_inspected / clean_district written…", "Size estimator…".
- [x] **C9** Write the inspected/district part of report sections 2 and 3. Done 2026-11-30: `report/internal/inspected_district_sections_2_3_draft.md`, figures from `code/notebooks/01_c9_figures.py`.
  → **Done:** Inspected/district part of sections 2 and 3: category and statistics tables, 5 figures with English labels (made by `notebooks/01_c9_figures.py`), evidence table of the 8 problems, "checked, no problem found" list. Corrects the notebook claim that a higher spruce share means more infestation (means 72.8 vs 72.6 %). Why: log 2026-11-30 "C9 written".

**Joint (both)**
- [x] **J1** Review each other's EDA and cleaning rules (read the notebooks and functions, ask questions). Aristides → Caspar done 2026-11-24 (fixes applied, notes in the code). Caspar → Aristides not required as a gate (decision 2026-11-30); Caspar reads the summary and can still reopen a rule.
  → **Done:** Aristides → Caspar (2026-11-24): cleaning moved from the notebook into the package, missed unit problems fixed, `interpolate()` replaced, `bore_dust` kept as NaN, sample share corrected; review notes at the top of `clean_inspected.py` / `clean_district.py` and in notebook 01 Caspar.
- [x] **J2** Integrate: one function that cleans all three files and returns the felling-list columns; confirm no missing values remain. Done 2026-11-30: `bark/prepare.py` (`prepare_felled`, `prepare_inspected`, `prepare_district`, `check_complete`) + `fit_models.py`.
  → **Done:** `bark/prepare.py`: `prepare_felled/inspected/district` = clean + estimate + `fill_site()` safety net + `check_complete()`. Cleaned data are not saved as CSV; every task starts from these functions. `fit_models.py` refits all saved models from `train/`. A full audit of every column found no other problem (no duplicates, coordinates and site columns OK). Why: log 2026-11-30 "Task 1 audit…", "J2: prepare.py…", "fit_models.py…".
- [x] **J3** Each member writes their own 2–3 sentence Task 1 discussion. Moved to report assembly (J7); Aristides' draft is already in `report/internal/felled_sections_2_3_draft.md`.
  → **Done:** Caspar's discussion at the end of `report/internal/inspected_district_sections_2_3_draft.md` (2026-12-12). Least-sure choice: bore-dust "none" → "not found" (never seen in `train/`).

### Status

Update the checkboxes above as steps are finished. Under each finished step add a `→ **Done:**` note (2–4 lines: what was done, where it is, key result, and which log entry explains why), and say who did it in the commit message.

## 5b. Tasks 2–5 — Models, Bayes, decisions (current work)

**Split rule (same as Task 1):** each member continues with the data they cleaned.
Aristides: Task 2 (felled → `biomass_kg`, `V`) and Task 5 (decisions, uses `V`).
Caspar: Task 3 (inspected → `p_model`) and Task 4 (Bayes, follows directly from `p_model`).
Both: integration into `predict.py`, `test/` comparison, report assembly. Each member must still
be able to explain the other's tasks in the oral (section 1), so the cross-review (J-steps) is part of the work.

**Order and dependencies:** Task 2 and Task 3 run in parallel. Task 4 needs `p_model` (can be built
and tested with a dummy `p_model` first). Task 5 needs `V` and `p` (can be built with dummy values first).
C19 (tree diagram) needs the check list from A19. Class material: Task 2 W4, W6, W7, W11; Task 3 W7–W9;
Task 4 W2–W3; Task 5 W2, W3, W9.

### Interfaces (agree before coding, so both can work in parallel)

All functions take cleaned DataFrames (after `clean_*` + `estimate_*`) and never read files.
Fitted models are saved in `code/models/` via `models_io.py`; `predict.py` only loads them.

| Function | Module | Returns | Owner |
|---|---|---|---|
| `predict_biomass(df, model)` | `bark/biomass.py` | biomass in kg per row (Series) | Aristides |
| `predict_p_model(df, model)` | `bark/infestation.py` | `p_model` per row (Series) | Caspar |
| `compute_p_prior(p_model, sample_share, district_share)` | `bark/bayes.py` | `p_prior` | Caspar |
| `compute_p(p_prior, bore_dust, sensitivity, specificity)` | `bark/bayes.py` | `p` (= `p_prior` where `bore_dust` is NaN) | Caspar |
| `decide_fell(p, V, facts)` | `bark/decide.py` | `fell` 0/1 | Aristides |
| `check_values(p, V, bore_dust, facts)` | `bark/decide.py` | value of a check in CHF per tree | Aristides |

- `predict.py` gets only the district file and `facts.yaml`. So the **sample share** (0.425 on `train/`)
  and, for the kNN feature, the **coordinates and labels of all inspected `train/` trees** must be saved
  with the infestation model, not recomputed from a file.
- `V = biomass_kg × price_per_kg` (from `facts.yaml`), computed in `predict.py`.

### Work split

**Aristides — Task 2, timber value `V`** (notebook `02_biomass_aristides.ipynb`, module `bark/biomass.py`)
- [x] **A9** Two linear models: raw values and logarithms (power law). Residual plots of both; residuals against the other columns.
  → **Done:** Notebook `02_biomass_aristides.ipynb`, `bark/biomass.py` (`make_raw_model`, `make_log_model`). Raw model: U-shaped residuals, negative predictions (down to −200 kg) for small trees. Log model (power law): flat residuals, exponents ≈ 2.1 (diameter) and 0.95 (height) ≈ stem volume d²·h. Only altitude shows a residual trend (r = 0.22). Figures `biomass_residuals_raw_vs_log.png`, `biomass_log_residuals_vs_columns.png`.
- [x] **A10** 5-fold CV RMSE in kg (log model: `exp` back-transform before the RMSE). Baseline: mean biomass of the felled trees.
  → **Done:** 5-fold CV (shuffled, `random_state=42`) on the 481 measured felled trees: baseline (mean) 350.8 kg, raw linear 114.7 kg, log linear 69.8 kg. The power law cuts the baseline error by 80 %.
- [x] **A11** Does a site property help? CV RMSE with and without (`altitude_m`, `water_deficit_mm`, `spruce_share`, `aspect`).
  → **Done:** Log model + altitude 69.1 kg; paired check (10 × 5-fold, same splits) → altitude better in 74 % of 50 folds, +2.3 % biomass per 100 m. Water deficit adds nothing on top of altitude; spruce share and aspect make it worse. District altitude range = felled range, so no extrapolation in that term.
- [x] **A12** Compare district vs felled diameters and heights; list the district trees where the model must extrapolate.
  → **Done:** Felled diameters 12.5–47.7 cm, heights 12.5–41.8 m; district up to 79.7 cm and 51.8 m. 425 district trees (11.6 %) outside the felled range, 422 thicker than 47.7 cm; they hold 38.7 % of the total V. Figure `biomass_extrapolation_range.png`.
- [x] **A13** Random forest (fixed `random_state`). Plot both models' predictions against diameter for the district trees; where do they disagree, which one to trust.
  → **Done:** Random forest (500 trees, `min_samples_leaf=3`, `random_state=42`): CV 74.2 kg. Inside the felled range it agrees with the power law (median gap 13 kg); beyond 47.7 cm it stays flat at about 1,400 kg (median gap 601 kg), while the power law grows with d²·h. We trust the power law there. Figure `biomass_rf_vs_powerlaw_district.png`.
- [x] **A14** Choose the model, fit on all `train/` felled trees, save `models/biomass_model.joblib`, write `predict_biomass()`.
  → **Done:** Chosen: log(biomass) = −4.716 + 2.036 log d + 1.086 log h + 0.000230 altitude, fitted on the 481 measured felled trees (the 59 with values estimated from biomass are left out, to keep the target out of the inputs). `fit_biomass_model()` / `predict_biomass()` in `bark/biomass.py`, saved to `models/biomass_model.joblib` by `fit_models.py`. District V: CHF 6–1,146, median 85, total 494,381. Why: log 2026-11-30 "Task 2 (A9–A14)…", "Biomass model fitted only on measured felled trees".
- [x] **A15** Report section 4 + 2–3 sentence discussion. Draft: `report/internal/section_4_biomass_draft.md` (2026-11-30).
  → **Done:** Section 4 draft: data used, raw vs log, site properties, CV table, extrapolation, RF vs power law, formula, V summary, discussion. Figures 10–11 for the report, 12–13 optional.

**Caspar — Task 3, infestation probability `p_model`** (notebook `03_infestation_caspar.ipynb`, module `bark/infestation.py`)
- [x] **C10** Logistic regression on standardized features (no `class_weight`). Odds ratios exp(w); read them with the correlations from C5.
  → **Done:** `bark/infestation.py` (`make_logistic`, `odds_ratios`), notebook `03_infestation_caspar.ipynb`. CV log-loss 0.639, AUC 0.666 (baseline 0.682). Odds ratios: aspect N 0.35 vs E, W 1.83, height 1.46, diameter 1.22, altitude 1.21 per SD; spruce share, water deficit ≈ 1. Diameter/height (r 0.93) only readable together: bigger trees riskier. Figure `infestation_odds_ratios.png`. Why: log 2026-12-01 "Task 3 (C10–C15)…".
- [x] **C11** kNN on the coordinates for several k; mean 5-fold CV log-loss per k; choose k.
  → **Done:** k = 3…100; lowest mean log-loss at **k = 30** (0.583, AUC 0.763). Small k gives p = 0/1 → log-loss 4.0 (k = 3). Figure `infestation_knn_k_logloss.png`.
- [x] **C12** kNN feature (share of infested among the k nearest inspected trees): `cross_val_predict` for inspected trees; all `train/` inspected trees as neighbours for district trees.
  → **Done:** `KNNShare` transformer: `fit_transform` = out-of-fold share (never own neighbour), `transform` = all fitted trees as neighbours; inside the pipeline, so the outer CV has no leak either. Feature k = 15 (lowest log-loss of the whole model, 0.5325; k 20: 0.5334). With it, W and altitude lose their effect (they stood for location); N stays 0.46.
- [x] **C13** Evaluate each model with CV: confusion matrix, precision and recall at 0.5, ROC/AUC, log-loss. Baseline: every tree gets the sample share.
  → **Done:** Stratified 5-fold, `random_state=42`. Log-loss / AUC: baseline 0.682 / 0.5; logistic 0.639 / 0.666; kNN 0.583 / 0.763; **logistic + kNN 0.532 / 0.801** (precision 0.71, recall 0.68 at 0.5). Figure `infestation_roc.png`.
- [x] **C14** Calibration plot per model (5 bins, with tree counts per bin), using `cross_val_predict(..., method='predict_proba')`.
  → **Done:** All three models within ±0.1 in every bin. Chosen model within 0.03 in 4 bins, top bin 0.07 too low (54 trees). kNN slightly too high at 0.2–0.6. No adjustment. Figure `infestation_calibration.png`.
- [x] **C15** Choose the model, fit on all `train/` inspected trees, save `models/infestation_model.joblib` (with sample share and neighbour data), write `predict_p_model()`.
  → **Done:** Logistic regression + kNN share (k = 15), fitted by `fit_models.py` on 600 trees; bundle = model (neighbour coordinates + labels inside `KNNShare`) + `sample_share` 0.425 + `n_trees`. `predict_p_model(df, bundle)`. District p_model 0.013–0.947, mean 0.33; never 0 or 1.
- [ ] **C16** Report section 5 + 2–3 sentence discussion. Draft (without discussion): `report/internal/section_5_infestation_draft.md` (2026-12-01). Caspar's discussion written 2026-12-12 (end of the file).

**Caspar — Task 4, Bayes correction** (module `bark/bayes.py`)
- [x] **C17** `compute_p_prior()` (Step 1). Answer the handout question: what happens at `p_model` = 0 or 1, and can our model output that?
  → **Done:** `bark/bayes.py` (written by Claude with Aristides, Caspar reviews). Handout example 0.60 → 0.20 reproduced. On `train/` district: p_model mean 0.328 → p_prior mean 0.0835 (district share 0.085, so the correction is consistent). p_model 0/1 → p_prior and p stay 0/1 whatever the evidence; logistic output is never 0/1 (0.013–0.947). Why: log 2026-12-02 "Task 4 (C17–C18)…".
- [x] **C18** `compute_p()` (Step 2) with sensitivity and specificity from `facts.yaml`; trees without a check keep `p_prior`.
  → **Done:** `compute_p()` + `bayes_dust()` (one result type, reused for the C19 tree diagram). 58 "found": mean 0.135 → 0.392; 271 "not found": 0.085 → 0.036; 3338 unchecked keep p_prior. Unknown labels raise.
- [ ] **C19** Tree diagram with numbers for one tree of the check list (needs A19); discussion whether bore dust depends only on infestation (weather, crew, old bark). Report section 6 + discussion.
  → **Diagram done** (Claude with Aristides): `figures/bayes_tree_diagram.png`, notebook 05. Tree T429946 (first of the check list, the most valuable district tree, V CHF 1,146): p = p_prior 0.115, break-even 0.113 (felled now, just above). Joint: 0.0771 / 0.0380 / 0.1062 / 0.7787; Pr(found) 0.183; Pr(inf | found) 0.421 → fell; Pr(inf | no dust) 0.047 → leave. Report section 6 drafted: `report/internal/section_6_bayes_draft.md` (steps 1–2, 0/1 question, tables, tree diagram, bore-dust assumption: weather, crew, bark/age, timing). Caspar's discussion written 2026-12-12 (end of the file).

**Aristides — Task 5, decisions and field checks** (notebook `05_decision_aristides.ipynb`, module `bark/decide.py`)
- [x] **A16** Felling rule p × (L × V + S) > F, at most K trees (if more qualify: keep the K with the largest expected net saving — handout line 135, decided 2026-12-02). Number felled; expected net saving.
  → **Done:** `decide_fell()`, `decision_summary()` in `bark/decide.py` (Claude with Aristides). `train/` district: **219 felled** (all that qualify; K = 335 not binding). (a) Expected net saving **CHF 13,194**; (b) expected loss of the plan **CHF 75,508**; without felling CHF 88,702. Felled trees: p 0.115–0.835, median V 306 (district 85); 6 felled despite "no dust" (valuable trees). Notebook 05 still to write. Why: log 2026-12-02 "Task 5 (A16–A17)…", "Felling rule when more than K trees qualify".
- [x] **A17** Expected-loss table (4 boxes, as in the handout example).
  → **Done:** `expected_loss_table()` in `bark/decide.py`. `train/` district, 3,667 trees, F = CHF 85, 219 felled:

    | Box | Expected trees | % of trees | Expected loss (CHF) | % of loss |
    |---|---|---|---|---|
    | Fell, infested | 87.1 | 2.4 | 7,403 | 9.8 |
    | Fell, healthy | 131.9 | 3.6 | 11,212 | 14.8 |
    | Leave, infested | 220.7 | 6.0 | 56,893 | 75.3 |
    | Leave, healthy | 3,227.3 | 88.0 | 0 | 0 |
    | **Total** | **3,667** | **100** | **75,508** | **100** |

  Most loss is in "Leave, infested": ~221 infested trees expected among > 3,400 low-p trees, each below its break-even probability (best standing tree: saving −0.20 CHF), so felling any of them costs more than it saves on average; K is not the reason. More healthy than infested trees are felled because S = 190 makes a standing infested tree much more expensive than a felling (F = 85).
- [x] **A18** What-if: `district_share` × 2 and F × 1.5, without refitting Tasks 2–3; compare count, trees joining/leaving, net saving.
  → **Done:** `compare_lists()` in `bark/decide.py` (table in notebook 05 still to write). Share × 2: 516 qualify, **K binds**, 335 felled (+116 / −0), net saving 32,423, plan loss 123,091. F × 1.5: 107 felled (+0 / −112), net saving 6,654, plan loss 82,048. Why: log 2026-12-02 "Task 5 (A18–A19)…".
- [x] **A19** Value of a bore-dust check per unchecked tree; top M to `check_list.csv`; explain the ranking.
  → **Done:** `check_values()`, `check_list()` in `bark/decide.py`. 1,005 of 3,338 unchecked trees have value > 0 (corrected from 1,465 on 2026-12-10, see log); top 60: CHF 40.9 → 29.2 (sum 1,925). Ranking: p close to the break-even probability (median gap 0.012, so a result flips the decision) and high V (median 285, more at stake). 30 of the 60 are in the felling list.
- [x] **A20** One map: felled trees and trees to check.
  → **Done:** `figures/decision_map.png` (notebook `05_decision_aristides.ipynb`, which also has every A16–A19 table and the figures `decision_p_vs_V.png`, `decision_check_value.png`). Felled trees follow the infestation clusters of C4 (west–centre, north-east, south-east); the check list sits at the edges of these clusters.
- [x] **A21** Report section 7 + 2–3 sentence discussion.
  → **Done (draft):** `report/internal/section_7_decision_draft.md`: rule and break-even, felling list, expected-loss table, what-if table and reading, check value formula and ranking, 3 figures. Discussion drafted; Aristides rewrites it in his own words.

**Joint (both)**
- [x] **J4** `predict.py` end to end (Aristides writes, Caspar reviews): read district file + facts, clean, estimate, biomass, `V`, `p_model`, `p_prior`, `p`, `fell`, check list; write both CSVs unrounded; no NaN; runs on `train/district_trees.csv`.
  → **Done:** `code/predict.py` (Claude with Aristides; Caspar reviews in J5). On `train/`: 3,667 rows, 219 fell, 60 checks; two runs (also from another folder) give byte-identical files; `p_prior`, `p`, `fell` and `V` recomputed from the CSV alone match exactly. Why: log 2026-12-02 "predict.py: never drop rows…".
- [ ] **J5** Cross-review of Tasks 2–5 (each reads the other's notebook and module, asks questions).
  → **Pre-freeze technical review done 2026-12-10** (Aristides and Caspar together, with Claude): no bug, × 10 rule for too-small values examined and rejected (changes no decision), edge cases recorded. Why: log 2026-12-10 "Pre-freeze review…". Open: each member can explain the other's tasks (oral prep).
- [ ] **J6** Only after the pipeline is final: run on `test/`, write report section 8 (`test/` vs `train/`).
  → **Part A done (2026-12-09):** train side with 10 × 5-fold CV (`uv run evaluate.py ../train`): biomass RMSE 69.47 ± 10.01 kg, AUC 0.801 ± 0.036, log-loss 0.537 ± 0.042; clean-clone check passed. **Frozen 2026-12-10 18:30** (log "PIPELINE FROZEN"). **test/ run done 2026-12-10:** RMSE 76.17 kg (+0.67 SD), AUC 0.8205 (+0.54 SD), log-loss 0.5117 (−0.61 SD); `predict.py` on `test/` district: 199 felled, net saving CHF 11,504, no error (log "J6: test/ opened once…"). Open: report section 8 text. Why: log 2026-12-09 "J6 part A…".
- [ ] **J7** Report sections 1 (recommendation), 9 (limitations), 10 (AI use); final PDF (≤ 12 pages, hard limit; section 4b).
  → **First draft pushed 2026-12-10** (marked "FIRST DRAFT" in red under the title: remove before submitting) (`report/submission/main.pdf`, 11 pages, compiles with `tectonic main.tex`): all 10 sections written, figures at print size. Open (red TODOs, only the team can do them): Caspar's surname; the five discussions (sections 3–7) rewritten in our own words; Caspar's AI tools and the "Our view" paragraph in section 10. Why: log 2026-12-10 "Report: submission draft reviewed and completed".

## 6. Conventions

- **Language:** English everywhere.
- **Python:** managed by `uv` inside `code/`. Use `uv add <package>` so `pyproject.toml` and `uv.lock` stay in sync.
- **Packages used:** pandas, numpy, scikit-learn, matplotlib, seaborn, pyyaml (see `pyproject.toml`).
- **Cleaning functions** take a DataFrame and return a DataFrame. They never read files directly.
  File reading happens in `predict.py` only.
- **Plots** go to `code/figures/`, and exploration notebooks to `code/notebooks/`. Name notebooks
  `01_eda_felled_<name>.ipynb`, `01_eda_inspected_district_<name>.ipynb`.
- **Branches:** two long-lived personal branches, `aristides` (Aristides) and `caspar` (Caspar).
  - Each person does all their work on their own branch. Nobody commits directly to `main`.
  - Before starting a session, update the branch from `main` (`git pull` / merge `main`).
  - When a step or task is ready, open a pull request from your branch into `main`. The other
    member reviews it (step J1) before it is merged.
  - Do not edit files that belong to the other member's part without agreeing first in the
    decision log (section 8).
  - Do not force-push `main` or the personal branches.
  - Status: created from `main` (see log, section 8). Workflow steps are in section 9.
- **Commits:** small and descriptive, prefixed with the step ID, for example `A4: histograms of felled trees`.
  No `Co-Authored-By` or AI-tool attribution lines in commits or PR descriptions (see log, section 8).

## 7. Open decisions (to settle as a team)

- ~~Which tool writes the report~~ → LaTeX, decided 2026-12-02 (see log).
- Exact placeholder values and encodings. These are decided by the Task 1 EDA, not in advance.
- Whether `felling_list.csv` and `check_list.csv` are committed (default: git-ignored; they are regenerated by `predict.py`).
- Whether the branch workflow in section 6 is accepted by both members.
- Who owns `clean_shared()` (proposed: Aristides, reviewed by Caspar).

## 8. Decision log (project memory)

**Rule:** every time something is changed, decided or ruled out, append one entry here in the same
session, before finishing. This applies to Aristides, Caspar, and any AI agent working on either
branch. The log is the project's memory: anyone (or any agent) reading this file must be able to
see what was decided, when, by whom, and why.

**Entry format** (newest entries at the bottom, never delete old entries; if a decision is
reversed, add a new entry that references the old one):

```
### YYYY-MM-DD · <short title>
- **Who:** Aristides / Caspar / both
- **Status:** DECIDED | PROPOSED | REVERSED (see entry ...)
- **What:** the change or decision, in one or two sentences
- **Why:** the reason
- **Affects:** files, steps (e.g. A7), or sections of this file
```

### Log

### 2026-11-13 · Tasks C1-C9 finished
- **Who:** Caspar
- **Status:** DECIDED
- **What:** Open tasks for Caspar (step 1 of project) fulfilled
- **Why:** To accelerate the progress of the project
- **Affects:** `01_eda_inspected_district_caspar.ipynb`

### 2026-11-03 · Project context file is CLAUDE.md
- **Who:** Aristides
- **Status:** DECIDED
- **What:** Team context lives in `CLAUDE.md` at the repo root, not `CONTEXT.md`.
- **Why:** Claude Code loads `CLAUDE.md` automatically, so both members' agents read it without being told.
- **Affects:** `CLAUDE.md`

### 2026-11-03 · Task 1 split by file
- **Who:** Aristides and Caspar (proposed by Claude, to confirm)
- **Status:** PROPOSED
- **What:** Aristides: `felled_trees.csv` (A1–A8). Caspar: `inspected_trees.csv` and `district_trees.csv` (C1–C9). Both: shared contract (S1), cross-review (J1), integration (J2), discussion (J3).
- **Why:** Each file feeds a different downstream task, and the files are independent apart from shared columns.
- **Affects:** `CLAUDE.md` section 5

### 2026-11-03 · Shared-column cleaning owned by Aristides
- **Who:** Aristides (proposed), Caspar to review
- **Status:** PROPOSED
- **What:** `clean_shared()` (S2) for `aspect`, `crew`, `survey_batch` and shared placeholders is written by Aristides and reviewed by Caspar.
- **Why:** Shared rules must be identical for all three files, so one owner avoids divergence.
- **Affects:** `code/src/bark/clean_shared.py`

### 2026-11-03 · Handout moved into docs/
- **Who:** Aristides
- **Status:** DECIDED
- **What:** `Miniproj2026_Handout_v1_21Oct26.md` and `.pdf` moved to `docs/handout.md` and `docs/handout.pdf`.
- **Why:** Keep the root clean and give the handout a stable path for agents.
- **Affects:** `docs/`

### 2026-11-03 · Deliverable folder is code/, managed with uv
- **Who:** Aristides
- **Status:** DECIDED
- **What:** `code/` holds `pyproject.toml`, `uv.lock`, `predict.py`, `src/bark/`, `models/`, `notebooks/`, `figures/`. Python 3.12 pinned in `code/.python-version`; `requires-python >=3.11`.
- **Why:** The handout's required call `uv run predict.py ../test/district_trees.csv ../facts.yaml` runs from inside a folder next to `test/`.
- **Affects:** `code/`, `CLAUDE.md` section 2

### 2026-11-03 · Shared column contract in schema.py
- **Who:** Aristides (step S1 draft; needs Caspar's agreement)
- **Status:** PROPOSED
- **What:** Common columns, numeric and category columns, and target/extra columns are defined in `code/src/bark/schema.py`.
- **Why:** One agreed contract for both members' code.
- **Affects:** `code/src/bark/schema.py`, step S1

### 2026-11-03 · Test data not analysed during setup
- **Who:** Aristides (via Claude during setup)
- **Status:** DECIDED
- **What:** During setup, Claude printed the header and first data row of each `test/` file to read the column names. No analysis was done on `test/`. Going forward, `test/` stays closed until the pipeline is final (section 4, rule 1).
- **Why:** The handout forbids opening `test/` before the pipeline is final. Recording it here keeps the history honest.
- **Affects:** section 4, rule 1

### 2026-11-03 · Outputs git-ignored, saved models committed
- **Who:** Aristides
- **Status:** DECIDED
- **What:** `code/felling_list.csv` and `code/check_list.csv` are in `.gitignore`. `code/models/` is committed.
- **Why:** The two CSVs are regenerated by `predict.py`. The handout requires the saved models to be handed in.
- **Affects:** `.gitignore`, `code/models/`

### 2026-11-03 · Two personal branches (aristides, caspar)
- **Who:** Aristides (proposed)
- **Status:** PROPOSED
- **What:** Two long-lived branches, one per member; PRs into `main`; reviewed by the other member.
- **Why:** Keeps each person's work separate while both work on the same repo.
- **Affects:** section 6, Branches

### 2026-11-03 · Commit attribution: no co-author lines
- **Who:** Aristides
- **Status:** DECIDED
- **What:** Commits and PR descriptions do not get `Co-Authored-By` or AI-tool attribution lines. Commits are authored by the person who makes them (`AristidesNieto` / Caspar's own git identity).
- **Why:** The team wants commit history to show the people, not the tools.
- **Affects:** section 6, Commits

### 2026-11-03 · Initial project setup committed to main
- **Who:** Aristides
- **Status:** DECIDED
- **What:** First commit with the base structure (CLAUDE.md, README, docs/, code/ skeleton, report/ placeholder, .gitignore update) pushed directly to `main`. This is the only direct commit to `main` planned; everything after goes through the personal branches.
- **Why:** The base must exist on `main` before the two personal branches are created from it.
- **Affects:** whole repo

### 2026-11-03 · Personal branches created from main
- **Who:** Aristides
- **Status:** DECIDED
- **What:** Branches `aristides` and `caspar` created from `main` and pushed to GitHub.
- **Why:** Each member works on their own branch as described in section 6.
- **Affects:** section 6, Branches

### 2026-11-03 · GitHub workflow guide added to CLAUDE.md
- **Who:** Aristides
- **Status:** DECIDED
- **What:** Section 9 explains the GitHub workflow step by step for members new to git.
- **Why:** Caspar has little experience with the GitHub workflow; the guide lets him and his agent follow the same process.
- **Affects:** section 9

### 2026-11-03 · Findings in felled_trees.csv (step A6)
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (these are facts from the data, not choices)
- **What:**
  1. Diameters in mm for crew B: 136 rows, all of crew B; crew B has no diameter below 100 cm (evidence: crosstab of `crew` vs `diameter_cm > 100`, and the biomass vs diameter scatter, two separate clouds).
  2. Height placeholder 0: 18 rows, spread over all crews (evidence: crosstab of `crew` vs `height_m == 0`).
  3. Height missing (NaN): 40 rows, spread over all crews (evidence: `isna()` by crew).
  4. Impossible diameter 1.6 cm, crew A, row T742819: biomass 85.7 kg and height 15.0 m both match a diameter of about 16 cm (probable decimal error).
  5. Single outlier check: no other diameter below 5 cm was found.
- **Why:** Needed for the cleaning rules in A7.
- **Affects:** step A6, `code/src/bark/clean_felled.py` (A7)

### 2026-11-03 · Impossible diameter estimated, not hand-fixed
- **Who:** Aristides
- **Status:** DECIDED
- **What:** A diameter that is impossible (below a plausible minimum, for example 5 cm) is treated as missing and estimated from the other measurements of the tree, the same way as missing heights. No single row is corrected by hand.
- **Why:** Hand fixes are forbidden (section 4, rule 6 and the project rules: every rule must be general and work on test/ and test_exam/). Estimating from other measurements uses the handout's instruction "write your best estimate".
- **Affects:** step A7, `clean_felled()`

### 2026-11-03 · Diameter for crew B divided by 10
- **Who:** Aristides and Claude (proposed)
- **Status:** DECIDED (confirmed by Aristides)
- **What:** Diameters of crew B are divided by 10 (mm to cm).
- **Why:** Finding 1 above. Evidence: the B-only values after dividing fall into the same cloud as the other crews.
- **Affects:** step A7, `clean_felled()`

### 2026-11-03 · Height placeholder 0 treated as missing
- **Who:** Aristides and Claude (proposed)
- **Status:** DECIDED (confirmed by Aristides)
- **What:** Height 0 is treated as missing, then estimated like the other missing heights (method to be decided, likely a regression on diameter, class material week 4).
- **Why:** Finding 2 above; a tree cannot be 0 m tall.
- **Affects:** step A7, `clean_felled()`

### 2026-11-03 · Findings: aspect spellings in felled_trees.csv (step A3)
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (fact from the data)
- **What:** The `aspect` column uses several spellings for the same directions: `S`, `South`, `s`, `SÜD` (for south). Counts before cleaning: E 190, W 105, S 92, N 50, South 40, s 36, SÜD 27.
- **Why:** Same category written in different ways is a typical field-data problem (handout, Task 1).
- **Affects:** step A3, `code/src/bark/clean_shared.py`

### 2026-11-03 · Aspect spellings mapped to N, E, S, W (shared rule)
- **Who:** Aristides (proposed), Caspar to review
- **Status:** PROPOSED
- **What:** `clean_shared()` removes spaces, uses upper case, and maps every known spelling to N, E, S or W (`ASPECT_MAP`). Unknown spellings become missing. After the mapping, `S` has 195 rows in `train/felled_trees.csv`.
- **Why:** The rule must be identical for all three files, so it belongs to the shared cleaning.
- **Affects:** `code/src/bark/clean_shared.py`, step S2

### 2026-11-03 · Impossible diameter threshold: 5 cm
- **Who:** Aristides
- **Status:** DECIDED
- **What:** Diameters below 5 cm are treated as impossible and become missing (`MIN_PLAUSIBLE_DIAMETER_CM = 5.0`). In `train/` the smallest valid diameter after the crew B fix is 12.5 cm, so 5 cm separates the impossible value (1.6 cm) from real trees with a wide margin.
- **Why:** Rule 3 of `clean_felled()`, agreed in the decision "Impossible diameter estimated, not hand-fixed".
- **Affects:** `code/src/bark/clean_felled.py`

### 2026-11-03 · Missing diameters and heights estimated with linear models on the logarithms
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** Two linear regressions on the logarithms, fitted only on rows with diameter, height and biomass observed in `train/`. Diameter model: log(diameter) from log(height) and log(biomass). Height model: log(height) from log(diameter) and log(biomass). Diameter is estimated first, because the height model uses it. R² on the fit data: about 0.97 (diameter), 0.90 (height). The 58 height values and 1 diameter value are filled this way.
- **Why:** The biomass relation is a power law (Task 2), so its logarithm is linear. Using biomass as input uses information that is observed for every felled tree. Fitting only on observed rows avoids using estimated values to fit the model.
- **Affects:** `code/src/bark/clean_felled.py` (`fit_estimators`, `estimate_missing`), notebook `01_eda_felled_aristides.ipynb`

### 2026-11-03 · Estimation lives in the module, not only in the notebook
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** `fit_estimators()` and `estimate_missing()` are in `clean_felled.py`, and the notebook calls them. The notebook and `predict.py` must use the same code.
- **Why:** `predict.py` has to apply the same fitted models to `test/` and `test_exam/`, without refitting.
- **Affects:** `code/src/bark/clean_felled.py`, notebook

### 2026-11-03 · Open items after step A7
- **Who:** Aristides
- **Status:** PROPOSED (to do next)
- **What:** (1) Save the two fitted models in `code/models/` so `predict.py` can reuse them. (2) `estimate_missing()` raises an error if a row misses both diameter and height. This did not happen in `train/`, but it could in new data; decide how to handle it. (3) Write the felled-trees part of the report (A8). (4) Caspar reviews `clean_shared()` and agrees the schema (S1).
- **Why:** Needed for `predict.py` and for the report.
- **Affects:** steps A8, S1, S2, `code/models/`

### 2026-11-03 · Estimators saved to code/models/
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** The two fitted models (diameter and height) are fitted on `train/` only and saved to `code/models/felled_estimators.joblib` by `code/src/bark/models_io.py`. Reloading gives identical estimates (checked).
- **Why:** `predict.py` must apply the same models to `test/` and `test_exam/` without refitting. The handout asks for the saved models to be handed in.
- **Affects:** `code/src/bark/models_io.py`, `code/models/`

### 2026-11-03 · Figures for the felled-trees report section
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** Four figures in `code/figures/`: `felled_histograms_clean.png`, `felled_biomass_vs_diameter_raw.png`, `felled_biomass_vs_diameter_clean.png`, `felled_height_vs_diameter_clean.png`.
- **Why:** Figures required by the report (section 2 and 3, captions with labelled axes).
- **Affects:** `code/figures/`, report sections 2 and 3

### 2026-11-03 · Report draft in Markdown until the tool is chosen
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (temporary)
- **What:** The felled-trees text for sections 2 and 3 is in `report/felled_sections_2_3_draft.md`. It will be moved to the final report tool once that is decided (section 7).
- **Why:** The report tool is still open. A Markdown draft keeps the content and the numbers reviewable now.
- **Affects:** `report/`, section 7 (open decisions)

### 2026-11-03 · Session handoff (Aristides, end of session)
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (state at the end of the session)
- **What:**
  - **Done on branch `aristides`:** A1–A8 and S2 (felled trees, aspect rule), saved estimators, figures, report draft for sections 2 and 3 (felled part). Last commit `bcaba60`, pushed.
  - **Not started:** Caspar's part (C1–C9, J1–J3) and S1 (schema agreement). Caspar has not started yet, so nothing is blocked on him for now.
  - **Open decision:** report tool (LaTeX, Typst or Word). The draft is in Markdown until then.
  - **Open technical item:** `estimate_missing()` raises an error if a row misses both diameter and height. It does not happen in `train/`. Decide the handling before the pipeline is final.
  - **Next session, suggested order:** (1) decide the report tool; (2) decide the missing-both case; (3) start `predict.py` (load `felled_estimators.joblib` and run the cleaning on any district file); (4) Caspar starts C1 on his branch.
- **Why:** So that the next session, human or agent, starts from the right place without re-reading the whole history.
- **Affects:** section 5 (status), section 7 (open decisions)

### 2026-11-24 · J1 review of Caspar's C1–C9: problems found
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (facts from `train/`)
- **What:** (1) `clean_inspected.py` / `clean_district.py` were still stubs; the functions existed only in the notebook. (2) Crew B diameters in mm also in inspected (141 rows) and district (924 rows). (3) Missed: diameters in mm in other crews (1 + 9 rows, 174–589), heights in dm (1 + 10 rows, 179–373 m), heights 1.7–4.0 m (9 district rows), diameters < 5 cm (1 + 2 rows). After /10 resp. as listed, the height/diameter ratio of each rescaled row lies in the felled range 0.6–1.3. (4) Heights were filled with `interpolate()` (row-order dependent). (5) C1 printed yes/no = 0.739 with a reversed label; sample share is 255/600 = 0.425. (6) Notebook was in the repo root and depended on Colab.
- **Why:** These would have broken Task 3 (wrong diameters as model input) and Task 5 (wrong `V`).
- **Affects:** steps C7, C8, C9, J1

### 2026-11-24 · Measurement rules moved into clean_shared()
- **Who:** Aristides (with Claude); Caspar to review
- **Status:** DECIDED (agreed by Aristides; Caspar can reopen in J1)
- **What:** `clean_shared()` = `clean_aspect()` + `clean_measurements()`. Rules: crew with median diameter > 100 → all its diameters /10; single diameter > 100 → /10; height > 60 → /10; height 0 → NaN; anything still outside [5, 100] cm or [5, 60] m → NaN. The crew rule uses the median, not the name "B", so it generalises. `clean_felled()` now just calls `clean_shared()`; its output on `train/felled_trees.csv` and the saved felled estimators are unchanged (checked). All rules are idempotent.
- **Why:** The same problems occur in all three files; one rule set avoids divergence. Supersedes the crew-B-by-name rule in "Diameter for crew B divided by 10" (same result on train).
- **Affects:** `code/src/bark/clean_shared.py`, `code/src/bark/clean_felled.py`

### 2026-11-24 · Too-small values: missing + estimate, not ×10
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (can be revisited)
- **What:** Heights below 5 m and diameters below 5 cm become NaN and are estimated, consistent with the earlier decision "Impossible diameter estimated, not hand-fixed". Note: the evidence suggests they are decimal errors (×10 would fit the ratio), so ×10 is a possible alternative.
- **Why:** Keep one consistent rule with the existing felled decision; the estimate is close anyway.
- **Affects:** `clean_measurements()` rule 5

### 2026-11-24 · Size estimator for trees without biomass
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** `code/src/bark/estimate_size.py`: log(height) ~ log(diameter) and log(diameter) ~ log(height), fitted on the 4154 `train/` rows (all three cleaned files) with both observed (R² 0.87). Both missing → train medians (29.5 cm, 26.1 m). Saved to `code/models/size_estimators.joblib`. After cleaning + estimation, `east, north, aspect, diameter_cm, height_m` have no NaN in inspected and district train files.
- **Why:** Inspected and district have no biomass, so the felled estimators cannot be used. Replaces `interpolate()`. Also settles the "missing both" case for these files (the felled estimator still raises; open).
- **Affects:** `estimate_size.py`, `models_io.py`, `code/models/`

### 2026-11-24 · clean_inspected / clean_district written into the package
- **Who:** Aristides (with Claude), on Caspar's files with Aristides' go-ahead; Caspar to review
- **Status:** DECIDED
- **What:** `clean_inspected()`: shared rules + `infested` → 1/0 (unknown → NaN), plus `sample_share()`. `clean_district()`: shared rules + `bore_dust` → "found" / "not found" / NaN (= not checked; was the string "missing"). Each file starts with "Review notes for Caspar". The notebook moved to `code/notebooks/01_eda_inspected_district_caspar.ipynb` (local paths, no Colab, review cells, C8 cell uses the package, original code kept as comments) and was re-run.
- **Why:** So `predict.py` can use them; review notes let Caspar see what changed and why.
- **Affects:** `clean_inspected.py`, `clean_district.py`, notebook, steps C8, J1

### 2026-11-24 · Still open after the review
- **Who:** Aristides
- **Status:** PROPOSED
- **What:** (1) Caspar reviews Aristides' part and these fixes (J1). (2) C9 text needs numbers, English plot labels and the evidence table before going into the report. (3) J2: one function that cleans all three files (now mostly a call to `clean_*` + `estimate_*`). (4) Felled "missing both" case. (5) Task 2 can start now.
- **Why:** Hand-off.
- **Affects:** section 5

### 2026-11-24 · PR #3 merged without Caspar's review
- **Who:** Aristides
- **Status:** DECIDED
- **What:** PR #3 (J1 review fixes) was merged into `main` by Aristides directly, without waiting for Caspar's review, so Tasks 2–5 can start. Caspar should still read the changes (review notes in `clean_inspected.py`, `clean_district.py`, the notebook and the log entries above) and can reopen any rule.
- **Why:** Unblock the next tasks. Deviation from section 6 (other member reviews before merge), recorded here.
- **Affects:** section 6, J1

### 2026-11-24 · Tasks 2–5 split
- **Who:** Aristides (proposed, with Claude); Caspar to confirm
- **Status:** PROPOSED
- **What:** Same rule as Task 1, each continues with the data they cleaned: Aristides Task 2 (A9–A15) and Task 5 (A16–A21); Caspar Task 3 (C10–C16) and Task 4 (C17–C19); both J4–J7. Interfaces between modules fixed in section 5b so both can work in parallel.
- **Why:** Task 2 uses felled data (Aristides' Task 1 part), Task 3 uses inspected data (Caspar's part); Task 4 follows from `p_model`, Task 5 from `V`. Balanced load, and Task 2/3 can run at the same time.
- **Affects:** section 5b

### 2026-11-24 · Deadline and timeline
- **Who:** Aristides (proposed); Caspar to confirm
- **Status:** PROPOSED
- **What:** Presentation and submission: **Wednesday 2026-12-16**. Team goal: finish about one week earlier (**2026-12-09**), the last week only for oral preparation. Timeline: by 12-01 Task 2 + Task 3 done, Task 1 leftovers (S1, J1, J2, J3) closed; by 12-04 Task 4 + Task 5 + `predict.py` (J4) run end to end on `train/`; by 12-08 cross-review (J5), `test/` comparison (J6), report draft (J7); 12-09 final PDF; 12-09 to 12-16 oral prep (each explains the whole pipeline).
- **Why:** 31 steps left in about 15 days; Task 1 took three weeks, so the pace must about double, with Tasks 2 and 3 in parallel.
- **Affects:** sections 5, 5b

### 2026-11-30 · Task 1 audit: every column of train/ checked
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (facts from `train/`)
- **What:** All columns of the three raw files re-checked against the handout's list of typical problems. Problems found are exactly the ones already handled (aspect spellings; diameters in mm for a whole crew and for single rows; heights in dm; height 0 placeholder; heights < 5 m and diameters < 5 cm; empty heights; `infested`/`bore_dust` labels). **No problem** in: `tree_id` (all 7 characters, no duplicate within or across files), duplicate rows (none, also not when `tree_id` is ignored), `crew` (A–D), `survey_batch` (1–4, evenly spread over crews), `east`/`north` (all in one 2.5 × 2.5 km square, no two trees on the same point), `altitude_m` (905–1451 m), `spruce_share` (35–100 in steps of 5), `water_deficit_mm` (67–156). Spatial check: each site value against the median of its 10 nearest trees; largest gaps (altitude 38 m, water deficit 40 mm) are on a sharp, smooth natural gradient, not single wrong rows, and the mean gap is the same for every crew and batch (no crew or batch with shifted coordinates). After cleaning, the height–diameter and biomass–diameter residuals have the same mean for every crew and batch (no hidden unit problem left).
- **Why:** Handout Task 1: "check every column of every file" and show evidence; the report must also say which problems were looked for and not found.
- **Affects:** report section 3, step J1

### 2026-11-30 · crew and survey_batch normalised in clean_shared()
- **Who:** Aristides (with Claude); Caspar to review (J1)
- **Status:** DECIDED
- **What:** New `clean_categories()` in `clean_shared.py`, run first: `crew` → strip + upper case; `survey_batch` → number (non-numbers NaN). No change on `train/` (checked: cleaned output identical).
- **Why:** The crew-median unit rule groups by `crew`; a spelling like `" b"` in a new file would otherwise form its own crew and escape the mm fix. CLAUDE.md S2 already listed crew and survey_batch as part of the shared cleaning.
- **Affects:** `code/src/bark/clean_shared.py`

### 2026-11-30 · Safety net for aspect, site columns and coordinates
- **Who:** Aristides (with Claude); Caspar to review (J1)
- **Status:** DECIDED
- **What:** `fill_site()` in `estimate_size.py`: any NaN left in `aspect` gets the train mode (S); any NaN in `east`, `north`, `altitude_m`, `spruce_share`, `water_deficit_mm` gets the train median. Values are stored in `size_estimators.joblib` (key `site_fallback`). On `train/` nothing is filled (no NaN there).
- **Why:** Handout: every cell of `felling_list.csv` must hold a value, and Task 3 cannot predict with NaN inputs. An unknown aspect spelling in `test/` would otherwise end as NaN. The handout says no rules are needed for problems `train/` does not show, so this is only a fallback, not a repair rule; a median is a weak estimate, which is acceptable for a case we have not seen.
- **Affects:** `code/src/bark/estimate_size.py`, `code/models/size_estimators.joblib`

### 2026-11-30 · J2: prepare.py, one entry point per file; no cleaned CSV files
- **Who:** Aristides (with Claude); Caspar to review
- **Status:** DECIDED
- **What:** `bark/prepare.py`: `prepare_felled(raw, felled_models)`, `prepare_inspected(raw, size_models)`, `prepare_district(raw, size_models)` run cleaning + estimation + safety net and then `check_complete()`, which raises if a model input is still missing. Cleaned data are **not** saved as CSV: notebooks, Tasks 2–5 and `predict.py` call these functions on the raw file. On `train/`: felled 540, inspected 600, district 3667 rows; only `bore_dust` has NaN (3338 = not checked, on purpose). `infested` keeps NaN for unknown labels; Task 3 drops those rows when fitting.
- **Why:** `predict.py` must apply the same cleaning to `test/` and `test_exam/`; a saved cleaned CSV would be a second copy that can get out of date. Answers Caspar's question (2026-11-30) on where the cleaned data are.
- **Affects:** `code/src/bark/prepare.py`, step J2, Tasks 2–5 (start from `prepare_*`)

### 2026-11-30 · fit_models.py: the code that fits the saved models
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** `code/fit_models.py` (`uv run fit_models.py ../train`) refits and saves `felled_estimators.joblib` and `size_estimators.joblib` from `train/`. Refitting gives identical coefficients and medians to the files saved on 2026-11-03 / 2026-11-24 (checked). Tasks 2 and 3 add their model fits to this script.
- **Why:** Handout deliverable: "the code that fits your models, your saved models". Until now the size estimators were saved from an interactive session and no file in the repo recreated them.
- **Affects:** `code/fit_models.py`, `code/models/`, steps A14, C15

### 2026-11-30 · Felled "missing both" case: keep the error
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (closes the open item of 2026-11-03)
- **What:** `estimate_missing()` still raises if a felled tree misses both diameter and height.
- **Why:** Felled trees are only used to fit models on `train/`, never processed by `predict.py`, and `train/` has no such row. A loud error is safer than a silent guess in training data. District and inspected trees use `estimate_size()`, which handles the case with train medians.
- **Affects:** `code/src/bark/clean_felled.py`

### 2026-11-30 · Task 1 status after the audit
- **Who:** Aristides (with Claude)
- **Status:** PROPOSED (to do)
- **What:** Code side of Task 1 is complete (J2 done). Still open: **S1** Caspar agrees `schema.py`; **J1** Caspar reviews Aristides' part and the 2026-11-30 changes; **J3** each member's 2–3 sentence discussion; **C9** inspected/district report text needs numbers, English plot labels and the evidence table; report section 3 needs a "checked, no problem found" line for the site columns, coordinates and duplicates (audit entry above). None of these blocks Tasks 2 and 3.
- **Why:** Hand-off.
- **Affects:** section 5

### 2026-11-30 · C9 written: inspected/district report sections 2 and 3
- **Who:** Aristides (with Claude), from Caspar's EDA notebook and the J1 review
- **Status:** DECIDED
- **What:** `report/inspected_district_sections_2_3_draft.md` with numbers, evidence table (8 problems) and a "checked, no problem found" list. Five figures with English labels: `inspected_district_diameter_by_crew_raw.png`, `inspected_map_infested.png`, `inspected_correlation.png`, `inspected_properties_by_infested.png`, `inspected_district_histograms_clean.png`, made by `code/notebooks/01_c9_figures.py` from `bark.prepare`. Key numbers: sample share 255/600 = 0.425; infested share by diameter quartile 0.24 → 0.61; north aspect 0.13 infested vs 0.41–0.55 elsewhere; corr(diameter, height) = 0.93. The notebook claim "higher spruce share → more infested" is not supported (means 72.8 vs 72.6 %, r = 0.01) and is corrected in the text. Felled draft problem 1 updated to the crew-median rule.
- **Why:** C9 needed numbers, English plots and the evidence table before going into the report (log 2026-11-24).
- **Affects:** `report/`, `code/figures/`, `code/notebooks/01_c9_figures.py`, step C9

### 2026-11-30 · Task 1 declared complete
- **Who:** Aristides
- **Status:** DECIDED
- **What:** Task 1 is closed so the team can start Tasks 2 and 3. S1 (schema) and J1 (Caspar → Aristides review) are closed without a separate approval step; Caspar gets a written summary of all changes and can still reopen any rule. J3 (each member's 2–3 sentence discussion) moves to report assembly (J7). Supersedes the "Still open" items of the entries "Task 1 status after the audit" (2026-11-30) and "Still open after the review" (2026-11-24).
- **Why:** Deadline (Task 2 + 3 due 2026-12-01); the code side and the report text of Task 1 are done and verified on `train/`.
- **Affects:** section 5 (S1, J1, J3, C9), section 8

### 2026-11-30 · Task 2 (A9–A14): biomass model chosen and saved
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** Notebook `code/notebooks/02_biomass_aristides.ipynb`, module `bark/biomass.py`, model `code/models/biomass_model.joblib` (fitted by `fit_models.py`). **Chosen model: log(biomass) = −4.716 + 2.036 log(d) + 1.086 log(h) + 0.000230 altitude_m**, predictions back-transformed with `exp`. 5-fold CV RMSE (KFold, shuffle, `random_state=42`): baseline (mean) 350.8 kg; raw linear 114.7; log linear 69.8; log + altitude 69.1; random forest (500 trees, `min_samples_leaf=3`) 74.2. Figures: `biomass_residuals_raw_vs_log.png`, `biomass_log_residuals_vs_columns.png`, `biomass_extrapolation_range.png`, `biomass_rf_vs_powerlaw_district.png`. On `train/` district: biomass 30–5729 kg (median 425), V = biomass × `price_per_kg`.
- **Why:** (1) Raw model residuals are U-shaped, it predicts negative biomass for small trees; log residuals are flat → power law. (2) Log residuals correlate 0.22 with altitude (no pattern with aspect, crew, other site columns, coordinates); adding altitude wins in 74 % of 50 paired folds (10 × 5-fold), +2.3 % biomass per 100 m; district altitude range = felled range, so no extrapolation in that term. Water deficit gives half the gain and adds nothing on top of altitude; spruce share and aspect make it worse. (3) 425 district trees (11.6 %) are outside the felled size range, 422 of them thicker than the largest felled tree (47.7 cm, district up to 79.7 cm). The random forest stays flat at about 1400 kg there (median gap to the power law 601 kg), while the power law grows like d²·h (stem volume). Inside the range both agree (median gap 13 kg). We trust the power law for extrapolation; the RF is also worse in CV.
- **Affects:** `code/src/bark/biomass.py`, `code/models/`, `code/fit_models.py`, steps A9–A14, Task 5 (uses V)

### 2026-11-30 · Biomass model fitted only on measured felled trees
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** Task 2 models use the 481 felled trees with diameter and height both measured, not the 59 whose diameter/height were estimated in Task 1.
- **Why:** Those values were estimated from `biomass_kg` itself (`estimate_missing`), so using them would put the target into the inputs and make the CV error too optimistic.
- **Affects:** `bark/biomass.py` (`observed_rows`), notebook 02

### 2026-11-30 · nbformat and nbclient as dev dependencies
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** `uv add --dev nbformat nbclient` so notebooks can be built and executed from the command line. Dev group only; `predict.py` does not need them.
- **Why:** Reproducible notebook outputs.
- **Affects:** `code/pyproject.toml`, `code/uv.lock`

### 2026-11-30 · A15: report section 4 drafted
- **Who:** Aristides (with Claude)
- **Status:** DECIDED
- **What:** `report/section_4_biomass_draft.md`: data used, raw vs log, site properties, CV table (Table 2), extrapolation, RF vs power law, chosen formula, V summary, discussion. Figures 10–11 proposed for the report, 12–13 optional (page limit). New number: the 425 district trees outside the felled size range hold 38.7 % of the total V (CHF 494,381 on `train/`).
- **Why:** Report section 4 deliverable of Task 2.
- **Affects:** `report/`, step A15

### 2026-11-30 · Two report versions: internal (full) and submission (8 pages)
- **Who:** Aristides (proposed by Aristides, set up with Claude); Caspar to follow
- **Status:** DECIDED
- **What:** `report/internal/` holds the full report: every number, figure, decision with reason, rejected alternatives and doubts, no page limit, Markdown. `report/submission/` holds the submitted report (≤ 8 pages + appendix), built from `internal/` by cutting only. The three existing drafts moved to `report/internal/` (figure paths updated). `report/README.md` describes the workflow and the file per section.
- **Why:** The 8-page limit is already nearly used by sections 2–4 (about 3,460 words, 13 figures), but both members need the full context for the oral. One full version keeps the knowledge; the submitted version is a cut of it, so no number exists only in the short version.
- **Affects:** `report/`, section 2 (layout), section 7, steps A15, C16, C19, A21, J7

### 2026-11-30 · Step cards in report/internal/steps.md
- **Who:** Aristides and Caspar (idea), set up by Aristides with Claude
- **Status:** REVERSED (see entry "Step descriptions live in CLAUDE.md, not in steps.md")
- **What:** Besides the topic-ordered report sections, `report/internal/steps.md` has one short card per step ID (what, where, key result, pointer to the full explanation). Cards written for all finished steps (S1–S2, A1–A15, C1–C9, J1–J3). Rule: when a step is finished, its owner adds the card.
- **Why:** The team wanted a description of each step (A7, A8, …). The report sections explain topics, not steps; the cards give the step view without repeating the explanations.
- **Affects:** `report/internal/steps.md`, `report/README.md`, all steps

### 2026-11-30 · Step descriptions live in CLAUDE.md, not in steps.md
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (REVERSES "Step cards in report/internal/steps.md", 2026-11-30)
- **What:** `report/internal/steps.md` is deleted. Each finished step in sections 5 and 5b now has a `→ Done:` note under its checkbox (what, where, key result, pointer to the log entry with the reason).
- **Why:** A separate file spread the same information over four places (task list, log, steps file, report drafts), so a changed number would have to be fixed in several files. Now: `CLAUDE.md` = what to do, what was done and why (one place); `report/internal/` = only the report text.
- **Affects:** `CLAUDE.md` sections 5 and 5b, `report/README.md`

### 2026-12-01 · Task 3 (C10–C15): code written ahead, walk-through afterwards
- **Who:** Caspar (decision); code written by Claude for Caspar
- **Status:** DECIDED
- **What:** Because of other deadlines, Claude wrote the Task 3 code, notebook and report draft first, so Aristides can continue (Task 4/5, `predict.py`). Caspar goes through every step with Claude afterwards and writes the C16 discussion himself.
- **Why:** Keep the timeline (Task 3 due 2026-12-01) without Caspar losing the understanding needed for the oral.
- **Affects:** steps C10–C16, J5

### 2026-12-01 · Task 3 model chosen: logistic regression + kNN neighbour share (k = 15)
- **Who:** Caspar (with Claude)
- **Status:** DECIDED
- **What:** `bark/infestation.py`, notebook `code/notebooks/03_infestation_caspar.ipynb`, model `code/models/infestation_model.joblib` (fitted by `fit_models.py`). Features: diameter, height, altitude, spruce share, water deficit (standardized), aspect (one-hot, ref. E), plus the share of infested among the 15 nearest inspected trees (standardized). 5-fold stratified CV, `random_state=42`, mean log-loss over folds: baseline 0.682, logistic 0.639, kNN (k = 30) 0.583, **logistic + kNN 0.532**; AUC 0.500 / 0.666 / 0.763 / **0.801**. All three calibrated within ±0.1 per bin.
- **Why:** (1) Lowest log-loss and highest AUC, and calibrated (handout: Task 4 needs calibrated p). (2) k for kNN alone (30) and for the feature (15) each chosen by lowest mean CV log-loss, as the handout asks. (3) Leakage: the feature for inspected trees is out-of-fold (`cross_val_predict` inside `KNNShare.fit_transform`); because it sits in the pipeline, the outer CV recomputes it per fold. (4) The bundle stores the 600 neighbours (inside the fitted `KNNShare`) and the sample share 0.425, so `predict.py` needs only the district file and `facts.yaml`. (5) Logistic output is never 0 or 1 (C17 question).
- **Affects:** `code/src/bark/infestation.py`, `code/src/bark/models_io.py` (`INFESTATION_MODEL_PATH`), `code/fit_models.py`, `code/models/`, figures `infestation_*.png`, `report/internal/section_5_infestation_draft.md`, Task 4 (uses `p_model`, `sample_share`)

### 2026-12-01 · Other saved models not re-committed after fit_models.py
- **Who:** Caspar (with Claude)
- **Status:** DECIDED
- **What:** Running `fit_models.py` rewrites all four model files. The three existing ones (felled, size, biomass) give identical coefficients and predictions to the committed files, but different bytes, so they were restored from git and only `infestation_model.joblib` is committed.
- **Why:** Keep the commit limited to Task 3; no change in content.
- **Affects:** `code/models/`

### 2026-12-02 · Pipeline finished first, walk-through together afterwards
- **Who:** Aristides and Caspar (agreed between them); code written by Claude with Aristides
- **Status:** DECIDED
- **What:** To gain time for the oral, Claude writes the remaining code (C17–C18, A16–A21, J4) and report drafts with Aristides, who makes the decisions; Aristides and Caspar then go through the whole pipeline together. Caspar's personal discussions (C16, C19 discussion, J3) are left as drafts marked "Caspar: rewrite in your own words". Before `test/` is run (J6) the pipeline is declared frozen in this log; any change after that is logged as a bug fix, not tuning.
- **Why:** Deadline 2026-12-16; the team prefers a finished pipeline early and a joint walk-through, so both can explain every task in the oral. Recorded honestly for report section 10 (AI use).
- **Affects:** steps C17–C19, A16–A21, J4–J7; report section 10

### 2026-12-02 · Report tool: LaTeX
- **Who:** Aristides
- **Status:** DECIDED (closes the open decision in section 7)
- **What:** The submitted 8-page report is written in LaTeX in `report/submission/`. `report/internal/` stays Markdown.
- **Why:** Many formulas (Bayes, felling rule, expected loss); LaTeX handles them best.
- **Affects:** `report/submission/`, section 7, step J7

### 2026-12-02 · Felling rule when more than K trees qualify
- **Who:** Aristides (with Claude)
- **Status:** DECIDED (settles the "to confirm" in A16)
- **What:** If more than K trees satisfy p·(L·V + S) > F, fell the K with the largest expected net saving p·(L·V + S) − F. If fewer qualify, fell only those (no filling up to K).
- **Why:** Stated in the handout ("The felling rule", line 135). A tree with negative net saving loses money on average.
- **Affects:** `bark/decide.py`, step A16

### 2026-12-02 · Task 4 (C17–C18): Bayes correction in bark/bayes.py
- **Who:** Claude with Aristides (Caspar's step, by the agreement above); Caspar reviews
- **Status:** DECIDED
- **What:** `compute_p_prior(p_model, sample_share, district_share)` implements handout steps a–c; `compute_p(p_prior, bore_dust, sensitivity, specificity)` updates with the bore-dust likelihoods, NaN = not checked keeps p_prior; `bayes_dust()` does one result type and is reused for the C19 tree diagram. Inputs outside [0, 1] and unknown bore-dust labels raise an error. Results on `train/` district: p_model mean 0.328 → p_prior mean 0.0835 (≈ district share 0.085, a consistency check of the Task 3 calibration); found (58): 0.135 → 0.392; not found (271): 0.085 → 0.036. At p_prior = 0.085, dust found → 0.34, no dust → 0.034.
- **Why:** Handout Task 4. No clipping of p_model: the logistic model cannot output exactly 0 or 1, so the 0/1 trap of the handout question does not occur; it is documented in the module docstring.
- **Affects:** `code/src/bark/bayes.py`, steps C17, C18, C19

### 2026-12-02 · Task 5 (A16–A17): felling rule and expected-loss table in bark/decide.py
- **Who:** Claude with Aristides
- **Status:** DECIDED
- **What:** `decide_fell()` (rule p·(L·V+S) > F, at most K by largest net saving, stable sort for ties), `expected_loss_table()` (4 boxes + total, as in the handout), `decision_summary()`. Two totals reported: (a) net saving = Σ over felled of p·(L·V+S) − F; (b) expected loss of the plan = table total; (a) = loss without felling − (b). On `train/` district: 219 trees qualify and are felled (K = 335 not binding); net saving CHF 13,194; loss of the plan CHF 75,508; loss without felling CHF 88,702. "Leave, infested" holds 75.3 % of the loss (220.7 expected infested trees left standing, each below its break-even probability). Felled trees: p 0.115–0.835, median V 306 vs 85 for all trees; 32 have dust found, 6 no dust (valuable trees), 181 unchecked.
- **Why:** Handout Task 5. (a) alone would make a worse district look like good news in the what-if (A18); (b) shows the remaining risk.
- **Affects:** `code/src/bark/decide.py`, steps A16, A17, A18

### 2026-12-02 · Task 5 (A18–A19): what-if and value of a bore-dust check
- **Who:** Claude with Aristides
- **Status:** DECIDED
- **What:** `check_values()` (value = min(F, p·C) − [Pr(found)·min(F, p_found·C) + Pr(no)·min(F, p_no·C)], C = L·V + S, already-checked trees NaN, K ignored), `check_list()` (top M, stable sort), `compare_lists()` in `bark/decide.py`. Results on `train/` district (base: 219 felled, saving 13,194, plan loss 75,508):
  - **district_share × 2:** 516 qualify, K = 335 binds (181 qualifying trees left, net saving ≤ CHF 25.4, cut-off 25.46); 116 join, 0 leave; net saving 32,423; plan loss 123,091; loss without felling 155,514.
  - **F × 1.5:** 107 felled; 0 join, 112 leave; net saving 6,654; plan loss 82,048; loss without felling unchanged (88,702, F does not enter it).
  - **Check list:** 1,465 of 3,338 unchecked trees have a value > 0; top M = 60 values CHF 40.9 → 29.2 (sum 1,925); all have p close to their break-even probability (median gap 0.012), median V 285; 30 of the 60 are felled in the current list.
- **Why:** Handout Task 5. A check is only worth something if one of its results flips the decision, which happens near the break-even probability and more for valuable trees (larger stake).
- **Affects:** `code/src/bark/decide.py`, steps A18, A19, C19 (tree diagram uses the first tree of the check list)

### 2026-12-02 · predict.py: never drop rows, stop on missing values
- **Who:** Aristides (decision), code by Claude
- **Status:** DECIDED
- **What:** `predict.py` (J4) keeps every input row, also duplicated `tree_id`s (only a warning). If any cell of `felling_list.csv` is still empty, or the row count differs from the input, it stops with an error instead of writing the file. Output goes to the `code/` folder (next to the script), whatever the working directory. Floats written with pandas' default full precision.
- **Why:** The office needs one row per district tree; the cleaning already fills every value with a best estimate (Task 1), so an empty cell means a new kind of problem, and a clear error is better than a list filled with wrong values.
- **Affects:** `code/predict.py`, step J4

### 2026-12-02 · Notebook 05 and figures for Tasks 4–5
- **Who:** Claude with Aristides
- **Status:** DECIDED
- **What:** `code/notebooks/05_decision_aristides.ipynb` (built and executed from the command line) runs `predict.run()` on the `train/` district, so its numbers are exactly those of `predict.py`; it holds A16–A19 tables, A20 map and the C19 tree diagram. Figures: `decision_p_vs_V.png` (trees in the (V, p) plane with the break-even curve), `decision_check_value.png` (check value against p − break-even, coloured by V), `decision_map.png`, `bayes_tree_diagram.png`. C19 tree: first tree of the check list (T429946).
- **Why:** Report sections 6 and 7 need these tables and figures; the handout asks for the tree diagram of a check-list tree and one map.
- **Affects:** `code/notebooks/`, `code/figures/`, steps A16–A20, C19

### 2026-12-02 · Report sections 6 and 7 drafted
- **Who:** Claude with Aristides
- **Status:** DECIDED
- **What:** `report/internal/section_6_bayes_draft.md` (Task 4) and `section_7_decision_draft.md` (Task 5, A21). Each ends with a discussion draft marked for its owner to rewrite (Caspar: section 6; Aristides: section 7). New argument in section 7: with district_share × 2 the 181 trees left out by K still have a positive net saving, so the office should look for more felling capacity in that case; in the base case the checks matter more than capacity (K not binding).
- **Why:** Report deliverables of Tasks 4 and 5.
- **Affects:** `report/internal/`, `report/README.md`, steps A21, C19

### 2026-12-03 · Technical review before the J5 walk-through (no test/ opened)
- **Who:** Claude with Aristides
- **Status:** DECIDED (facts; nothing changed in the code)
- **What:** (1) `fit_models.py` refit from scratch: biomass and V identical; p_model / p_prior / p differ by at most 1.4e-15 (floating-point noise, the committed infestation model was fitted on Caspar's machine); `fell` and the check list identical. Two refits on the same machine are byte-identical. Committed models kept. (2) `predict.py` on a copy of the `train/` district with injected problems (unknown aspect "nord", diameter and height both missing, bore_dust " FOUND ", crew " b", height 0, diameter 412 mm, missing altitude): runs, 3,667 rows, no empty cell; each value repaired or estimated. (3) Known weakness found: the crew-median rule divides **every** diameter of a crew in mm by 10, so a single row already in cm inside such a crew would become 10× too small (57.4 → 5.74 cm in the test). `train/` has no such row (crew B is all > 100), so per the handout no rule is added; listed for report section 9 and the J5 review. Unknown aspect spellings fall back to the train mode (S), not to the meaning of the word.
- **Why:** Check reproducibility and robustness before the pipeline is frozen.
- **Affects:** report section 9 (limitations), step J5

### 2026-12-03 · Crew-level mm rule removed; one row rule for diameters in mm
- **Who:** Aristides (decision), code by Claude
- **Status:** DECIDED (REVERSES the crew-median part of "Measurement rules moved into clean_shared()", 2026-11-24; the weakness was found in "Technical review before the J5 walk-through", 2026-12-03)
- **What:** `clean_measurements()` no longer divides a whole crew by 10 when its median diameter is above 100. Only the row rule stays: any diameter above 100 cm → ÷ 10. Rules renumbered 1–4 (diameter mm, height dm, height 0, implausible → NaN). Checked: cleaned felled, inspected and district `train/` data are identical (`assert_frame_equal`), `predict.py` output is byte-identical, so the saved models are unchanged (same inputs). The injected test case (a cm row inside a mm crew, 57.4 cm) now stays 57.4 instead of 5.74.
- **Why:** The thinnest real tree in `train/` is 12.4 cm, so a diameter in mm is always > 100 and the row rule already catches every crew B value (124–784). The crew rule added nothing on `train/` and only a risk on new data (a row already in cm inside a mm crew would become 10× too small). Simpler to explain in the oral. Remaining unhandled case: a tree under 10 cm measured in mm (never seen; would stay as e.g. 95 cm).
- **Affects:** `code/src/bark/clean_shared.py`, review notes in `clean_inspected.py` and `clean_district.py`, `report/internal/felled_sections_2_3_draft.md` (problem 1), `report/internal/inspected_district_sections_2_3_draft.md` (table row 1), CLAUDE.md S2 note

### 2026-12-03 · PR #8 merged without Caspar's review
- **Who:** Aristides
- **Status:** DECIDED
- **What:** PR #8 (Tasks 4–5, `predict.py`, notebook 05, report sections 6–7 drafts, crew-rule removal) is merged into `main` by Aristides without waiting for Caspar's review. Caspar reviews the merged code in the J5 walk-through and can reopen anything; the pipeline is NOT frozen yet and `test/` is still closed.
- **Why:** Same reason as PR #3 (2026-11-24): keep `main` up to date so Caspar starts from the finished pipeline. Deviation from section 6 (review before merge), recorded here.
- **Affects:** section 6, steps J5, J6

### 2026-12-03 · Report sections 9 and 10 drafted
- **Who:** Claude with Aristides
- **Status:** PROPOSED (both members review)
- **What:** `report/internal/section_9_limitations_draft.md`: 8 limits (extrapolated V of the large trees, fixed bore-dust likelihoods, 600-tree calibration, random-selection assumption of Task 4 step 1, estimated inputs, cleaning gaps, constant costs and independent decisions, `test/` point to complete after J6) and 5 next checks. `section_10_ai_use_draft.md`: tools, table of what Claude did vs what the team decided per task, how the AI work was checked; Caspar adds his own tools and both rewrite the closing paragraph.
- **Why:** Report sections 9 and 10 (part of J7); neither depends on `test/` except point 8.
- **Affects:** `report/internal/`, `report/README.md`, step J7

### 2026-12-09 · Deadline corrected: submission Saturday 2026-12-12
- **Who:** Aristides
- **Status:** DECIDED (corrects "Deadline and timeline", 2026-11-24)
- **What:** Code + PDF report are handed in on **Saturday 2026-12-12**; the oral exam stays on **Wednesday 2026-12-16**. Plan: 12-09 J6 preparation (train side, clean clone); 12-10 freeze + `test/` run + section 8; 12-10/11 report in LaTeX; 12-12 hand-in; 12-13 to 12-16 oral prep.
- **Why:** Submission date confirmed by Aristides; the 2026-11-24 entry assumed submission on the day of the oral.
- **Affects:** section 5b timeline, J6, J7

### 2026-12-09 · J6 part A: train side of the test/ vs train/ table (test/ still closed)
- **Who:** Claude with Aristides
- **Status:** DECIDED
- **What:** `bark/evaluation.py` + `code/evaluate.py` (`uv run evaluate.py ../train`; `--test ../test` only after the freeze). Chosen models only, same constructors as `fit_models.py`. Biomass: `RepeatedKFold(5, 10 repeats, random_state=42)` on the 481 measured felled trees. Infestation: `RepeatedStratifiedKFold(5, 10, 42)` on the 600 inspected trees (stratified, the repeated version of the Task 3 splitter, so it is comparable to C13). Mean ± SD (ddof=1) over 50 folds: **biomass RMSE 69.47 ± 10.01 kg; AUC 0.801 ± 0.036; log-loss 0.537 ± 0.042**. Repeat 1 alone reproduces A11 (69.12 kg) and C13 (log-loss 0.5325). Per-repeat means vary only 69.0–69.8 kg, 0.793–0.812, 0.522–0.548; single folds 51–86 kg, 0.70–0.87, 0.46–0.67. Output in `code/results/` (committed: evidence for section 8, not regenerated by `predict.py`). Two runs byte-identical. Clean clone (`git clone` + `uv sync` + `predict.py` on `train/`) gives outputs byte-identical to the local ones. Test side (`test_biomass_rmse`, `test_infestation_metrics`) written but not run; the test RMSE uses measured felled trees only, like the train CV.
- **Why:** Handout "Compare test/ with train/": the SD over 50 folds is the yardstick for whether a test value is surprising. Doing this before opening `test/` keeps it independent of the test data. Caspar is asked before the freeze whether he wants to change anything in the models.
- **Affects:** `code/src/bark/evaluation.py`, `code/evaluate.py`, `code/results/`, step J6, report section 8

### 2026-12-10 · Pre-freeze review: too-small values stay "missing → estimate" (× 10 rejected)
- **Who:** Aristides and Caspar (decision), review and simulation by Claude
- **Status:** DECIDED (confirms rule 4 of `clean_measurements()`; settles the open note in "Too-small values: missing + estimate, not ×10", 2026-11-24)
- **What:** Review of the whole pipeline (`predict.py`, cleaning, estimation, Bayes, decision) before the freeze: no bug, no required change. One optional change examined: heights < 5 m and diameters < 5 cm look like decimal errors (× 10 fits the tree's other size in all 13 `train/` rows: felled 1, inspected 1, district 11). Simulated in memory with a × 10 rule, refitting the same models (`code/notebooks/pre_freeze_x10_check.py`; nothing in `models/` written): biomass formula −4.716 + 2.036 log d + 1.086 log h → −4.692 + 2.041 log d + 1.074 log h (481 → 482 felled trees); **0 trees change `fell`** (219 both); check list **same 60 trees**, same first 10, 19 change place; net saving 13,194 → 13,172; plan loss 75,508 → 75,515; 10 × 5-fold CV biomass RMSE 69.47 ± 10.01 → 68.99 ± 12.21 kg, AUC 0.8008 and log-loss 0.5371 unchanged; on the 11 district trees V moves by at most CHF 36 (T110772 683 → 648), none felled in either version; all other trees ≤ CHF 3.5 in V and ≤ 0.0012 in p. **Decision: keep the current rule.**
  Smaller edge cases checked, no change (handout: no rule for problems `train/` does not show): (1) a placeholder like 999 in the diameter would become 99.9 cm through the mm rule; (2) an unknown `bore_dust` spelling becomes NaN = not checked (keeps `p_prior`, can enter the check list); an unknown `infested` label only drops that tree from fitting; (3) an unknown aspect spelling falls back to the train mode S (already logged 2026-12-03); (4) a missing site value in `test/` felled trees would stop `evaluate.py` with an error (`predict.py` fills site values with the train median), to be fixed as a bug if it happens. Also confirmed: formulas match the handout, outputs reproducible, no rows dropped, every parameter read from `facts.yaml`, `caspar` and `aristides` branches have identical content.
- **Why:** × 10 changes no decision and no CV number beyond noise, so the simpler, consistent rule ("impossible → missing → estimate from the other size") is kept. Cost, stated in report section 9: on `test_exam/` these rows (about 0.3 % of trees) get an estimate within about 0–20 % instead of the probably exact value, which may matter for the lecturers' check "which data problems your script repairs".
- **Affects:** `code/src/bark/clean_shared.py` (unchanged), `code/notebooks/pre_freeze_x10_check.py`, `report/internal/inspected_district_sections_2_3_draft.md` (section 3), `report/internal/section_9_limitations_draft.md` (point 6), step J5

### 2026-12-10 18:30 CET · PIPELINE FROZEN
- **Who:** Aristides and Caspar (agreed together)
- **Status:** DECIDED
- **What:** The pipeline is final. Frozen state = the commit that adds this entry; its `code/src/`, `code/models/`, `code/predict.py`, `code/fit_models.py`, `code/evaluate.py` are identical to commit `2887d99` (no code or model change since `1092522`, 2026-12-09). Saved models: `felled_estimators.joblib`, `size_estimators.joblib`, `biomass_model.joblib` (power law + altitude), `infestation_model.joblib` (logistic regression + kNN share k = 15, sample share 0.425). Next: `test/` is opened once (`uv run evaluate.py ../train --test ../test`, `uv run predict.py ../test/district_trees.csv ../facts.yaml`). From here on, models are not changed or refitted; any later code change is a bug fix (the script crashes or writes a wrong value), logged as such with its reason, never tuning to `test/`.
- **Why:** Handout: "Do not open `test/` until your pipeline is final … Do not change or refit your models afterwards."
- **Affects:** all of `code/`, steps J6, J7, report section 8

### 2026-12-10 · J6: test/ opened once, frozen pipeline (commit fe73c6b) — results
- **Who:** Aristides and Caspar (ran both commands themselves); checks by Claude
- **Status:** DECIDED (facts; no code or model changed, no bug found)
- **What:** (1) `uv run evaluate.py ../train --test ../test` (table saved in `code/results/comparison_table.csv`, unrounded):

    | Number | train/: mean ± SD (50 folds) | test/ | Distance in SD |
    |---|---|---|---|
    | Biomass RMSE | 69.47 ± 10.01 kg | 76.17 kg (155 measured felled trees) | +0.67 |
    | AUC | 0.8008 ± 0.0364 | 0.8205 (200 inspected trees) | +0.54 |
    | Log-loss | 0.5371 ± 0.0416 | 0.5117 | −0.61 |

  All three within 1 SD; `test/` inspected infested share 0.425 = train (same sampling design, so the Task 4 step 1 correction applies unchanged).
  (2) `uv run predict.py ../test/district_trees.csv ../facts.yaml`: ran without error or warning; 3,666 rows = input, 0 empty cells, 0 duplicate `tree_id`; bore_dust found 50 / not found 237 / empty 3,379. Recomputed from the CSV alone: `p_prior` and `p` match exactly (max diff 0.0), `fell` = rule (199 qualify, K = 335 not binding). Results (train/ district in brackets): **199 felled** (219); net saving **CHF 11,504** (13,194); plan loss **CHF 74,325** (75,508); loss without felling 85,829 (88,702); "Leave, infested" 77.2 % of the loss (75.3 %); mean p_model 0.325 (0.328), mean p_prior 0.0819 (0.0835; district share 0.085); total V CHF 494,666 (494,381); 425 trees thicker than 47.7 cm (425); check list 60 trees, values CHF 38.04 → 29.07 (40.9 → 29.2), 25 of them in the felling list (30), none already checked.
- **Why:** Handout "Compare test/ with train/": no value is more than about 2 SD from the train mean, so nothing needs a special explanation and nothing points to a bug; the CV estimate held on new data. Biomass slightly worse and infestation slightly better = ordinary variation (a real problem would be far out and one-sided). The two districts give almost the same decisions and totals, as expected for two samples of one forest.
- **Affects:** `code/results/comparison_table.csv`, step J6, report sections 8 and 9 (point 8)

### 2026-12-10 · Official submission and oral information saved; page limit 12
- **Who:** Aristides
- **Status:** DECIDED (information from the lecturers)
- **What:** Moodle announcement on the oral and the handout updates saved as section 4b. Key changes: the report limit is **12 pages (hard)**, not 8; hand-in is **one zip (code folder + PDF) via Moodle**; required pre-submission check = unzip next to `test/` and `facts.yaml` and run `predict.py` there; the oral uses only our PDF (projected), every student is asked, no Python questions. "8 pages" mentions in sections 1, 2, 5b and 7 updated; older log entries keep their wording (they were true when written).
- **Why:** These rules decide how the report is cut (12 pages leaves room for more of `report/internal/`) and how the code folder is packaged.
- **Affects:** section 4b (new), sections 1, 2, 5b (J7), 7, `report/README.md`, report work (J7)

### 2026-12-10 · Report: submission draft reviewed and completed
- **Who:** Claude with Aristides (the LaTeX skeleton and sections 2–7 were written by another Claude session on 2026-12-09)
- **Status:** DECIDED (draft; the personal parts stay with the team)
- **What:** Reviewed `report/submission/` (LaTeX, `make_figures.py` draws the figures at print size with 10 pt text). Sections 2–7 checked against the code and the log: numbers correct. Fixes: (1) section 4 now says the 47.7 cm limit is for the 481 measured felled trees (the thickest felled tree, 47.9 cm, has no measured height; section 2 says both); (2) section 6 discussion: without step 1 trees look "about four times" more risky (mean 0.328 vs 0.0835), not "five times" (5 = 0.425/0.085 is the share ratio, a different number), also fixed in the internal draft; (3) section 5 claimed the too-low top calibration bin "only concerns trees felled anyway" — checked: of the 131 district trees with `p_model` ≥ 0.8, 122 are felled and 9 cheap ones are not (p 0.17–0.38, V CHF 35–129), so the list is, if anything, a few trees too short (answers the handout question "too long or too short?"); fixed in internal and submission; (4) figure 3 right panel: legend and "largest felled" label no longer overlap the dashed line or the data; (5) section 3 table points to the × 10 check. Added: section 1 (recommendation), section 8 (test/ table + explanation; new fact: the thickest measured felled `test/` tree is 47.0 cm, so `test/` cannot test the extrapolated V), section 9 (6 limits + next checks), section 10 (tools, who did what, how checked); discussion drafts for sections 5–7 with a red TODO each (section 5 had none: drafted for Caspar in the internal file). Appendix removed (examiners do not read it). Page-limit notes changed to 12. New internal files: `section_1_recommendation_draft.md`, `section_8_test_vs_train_draft.md`; internal section 9 point 8 completed; section 10 table updated. Result: 11 pages, no LaTeX error or overfull line.
- **Why:** Report deliverable (J7). Rule kept: every number in the submission also exists in `report/internal/`. Discussions must be the team's own words (oral), so they stay marked.
- **Affects:** `report/submission/` (all sections, `main.tex`, `make_figures.py`, `README.md`, figures), `report/internal/` (sections 1, 5, 6, 8, 9, 10), step J7

### 2026-12-10 · Report fix: 1,005 (not 1,465) trees have a positive check value
- **Who:** Aristides (decision), check by Claude
- **Status:** DECIDED (corrects a number in "Task 5 (A18–A19)…", 2026-12-02; no code or model change, pipeline stays frozen)
- **What:** The count of unchecked `train/` district trees with a bore-dust check value > 0 is **1,005**, not 1,465. The other 460 trees get a computed value between 5.6e-17 and 3.6e-15 CHF: floating-point noise from subtracting two equal expected losses (both results lead to the same decision, so the true value is exactly 0). Any threshold from 1e-12 to 1e-6 gives 1,005. Fixed in `report/submission/sections/07_decision.tex` and `report/internal/section_7_decision_draft.md`, and in the A19 note above. The check list (top 60), its values and every decision are unchanged; notebook 05 still prints 1,465 (`> 0`) and is left as is.
- **Why:** Found while building the study guide; the report must not state a number that is an artefact of rounding.
- **Affects:** report section 7, step A19

### 2026-12-10 · Study guide added to the repo (Spanish + Dutch)
- **Who:** Aristides
- **Status:** DECIDED
- **What:** `study/` holds the interactive study guide for the oral: `guia_estudio_es.html` (Spanish, for Aristides) and `studiegids_nl.html` (Dutch translation, for Caspar). Each is one self-contained HTML file (data, figures and scripts inlined; open it in a browser). Model oral answers stay in English. Not part of the hand-in zip (only `code/` and the PDF are submitted).
- **Why:** Both members must explain the whole pipeline in the oral; the guide walks through every task with the `train/` numbers, interactive labs and 92 practice questions.
- **Affects:** `study/`

### 2026-12-10 · Report: gaps against the handout closed (sections 2, 5, 7)
- **Who:** Aristides (decision), edits by Claude
- **Status:** DECIDED (report text only; no code or model change, pipeline stays frozen)
- **What:** Checked the submission against the handout and added the missing items. (1) Section 2, Table 1: median added (handout Task 1 statistics list) and a caption note that after cleaning no value is missing; category counts after cleaning in the text (aspect E/N/S/W felled 190/50/195/105, inspected 198/39/217/146, district 1,316/356/1,295/700; crews A–D and batches 1–4 balanced). (2) Section 5, Table 4: confusion matrix TN/FP/FN/TP at 0.5 (baseline 345/0/255/0, logistic 257/88/140/115, kNN 237/108/69/186, chosen 273/72/81/174), recomputed with `bark.infestation` (identical to notebook 03). (3) Section 7: which trees join or leave in the what-ifs (share × 2: 116 trees just below their break-even line, base median p 0.245 → 0.417, median V CHF 213, e.g. T579166; F × 1.5: the 112 cheaper, less certain trees of the list, p 0.12–0.52, median V 254 against 427 for the 107 that stay, among them T429946). Report still 11 pages, no overfull line; Table 1 set in footnotesize (10 pt, the handout minimum).
- **Why:** The handout names these items explicitly (statistics, category counts, confusion matrix, "which trees join or leave"); the examiners prepare the oral with the PDF.
- **Affects:** `report/submission/sections/02_eda.tex`, `05_infestation.tex`, `07_decision.tex`, `main.pdf`

### 2026-12-12 · J3: Caspar's Task 1 discussion; "none" bore-dust label questioned
- **Who:** Caspar (content), English wording with Claude
- **Status:** DECIDED (discussion) / PROPOSED (question to settle with Aristides, no code change: pipeline frozen)
- **What:** Caspar's Task 1 discussion added to `report/internal/inspected_district_sections_2_3_draft.md` (first written 2026-12-10, lost in a merge, re-added). He questions mapping `bore_dust` "none" to "not found" in `clean_district.py`: it could mean "not checked"; `train/` never contains it.
- **Why:** Personal discussion required (J3).
- **Affects:** `report/internal/inspected_district_sections_2_3_draft.md`, step J3

### 2026-12-12 · C16: Caspar's Task 3 discussion
- **Who:** Caspar (content), English wording with Claude
- **Status:** DECIDED
- **What:** Caspar's own Task 3 discussion added at the end of `report/internal/section_5_infestation_draft.md`. Least-sure choice: the neighbour feature for district trees far from any inspected tree. Still to copy into the submission (section 5).
- **Why:** Personal discussion required for each task (C16); written after the Task 3 walk-through.
- **Affects:** `report/internal/section_5_infestation_draft.md`, step C16

### 2026-12-12 · C19: Caspar's Task 4 discussion
- **Who:** Caspar (content), English wording with Claude
- **Status:** DECIDED
- **What:** Caspar's own Task 4 discussion added at the end of `report/internal/section_6_bayes_draft.md`. Least-sure choice: the district share 0.085 from `facts.yaml` (origin unknown; × 2 → 335 instead of 219 felled). Still to copy into the submission (section 6).
- **Why:** Personal discussion required (C19); written after the Task 4 walk-through.
- **Affects:** `report/internal/section_6_bayes_draft.md`, step C19

### 2026-12-12 · Submission: Caspar's discussions and AI tools in the LaTeX report
- **Who:** Caspar (content), edits by Claude
- **Status:** DECIDED (section 3 still needs Aristides' part; PDF not yet rebuilt: no `tectonic` on Caspar's machine)
- **What:** Discussions of sections 5 and 6 replaced by Caspar's own (C16, C19); section 3 gets Caspar's Task 1 discussion with a TODO for Aristides' part; section 10: Caspar used only Claude Code (no other AI tool). Surname added; Caspar's part of "Our view" added. **Open for Aristides:** (1) red TODOs in sections 3 (his part of the Task 1 discussion), 4 and 7 (his discussions) and 10 ("Our view", his part); (2) remove the "FIRST DRAFT" line in `main.tex`; (3) rebuild with `tectonic main.tex`, check ≤ 12 pages and no red text; (4) zip check (section 4b) and Moodle upload.
- **Why:** Report hand-in 2026-12-12 (J7).
- **Affects:** `report/submission/sections/03_cleaning.tex`, `05_infestation.tex`, `06_bayes.tex`, `10_ai_use.tex`, step J7

### 2026-12-12 · Task 1 discussion: Aristides' part; least-sure choice changed to the estimated sizes
- **Who:** Aristides (decision), wording with Claude; Caspar to be informed (his sentence replaced)
- **Status:** DECIDED
- **What:** Submission section 3 discussion: Aristides' part added (the two clouds of biomass against diameter point to a unit error, not wrong trees). Least-sure choice changed from bore-dust "none" (never occurs in `train/` or `test/`, no effect on any result) to the estimated sizes: heights are missing mainly for the largest trees (24 % in the top diameter quartile, about 10 % below), and 67 of the 219 felled and 14 of the 60 check-list trees rely on an estimated size. "Bore-dust spellings" removed from the problem list (contradicted Table 2). Numbers recorded in `report/internal/inspected_district_sections_2_3_draft.md`; Caspar's original text kept there. Report still 11 pages.
- **Why:** The least-sure choice should be a real decision that changes results; this one does and preempts the oral question why estimated trees are overrepresented on the lists. Wording made explicit (same day): the doubt is the accuracy of the estimates (typically off by about 9 %, about 2 m for the largest trees, 5-fold CV), not the decision to estimate (the handout requires a value in every cell).
- **Affects:** `report/submission/sections/03_cleaning.tex`, `report/internal/inspected_district_sections_2_3_draft.md`, step J3

### 2026-12-12 · Task 2 discussion in Aristides' own words
- **Who:** Aristides (content), English wording with Claude
- **Status:** DECIDED
- **What:** Submission section 4 discussion replaced by Aristides' own: a model works when its form matches the data (residuals → stem-volume formula d²h → power law); a model that only memorises (random forest) fails beyond the felled sizes; least sure: the 425 district trees thicker than 47.7 cm (almost 40 % of V), whose value is an unchecked extrapolation. Also appended to `report/internal/section_4_biomass_draft.md`.
- **Why:** Personal discussion required (A15, J7).
- **Affects:** `report/submission/sections/04_timber_value.tex`, `report/internal/section_4_biomass_draft.md`

### 2026-12-12 · Task 5 discussion in Aristides' own words
- **Who:** Aristides (content), English wording with Claude
- **Status:** DECIDED
- **What:** Submission section 7 discussion replaced by Aristides' own: the problem is not felling capacity (219 of 335) but knowing which trees are infested (three quarters of the loss), hence the value of the checks; the decision depends on p and V together; least sure: the large trees, whose V is extrapolated or size estimated, dominate both lists (137 of 219 felled, 32 of 60 checks, against 22 % of the district). Numbers recorded in `report/internal/section_7_decision_draft.md`.
- **Why:** Personal discussion required (A21, J7); links the doubts of Tasks 1, 2 and 5.
- **Affects:** `report/submission/sections/07_decision.tex`, `report/internal/section_7_decision_draft.md`

### 2026-12-12 · Section 10 (AI use): joint "Our view", report structure and LaTeX declared
- **Who:** Aristides (decision), wording with Claude; Caspar to agree (his paragraph replaced)
- **Status:** DECIDED (pending Caspar's agreement)
- **What:** "Our view" rewritten as one joint paragraph (AI as a tool for code and text; all choices ours, from the evidence in `train/`; AI suggestions rejected or changed, e.g. crew-level rule and the Task 1 least-sure choice; every task gone through together). Caspar's sentence "Claude wrote almost all of the code and helped him understand it" removed because it read as if he had not contributed; internal tools (decision log, study guide) no longer named. "What the AI did" keeps "first drafts of the report sections" and adds help with the report structure and LaTeX typesetting.
- **Why:** The examiners should see what we controlled and how we checked it; the description of the AI's role stays accurate (handout: which tools, for which steps).
- **Affects:** `report/submission/sections/10_ai_use.tex`, `report/internal/section_10_ai_use_draft.md`

### 2026-12-12 · Report ready for submission (text side)
- **Who:** Aristides (decision), edits by Claude
- **Status:** DECIDED (pending Caspar's agreement on section 10 "Our view")
- **What:** "FIRST DRAFT" line removed from `main.tex`; section 10 no longer names the decision log ("its reason is recorded"). Rebuilt with `tectonic`: 11 pages (limit 12), no overfull line, no red text, no `\todo`. Still open: commit, zip check (section 4b), Moodle upload.
- **Why:** Hand-in 2026-12-12 (J7).
- **Affects:** `report/submission/main.tex`, `report/submission/sections/10_ai_use.tex`, `report/submission/main.pdf`

### 2026-12-12 · Final review before hand-in; submission zip built and checked
- **Who:** Aristides (request), review by Claude
- **Status:** DECIDED
- **What:** (1) Handout PDF and `docs/handout.md` compared: same content. (2) Code against the handout formulas (Bayes steps a–c and step 2, felling rule with K, check value): correct; no `class_weight`, seeds fixed, every parameter read from `facts.yaml`. (3) `predict.py` on `train/` and `test/`, twice each: byte-identical; every column recomputed from the CSV with the handout formulas alone (V, p_prior with sample share 255/600, p, fell, check list): all match; no empty cell, numbers unrounded. (4) Every number quoted in the report recomputed from `train/`: all match except one wording error, fixed: the Task 2 discussion said "425 thicker" trees; 425 lie outside the felled range, 422 because they are thicker (3 are thinner than 12.5 cm). (5) PDF: 11 A4 pages (limit 12), no red text or TODO, all 6 figures and 7 tables captioned; only maths sub/superscripts are below 10 pt. (6) Zip `~/Desktop/AIFo_Miniproject_Nieto_Wolthekker.zip` (3.6 MB): flat root with the tracked files of `code/` (no `.venv`, caches or output CSVs), `report.pdf` and a short `README.md` (also added as `code/README.md`). Section 4b check done: unzipped next to copies of `test/` and `facts.yaml`, `uv run predict.py ../test/district_trees.csv ../facts.yaml` built a fresh environment from `uv.lock` and wrote files byte-identical to the repository run; `fit_models.py ../train` in the unzipped copy refits the same models (max difference 1.3e-15, same felling and check lists); 13 injected data problems handled without error or empty cell.
- **Why:** Last check before the Moodle upload (J7).
- **Affects:** `report/submission/sections/04_timber_value.tex`, `report/submission/main.pdf`, `report/internal/section_4_biomass_draft.md`, `code/README.md`

## 9. GitHub workflow guide (read this if you are new to git)

Repository: `https://github.com/AristidesNieto/AI_Foundation_Project`

**Words**
- **Repository (repo):** the project folder plus its full history.
- **Branch:** a separate line of work. Your branch can change without touching anyone else's.
- **Commit:** a saved snapshot of changes, with a message. Make small commits, one per step (for example `A4: histograms of felled trees`).
- **Push:** send your local commits to GitHub.
- **Pull:** bring new commits from GitHub into your local copy.
- **Pull request (PR):** a request to merge your branch into `main`. The other member reviews it before merging.

**First time only: get the project**
```sh
git clone https://github.com/AristidesNieto/AI_Foundation_Project.git
cd AI_Foundation_Project
git checkout caspar          # Caspar's branch (Aristides uses: git checkout aristides)
```

**Start of every work session**
```sh
git checkout caspar          # make sure you are on your own branch
git pull                     # get the latest changes from GitHub
git merge main               # bring in what has been merged into main
```

**While working**
```sh
git status                   # what changed
git add <file> ...           # choose the files for this commit (do not use `git add -A` blindly)
git commit -m "C4: map of inspected trees coloured by infested"
git push                     # send your commits to GitHub
```

**Finishing a step or task**
1. Make sure your code runs and the decision log (section 8) is updated.
2. Push your branch (`git push`).
3. On GitHub, open a pull request from your branch (`caspar`) into `main`.
4. Ask the other member to review it. They check the code and the log, then approve and merge.
5. After merging, update your local branch: `git checkout caspar && git pull && git merge main`.

**Rules**
- Never commit directly to `main`.
- Never force-push (`git push --force`). It overwrites the other person's history.
- Never commit secrets, API keys or `.venv/`. `.gitignore` already excludes `.venv/` and generated CSVs.
- If `git pull` reports a conflict, stop and ask the other member or Aristides. Do not guess which version to keep.
- Do not add `Co-Authored-By` or AI-tool lines to commits or PRs (section 6, Commits).
