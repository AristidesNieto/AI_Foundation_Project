"""Pre-freeze check (2026-12-10): should too-small values be multiplied by 10?

Question: heights < 5 m and diameters < 5 cm are treated as impossible -> missing -> estimated
(clean_shared rule 4). The evidence suggests decimal errors, so x10 is the alternative.
This script simulates the x10 rule IN MEMORY: it re-cleans train/, refits the same models
(same formulas, features, k) and reruns the pipeline on the train/ district. Nothing in
code/models/ or in the package is written. Decision: keep the current rule (CLAUDE.md log
2026-12-10 "Pre-freeze review").

Usage (from the code/ folder):
    uv run python notebooks/pre_freeze_x10_check.py
"""

import numpy as np
import pandas as pd
import yaml

import bark.clean_shared as cs
from bark.bayes import compute_p, compute_p_prior
from bark.biomass import fit_biomass_model, predict_biomass
from bark.clean_district import clean_district
from bark.clean_felled import clean_felled
from bark.clean_inspected import clean_inspected
from bark.decide import check_list, check_values, decide_fell, decision_summary
from bark.estimate_size import fit_size_estimators
from bark.evaluation import repeated_cv_biomass, repeated_cv_infestation
from bark.infestation import fit_infestation_model, predict_p_model
from bark.models_io import BIOMASS_MODEL_PATH, INFESTATION_MODEL_PATH, SIZE_ESTIMATORS_PATH, load_estimators
from bark.prepare import prepare_district, prepare_inspected

TRAIN = "../train/"
facts = yaml.safe_load(open("../facts.yaml"))


def x10_rule(df: pd.DataFrame) -> pd.DataFrame:
    """clean_measurements with one extra step: values in (0, 5) are multiplied by 10."""
    out = df.copy()
    out["diameter_cm"] = pd.to_numeric(out["diameter_cm"], errors="coerce")
    out["height_m"] = pd.to_numeric(out["height_m"], errors="coerce")
    out.loc[out.diameter_cm > 100, "diameter_cm"] /= 10
    out.loc[out.height_m > 60, "height_m"] /= 10
    out.loc[out.height_m == 0, "height_m"] = np.nan
    out.loc[(out.diameter_cm > 0) & (out.diameter_cm < 5), "diameter_cm"] *= 10   # new
    out.loc[(out.height_m > 0) & (out.height_m < 5), "height_m"] *= 10            # new
    out.loc[~out.diameter_cm.between(5, 100), "diameter_cm"] = np.nan
    out.loc[~out.height_m.between(5, 60), "height_m"] = np.nan
    return out


def pipeline(size_m, bio_m, inf_b):
    d = prepare_district(pd.read_csv(TRAIN + "district_trees.csv"), size_m)
    d["biomass_kg"] = predict_biomass(d, bio_m)
    d["V"] = d.biomass_kg * facts["price_per_kg"]
    d["p_model"] = predict_p_model(d, inf_b)
    d["p_prior"] = compute_p_prior(d.p_model, inf_b["sample_share"], facts["district_share"])
    d["p"] = compute_p(d.p_prior, d.bore_dust, facts["bore_dust"]["sensitivity"], facts["bore_dust"]["specificity"])
    d["fell"] = decide_fell(d.p, d.V, facts)
    checks = check_list(check_values(d.p, d.V, d.bore_dust, facts), d.tree_id, facts["M"])
    return d, checks


# Current pipeline (saved models).
current = [load_estimators(p) for p in (SIZE_ESTIMATORS_PATH, BIOMASS_MODEL_PATH, INFESTATION_MODEL_PATH)]
dA, clA = pipeline(*current)

# x10 rule: re-clean train/ and refit the same models in memory.
cs.clean_measurements = x10_rule
felled = clean_felled(pd.read_csv(TRAIN + "felled_trees.csv"))
inspected = clean_inspected(pd.read_csv(TRAIN + "inspected_trees.csv"))
district = clean_district(pd.read_csv(TRAIN + "district_trees.csv"))
size_new = fit_size_estimators([felled, inspected, district])
bio_new = fit_biomass_model(felled)
inspected_new = prepare_inspected(pd.read_csv(TRAIN + "inspected_trees.csv"), size_new)
inf_new = fit_infestation_model(inspected_new)
dB, clB = pipeline(size_new, bio_new, inf_new)

lin_old, lin_new = current[1].regressor_.named_steps["linear"], bio_new.regressor_.named_steps["linear"]
print("biomass formula old:", round(lin_old.intercept_, 3), lin_old.coef_.round(5))
print("biomass formula new:", round(lin_new.intercept_, 3), lin_new.coef_.round(5))
print("felled trees used for biomass:", len(felled.dropna(subset=["diameter_cm", "height_m", "biomass_kg"])))

raw = pd.read_csv(TRAIN + "district_trees.csv")
rd = pd.to_numeric(raw.diameter_cm, errors="coerce")
rh = pd.to_numeric(raw.height_m, errors="coerce")
rd, rh = rd.where(rd <= 100, rd / 10), rh.where(rh <= 60, rh / 10)
small = ((rd > 0) & (rd < 5)) | ((rh > 0) & (rh < 5))
print(f"\ndistrict trees with a raw value < 5: {int(small.sum())}")
print(pd.DataFrame({
    "tree": dA.tree_id[small], "d_raw": rd[small], "h_raw": rh[small],
    "d_now": dA.diameter_cm[small].round(1), "d_x10": dB.diameter_cm[small].round(1),
    "h_now": dA.height_m[small].round(1), "h_x10": dB.height_m[small].round(1),
    "V_now": dA.V[small].round(1), "V_x10": dB.V[small].round(1),
    "fell": dA.fell[small].astype(str) + "->" + dB.fell[small].astype(str),
}).to_string(index=False))

print(f"\nother trees: max |dV| CHF {(dA.V - dB.V)[~small].abs().max():.2f}, max |dp| {(dA.p - dB.p)[~small].abs().max():.4f}")
print("trees changing fell:", int((dA.fell != dB.fell).sum()))
print("check list same 60 trees:", set(clA.tree_id) == set(clB.tree_id),
      "| same first 10:", list(clA.tree_id[:10]) == list(clB.tree_id[:10]),
      "| positions changed:", int((clA.tree_id.values != clB.tree_id.values).sum()))
sA, sB = decision_summary(dA.p, dA.V, dA.fell, facts), decision_summary(dB.p, dB.V, dB.fell, facts)
for key in ["n_felled", "net_saving", "loss_plan"]:
    print(f"{key}: {sA[key]:.1f} -> {sB[key]:.1f}")

b, i = repeated_cv_biomass(felled), repeated_cv_infestation(inspected_new)
print(f"\nx10, 10 x 5-fold CV: RMSE {b.rmse_kg.mean():.2f} ± {b.rmse_kg.std():.2f} kg, "
      f"AUC {i.auc.mean():.4f}, log-loss {i.log_loss.mean():.4f}  (now: 69.47 ± 10.01, 0.8008, 0.5371)")
