# Pre-registration: step 0.11.0, is the pooled-versus-averaged reversal a weighting effect?

PREREG-MARKER: corn-heat-tolerance-0.11.0-wdecomp-prereg

Written 2026-12-07 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.), before any value of
this step was computed. Code: `wdecomp.py`, tests: `test_wdecomp.py`, dependencies: `fetch_deps_wd.py`
(it refuses to run until this file, with the marker above, is public on `main`, and fetches `estdep.py`
and the six modules it imports at the v0.16.0 commit `1c1d650c`, checking each file's git blob sha).
Code Apache-2.0, text CC BY 4.0. No human expert has checked this design.

## The question

Step 0.10.0 (`PREREG-ESTDEP.md`, graded in `docs/result-0.10.0.md`) found that of the six choices
separating this project's two estimators, one, pooling counties into a single regression versus
averaging per-county slopes, carries the largest part of soybeans' gap (Shapley -0.421 of -0.659) and
sets the sign in 61 of 64 cells. On the balanced county set with corner A's other choices, the pooled
cell (mask 32) gives soybeans R = 1.373 (a rise in loss per hot degree day from 1960-1989 to 1990-2019)
and the county-mean cell (mask 36) gives R = 0.900 (a fall); corn 1.055 against 0.959.

This step asks why. A pooled regression with county effects is an exact weighted mean of county slopes
(Frisch-Waugh-Lovell; the point of Gibbons, Suarez Serrato & Urbancic, "Broken or Fixed Effects?",
J. Econometric Methods 2019, and of Keane & Neal, Quantitative Economics 2020, for the level of heat
sensitivity). Writing \(\tilde x_{it}\) for county \(i\)'s KDD residualised on the other weather
columns over the whole pooled window,

    b_pool = sum_i w_i bt_i,   w_i = S_i / sum_j S_j,   S_i = sum_t xt_it^2,   bt_i = sum_t xt_it y_it / S_i.

A county's weight is its share of the window's residual KDD variation. The mean estimator is
\((1/n)\sum_i b_i\) with \(b_i\) the county's own multiple-regression slope. So the ratio of two
windows can reverse between the two estimators for three reasons, and only three:

| Switch | 0 | 1 |
|---|---|---|
| nuis | pooled-residualised county slopes \(\tilde b_i\) | own county slopes \(b_i\) (county-specific nuisance coefficients) |
| shift | late window uses its own weights \(w_{iL}\) | late window uses the early window's weights \(w_{iE}\) |
| eq | variance weights in both windows | equal weights \(1/n\) in both windows |

Cell (0,0,0) is the pooled estimator (R_P) and cell (1,1,1) the mean estimator (R_M), exactly. When
`eq` is on, `shift` changes nothing (both windows are equal-weighted), so `shift` is nested in `eq`.

## Design

Sample: estdep's balanced county set, corner A's other choices (county-by-window fixed effects and
state-by-window quadratic trends, log yield, GDD(10..b), KDD(>b), P, P^2, March-August; b = 29 C
corn, 30 C soybeans), windows 1960-1989 and 1990-2019, exactly estdep cells 32 and 36. For each crop:

- the per-county \(S_i, w_i, \tilde b_i, b_i\) in each window (`wdecomp_counties_<crop>.csv`);
- all \(2^3 = 8\) cells, the Shapley split of \(R_M - R_P\) into nuis, shift and eq, and the
  fixed-order path P -> nuis -> shift -> eq (its three steps also sum to \(R_M - R_P\));
- county groups: the top quartile by mean weight \((w_{iE} + w_{iL})/2\) against the rest, each
  group's ratio of mean own slopes \(R_g = \bar b_{L,g} / \bar b_{E,g}\) and its weight share;
- states ranked by mean county weight (states with fewer than 10 counties in the sample are listed
  but not ranked);
- a county (cluster) bootstrap of the whole decomposition, 200 draws, seed 20261207, 5th-95th
  percentiles, the balanced set held fixed.

## Gates (no reading unless all pass)

- G1 (both crops): cell (0,0,0)'s two coefficients equal `estdep.estimate(..., "pooled")` and cell
  (1,1,1)'s equal `estdep.estimate(..., "mean")` on the same rows in the same run, within 1e-6
  relative. These are algebraic identities; `test_wdecomp.py` demands 1e-8 on synthetic data with the
  full four-column weather set, so the gate is sized a hundred times looser than the dry run.
- G2 (both crops): every county has rows in both windows and an own slope in both (nothing dropped,
  nothing skipped), so all eight cells use one county set.
- G3: the conflict is present in this run: soybeans R_P > 1 and R_M < 1.

The gaps of R_P and R_M to the published v0.16.0 cells are reported, not gated (a fresh NASS pull may
move them).

## Predictions (graded mechanically by `grade()`)

- WP1 (soybeans): the weighting switches together outweigh the nuisance switch,
  |Shapley(shift)| + |Shapley(eq)| > |Shapley(nuis)|.
- WP2 (soybeans): the sign survives own slopes: the variance-weighted mean of own county slopes
  still rises, cell (1,0,0) R > 1.
- WP3 (soybeans): the top-quartile counties by weight show a rise, \(R_{top} > 1\), and the rest a
  fall, \(R_{rest} < 1\) (the Simpson-type pattern).
- WP4 (soybeans): Kansas, Nebraska and Missouri are all among the four states with the highest mean
  county weight (of states with at least 10 counties in the sample).
- WP5 (corn): WP1 holds for corn as well.

Honest guesses, not results. We do not predict whether the shift between windows or the level of
weighting is the larger part; that is reported as a ranking.

## Reading rule (soybeans; applied by `reading()`)

- "weighting (shift-led)" if |Shapley(shift)| + |Shapley(eq)| > |Shapley(nuis)| and, on the
  fixed-order path, |shift step| > |eq step|; "weighting (level-led)" if the path's eq step is the
  larger; otherwise "nuisance".
- Rankings only, no round cuts and no significance tests (lesson of steps 0.4.0, 0.9.0 and 0.10.0,
  where round-number gates were missed by a hair). The bootstrap intervals and the share of draws with
  each reading are reported alongside.
- If any gate fails: "gates failed: no reading".

## What would be new

A trend in crop heat sensitivity has, to our knowledge, not been decomposed into the variance weights
of a pooled panel. If "weighting" holds, the sign of soybeans' adaptation trend in county panels is a
statement about which counties have the biggest heat swings, and pooled and averaged estimates answer
different questions (heat-exposure-weighted versus county-average adaptation) rather than one of them
being wrong. If "nuisance" holds, the reversal comes from letting each county have its own GDD and
rainfall coefficients, which is a different and more ordinary story. Either is reported in full.

## Limits stated in advance

Two windows, one balanced sample, corner A's other choices only (the decomposition of the agg switch
at other settings of the five remaining choices is not computed); weights are residual sums of squares,
which combine within-county variance and county size in years (the balanced set keeps that spread
small); group ratios use own slopes; Shapley values with one nested switch; the bootstrap holds the
balanced set fixed. A ratio of two window coefficients describes a change, not adaptation.
