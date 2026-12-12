# 6 Correcting the probabilities (Task 4)

Draft written by Claude with Aristides, 2026-12-02 (Caspar's task, by agreement; see CLAUDE.md log
"Pipeline finished first, walk-through together afterwards"). Code: `code/src/bark/bayes.py`;
numbers and tree diagram: `code/notebooks/05_decision_aristides.ipynb`. The discussion at the end
is a draft for Caspar to rewrite in his own words.

All numbers are for the 3,667 district trees of `train/`, with `facts.yaml`
(district share 0.085, sensitivity 0.67, specificity 0.88).

## Step 1: correct for the sampling (`p_prior`)

The forester kept every infested tree found but only a random share of the healthy ones, so the
inspected trees have a sample share of 255/600 = 0.425 (Section 2), five times the district share
of 0.085. Our model (Section 5) learned from these trees, so `p_model` has the sample share built
in as its prior.

In Bayes' rule, only the prior differs between the inspected and the district trees. The likelihood
Pr(features | infested) and Pr(features | healthy) is the same for both, because within each group
the forester chose trees at random. So we divide out the old prior and multiply in the new one:

$$a = \frac{p_\text{model}}{0.425}\cdot 0.085, \qquad
b = \frac{1-p_\text{model}}{1-0.425}\cdot (1-0.085), \qquad
p_\text{prior} = \frac{a}{a+b}$$

The handout example (sample share 0.40, district share 0.10, `p_model` = 0.60 → 0.20) is
reproduced exactly by `compute_p_prior()`.

| | min | median | mean | max |
|---|---|---|---|---|
| `p_model` | 0.013 | 0.266 | 0.328 | 0.947 |
| `p_prior` | 0.002 | 0.044 | **0.0835** | 0.693 |

*Table 6a: probabilities of the district trees before and after step 1.*

The mean of `p_prior` (0.0835) is almost exactly the district share (0.085). This only happens if
`p_model` is calibrated, so it is an independent check of the calibration found in Section 5.

**`p_model` = 0 or 1.** Then *a* or *b* is 0, so `p_prior` = 0 or 1 whatever the district share,
and step 2 keeps it there whatever the bore dust shows (0 times any likelihood is 0). The felling
rule would act as if it were certain, which no model can justify. Our logistic regression cannot
output exactly 0 or 1 (the sigmoid stays strictly between them; district range 0.013–0.947), so
no value is clipped. A kNN model alone could: if all k neighbours are healthy it gives 0. This is
one more reason for the chosen model.

## Step 2: add the bore-dust check (`p`)

The posterior of step 1 is the prior of step 2 (sequential update). The likelihoods come from
`facts.yaml`: Pr(dust found | infested) = sensitivity = 0.67,
Pr(dust found | healthy) = 1 − specificity = 0.12.

$$p = \frac{p_\text{prior}\cdot 0.67}{p_\text{prior}\cdot 0.67 + (1-p_\text{prior})\cdot 0.12}
\ \text{(dust found)}, \qquad
p = \frac{p_\text{prior}\cdot 0.33}{p_\text{prior}\cdot 0.33 + (1-p_\text{prior})\cdot 0.88}
\ \text{(no dust)}$$

Trees without a check keep p = `p_prior`.

| Bore dust | Trees | mean `p_prior` | mean `p` |
|---|---|---|---|
| found | 58 | 0.135 | 0.392 |
| no dust | 271 | 0.085 | 0.036 |
| not checked | 3,338 | — | = `p_prior` |

*Table 6b: effect of the bore-dust result.*

For a tree at the district share (`p_prior` = 0.085), dust found raises p to 0.34 (four times),
no dust lowers it to 0.034. A found result moves p more than a missing one, because the check
rarely finds dust on a healthy tree (12 %) but misses a third of the infested ones (33 %).

## Tree diagram for one tree of the check list

Tree T429946 is first on the check list (Section 7). It is the most valuable district tree
(V = CHF 1,146), has no bore-dust result yet, and p = `p_prior` = 0.115, just above its
break-even probability of 0.113.

![Tree diagram](../../code/figures/bayes_tree_diagram.png)

*Figure: tree diagram of the bore-dust check for tree T429946. Left to right: the generative model
(hidden state → observation), with the probability on every branch and the joint probability of
every path. Bayes' rule goes from right to left.*

| Path | Calculation | Joint probability |
|---|---|---|
| infested, dust found | 0.115 × 0.67 | 0.0771 |
| infested, no dust | 0.115 × 0.33 | 0.0380 |
| healthy, dust found | 0.885 × 0.12 | 0.1062 |
| healthy, no dust | 0.885 × 0.88 | 0.7787 |

- Pr(dust found) = 0.0771 + 0.1062 = 0.1833; Pr(no dust) = 0.8167.
- **Pr(infested | dust found) = 0.0771 / 0.1833 = 0.421** → above 0.113 → fell.
- **Pr(infested | no dust) = 0.0380 / 0.8167 = 0.047** → below 0.113 → leave standing.

Either result decides the tree clearly, which is why this check has the highest value (Section 7).

## Does bore dust depend only on infestation?

Step 2 assumes that sensitivity and specificity are the same for every tree, i.e. the result
depends only on whether the tree is infested. This is doubtful:

- **Weather:** rain washes the dust off bark and the foot of the trunk, so after wet days dust is
  missed more often (lower sensitivity).
- **Crew:** foresters differ in how carefully they look; the crews already differ in how they
  measure (Section 3), so they may also differ in how they check.
- **Bark and age:** thick, rough bark of old trees hides the dust (lower sensitivity for the large
  trees, which are exactly the valuable ones on the check list); other insects or woodpeckers can
  leave similar dust (lower specificity).
- **Timing:** an attack that started only days ago may not have produced dust yet.

If sensitivity is lower for some trees, our `p` after "no dust" is too low for them, and we may
leave infested trees standing. We cannot test this with our data (no tree has both a bore-dust
result and a known infestation label), so the values from `facts.yaml` are used as given.

## Discussion (Caspar: rewrite in your own words)

*Draft:* Step 1 showed that a model trained on a selected sample cannot be used as it is: without
the prior correction every district tree would look about four times more risky (mean 0.328 instead of 0.0835). The match between the
mean `p_prior` and the district share gave us confidence in the calibration of Task 3. We are least
sure about the bore-dust likelihoods: they are treated as fixed for every tree, although weather,
crew and bark likely change them, and our data cannot check this.

### Discussion of Task 4 (Caspar, step C19)

In Task 4 we learned that a model trained on a non-random sample (42.5 % infested) overstates the
risk in the district (8.5 %); converting p_model to odds and rescaling them to the district share
replaces the base rate while keeping what the model learned from each tree's properties, and the
bore-dust result then updates this prior with Bayes' rule. This only works if the inspected trees
were selected by infestation alone, not by size or location. The choice we are least sure of is the
district share of 8.5 % from `facts.yaml`: we do not know how the office estimated it, and every
p_prior, p and felling decision depends on it; if it were twice as high, 335 trees instead of 219
would be felled.
