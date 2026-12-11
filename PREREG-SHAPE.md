# Pre-registration, step 0.14.0: is soybeans' half-to-half zigzag in heat sensitivity a change of shape or of sensitivity?

PREREG-MARKER: corn-heat-tolerance-0.14.0-shape-prereg

Written 2026-12-11 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com), before any value of this step was computed. No human expert has checked
it. Text CC BY 4.0; code Apache-2.0. Code: `shape.py`, `test_shape.py`, `fetch_deps_sh.py`.
`fetch_deps_sh.py` refuses to read any data until this file, with the marker above, is public on
`main`.

## Why

Step 0.13.0 ([result](docs/result-0.13.0.md)) split 1960-2019 into four 15-year halves, each
partialled on its own (county-by-half effects, state-by-half quadratic trends), and measured each
county's own multiple-regression slope of log soybean yield on degree days above 30 C (KDD, with
GDD, P and P^2, March-August, 12 Midwest states, 788 balanced counties). The mean slope, in % of
yield per degree day, **zigzags**: 0.86 (1960-74), 0.63 (1975-89), 0.87 (1990-2004), 0.57
(2005-19). The two low halves hold the large Corn Belt droughts (1980, 1983, 1988; 2012). Also,
the well-identified counties' loss per degree day nearly doubled from 1975-89 to 1990-2004 (the
"spike", ratio 1.89) and then fell.

If log yield falls **less than linearly** in the hottest years (the loss "saturates"), a half that
contains extreme years shows a flatter *linear* slope even if the crop's response never changed. A
zigzag would then be a change in the heat a period happened to see, read through a curved
response, not a change in sensitivity. Rolling-window and split-period studies of adaptation to
heat (e.g. Raghuram & Coffel, ERL 2026; Keane & Neal, QE 2020) compare periods with different
extreme years, so this matters for how their changes are read. We found no published test of
this for county-level own slopes (searches listed in the result note).

## Design (applied identically to soybeans, KDD > 30 C, and corn, KDD > 29 C)

Sample, specification and groups exactly as 0.13.0 (`placebo.pair_window` on the 0.12.0 sample;
groups = the 0.12.0 two-window classification: residual KDD sd above the median in both 30-year
windows). Halves H1 1960-74, H2 1975-89 (placebo window E), H3 1990-2004, H4 2005-19 (window L).
Three arms, each re-estimating every county's own slopes in every half:

- **base**: 0.13.0 unchanged.
- **drop**: in each half each county loses its own N = 2 rows with the highest raw KDD (ties: the
  earlier year goes first), *before* partialling. Selection on the regressor leaves a linear slope
  unbiased: a linear response gives the same zigzag; a flattening one gives a smaller one.
- **quad**: KDD^2 / 100 is added as a fifth weather column (partialled like the others) and each
  county-half response is evaluated at a common point, the county's mean raw KDD over all its
  1960-2019 rows (kref): m = b_KDD + 2 b_KDD2 kref / 100. A stable curve gives the same m in every
  half whatever heat each half saw.

All three arms are compared on the **common set** of each window: counties with own values in both
halves in all three arms (counties lost relative to base are reported).

Statistics (group means of own values over the common set):

- Zigzag Z = ((a1 + a3) - (a2 + a4)) / (a1 + a2 + a3 + a4), a_h = minus the all-county mean in
  half h. Z_base, Z_drop, Z_quad; dZ_drop = Z_drop - Z_base, dZ_quad = Z_quad - Z_base.
- Spike S = identifiable-group mean in H3 / in H2, per arm.
- Curvature: mean own b_KDD2 per half (quad arm, all counties), and its average over the four
  halves, curv_mean (positive = the loss per degree day shrinks as KDD rises).
- County (cluster) bootstrap, 200 draws, seed 20261211, balanced set fixed, every arm re-run on
  every draw (paired dZ). Medians, the ident/nonident zigzags, the years each county dropped and
  the two hottest sample-mean years per half are reported, not graded.

## Gates (all must pass, or there is no reading)

- **G1** (both crops): base-arm half slopes equal `placebo.py`'s on the same sample (scaled max gap
  <= 1e-9), the groups are identical, the number of counties with slopes in both halves equals
  0.13.0's (soy 788 / 786, corn 867 / 863) and the base group means (all, identifiable, not
  identifiable; both halves of both windows) equal the published 0.13.0 values (relative 1e-6).
- **G2** (both crops): every group on every window's common set has >= 100 counties; every path
  value and curvature is finite.
- **G3** (soy): Z_base > 0 (the zigzag is present on the common set).
- **G4** (both crops): every all-county half mean is negative in every arm, and the identifiable
  group's H2 and H3 means are negative in every arm.

## Predictions (MV2's expectations, graded mechanically)

- **SP1** (soy): Z_drop < Z_base.
- **SP2** (soy): Z_quad < Z_base.
- **SP3** (soy): the spike survives both arms: S_drop > 1 and S_quad > 1 (1990-2004 had few
  extreme years, so a saturation story should not explain it).
- **SP4** (soy): curv_mean > 0.
- **SP5** (corn): curv_mean > 0.

## Reading (soybeans; corn's is reported with the same rule)

From the 5-95% bootstrap intervals of the paired differences:

- **"shape"**: the 95th percentile of dZ_drop AND of dZ_quad is below 0. The zigzag is at least
  partly a change in which extremes each period saw, read through a response that flattens at high
  heat; half-to-half (and window-to-window) changes in a linear heat slope are then not clean
  measures of changing sensitivity, and the size of the shrinkage says how much of the zigzag that
  explains.
- **"sensitivity"**: neither 95th percentile is below 0. Removing each county's hottest years or
  fixing the evaluation point does not shrink the zigzag: the loss per degree day itself differed
  between the halves (or the curvature is too poorly measured to say otherwise; the intervals will
  show which).
- **"mixed"**: exactly one of the two is below 0. The arms disagree; dropping years and modelling
  curvature see different things (for example, curvature present only above the range most counties
  see), and neither reading is supported.
- Fewer than 160 of 200 draws completing gives "unresolved: bootstrap incomplete".

What the spike outcome means: if SP3 holds, the well-identified counties' 1990-2004 rise is not a
shape artefact and stays a real period change to explain; if it fails in an arm, that arm says the
rise was at least partly produced by the extremes of 1975-89.

## Dry run (in `test_shape.py`)

Synthetic panels of 60 counties with KDD extremes of +300 degree days in 1983, 1988 and 2012. In a
"saturation" world (one curved response, log yield = -0.008 d + 8e-6 d^2) the base zigzag is about
0.17, both arms remove it (|Z| < 0.06), the curvature is recovered (true 0.0008) and the shape
alone makes the identifiable group's H3/H2 ratio look like a rise (> 1.15) that the drop arm
removes. In a "sensitivity" world (a linear slope that really alternates, -0.009 / -0.006) the
zigzag is about 0.20 in every arm. The tests also check that the base arm equals `placebo.py`
exactly and that the dropped years are the extremes.

## Limits named in advance

Fifteen-year halves leave about nine residual degrees of freedom per county in the quad arm, so
own curvatures are noisy and only group means and their bootstrap intervals are read; dropping
each county's two hottest years also drops some identifying variation, and with KDD measured with
error that biases the drop arm toward a smaller slope in the halves that lose the most variation
(against SP1); one curvature form (quadratic) and one N (2); the common set drops counties whose
heat in a half is too rare to fit the arms; drought and heat coincide in the extreme years, and
this step cannot separate a flattening heat response from a drought interaction; round-year halves;
one specification and balanced sample, as in 0.13.0.
