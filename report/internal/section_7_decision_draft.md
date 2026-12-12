# 7 Decision and field checks (Task 5)

Draft written by Claude with Aristides, 2026-12-02 (step A21). Code: `code/src/bark/decide.py`,
`code/predict.py`; tables and figures: `code/notebooks/05_decision_aristides.ipynb`. The discussion
at the end is a draft for Aristides to rewrite in his own words.

All numbers are for the 3,667 district trees of `train/`, with `facts.yaml`: price CHF 0.20/kg,
L = 0.49, S = CHF 190, F = CHF 85, K = 335, M = 60.

## Felling rule

Leaving a tree standing has the expected loss p·(L·V + S); felling it costs F. We fell a tree if

$$p\,(L\,V + S) > F \iff p > \frac{F}{L\,V + S} \quad\text{(break-even probability)}$$

and its expected net saving is p·(L·V + S) − F. If more than K trees qualify, the K with the largest
net saving are felled (handout); if fewer qualify, only those are felled, since felling a tree with
a negative net saving loses money on average. Ties are broken by input order, so the list is
reproducible.

Because S = CHF 190 is large compared with L·V for most trees (median V = CHF 85, so L·V ≈ CHF 42),
the break-even probability is mostly set by the damage to neighbours: about 0.44 for the cheapest
tree, 0.37 for a median tree and 0.11 for the most valuable tree (V = CHF 1,146).

![p vs V](../../code/figures/decision_p_vs_V.png)

*Figure: every district tree by timber value V (CHF) and probability p after Task 4; red = fell.
The black curve is the break-even probability F / (L·V + S). The same p can mean fell for a
valuable tree and leave for a cheap one.*

## Felling list

- **219 trees qualify and all are felled.** K = 335 does not bind.
- **Expected net saving: CHF 13,194.** This is the expected loss the 219 trees would cause if left
  standing, minus their felling costs; equivalently, the expected loss without any felling
  (CHF 88,702) minus the expected loss of our plan (CHF 75,508).
- **Expected loss of the plan: CHF 75,508**, of which CHF 56,893 from the trees left standing.
- The felled trees have p from 0.115 to 0.835 and a median V of CHF 306 (district: CHF 85).
  32 had dust found, 181 were not checked, and 6 had no dust but are so valuable that even the
  lowered p stays above their break-even probability.

## Expected-loss table

| Box | Expected trees | % of trees | Expected loss (CHF) | % of loss |
|---|---|---|---|---|
| Fell, infested | 87.1 | 2.4 | 7,403 | 9.8 |
| Fell, healthy | 131.9 | 3.6 | 11,212 | 14.8 |
| Leave, infested | 220.7 | 6.0 | 56,893 | 75.3 |
| Leave, healthy | 3,227.3 | 88.0 | 0 | 0 |
| **Total** | **3,667** | **100** | **75,508** | **100** |

*Table 7a: expected-loss table of the felling list. Each tree counts as infested with weight p and
as healthy with weight 1 − p.*

**Most of the expected loss (75 %) is in "Leave, infested".** About 221 infested trees are
expected among the 3,448 trees left standing, but they are spread over many trees with a low p:
every tree left standing has p below its break-even probability (the best one has a net saving of
−CHF 0.20). Felling any of them would cost more than it saves on average. K is not the reason,
since 116 fellings are unused. The loss comes from not knowing *which* trees are infested, which is
what the bore-dust checks address. The crew fells more healthy (132) than infested (87) trees:
with S = CHF 190 against F = CHF 85, felling pays already at p ≈ 0.2–0.4.

## What-if questions

Each question changes one number of `facts.yaml` and keeps all others (also K). Task 4 and Task 5
are redone; `p_model` and V are not refitted.

| | Base | district_share × 2 (0.17) | F × 1.5 (CHF 127.5) |
|---|---|---|---|
| Trees meeting the rule | 219 | 516 | 107 |
| Trees felled | 219 | **335 (K binds)** | 107 |
| Join / leave the list | — | +116 / −0 | +0 / −112 |
| Expected net saving (CHF) | 13,194 | 32,423 | 6,654 |
| Expected loss of the plan (CHF) | 75,508 | 123,091 | 82,048 |
| Expected loss without felling (CHF) | 88,702 | 155,514 | 88,702 |

*Table 7b: what-if comparison.*

- **District share twice as high.** A higher prior in Task 4, step 1 raises every p (the 116 trees
  that join: median p 0.245 → 0.417, median V CHF 213). Now 516 trees qualify, so the crew limit
  binds and the ranking by net saving decides: 181 trees with a positive net saving (at most
  CHF 25.40, just below the cut-off of CHF 25.46) stay standing. No tree leaves the list. The net
  saving rises 2.5-fold, but this is not good news: the expected loss of the plan rises by
  CHF 47,600. The district is worse off; the plan prevents more of a larger loss. If the aerial
  survey really missed half of the infested trees, the office should look for more felling
  capacity: the 181 trees left out are worth felling.
- **Felling cost 50 % higher.** Every break-even probability rises by half, so 112 trees leave the
  list (median V CHF 254, median p 0.322) and none join (p is unchanged). The net saving halves and
  the expected loss of the plan rises by CHF 6,540. The loss without felling is unchanged, because
  F does not enter it.

## Field checks

The forester can check M = 60 more trees before felling starts. For each of the 3,338 trees without
a bore-dust result we compute the value of a check (C = L·V + S):

$$\text{value} = \min(F,\ pC) - \Big[\Pr(\text{found})\min(F,\ p_\text{found}C) +
\Pr(\text{no dust})\min(F,\ p_\text{no}C)\Big]$$

with p_found and p_no from Task 4, step 2, and Pr(found) = p·0.67 + (1 − p)·0.12. The first term
is the expected loss of the better decision now, the second the expected loss of the better
decision after the check, weighted by the two results. K is ignored. The value is never negative
(more information cannot make the decision worse on average) and is positive only if one result
would change the decision.

- 1,005 of the 3,338 unchecked trees have a value > 0. (Earlier drafts said 1,465: that count included 460 trees
  whose computed value is floating-point noise of about 1e-15 CHF, that is, exactly 0 in theory. The count
  uses value > 1e-9; any threshold between 1e-12 and 1e-6 gives 1,005.)
- The 60 trees on the check list have values from CHF 40.9 to CHF 29.2 (total CHF 1,925).
- **Ranking:** a check is worth most where p is close to the break-even probability (median gap of
  the 60 trees: 0.012), so that either result flips the decision, and where V is large (median
  CHF 285), because more is at stake. 30 of the 60 are on the felling list and 30 are not: they sit
  on both sides of the break-even line. Example: tree T429946 (Section 6).

![check value](../../code/figures/decision_check_value.png)

*Figure: value of a check (CHF) against p minus the break-even probability, for the unchecked
trees, coloured by V. Red circles: the 60 trees of the check list. Far from the break-even line no
result can change the decision and the value is 0.*

![map](../../code/figures/decision_map.png)

*Figure: map of the `train/` district (LV95, m). Red: the 219 trees to fell. Blue triangles: the
60 trees to check next.*

The felled trees follow the infestation clusters found in Section 2 (west–centre, north-east,
south-east), because the neighbour share is a feature of the model. The trees to check lie mostly
at the edges of these clusters, where p is near the break-even probability.

## Discussion (Aristides: rewrite in your own words)

*Draft:* The decision depends on p and V together, not on a ranking: the same p means fell for a
valuable tree and leave for a cheap one, and the damage to neighbours S sets most of the break-even
probabilities. Most of the expected loss comes from infested trees we cannot identify, so the
bore-dust checks at the break-even line are worth more than extra felling capacity in the base
case. We are least sure about the large trees: their V is extrapolated beyond the felled sizes
(Section 4), and they dominate both the felling list and the check list.


**Discussion as submitted (Aristides, own words, 2026-12-12).** We learned that the main problem is not the
capacity to fell (only 219 of the possible 335 trees are felled) but knowing which trees are infested: three
quarters of the expected loss come from infested trees we cannot identify, which is why the bore-dust checks
matter. We also learned that the right decision depends on p and V together, not on p alone. We are least sure
about the large trees: their V is extrapolated (Section 4) or their size estimated (Section 3), and exactly these
trees dominate both lists, 137 of the 219 trees to fell and 32 of the 60 to check, so our decisions rest largely on
values we had to estimate.

New numbers (`train/` district, `predict.run`; "thick" = diameter > 47.7 cm, the largest felled tree;
"estimated" = height or diameter estimated in Task 1):
- District: 422 thick (11.5 %), 500 estimated, 798 either (21.8 %).
- Felling list: 118 of 219 thick (53.9 %), 67 estimated, **137 either (62.6 %)**; thick trees hold 77.4 % of the
  V of the felling list.
- Check list: 27 of 60 thick (45 %), 14 estimated, **32 either (53.3 %)**.
