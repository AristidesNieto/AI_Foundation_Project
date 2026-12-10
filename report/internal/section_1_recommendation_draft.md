# 1 Recommendation (for the forest office)

Draft written by Claude with Aristides, 2026-12-10, from section 7 and the J6 log entry. Numbers are for
the `train/` district (3,667 trees), as written by `predict.py`; facts from `facts.yaml`.

- **Fell 219 trees** (list: `felling_list.csv`, `fell = 1`). They are all the trees whose expected loss if
  left standing, p·(L·V + S), is larger than the felling cost F = CHF 85. K = 335 does not limit the plan:
  116 crew slots stay free.
- **Expected net saving: CHF 13,194** (expected loss without any felling CHF 88,702 minus expected loss of
  the plan CHF 75,508).
- **Expected loss from the trees left standing: CHF 56,893** ("Leave, infested" box of the expected-loss
  table, 75 % of the plan's loss): about 221 infested trees are expected among the 3,448 trees left, but
  each has a probability below its break-even point, so felling any of them would cost more than it saves.
- **Check next: the 60 trees of `check_list.csv`** (values CHF 40.9 down to 29.2, CHF 1,925 in total),
  starting with T429946. They lie close to their break-even probability and are valuable, so a bore-dust
  result changes the decision. 30 of them are on the felling list: check these before they are felled, and
  fell any tree where dust is found.
- The plan relies on the timber value of the largest trees, which is extrapolated (Section 9). On the
  `test/` district (3,666 trees) the same pipeline fells 199 trees with an expected net saving of
  CHF 11,504 (Section 8), so the recommendation is stable across districts.
