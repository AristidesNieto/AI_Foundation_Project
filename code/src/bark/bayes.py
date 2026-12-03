"""Task 4: correct p_model with Bayes' rule in two steps. Owner: Caspar (C17-C18).

Written by Claude on 2026-12-02 with Aristides, by agreement with Caspar (see log,
"Pipeline finished first, walk-through together afterwards"). Caspar reviews it.

Step 1 (compute_p_prior): the sampling correction.
    The inspected trees were not a random sample of the district: the forester kept every
    infested tree found but only a random share of the healthy ones. So p_model has the
    SAMPLE share (0.425 on train/) built in as its prior. For a district tree the prior
    must be the DISTRICT share (facts.yaml). The likelihood Pr(features | infested/healthy)
    is the same in both groups (random selection within each group), so we only swap the
    prior: divide out the old prior, multiply in the new one, renormalise.
        a = p_model / sample_share * district_share                 (infested)
        b = (1 - p_model) / (1 - sample_share) * (1 - district_share)  (healthy)
        p_prior = a / (a + b)

Step 2 (compute_p): the bore-dust check, a sequential update.
    The posterior of step 1 is the prior of step 2. Likelihoods from facts.yaml:
        sensitivity = Pr(dust found | infested)
        specificity = Pr(no dust   | healthy)
    dust found:  p = p_prior*sens / (p_prior*sens + (1-p_prior)*(1-spec))
    no dust:     p = p_prior*(1-sens) / (p_prior*(1-sens) + (1-p_prior)*spec)
    not checked (bore_dust NaN): p = p_prior.

Handout question (C17): a tree with p_model exactly 0 or 1 keeps p_prior = 0 or 1 and
p = 0 or 1 whatever the district share and the bore dust say (0 times anything is 0).
The felling rule would then be certain, which is never justified. Our Task 3 model
(logistic regression) cannot output exactly 0 or 1: the sigmoid is strictly between
them (train/ district: 0.013-0.947). A kNN model alone could (all k neighbours alike).

This module never reads files.
"""

import numpy as np
import pandas as pd

# Labels written by clean_district() (bore_dust column).
DUST_FOUND = "found"
DUST_NOT_FOUND = "not found"


def _check_probability(name: str, value) -> None:
    arr = np.asarray(value, dtype=float)
    if np.isnan(arr).any() or (arr < 0).any() or (arr > 1).any():
        raise ValueError(f"{name} must be in [0, 1] without missing values")


def compute_p_prior(p_model, sample_share: float, district_share: float):
    """Step 1: replace the sample share by the district share as prior (handout a-c).

    p_model may be a float, a numpy array or a pandas Series; the same type comes back.
    """
    _check_probability("p_model", p_model)
    for name, share in [("sample_share", sample_share), ("district_share", district_share)]:
        if not 0 < share < 1:
            raise ValueError(f"{name} must be strictly between 0 and 1, got {share}")

    infested = p_model / sample_share * district_share                    # (a)
    healthy = (1 - p_model) / (1 - sample_share) * (1 - district_share)   # (b)
    return infested / (infested + healthy)                                # (c)


def bayes_dust(p_prior, found: bool, sensitivity: float, specificity: float):
    """Posterior Pr(infested | bore-dust result) for one result type (used by compute_p
    and by the tree diagram in C19)."""
    if found:
        like_inf, like_healthy = sensitivity, 1 - specificity      # Pr(found | H)
    else:
        like_inf, like_healthy = 1 - sensitivity, specificity      # Pr(no dust | H)
    joint_inf = p_prior * like_inf
    joint_healthy = (1 - p_prior) * like_healthy
    return joint_inf / (joint_inf + joint_healthy)                 # divided by Pr(E)


def compute_p(p_prior: pd.Series, bore_dust: pd.Series,
              sensitivity: float, specificity: float) -> pd.Series:
    """Step 2: update p_prior with the bore-dust result; p = p_prior where not checked."""
    _check_probability("p_prior", p_prior)
    unknown = bore_dust.notna() & ~bore_dust.isin([DUST_FOUND, DUST_NOT_FOUND])
    if unknown.any():
        raise ValueError(f"unknown bore_dust labels: {sorted(bore_dust[unknown].unique())}")

    p = p_prior.astype(float).copy()
    found = bore_dust == DUST_FOUND
    not_found = bore_dust == DUST_NOT_FOUND
    p[found] = bayes_dust(p_prior[found], True, sensitivity, specificity)
    p[not_found] = bayes_dust(p_prior[not_found], False, sensitivity, specificity)
    return p
