# 9 Limitations (whole pipeline)

Draft written by Claude with Aristides, 2026-12-03. Both members review it; one point is completed
after the `test/` run (J6). Numbers are for `train/`; the source of each is given in brackets.

## What limits the pipeline

1. **Timber value of the largest trees is extrapolated.** The thickest felled tree is 47.7 cm; 422
   district trees are thicker (up to 79.7 cm) and hold 38.7 % of the total V (Section 4). The power
   law is physically plausible (biomass ∝ d²·h), but nothing in our data confirms it beyond 47.7 cm.
   These trees dominate both lists: the felled trees have a median V of CHF 306 against CHF 85 for
   the district, and the check list a median of CHF 285 (Section 7). An error in V moves their
   break-even probability and so their decision.

2. **Bore-dust likelihoods are taken as fixed.** Step 2 of Task 4 uses one sensitivity (0.67) and
   one specificity (0.88) for every tree. Weather, crew, bark thickness and the age of the attack
   can change them (Section 6). No tree has both a bore-dust result and a known infestation label,
   so we cannot check this. If sensitivity is lower for the large, old trees, "no dust" lowers their
   p too much.

3. **`p_model` rests on 600 inspected trees.** It is calibrated within 0.03 in four of five bins, but
   the top bin (54 trees) is 0.07 too low (Section 5). The decision uses the values of p, not only
   their ranking, so a calibration error shifts the felling list directly. The neighbour feature
   only knows the 600 inspected trees; a district tree far from all of them gets a weak neighbour
   signal.

4. **The sampling correction assumes the forester selected at random within each group.** Step 1 of
   Task 4 is exact only if infested and healthy trees were each chosen at random. If the forester
   preferred, for example, trees near roads, the likelihood differs between sample and district and
   `p_prior` is biased. The match between mean `p_prior` (0.0835) and the district share (0.085)
   supports the assumption but does not prove it.

5. **Estimated inputs.** Missing or impossible heights and diameters are estimated from the other
   size measurement (Section 3); a tree missing both gets the train median, and any missing site
   value or aspect gets the train median or mode. These trees carry more error in V and in `p_model`
   than their unrounded numbers suggest.

6. **Cleaning rules cover the problems seen in `train/`.** As the handout allows, there is no rule
   for problems `train/` does not show. Known gaps: a tree under 10 cm measured in mm would stay
   10× too large (never seen; the thinnest tree is 12.4 cm), and an aspect spelling outside our
   list falls back to the most common aspect (S), not to its meaning. If a value is still missing
   after cleaning, `predict.py` stops with an error instead of writing a list.

   Pre-freeze review (2026-12-10, Aristides and Caspar, with Claude) of the edge cases on new data:
   - **Too-small values are estimated, not multiplied by 10.** Heights under 5 m and diameters under
     5 cm are most likely decimal errors (× 10 fits the tree's other size in all 13 `train/` rows).
     We estimate them instead. A simulation with a × 10 rule changed no felling decision and kept the
     same 60 trees in the check list (Section 3), so we kept the simpler rule. On `test_exam/` these
     rows will be close to, but probably not exactly, the true value.
   - **A placeholder such as 999** in the diameter would be read as mm and become 99.9 cm, a
     plausible value. `train/` has no such placeholder, so there is no rule for it (handout).
   - **An unknown `bore_dust` spelling** becomes missing, so the tree is treated as not checked: it
     keeps `p_prior` and can enter the check list. An unknown `infested` label drops that tree from
     model fitting only.
   - **A missing site value in the felled trees of a new file** (e.g. altitude) would stop
     `evaluate.py` with an error instead of giving a wrong RMSE; `predict.py` itself fills site
     values with the train median.

7. **One cost per box, decided tree by tree.** L, S and F are the same for every tree, and the rule
   treats trees as independent. In reality, damage to neighbours S depends on how many spruces
   stand nearby, and felling one infested tree lowers the risk of its neighbours. The plan does not
   use this.

8. **`test/` compared with `train/`.** The three numbers held on `test/` (all within one SD of the
   50-fold train mean, Section 8), and the `test/` district gives almost the same decisions (199 felled,
   net saving CHF 11,504). This supports the models inside the range of the data; it cannot test the
   extrapolated V of the thickest trees (point 1) or the fixed bore-dust likelihoods (point 2), because
   the thickest measured felled `test/` tree is 47.0 cm (checked 2026-12-10), and no tree has both a
   bore-dust result and a label.

## What we would check next

- Weigh a few felled spruces thicker than 48 cm to test the power law where we extrapolate.
- Run bore-dust checks on trees whose state is then confirmed (e.g. at felling), to estimate
  sensitivity and specificity, also by crew and by tree size.
- Inspect more trees, especially in areas far from the current inspected trees, to strengthen the
  neighbour feature and the calibration in the top bin.
- Ask the office how the inspected trees were selected, to check the assumption of Task 4, step 1.
- Make S depend on the number of spruces nearby (`spruce_share`, neighbours), so that the rule
  values infested trees in dense stands more.
