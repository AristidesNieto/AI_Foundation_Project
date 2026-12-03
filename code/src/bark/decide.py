"""Task 5: decide which trees to fell (A16-A17) and which to check (A19). Owner: Aristides.

Written by Claude with Aristides on 2026-12-02 (see log, "Pipeline finished first...").

Cost table (handout, "The felling rule"):
                     infested (p)     healthy (1 - p)
    fell now         F                F
    leave standing   L*V + S          0

Expected loss of leaving a tree standing: p * (L*V + S). Expected loss of felling it: F.
    fell if p * (L*V + S) > F          (strict, as in the handout)
    expected net saving of felling = p * (L*V + S) - F
At most K trees: if more qualify, the K with the largest net saving (handout line 135).
If fewer qualify, only those are felled (felling a tree with negative saving loses money).

Two totals are reported (log 2026-12-02 "Net saving and remaining loss"):
    (a) net saving      = sum over felled trees of [p*(L*V+S) - F]
                        = loss without any felling - loss of the plan
    (b) loss of plan    = sum of F over felled + sum of p*(L*V+S) over standing
                        = the "Total" row of the expected-loss table

`facts` is the dict read from facts.yaml by the caller. This module never reads files.
"""

import numpy as np
import pandas as pd


def loss_if_standing(p, V, facts: dict):
    """Expected loss of leaving a tree standing: p * (L*V + S)."""
    return p * (facts["L"] * V + facts["S"])


def net_saving(p, V, facts: dict):
    """Expected net saving of felling a tree: p * (L*V + S) - F (negative = do not fell)."""
    return loss_if_standing(p, V, facts) - facts["F"]


def break_even(V, facts: dict):
    """Probability above which felling pays: F / (L*V + S)."""
    return facts["F"] / (facts["L"] * V + facts["S"])


def decide_fell(p: pd.Series, V: pd.Series, facts: dict) -> pd.Series:
    """fell = 1 for trees with positive net saving, at most K of them (largest saving first).

    Ties at the K-th place are broken by the order of the input rows (stable sort),
    so the result is reproducible.
    """
    saving = net_saving(p, V, facts)
    candidates = saving[saving > 0]
    chosen = candidates.sort_values(ascending=False, kind="mergesort").index[: int(facts["K"])]
    fell = pd.Series(0, index=p.index, dtype=int)
    fell[chosen] = 1
    return fell


def expected_loss_table(p: pd.Series, V: pd.Series, fell: pd.Series, facts: dict) -> pd.DataFrame:
    """The four-box table of the handout (Task 5) plus a total row.

    Each tree counts as infested with weight p and as healthy with weight 1 - p.
    """
    felled = fell == 1
    cost_infested_standing = facts["L"] * V + facts["S"]
    rows = {
        "Fell, infested": (p[felled].sum(), (p[felled] * facts["F"]).sum()),
        "Fell, healthy": ((1 - p[felled]).sum(), ((1 - p[felled]) * facts["F"]).sum()),
        "Leave, infested": (p[~felled].sum(), (p[~felled] * cost_infested_standing[~felled]).sum()),
        "Leave, healthy": ((1 - p[~felled]).sum(), 0.0),
    }
    table = pd.DataFrame(rows, index=["expected_trees", "expected_loss"]).T
    table.loc["Total"] = table.sum()
    table.insert(1, "pct_trees", 100 * table["expected_trees"] / len(p))
    table["pct_loss"] = 100 * table["expected_loss"] / table.loc["Total", "expected_loss"]
    return table


def decision_summary(p: pd.Series, V: pd.Series, fell: pd.Series, facts: dict) -> dict:
    """Headline numbers of a felling list: count, (a) net saving, (b) loss of the plan."""
    felled = fell == 1
    standing_loss = loss_if_standing(p, V, facts)
    n_qualify = int((net_saving(p, V, facts) > 0).sum())
    loss_plan = facts["F"] * felled.sum() + standing_loss[~felled].sum()
    return {
        "n_felled": int(felled.sum()),
        "n_qualify": n_qualify,                       # trees meeting the rule before the K limit
        "K_binding": n_qualify > int(facts["K"]),
        "net_saving": float(net_saving(p, V, facts)[felled].sum()),          # (a)
        "loss_plan": float(loss_plan),                                        # (b)
        "loss_no_felling": float(standing_loss.sum()),
        "loss_standing_infested": float(standing_loss[~felled].sum()),       # handout section 1
    }


# --- A19: value of a bore-dust check -------------------------------------------------

def check_values(p: pd.Series, V: pd.Series, bore_dust: pd.Series, facts: dict) -> pd.Series:
    """Value in CHF of one more bore-dust check, per tree (handout Task 5, "next field checks").

    value = best expected loss now - expected best loss after the check
      best loss now   = min(F, p * (L*V + S))
      after the check = Pr(found) * min(F, p_found * C) + Pr(no dust) * min(F, p_no * C)
    with C = L*V + S, p_found / p_no from Bayes (as in Task 4, step 2) and
    Pr(found) = p * sens + (1 - p) * (1 - spec).
    The value is >= 0, and > 0 only if one of the two results flips the decision.
    Trees that already have a bore-dust result get NaN (not eligible). K is ignored.
    """
    from bark.bayes import bayes_dust

    sens = facts["bore_dust"]["sensitivity"]
    spec = facts["bore_dust"]["specificity"]
    F = facts["F"]
    C = facts["L"] * V + facts["S"]

    pr_found = p * sens + (1 - p) * (1 - spec)
    p_found = bayes_dust(p, True, sens, spec)
    p_no = bayes_dust(p, False, sens, spec)

    best_now = np.minimum(F, p * C)
    best_after = pr_found * np.minimum(F, p_found * C) + (1 - pr_found) * np.minimum(F, p_no * C)
    value = best_now - best_after
    # Rounding noise can make an exact 0 slightly negative; the value cannot be < 0.
    value = value.clip(lower=0)
    value[bore_dust.notna()] = np.nan
    return value


def check_list(values: pd.Series, tree_id: pd.Series, M: int) -> pd.DataFrame:
    """The M unchecked trees with the highest check value (ties: input order)."""
    top = values.dropna().sort_values(ascending=False, kind="mergesort").index[: int(M)]
    return pd.DataFrame({"tree_id": tree_id[top].to_numpy(), "value": values[top].to_numpy()})


# --- A18: what-if ----------------------------------------------------------------------

def compare_lists(fell_base: pd.Series, fell_new: pd.Series) -> dict:
    """Which trees join or leave the felling list (index labels)."""
    return {
        "join": fell_new.index[(fell_new == 1) & (fell_base == 0)],
        "leave": fell_new.index[(fell_new == 0) & (fell_base == 1)],
    }
