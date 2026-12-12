# 10 AI use

Draft written by Claude with Aristides, 2026-12-03, from the decision log in `CLAUDE.md` (section 8),
which records for every step who did it and with which tool. Caspar completes the part marked for
him. The submitted version can be shortened to a short paragraph plus the table.

## Tools

- **Claude Code** (Anthropic, Claude Opus models), used by both members in the terminal on the
  project repository: writing and running code and notebooks, checking data, drafting report text.
- *Caspar: add any other AI tool you used (for example in the first EDA notebook in Colab).*

## What the AI did, and what we did

| Part | AI (Claude Code) | Team |
|---|---|---|
| Project setup | Folder structure, `pyproject.toml`, `CLAUDE.md` template, git workflow guide | Chose the structure and the rules (no `test/` before the end, no co-author lines, branch per person) |
| Task 1, felled (A1–A8) | Code for EDA, cleaning, estimators; figures; report draft | Aristides: went through every finding, decided each rule (e.g. height 0 → missing, 5 cm threshold) |
| Task 1, inspected/district (C1–C9) | Moved Caspar's notebook code into the package and fixed it during the J1 review; report draft | Caspar: first EDA notebook (counts, map, correlations, box plots). Aristides: review J1 |
| Task 2 (A9–A15) | Code, CV comparisons, figures, report draft | Aristides: model choice (power law + altitude, no random forest), fit only on measured trees |
| Task 3 (C10–C16) | Code, notebook and report draft, written for Caspar on 2026-12-01 | Caspar: decided to have it written first and go through it afterwards; writes the discussion |
| Task 4 (C17–C19) | `bayes.py`, tree diagram, report draft | Agreed with Caspar; Aristides checked the formulas against the handout example |
| Task 5 (A16–A21) | `decide.py`, notebook 05, figures, report draft | Aristides: K rule, reporting both net saving and loss of the plan, reading of the results |
| `predict.py` (J4) | Script and checks | Aristides: never drop rows, stop on missing values |
| Cleaning rule change (2026-12-03) | Found the weakness in a robustness test | Aristides: decided to drop the crew-level rule |
| Freeze and `test/` (J5, J6, 2026-12-10) | `evaluate.py` (10 × 5-fold CV), pipeline review, simulation of the × 10 alternative | Aristides and Caspar: reviewed the pipeline together, rejected × 10, froze the pipeline, ran `test/` themselves |
| Report | Drafts of all sections in `report/internal/` | Both: rewrite the discussions of sections 3–7 in our own words, cut to 12 pages |

## How we checked the AI's work

- Every rule and model choice is backed by evidence from `train/` and recorded with its reason in
  the decision log; nothing was accepted without a number behind it.
- Cross-review between the members (J1, J5) and a joint walk-through of the whole pipeline before
  `test/` was opened.
- Independent recomputation: `p_prior`, `p`, `fell` and `V` recomputed from `felling_list.csv` with
  the handout formulas alone match exactly; `predict.py` gives byte-identical files on two runs.
- The AI found errors in its own and in our work (e.g. the sample share printed as 0.739, the
  crew-level mm rule), which we then decided on.

## Our view

The AI made us much faster, especially in code and in checking every column. The risk is that the
team understands less of what was written. We addressed it with the decision log, a study guide
with self-test questions, and the agreement that both members walk through every task before the
oral. *(Aristides and Caspar: rewrite this paragraph in your own words.)*


## As submitted (2026-12-12)

- "What the AI did": added that the AI helped with the structure of the report and its LaTeX typesetting
  (the sentence "first drafts of the report sections" stays).
- "Our view" rewritten as a joint paragraph (Aristides' decision; replaces Caspar's version, Caspar to agree):
  the AI was a tool to write code and text faster, the choices were ours; every rule and model chosen from the
  evidence in `train/`; AI suggestions rejected or changed when the data did not support them (crew-level unit
  rule; least-sure choice of Task 1, "none" → estimated sizes); risk = understanding less, addressed by going
  through every task together. Internal tools (decision log, study guide) are no longer named in the report.
