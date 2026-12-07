# Result 0.10.0: which modelling choice turns soybeans' rise into a fall?

Graded 2026-12-07 (UTC) from the output of job `estdep-v1` (run on MV2's Inspiron computer,
2026-12-06 05:48Z to 11:14Z; all four steps exit 0; 15 unit tests passed before the main step).
Pre-registration: [PREREG-ESTDEP.md](../PREREG-ESTDEP.md) (marker
`corn-heat-tolerance-0.10.0-estdep-prereg`, public on `main` before the job started; `fetch_deps_ed.py`
checked it). Results file, copied unchanged: [docs/results/estdep_results.json](results/estdep_results.json).
Graded exactly as `grade()` and `reading()` in `estdep.py` graded it; nothing is re-graded.

By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human
expert has checked it yet. Text CC BY 4.0.

## Verdict

**Reading (as coded): "shared: detrend, std, agg, weather, season".** All three gates passed. Four of
five predictions held (EP3 failed). Aggregation (`agg`: one pooled regression versus the mean of
per-county regressions) is the largest switch for both crops and decides soybeans' sign in 61 of 64
specifications, but it is not "decisive" under the pre-registered rule, for two reasons: five of the
six switches have bootstrap intervals that exclude zero (the rule needs exactly one), and `agg`'s
share of the summed absolute Shapley values is 49.93% (the rule needs at least 50%).

## Data

USDA NASS county yields and NOAA nClimGrid weather, 12 Census Midwest states, windows 1960-1989 (E)
and 1990-2019 (L), log yield. Corn: 110,832 county-years in 2,299 counties nationally, 952 Midwest
counties in the estimation blocks, 867 balanced; threshold 29 C. Soybeans: 90,976 county-years in
2,093 counties, 941 in the blocks, 788 balanced; threshold 30 C. The NASS stream failed once on a
truncated download and succeeded on the second attempt (0 conflicting records). `rcx.py` was fetched
from `main` (as `fetch_deps_ed.py` is written); gate G2 confirms it reproduces the published 0.8.0
values.

## Gates

| Gate | Soybeans | Corn |
|---|---|---|
| G1: cell A equals `cornheat_model.fit` (1e-6 relative) | pass (gap 1.4e-11) | pass (8.1e-12) |
| G2: cell B equals `rcx.py` log form (1e-6 relative) | pass (3.7e-16) | pass (3.6e-16) |
| G3: soybean conflict present (R_A > 1, R_B < 1) | pass (1.397, 0.739) | - |

Gaps to the published results files (reported, not gated): soybeans A 1.1e-14, B 3.7e-16; corn A
2.5e-15, B 3.6e-16. The NASS revisions since 0.6.0 and 0.8.0 did not move the corner values.

## The decomposition

R is the KDD coefficient of 1990-2019 over that of 1960-1989 (above 1 = more loss per hot degree
day). Shapley values split R_B - R_A among the six switches and sum to it exactly. Intervals: 200
county-bootstrap draws (seed 20261205, 200 of 200 succeeded for each crop), 5th-95th percentiles.

| Switch | Soybeans Shapley | 5-95% | Corn Shapley | 5-95% |
|---|---|---|---|---|
| detrend | +0.092 | +0.078 to +0.106 | +0.086 | +0.071 to +0.102 |
| std | -0.076 | -0.087 to -0.065 | -0.039 | -0.046 to -0.031 |
| **agg** | **-0.421** | -0.465 to -0.368 | **-0.183** | -0.222 to -0.152 |
| weather | -0.102 | -0.121 to -0.082 | -0.085 | -0.098 to -0.073 |
| season | -0.139 | -0.150 to -0.126 | -0.041 | -0.051 to -0.032 |
| sample | -0.014 | -0.032 to +0.003 | -0.001 | -0.012 to +0.010 |
| total R_B - R_A | -0.659 | -0.733 to -0.594 | -0.263 | -0.314 to -0.223 |

R_A (pooled panel, 0.6.0 corner): soybeans 1.397 (5-95% 1.343-1.454), corn 1.059 (1.024-1.100).
R_B (per-county log estimator, 0.8.0 corner): soybeans 0.739 (0.703-0.780), corn 0.795 (0.763-0.826).
`agg` was the largest switch in 200 of 200 draws for both crops.

Share of summed |Shapley| carried by `agg`: soybeans 49.93%, corn 42.10%.

## Sign split (each switch's 32 cells on each side)

| Switch | Soybeans: share of its A-side cells with R > 1 | B-side cells with R < 1 | Corn: A side R > 1 | B side R < 1 |
|---|---|---|---|---|
| detrend | 0.50 | 0.41 | 0.22 | 0.47 |
| std | 0.56 | 0.47 | 0.41 | 0.66 |
| **agg** | **1.00** (32 of 32) | **0.91** (29 of 32) | 0.72 (23 of 32) | 0.97 (31 of 32) |
| weather | 0.59 | 0.50 | 0.50 | 0.75 |
| season | 0.59 | 0.50 | 0.41 | 0.66 |
| sample | 0.53 | 0.44 | 0.38 | 0.63 |

Soybeans: 35 of 64 cells show a rise. Every one of the 32 pooled cells shows a rise (R from 1.016 to
1.481); 29 of the 32 county-mean cells show a fall (R from 0.636 to 1.056). The three county-mean
cells that still rise (masks 5, 37, 39: R 1.027, 1.056, 1.005) all use the per-county linear trend,
the project's weather terms and the March-August season. Corn: 24 of 64 cells rise; the 9 pooled
cells that fall all use the state quadratic trends (masks 8, 10, 24, 26, 40, 42, 50, 56, 58), and 8
of them use the paper's weather terms; one county-mean cell rises (mask 37, R 1.002).

## Predictions (graded by `grade()`)

| | Prediction | Outcome | Held |
|---|---|---|---|
| EP1 | soybeans: `agg` has the largest abs. Shapley | `agg` (-0.421; next season -0.139) | yes |
| EP2 | soybeans' `agg` Shapley < 0 | -0.421 | yes |
| EP3 | abs. `season` Shapley < 0.10 for both crops | soybeans -0.139, corn -0.041 | **no** |
| EP4 | `agg` decides soybeans' sign (>= 0.75 / >= 0.75) | 1.00 / 0.91 | yes |
| EP5 | corn's largest switch equals soybeans' | `agg` for both | yes |

Four of five held. EP3 failed: for soybeans the season window (March-August versus April-September)
moves R by 0.14, more than the 0.10 we guessed; for corn it stays small.

## What it means (descriptive; not part of the grading)

- On one data set, the choice between pooling counties into one regression and averaging per-county
  regressions carries half of the gap between a 40% rise and a 26% fall in soybeans' heat
  sensitivity, and alone it sets the sign in 61 of 64 combinations of the other five choices. For
  corn it is also the largest switch (42% of the gap) but sets the sign less cleanly (23 of 32 pooled
  cells rise).
- A pooled regression with county effects weights each county by how much its heat exposure varies
  within the window; the mean of county slopes weights counties equally. That the two disagree in
  sign suggests that counties with large swings in extreme heat moved differently from the typical
  county (a Simpson-type effect). This step does not test that mechanism; it is a candidate for a
  later pre-registered step.
- The pre-registered reading is "shared", not "decisive": the other four non-sample switches are
  each small but clearly non-zero, and the per-county linear trend pushes the other way (+0.09 for
  both crops). We report the reading as coded.
- Season matters more for soybeans than we expected (EP3 failed), which fits soybeans' later
  seed-fill period: whether September heat counts changes their measured trend.

## Limits

County data and fixed seasons; two 30-year windows only; the six switches are those that separate
this project's two estimators, not every choice in the literature (no long differences, no spatially
varying coefficients, no humidity or vapour-pressure terms beyond P and P^2). Shapley values average
interactions over all switching orders. The bootstrap holds the balanced county set fixed. Ratios of
two window coefficients are descriptions, not tests of adaptation. Carried out with AI agents
working in MV2's name; no human expert has checked it yet.
