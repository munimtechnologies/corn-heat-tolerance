# Pre-registration: step 0.10.0, which modelling choice turns soybeans' rise into a fall?

PREREG-MARKER: corn-heat-tolerance-0.10.0-estdep-prereg

Written 2026-12-05 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.), before any value of
this step was computed. Code: `estdep.py`, tests: `test_estdep.py`, dependencies: `fetch_deps_ed.py`
(it refuses to run until this file, with the marker above, is public on `main`). Code Apache-2.0,
text CC BY 4.0. No human expert has checked this design.

## The question

Two of this project's estimators, run on the same USDA NASS county yields and NOAA nClimGrid weather
(12 Census Midwest states, log yield, windows 1960-1989 and 1990-2019), disagree in sign for soybeans:

| Corner | Step | Estimator | Soybeans R | Corn R |
|---|---|---|---|---|
| A | 0.6.0 (`rcheck.py`) | one pooled panel per window | 1.397 (a 40% rise) | 1.059 |
| B | 0.8.0 (`rcx.py`, log form) | mean of per-county regressions | 0.739 (a 26% fall) | 0.795 |

R is the KDD coefficient of 1990-2019 over that of 1960-1989 (above 1 = more loss per hot degree day).
Published values: `docs/results/rcheck_results.json` (`rc2_joint_mw12`) and `docs/results/rcx_results.json`
(`robustness.soy_mw12.log`, `primary.log`).

Papers on whether crops are adapting to heat disagree (Yu, Miao & Khanna 2021: a fall; Raghuram & Coffel
2026: a rise; Keane & Neal 2020 on slope heterogeneity; Schlenker & Roberts-type pooled panels). Our own
two estimators reproduce that disagreement on one data set. This step asks which of the choices that
separate them carries the sign.

## Design

A and B differ in exactly six choices (level 0 = A, level 1 = B):

| Switch | A | B |
|---|---|---|
| detrend | county-by-window fixed effects + state-by-window quadratic trends (partialled from yield and weather) | per-county linear trend over 1960-2019, removed once from yield and weather; county-by-window means removed |
| std | none | detrended yield divided by its county SD (n - 1) |
| agg | one pooled OLS per window | unweighted mean of per-county OLS slopes |
| weather | GDD(10..b), KDD(>b), P, P^2 | GDD(9..b), KDD(>b) |
| season | March-August | April-September |
| sample | counties with >= 20 of 30 years in a window (`run_cornheat.era_filter`) | rcx's balanced counties (>= 20 years in every 30-year window, fit in all three forms) |

Thresholds b: corn 29 C, soybeans 30 C. All 2^6 = 64 combinations are estimated for each crop. The change
R_B - R_A is split into the six switches by Shapley values (the effect of switching one choice, averaged
over all orders of switching; they sum exactly to R_B - R_A). Also reported: each switch's effect when
switched alone from A and alone into B, and its "sign split" (share of the 32 cells with the switch at A
that show R > 1, and share of the 32 with it at B that show R < 1). Uncertainty: county (cluster)
bootstrap of the whole 64-cell decomposition, 200 draws, seed 20261205, 5th-95th percentiles; the balanced
county set stays the full-sample set.

## Gates (no reading unless all pass)

- G1 (both crops): cell A's two KDD coefficients equal `cornheat_model.fit` on `run_cornheat.era_filter`
  rows, computed in the same run, within 1e-6 relative.
- G2 (both crops): cell B's two coefficients equal `rcx.py`'s own log-form first and last window means on
  its common counties, same run, within 1e-6 relative.
- G3: the conflict is present in this run: soybeans R_A > 1 and R_B < 1.

The gaps to the published results files are reported, not gated (NASS revisions may move them slightly).

## Predictions (graded mechanically by `grade()`)

- EP1: for soybeans, aggregation (`agg`) has the largest |Shapley value| of the six switches.
- EP2: soybeans' `agg` Shapley value is negative (averaging county slopes lowers R).
- EP3: `season` matters little: |Shapley| < 0.10 for both crops.
- EP4: `agg` decides soybeans' sign: >= 75% of the 32 pooled cells show R > 1 and >= 75% of the 32
  county-mean cells show R < 1.
- EP5: corn's largest switch is the same as soybeans'.

These are honest guesses, not results: we expect the pooled-versus-averaged weighting (a Simpson-type
effect of heterogeneous county slopes) to carry the sign, but detrending is a strong rival.

## Reading rule (soybeans; applied by `reading()`)

- A switch's interval "excludes zero" if the bootstrap 5th-95th percentile range of its Shapley value
  does not contain 0.
- "decisive: <switch>" if exactly one switch has an interval excluding zero, |Shapley| share >= 50% of the
  sum of |Shapley| values, and both sign-split shares >= 0.75.
- Otherwise "shared: <switches whose interval excludes zero>"; if none, "unresolved".
- If fewer than 80% of bootstrap draws succeed: "unresolved: bootstrap incomplete".
- If any gate fails: "gates failed: no reading".

## What would be new

If one choice decides the sign, the soybean (and possibly corn) adaptation debate reduces to a single
modelling decision that can be argued on its merits, and published trends in crop heat sensitivity can be
re-read through it. A "shared" or "unresolved" outcome is also reported in full.

## Limits stated in advance

County data, fixed seasons, two windows only; the six switches are the ones that separate our two
estimators, not every choice in the literature; Shapley values attribute interactions by averaging; the
bootstrap holds the balanced set fixed; heat only (no vapour-pressure or drought terms beyond P, P^2).
