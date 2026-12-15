# corn-heat-tolerance

An open, pre-registered test of one question: **has the sensitivity of US corn yields
to extreme heat changed in the drought-tolerant-hybrid era (2011-2025)?** Earlier work
found that corn's heat tolerance peaked around 1960 and has declined since. Their data
end between 2005 and 2019. This project extends the test through the 2025 harvest
using public county data. Published studies also disagree about the direction: a 2021
long-difference study in log yields reports that corn's loss per extreme-heat degree day
fell by about half since 1960, and a 2026 rolling-window study in yield levels reports
that it rose by about 20%. Steps 0.6.0, 0.7.0 and 0.7.1 test both on the same data,
steps 0.8.0 and 0.8.1 test whether the difference in yield scale (levels versus
proportions) explains the contradiction, step 0.10.0 asks which modelling choice
decides the sign for soybeans, step 0.11.0 asks why that choice flips it, step 0.12.0
asks whether soybeans' county-average fall tracks the heat variation that identifies each
county's slope rather than adaptation, step 0.13.0 asks whether the convergence 0.12.0
found between well- and poorly identified counties is a change between the two periods or
appears inside any 30-year window, and step 0.14.0 asks whether soybeans' half-to-half zigzag
in heat sensitivity is a change in the shape of the heat response or in sensitivity itself.

**Soybeans' zigzag sits in each county's hottest years, but the response does not flatten
(2026-12-15):** step 0.14.0 ([docs/result-0.14.0.md](docs/result-0.14.0.md)) re-estimated every
county's own slopes in the four 15-year halves of 0.13.0 three ways: unchanged, without each
county's two hottest years per half, and with a squared heat term evaluated at a common point.
Gates G1-G4 passed (0.13.0 reproduced exactly); three of five predictions held; the pre-registered
reading for soybeans is **"mixed"** (and for corn). Dropping each county's two hottest years
**removes the soybean zigzag entirely** (index Z 0.183 to 0.000; paired change -0.182, 5-95% -0.256
to -0.106), while the squared term shrinks it less (0.126; change -0.057, -0.108 to +0.004). **SP4
and SP5 failed:** the expected flattening is absent; within counties the loss per degree day grows
with heat in both crops (mean curvature soybeans -0.022, corn -0.018, intervals below zero). The
well-identified counties' 1990-2004 spike survives both arms (S 1.68 and 1.55). Post hoc: dropping
the hottest years mostly lowers the steep halves without big droughts (1960-74 0.87 to 0.47,
1990-2004 0.87 to 0.59), where curvature is also most negative; part of this can be
measurement-error attenuation.

**The convergence is two episodes, not a trend and not an estimator artefact (2026-12-11):**
step 0.13.0 ([docs/result-0.13.0.md](docs/result-0.13.0.md)) split each 30-year window into
15-year halves and recomputed the 0.12.0 group ratios between the halves, with group membership
taken from the other window. Gates G1-G4 passed (the 0.12.0 values reproduced exactly); four of
five predictions held; the pre-registered reading for soybeans is **"mixed"**: the 0.12.0 pattern
(well-identified counties' loss per hot degree day rising, the rest falling) appears inside
1960-1989 (R 1.01 against 0.59) but **reverses inside 1990-2019** (R 0.41 against 1.03; contrast
-0.62, 5-95% -0.90 to -0.48), so comparing two sub-periods does not produce it on its own ("mixed"
in 142 of 200 bootstrap draws, "period change" in 58, never "mechanical"). PP3 failed: the 0.12.0
tertile reversal does not reproduce inside either window. A post hoc reading of the four halves:
the poorly identified counties' fall happened between 1960-74 and 1975-89 and stayed flat; the
well-identified counties' rise is one 1990-2004 episode (loss per hot degree day 0.56% to 1.06%,
then 0.42% in 2005-19). Corn's reading is also "mixed".

**Soybeans' fall does not follow the drop in heat variation (2026-12-08):** step 0.12.0
([docs/result-0.12.0.md](docs/result-0.12.0.md)) measured, for each of 788 soybean and 867 corn
counties, the year-to-year heat (KDD) variation that identifies its own heat slope in 1960-1989
and 1990-2019. That variation fell in 94.5% of soybean counties (median residual sd 7.90 to 6.18).
Measurement error in gridded heat, or a convex response, would put the fall in loss per hot
degree day where the variation fell most. **It sits at the other end, in both crops:** soybeans
R = 1.070 where variation fell most, 0.854 in the middle third, 0.748 where it fell least (corn
1.110, 0.908, 0.843), with the reverse ordering in 0 of 200 bootstrap draws, so IP1 and IP5
failed. Counties well identified in both windows rise (soybeans R 1.401, corn 1.115); the rest
fall (0.660, 0.858); fixed precision weights give soybeans a rise (1.131). Gates G1-G4 passed;
three of five predictions held; the pre-registered reading is **"mixed"** for soybeans (and for
corn, reported) in all 200 draws.

**Soybeans' flip needs two choices at once (2026-12-08):** step 0.11.0
([docs/result-0.11.0.md](docs/result-0.11.0.md)) wrote the pooled coefficient as an exact
weighted mean of county slopes (weights = each county's share of residual heat variation) and
split the move from the pooled ratio (soybeans R = 1.373, a rise) to the county-mean ratio
(R = 0.900, a fall) into three switches: own versus pooled-residualised county slopes, the
late window's weights, and variance versus equal weights. Gates G1-G3 passed (identities to
3e-15). Four of five predictions held; **WP1 failed and the pre-registered reading for soybeans
is "nuisance"** (own slopes, Shapley -0.296, against weighting 0.267; "nuisance" in 143 of 200
bootstrap draws). Corn's reading is "weighting (level-led)" in all 200 draws. The top quarter of
soybean counties by weight (mostly Kansas and Missouri; 61-65% of all weight) rises (R 1.57)
while the other 591 counties fall (R 0.77). A post hoc reading of the graded cells (not a
re-grade): neither switch alone removes soybeans' rise (own slopes 1.262, equal weights 1.371);
only both together give 0.900, an interaction of -0.361, about 76% of the gap (5-95% -0.419 to
-0.303 over the 200 published bootstrap draws, the largest of the three parts in every draw;
[docs/results/wd_interact.json](docs/results/wd_interact.json), 2026-12-08).

**Pooling or averaging counties sets the sign of soybeans' heat trend (2026-12-07):** step
0.10.0 ([docs/result-0.10.0.md](docs/result-0.10.0.md)) ran all 64 combinations of the six
choices that separate this project's pooled panel (soybeans R = 1.40, a 40% rise) from its
per-county log estimator (R = 0.74, a 26% fall) on the same county data, and split the gap by
Shapley values with a 200-draw county bootstrap. Aggregation (one pooled regression versus the
mean of per-county regressions) is the largest switch for both crops (soybeans -0.42 of the
-0.66 gap; corn -0.18 of -0.26) and was largest in all 200 draws. For soybeans **all 32 pooled
cells show a rise and 29 of 32 county-mean cells show a fall**. Gates G1-G3 passed and four of
five predictions held (EP3 failed: the season window moves soybeans' R by 0.14). The reading
as coded is **"shared: detrend, std, agg, weather, season"**, not "decisive": five switches
have intervals excluding zero, and aggregation carries 49.93% of the summed absolute Shapley
values, just under the 50% the rule required.

**On the authors' own data, the 2026 rise is a yield-scale effect too (2026-12-04):** step
0.8.1 ([docs/result-0.8.1.md](docs/result-0.8.1.md)) re-ran Raghuram & Coffel's own pipeline
on their own Zenodo archive (pooled 45 km Midwest cells, 31 rolling 30-year windows). Unchanged,
it reproduces their rise: R = 1.16 between the end windows (1.17 on their trend line, whose slope
and intercept we match). With only the yield scale changed, the same estimator shows a **28%
fall relative to trend yield** (24% on the trend line) and an 11% fall in logs, while trend yield
grew 1.67-fold. Five of five predictions held. **Gate RG1 failed as coded**: the comparison with
their saved window table paired only 2 of 31 rows. A post hoc check on 2026-12-05
([docs/note-0.8.1-rg1.md](docs/note-0.8.1-rg1.md), not a re-grade) confirmed the cause: their
table names windows by first year and ours by last year; aligned, **all 31 saved windows match our
re-run of their unchanged step to 7e-15** (relative). Without 2012, their unchanged pipeline shows
no rise (R = 0.95, trend slope p = 0.79).

**The 2026 rise is a yield-scale effect on independent data (2026-12-03):** step 0.8.0
([docs/result-0.8.0.md](docs/result-0.8.0.md)) ran the 2026 study's own estimator
(per-county regressions in 31 rolling 30-year windows, averaged over 867 Midwest
counties) and changed only the yield scale. In yield levels, corn's loss per degree day
above 29 °C rose 10% from 1960-1989 to 1990-2019. On the same counties, measured as a
share of trend yield it **fell 26%**, and in logs it fell 20%; to 2025 the relative fall
is 31%. Trend yield grew 1.64-fold between the window midpoints, so a constant share lost
per hot day would have shown a 64% "rise" in levels. Five of five predictions held, and the
pre-registered verdict is "scale". The level-form rise itself is fragile here (none without
2012). Step 0.7.1 ([docs/result-0.7.1.md](docs/result-0.7.1.md)) replicated the 2021
long-difference fall on its authors' exact variables at 42% for both crops (they report 58%
and 55%), five of five predictions holding. A post hoc reading there: for corn the
proportional fall survives within states (-0.40), for soybeans it mostly does not (-0.12). On
proportional scales, no estimator in this project shows a rise in corn's heat sensitivity.

**The dry-county gap is soybeans (2026-12-04, no graded reading):** step 0.9.0
([docs/result-0.9.0.md](docs/result-0.9.0.md)) re-tested step 0.3.0's dry-versus-wet
county result. Gate GD2 failed (194 wet counties in the balanced panel, 200 required), so no
reading is drawn. Four of five predictions held: on a balanced panel corn changed alike in dry
and wet counties after 2010 (p = 0.74) and the gap comes from soybeans; the 1951-1980 vs
1981-2010 placebo moved the other way but not significantly (p = 0.15, DY5 failed).

**First results (2026-12-02 and 2026-12-03):** step 0.1.0 came out "no detectable change"
with all five pre-registered predictions holding ([docs/result-0.1.0.md](docs/result-0.1.0.md)).
A dated post hoc note ([docs/note-0.1.0-variance.md](docs/note-0.1.0-variance.md)) shows
that this verdict used a conservative fallback variance, triggered by a nuisance trend
column; with the two-way variance on the tested coefficients, corn's easing (about a third
less loss per extreme degree day in 2011-2025 than in 1981-2010) has p 0.037 instead of
0.076. The verdict is not re-graded. Step 0.2.0 ([docs/result-0.2.0.md](docs/result-0.2.0.md))
found that **soybeans eased too**: the corn-minus-soybean change is "no detectable
difference" (p 0.30, and in every reported variant), four of five predictions holding.
So the post-2010 easing is not specific to corn and shows no sign of a drought-tolerant
hybrid effect at national scale. Step 0.4.0 found no detectable dryland-versus-irrigated
difference, six of six predictions holding and one soybean gate failing
([docs/result-0.4.0.md](docs/result-0.4.0.md)). Step 0.3.0 found no difference between
the states with high and low drought-tolerant adoption. Its secondary test, against
MV2's prediction, found a corn-minus-soybean gap in the driest third of counties
([docs/result-0.3.0.md](docs/result-0.3.0.md)). A post hoc note (2026-12-03,
[docs/note-0.3.0-decomposition.md](docs/note-0.3.0-decomposition.md)) shows that about
98% of that gap comes from soybeans: corn's heat loss eased by the same amount in dry and
wet counties. Step 0.9.0 tested this (above). Step 0.7.0 replicated the direction of the 2021
long-difference fall at about half its size and found that more than half of it
disappears within states ([docs/result-0.7.0.md](docs/result-0.7.0.md)).

**The 2026 rise is not detected in a pooled log panel (2026-12-03):** step 0.6.0
([docs/result-0.6.0.md](docs/result-0.6.0.md)) re-tested the reported ~20% rise in Midwest
corn's heat sensitivity (1960-1989 vs 1990-2019) on independent data in log yields. Corn's
coefficient grew 6% (p 0.64-0.72), "rise in direction only"; with 2020-2025 added it did not
grow at all (ratio 0.99), so prediction RC3 failed. Soybeans' coefficient grew 40% (p 0.04).
The corn-minus-soybean change is "no detectable difference" (p 0.056, in corn's favour),
and corn in the fastest-warming counties changed no differently from corn in the slowest.
Four of five predictions held, three of three gates passed. The intervals are wide: a 20%
proportional rise is not excluded. Across 46 rolling 30-year windows, corn's coefficient
stays between 4% below and 10% above its 1951-1980 value. Step 0.10.0 later showed that
soybeans' 40% rise here belongs to the pooled estimator (above).

By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
Code Apache-2.0; text and derived tables CC BY 4.0.

- Pre-registration 0.1.0 (corn): [PREREG.md](PREREG.md), committed before any data were read.
  **Result:** [docs/result-0.1.0.md](docs/result-0.1.0.md). **Post hoc note:**
  [docs/note-0.1.0-variance.md](docs/note-0.1.0-variance.md).
- Pre-registration 0.2.0 (soybeans as the comparison crop): [PREREG-SOY.md](PREREG-SOY.md),
  committed before any soybean data were read and before any corn result existed.
  **Result:** [docs/result-0.2.0.md](docs/result-0.2.0.md).
- Pre-registration 0.3.0 (where drought-tolerant corn was adopted most):
  [PREREG-DT.md](PREREG-DT.md), committed before any result of 0.1.0 or 0.2.0 existed.
  **Result:** [docs/result-0.3.0.md](docs/result-0.3.0.md). **Post hoc note:**
  [docs/note-0.3.0-decomposition.md](docs/note-0.3.0-decomposition.md).
- Pre-registration 0.4.0 (dryland versus irrigated fields in the same county):
  [PREREG-IRR.md](PREREG-IRR.md), committed before any earlier result existed and before
  any irrigated or non-irrigated yield was read. **Result:**
  [docs/result-0.4.0.md](docs/result-0.4.0.md).
- Pre-registration 0.6.0 (replication of Raghuram & Coffel, *Environ. Res. Lett.* 2026):
  [PREREG-RC.md](PREREG-RC.md), committed before any result of this project existed. It
  tests whether their reported rise in corn's heat sensitivity (1960-1989 vs 1990-2019)
  appears with independent weather data, whether it is specific to corn (soybeans as the
  control), whether it persists with 2020-2025 added, and whether it follows local
  warming. **Result:** [docs/result-0.6.0.md](docs/result-0.6.0.md). Version 0.5.0 is
  reserved for the FSA practice-yield step
  ([docs/step-c-sources-addendum.md](docs/step-c-sources-addendum.md)).
- Pre-registration 0.7.0 (reconciliation with Yu, Miao & Khanna, *Sci. Rep.* 2021):
  [PREREG-LD.md](PREREG-LD.md), committed before any result of this project existed. Their
  "flexible long difference" (1958-62 vs 2013-17) identifies a change in heat sensitivity
  from whether hotter counties' yields grew faster. The step tests whether that fall
  replicates, and whether it shrinks when counties are compared only within their own
  state (regional catch-up rather than heat adaptation), for corn and soybeans.
  **Result:** [docs/result-0.7.0.md](docs/result-0.7.0.md).
- Pre-registration 0.7.1 (Yu et al.'s exact variables): [PREREG-LD-YU.md](PREREG-LD-YU.md),
  committed on 2026-11-25 before any result existed. It repeats the 0.7.0 test with
  their own definitions (April-September, degree days 0-29 C and above 29 C for both
  crops, rainfall as shortfall below and excess above 42 cm, counties kept if present in
  both periods) and grades the replication of the size of their fall.
  **Result:** [docs/result-0.7.1.md](docs/result-0.7.1.md).
- Pre-registration 0.8.0 (is the 2026 rise a matter of yield scale?):
  [PREREG-RCX.md](PREREG-RCX.md), committed on 2026-11-27 before any result existed.
  Raghuram & Coffel's estimator works on yields in levels, detrended and divided by one
  full-series standard deviation. If a hot degree day costs the same share of the crop
  in every decade, that estimator shows a "rise" as large as the growth in trend yield.
  The step runs their estimator (per-county OLS in 31 rolling 30-year windows, averaged
  over counties) on this project's data three ways, changing only the yield scale
  (level, relative to trend, log), and grades whether the rise disappears on a
  proportional scale. **Result:** [docs/result-0.8.0.md](docs/result-0.8.0.md).
- Pre-registration 0.8.1 (the same test on the authors' own data):
  [PREREG-0.8.1.md](PREREG-0.8.1.md), committed on 2026-12-03 before any value in their
  archive (doi:10.5281/zenodo.20185245) was read. Their notebook pools all masked 45 km
  Midwest cells in each 30-year window, regresses standardized detrended yield on detrended
  KDD and GDD, and keeps the KDD coefficient if p < 0.05. The step re-runs that unchanged
  as a gate (it must show a 10-30% rise and match their saved window values), rebuilds
  their standardized yield from their raw kg/ha stack, and re-runs it with only the yield
  scale changed (level, relative to trend, log). **Result:**
  [docs/result-0.8.1.md](docs/result-0.8.1.md) (gate RG1 failed as coded). **Post hoc
  note:** [docs/note-0.8.1-rg1.md](docs/note-0.8.1-rg1.md) (2026-12-05, not a re-grade:
  `rcz_rg1_check.py` found a 29-year window-label offset; aligned, 31 of 31 windows match
  to 7e-15; output [docs/results/rcz_rg1_check.json](docs/results/rcz_rg1_check.json)).
- Pre-registration 0.9.0 (is the dry-county result about corn or soybeans?):
  [PREREG-DRY.md](PREREG-DRY.md), committed on 2026-12-03 before `dryheat.py` read any
  data, and after 0.3.0 was graded (the known point estimates are stated in it). It
  repeats the 0.3.0 dry-versus-wet fit without 2012, on a balanced panel of counties
  that grew both crops in all three eras, and as a 1951-1980 vs 1981-2010 placebo, and
  applies a reading fixed in advance ("soybean see-saw", "soybean story", "corn story").
  **Result:** [docs/result-0.9.0.md](docs/result-0.9.0.md) (gate GD2 failed; no reading).
- Pre-registration 0.10.0 (which modelling choice decides the sign?):
  [PREREG-ESTDEP.md](PREREG-ESTDEP.md), committed on 2026-12-05 before any value of the
  step was computed. Soybeans' R is 1.40 in the pooled panel of 0.6.0 and 0.74 in the
  per-county log estimator of 0.8.0 on the same data. The step estimates all 64
  combinations of the six choices that separate them, for corn and soybeans, splits
  R_B - R_A by Shapley values with a 200-draw county bootstrap, gates the two corner
  cells against `cornheat_model.fit` and `rcx.py` in the same run (1e-6), and grades five
  predictions (EP1-EP5) and a fixed reading ("decisive", "shared", "unresolved").
  **Result:** [docs/result-0.10.0.md](docs/result-0.10.0.md) (reading "shared"; 4 of 5;
  output [docs/results/estdep_results.json](docs/results/estdep_results.json)).
- Pre-registration 0.11.0 (is the pooled-versus-averaged reversal a weighting effect?):
  [PREREG-WDECOMP.md](PREREG-WDECOMP.md), committed on 2026-12-07 (release v0.17.0) before
  any value of the step was computed. A pooled county-effects coefficient is an exact
  weighted mean of county slopes (Frisch-Waugh-Lovell), weights equal to each county's share
  of residual KDD variation. The step computes all 8 cells of three switches (nuis, shift,
  eq) between the pooled cell and the county-mean cell of 0.10.0, a Shapley split, a
  fixed-order path, county groups by weight and a state ranking, with a 200-draw county
  bootstrap, three gates and five predictions (WP1-WP5). **Result:**
  [docs/result-0.11.0.md](docs/result-0.11.0.md) (soybeans "nuisance", corn "weighting
  (level-led)"; 4 of 5; output [docs/results/wdecomp_results.json](docs/results/wdecomp_results.json)
  and per-county weights and slopes in `docs/results/wdecomp_counties_{soy,corn}.csv`).
  **Post hoc:** `wd_interact.py` (2026-12-08, not a re-grade) measures the interaction of
  own slopes and equal weights in the published cells and bootstrap draws; its output
  [docs/results/wd_interact.json](docs/results/wd_interact.json) (job wdinteract-v1,
  2026-12-08) puts soybeans' interaction at -0.361 (5-95% -0.419 to -0.303, the largest of
  the three parts in 200 of 200 draws) and corn's at -0.021 (-0.047 to +0.006).
- Pre-registration 0.12.0 (does soybeans' county-average fall track the heat variation that
  identifies it?): [PREREG-IDSPLIT.md](PREREG-IDSPLIT.md), committed on 2026-12-08 (release
  v0.19.0) before any value of the step was computed. For every county and window it computes
  the own residual KDD variation that identifies the county's own slope, its change between
  windows (rho), and the slope's precision; it compares the county-mean ratio across tertiles
  of rho, between counties well identified in both windows and the rest, and under fixed
  precision weights, with a 200-draw county bootstrap, four gates, five predictions (IP1-IP5)
  and a fixed reading ("variance-linked", "adaptation-compatible", "mixed"). **Result:**
  [docs/result-0.12.0.md](docs/result-0.12.0.md) (reading "mixed" for both crops; 3 of 5, IP1
  and IP5 failed in the opposite direction; output
  [docs/results/idsplit_results.json](docs/results/idsplit_results.json) and per-county terms in
  `docs/results/idsplit_counties_{soy,corn}.csv`).
- Pre-registration 0.13.0 (is the convergence between well- and poorly identified counties a
  change between the periods, or does it appear inside any window?):
  [PREREG-PLACEBO.md](PREREG-PLACEBO.md), committed on 2026-12-09 (release v0.21.0) before any
  value of the step was computed. Each 30-year window is split into 15-year halves; each half
  gets the same specification; the 0.12.0 group ratios (identifiable versus not, tertiles of the
  change in identifying heat variation) are recomputed between the halves, with membership built
  from the other window's heat variation; the cross-window contrast is also recomputed with
  membership from one window only; a 1975-1989 vs 1990-2004 bridge is reported; 200-draw county
  bootstrap, four gates, five predictions (PP1-PP5) and a fixed reading ("period change",
  "continuing", "mechanical", "mixed"). `test_placebo.py` dry-runs the design on synthetic
  panels with a one-time change (must read "period change") and a steady drift (must read
  "continuing"). **Result:** [docs/result-0.13.0.md](docs/result-0.13.0.md) (reading "mixed" for
  both crops; 4 of 5, PP3 failed; output
  [docs/results/placebo_results.json](docs/results/placebo_results.json) and per-county terms in
  `docs/results/placebo_counties_{soy,corn}.csv`).
- Pre-registration 0.14.0 (is soybeans' half-to-half zigzag a change of shape or of
  sensitivity?): [PREREG-SHAPE.md](PREREG-SHAPE.md), committed on 2026-12-11 (release v0.23.0)
  before any value of the step was computed. On the four 15-year halves of 0.13.0 it
  re-estimates every county's own slopes in three arms: base (0.13.0), drop (each county's two
  hottest years per half removed before partialling) and quad (a KDD^2/100 term, slope evaluated
  at the county's 1960-2019 mean KDD); it grades a zigzag index, the 1990-2004 spike and the mean
  curvature with a paired 200-draw county bootstrap, four gates, five predictions (SP1-SP5) and a
  fixed reading ("shape", "sensitivity", "mixed"). `test_shape.py` dry-runs a saturation world
  (both arms must remove the zigzag) and a sensitivity world (it must survive). **Result:**
  [docs/result-0.14.0.md](docs/result-0.14.0.md) (reading "mixed" for both crops; 3 of 5, SP4
  and SP5 failed; output [docs/results/shape_results.json](docs/results/shape_results.json) and
  per-county terms in `docs/results/shape_counties_{soy,corn}.csv`).
- Working paper draft: [docs/paper-draft.md](docs/paper-draft.md) (every number from a graded
  step; not submitted anywhere).
- Note to 0.8.0, the size of the scale effect on national data:
  [docs/scale-arithmetic.md](docs/scale-arithmetic.md) (2026-12-02). With the authors'
  1960-2019 linear detrend, US trend yield is 1.63 times higher at the last window's
  midpoint than at the first's (1.45 between 2012 and the mean of 1983 and 1988). A
  reported level rise of about 1.20 would then mean that the share of the crop lost per
  degree day fell by roughly 17-27%. In 1983 and 2012 the crop lost the same 22% of
  trend yield, but 2012's loss in tonnes was 52% larger. This is arithmetic, not the
  graded test, and adds no prediction.
- Second note to 0.8.0, the limits of the scale explanation:
  [docs/scale-arithmetic-lobell.md](docs/scale-arithmetic-lobell.md) (2026-12-02). Two
  other papers report rising maize sensitivity to **water stress**. Lobell et al. (Science
  2014) report VPD sensitivity in percent per kPa, which is already proportional, so yield
  scale cannot produce their rise. For Lobell, Deines & Di Tommaso (Nature Food 2020), whose
  unit we could not confirm, a level unit would let trend growth (1.285 times over
  1999-2018) explain a little over half of the 55% rise in log terms, leaving a
  proportional rise of about 20%. The scale explanation reconciles the two **heat**
  findings only. It does not show that corn became less sensitive to drought.
- Data: USDA NASS Quick Stats county corn and soybean yields (public domain), NOAA
  nClimGrid-Daily county averages, and the 2020 Census county gazetteer. State adoption
  groups and the dryland/irrigated adoption gap come from USDA ERS (EIB-204, 2019; 2016
  ARMS; Chart of Note, 29 July 2019). The national notes use FAO maize yields as
  processed by Our World in Data (CC BY 4.0). Step 0.8.1 uses Raghuram & Coffel's Zenodo
  archive (CC BY 4.0).
- Model: log yield on growing and extreme degree days (single sine; 29 °C for corn,
  30 °C for soybeans) and precipitation, with county-by-era fixed effects,
  state-by-era quadratic trends, three eras (1951-1980, 1981-2010, 2011-2025) and
  two-way clustered errors (state, year). If any diagonal of the two-way variance is not
  positive, `ols_twoway` falls back to the sum of the one-way variances for the whole
  matrix and flags it (`"fallback": true`); see
  [docs/note-0.1.0-variance.md](docs/note-0.1.0-variance.md) for what that did to 0.1.0.
  Every result note lists the flag for each fit.
- Soybean step: soybeans share the counties and the weather but had no widely sold
  drought-tolerant trait, so the corn-minus-soybean change in heat sensitivity
  (a difference-in-differences from a joint, cross-crop clustered regression) nets out
  what moved both crops.
- Adoption step: the corn-minus-soybean change in the high-adoption states (Nebraska,
  Kansas: about 40% of corn acres in drought-tolerant hybrids in 2016) minus the same
  change in seven low-adoption Corn Belt states (14-21%). It is a triple difference,
  judged by year-clustered inference together with randomization inference over all 36
  two-state splits. A secondary version splits counties into the driest and wettest
  thirds by 1981-2010 rainfall.
- Irrigation step: within the same Nebraska and Kansas counties, dryland fields (60% DT
  in Nebraska in 2016) against irrigated fields (31%), each net of soybeans on the same
  practice. Eras are 1981-2010 and 2011-2018, because NASS stopped county yields by
  practice after the 2018 crop. The test is judged by year-clustered inference with a
  1981-1995 vs 1996-2010 placebo.
- Replication step: the 12 Census Midwest states, two 30-year windows (1960-1989,
  1990-2019; extension 1966-1995, 1996-2025), corn alone and corn minus soybeans, and
  the counties with the warmest and coolest growing-season temperature trends.
- Long-difference step: county means of log yield and weather over two 5-year periods,
  with one intercept (as in Yu et al.) and with state fixed effects, state-clustered
  errors; a joint verdict with the replication step is fixed in advance.
- Scale step: the rolling-window estimator in level, relative and log form on the same
  counties, the trend-yield ratio a constant-share crop would show in levels, and a
  paired county bootstrap (reported only).
- Estimator step (0.10.0): a 2^6 factorial over detrending, standardization,
  aggregation, weather terms, season and sample between the pooled panel and the
  per-county estimator, with a Shapley split of the change in R.
- Weighting step (0.11.0): the pooled coefficient as a variance-weighted mean of county
  slopes, and a 2^3 factorial (own versus pooled-residualised slopes, late-window weights,
  variance versus equal weights) between the pooled and county-mean cells of 0.10.0.
- Identification step (0.12.0): the county-mean ratio split by each county's change in own
  residual heat variation, by identifiability in both windows, and under precision weights.
- Placebo step (0.13.0): the 0.12.0 group ratios recomputed between the two 15-year halves of
  each window, with membership from the other window, against the cross-window contrast.
- Shape step (0.14.0): the four half slopes re-estimated without each county's two hottest years
  and with a squared heat term at a common point, against the unchanged 0.13.0 slopes.

## Run

```
pip install numpy
python -m unittest -v test_cornheat test_soyheat test_dtstate test_irrpractice test_rcheck test_ldiff test_ldiff_yu test_rcx test_scale_arith test_lobell_scale test_results_digest test_dryheat
python run_cornheat.py --data-dir /data --out-dir /out
python soyheat.py --data-dir /data --out-dir /out
python dtstate.py --data-dir /data --out-dir /out
python irrpractice.py --data-dir /data --out-dir /out
python rcheck.py --data-dir /data --out-dir /out
python ldiff.py --data-dir /data --out-dir /out
python ldiff_yu.py --data-dir /data --out-dir /out
python rcx.py --data-dir /data --out-dir /out
python dryheat.py --data-dir /data --out-dir /out
python scale_arith.py --out scale_arith_results.json
python lobell_scale.py --out lobell_scale_results.json
python results_digest.py --results docs/results/cornheat_results.json --irr docs/results/irrpractice_results.json --out docs/results/cornheat_digest.json
```

Step 0.10.0 fetches the earlier modules at their published commits (`rcx.py` from `main`),
then runs (about 5.5 hours on a 4-thread laptop CPU, most of it the bootstrap):

```
python fetch_deps_ed.py
python -m unittest -v test_estdep
python estdep.py --data-dir /data --out-dir /out
```

Step 0.11.0 fetches `estdep.py` and its modules at the v0.16.0 commit (blob shas checked),
then runs (about 1.5 hours on a 4-thread laptop CPU including the NASS stream); the post hoc
interaction note needs only the standard library:

```
python fetch_deps_wd.py
python -m unittest -v test_wdecomp test_wd_interact
python wdecomp.py --data-dir /data --out-dir /out
python wd_interact.py --results docs/results/wdecomp_results.json --out /out/wd_interact.json
```

Step 0.12.0 fetches `wdecomp.py` at the v0.17.0 commit and `estdep.py` with its modules at
the v0.16.0 commit (blob shas and sizes checked), then runs (about 50 minutes on a 4-thread
laptop CPU including the NASS stream):

```
python fetch_deps_id.py
python -m unittest -v test_idsplit
python idsplit.py --data-dir /data --out-dir /out
```

Step 0.13.0 fetches `idsplit.py` at the v0.19.0 commit, `wdecomp.py` at v0.17.0 and `estdep.py`
with its modules at v0.16.0 (blob shas and sizes checked), then runs (about 3.5 hours on a
4-thread laptop CPU including the NASS stream; the bootstrap builds five detrended samples per
draw):

```
python fetch_deps_pl.py
python -m unittest -v test_placebo
python placebo.py --data-dir /data --out-dir /out
```

Step 0.14.0 fetches `placebo.py` at the v0.21.0 commit, `idsplit.py` at v0.19.0, `wdecomp.py` at
v0.17.0 and `estdep.py` with its modules at v0.16.0 (blob shas and sizes checked), then runs (about 8 hours on a 4-thread laptop CPU including the NASS stream,
most of it the paired bootstrap of three arms):

```
python fetch_deps_sh.py
python -m unittest -v test_shape
python shape.py --data-dir /data --out-dir /out
```

Step 0.8.1 needs R (Debian `r-base-core`; the `raster` package is optional) and numpy:

```
python setup_r.py
pip install numpy py7zr
python -m unittest -v test_rcz_scale test_rcz_rg1_check
python rcz_scale.py --data-dir /data/rcz --out-dir /out
python rcz_rg1_check.py --data-dir /data/rcz --out-dir /out
```

The scripts stream the roughly 1 GB NASS bulk file and about 1,600 monthly nClimGrid
files without keeping them. They cache only small derived tables under
`<data-dir>/cornheat/`, which all the scripts share (`ldiff_yu.py` and `rcx.py` only read
them). Results go to `<out-dir>/cornheat_results.json`, `soyheat_results.json`,
`dtstate_results.json`, `irrpractice_results.json`, `rcheck_results.json`,
`ldiff_results.json`, `ldiff_yu_results.json`, `rcx_results.json`,
`dryheat_results.json`, `rcz_scale_results.json`, `rcz_rg1_check.json`,
`estdep_results.json`, `wdecomp_results.json`, `idsplit_results.json`,
`placebo_results.json` and `shape_results.json`, each with the automatic grading of its
pre-registered predictions (the RG1 check and the interaction note are post hoc and grade
nothing). Finished results are copied to `docs/results/` unchanged.

## Files

- `cornheat_data.py`: degree days, nClimGrid / NASS / gazetteer parsers (stdlib)
- `cornheat_model.py`: fixed-effects panel regression with two-way clustering (numpy)
- `run_cornheat.py`: the corn pipeline and the 0.1.0 grading
- `soyheat.py`: the soybean pipeline, joint corn-soybean model and the 0.2.0 grading
  (2026-12-02: the NASS stream restarts on a truncated download; nothing else changed)
- `dtstate.py`: the adoption-group triple difference, randomization inference and the 0.3.0 grading
- `irrpractice.py`: the dryland/irrigated triple difference, placebo and the 0.4.0 grading
- `rcheck.py`: the replication windows, corn-minus-soybean and warming-trend contrasts,
  and the 0.6.0 grading (2026-12-03: job rcheck-v1 died on a truncated NASS download after
  waiting 8 hours for tables built on another machine; the version here takes soyheat.py
  from commit c609cb8a and, with the default `--max-wait-min 0`, builds its own inputs.
  Models, predictions and grading are unchanged)
- `ldiff.py`: the flexible long differences with and without state fixed effects, the
  0.7.0 grading and the joint verdict with 0.6.0
- `ldiff_yu.py`: the same models on Yu et al.'s exact variables and the 0.7.1 grading
- `rcx.py`: the rolling-window estimator in level, relative and log form and the 0.8.0
  grading (standard library only)
- `rcz_scale.py`: step 0.8.1 on the authors' own archive: their rolling-window step
  unchanged, the rebuilt level / relative / log forms, gates RG0-RG2 and the X1-X5 grading
  (numpy); `dump_rcz.R` writes the needed R objects to plain binary files (base R);
  `setup_r.py` installs R in the job container
- `rcz_rg1_check.py`: post hoc check (2026-12-04) of gate RG1 in 0.8.1: dumps the authors'
  saved window table again and compares it with the published unchanged series at every year
  offset; not a re-grade (ran 2026-12-05; see docs/note-0.8.1-rg1.md)
- `dryheat.py`: the dry-versus-wet decomposition, balanced panel, placebo and the 0.9.0
  grading
- `estdep.py`: step 0.10.0, the 64-cell factorial between the pooled panel and the
  per-county estimator, Shapley split, county bootstrap, gates G1-G3, EP1-EP5 grading and
  the reading rule (numpy; imports `cornheat_model.py`, `run_cornheat.py` and `rcx.py`
  fetched by `fetch_deps_ed.py`; ran 2026-12-06, graded 2026-12-07)
- `wdecomp.py`: step 0.11.0, the weighting decomposition of the pooled-versus-mean gap,
  8 cells, Shapley split and fixed path, groups and states by weight, county bootstrap, gates
  G1-G3, WP1-WP5 grading and the reading rule (numpy; imports `estdep.py` fetched by
  `fetch_deps_wd.py`; ran 2026-12-07, graded 2026-12-08)
- `wd_interact.py`: post hoc note to 0.11.0 (2026-12-08): rebuilds every cell difference of
  each bootstrap draw from its stored Shapley values and path steps and reports the
  own-slopes-by-equal-weights interaction with 5-95% intervals (standard library; not a
  re-grade; ran 2026-12-08 as job wdinteract-v1, output `docs/results/wd_interact.json`)
- `idsplit.py`: step 0.12.0, per-county own residual heat variation, its change between
  windows and slope precision; county-mean ratios by tertile of that change, by
  identifiability and under precision weights; county bootstrap, gates G1-G4, IP1-IP5
  grading and the reading rule (numpy; imports `wdecomp.py` and `estdep.py` fetched by
  `fetch_deps_id.py`; ran and graded 2026-12-08)
- `placebo.py`: step 0.13.0, the 0.12.0 group ratios recomputed between the two 15-year
  halves of each window (same specification per half, membership from the other window),
  the cross-window contrast with single-window membership, a bridge, county bootstrap,
  gates G1-G4, PP1-PP5 grading and the reading rule (numpy; imports `idsplit.py`,
  `wdecomp.py` and `estdep.py` fetched by `fetch_deps_pl.py`; pre-registered 2026-12-09, ran
  2026-12-10 as job placebo-v1, graded 2026-12-11)
- `shape.py`: step 0.14.0, the base, drop and quad arms on the four halves, common county
  sets, zigzag index, spike ratio and curvature, paired county bootstrap, gates G1-G4,
  SP1-SP5 grading and the reading rule (numpy; imports `placebo.py` and its modules fetched by
  `fetch_deps_sh.py`; pre-registered 2026-12-11, ran 2026-12-11/12 as job shape-v1, graded
  2026-12-15)
- `scale_arith.py`: the trend-yield ratio and the shares lost in 1983, 1988 and 2012 on
  national yields, with the national series embedded (standard library only)
- `lobell_scale.py`: the same arithmetic for the 1999-2018 window of Lobell, Deines & Di
  Tommaso (2020) and the proportional check for Lobell et al. (2014) (standard library;
  imports `scale_arith.py`)
- `results_digest.py`: the derived figures quoted in the result notes (percent per degree
  day, era ratios, rolling-window means), with the raw numbers embedded and checked
  against `docs/results/*.json` (standard library only)
- `tools/rcz_inspect.py`: structure-only check of the authors' Zenodo archive for 0.8.1
  (file list, table shapes and column names; no values). It ran on 2026-12-03 and found the
  notebook, the standardized yield array and the raw kg/ha yield stack that 0.8.1 uses
- `fetch_deps.py`, `fetch_deps_dt.py`, `fetch_deps_irr.py`, `fetch_deps_rc.py`,
  `fetch_deps_ld.py`, `fetch_deps_yu.py`, `fetch_deps_rcx.py`, `fetch_deps_dry.py`,
  `fetch_deps_ed.py`, `fetch_deps_wd.py`, `fetch_deps_id.py`, `fetch_deps_pl.py`,
  `fetch_deps_sh.py`: fetch the earlier modules at their pre-registration commits; all but the
  first also refuse to run until their pre-registration is public (`rcz_scale.py` does the
  same itself)
- `test_cornheat.py`, `test_soyheat.py`, `test_dtstate.py`, `test_irrpractice.py`,
  `test_rcheck.py`, `test_ldiff.py`, `test_ldiff_yu.py`, `test_rcx.py`, `test_dryheat.py`,
  `test_scale_arith.py`, `test_lobell_scale.py`, `test_results_digest.py`,
  `test_rcz_scale.py`, `test_rcz_rg1_check.py`, `test_estdep.py`, `test_wdecomp.py`,
  `test_wd_interact.py`, `test_idsplit.py`, `test_placebo.py`, `test_shape.py`: hand-checked
  unit tests and synthetic recovery tests (`test_idsplit.py` includes a synthetic dry run in
  which classical measurement error in heat, with no change in true sensitivity, produces the
  tertile contrast and its absence does not; `test_placebo.py` dry-runs a one-time change, which
  must read "period change", and a steady drift, which must read "continuing"; `test_shape.py`
  dry-runs a saturation world and a sensitivity world)
- `inspect_fsa.py` and `docs/`: the structure-only inspector and scoping notes for the
  FSA practice-yield step, written before any FSA yield was read, the two national scale
  notes, the result notes with their results files under `docs/results/`, post hoc
  notes on graded results, and the working paper draft

## Prior work this project builds on

Schlenker & Roberts (PNAS 2009); Roberts & Schlenker (NBER w16308, 2010, no gain in corn
or soybean heat tolerance to 2005); Annan & Schlenker (AER Papers & Proceedings 2015,
heat sensitivity roughly constant 1989-2013); Burke & Emerick (AEJ: Economic Policy 2016);
Anderson et al. (Environmental Research Letters 2015, on yield loss in levels versus
percentages); Yu, Miao & Khanna (Scientific Reports 2021); Raghuram & Coffel
(Environmental Research Letters 2026; code and data doi:10.5281/zenodo.20185245, CC BY
4.0); Raghuram & Coffel's EGU 2024 abstract (doi:10.5194/egusphere-egu24-20735, methods
only); Zhao et al. (Nature Food 2026, crop-specific heat thresholds); Ghanem, Pretis &
Schuurman (arXiv:2607.22028, 2026, on long-difference versus fixed-effects comparisons);
Valente (SSRN 6898120, 2026, county differences in corn's heat losses from long
differences); Lobell et al. (Science 2014, rising sensitivity to vapour pressure deficit
1995-2012); Lobell, Deines & Di Tommaso (Nature Food 2020, rising drought sensitivity
1999-2018); Butler & Huybers (Nature Climate Change 2013; PNAS 2018); McFadden, Smith &
Wallander (NBER w30121, 2022, what drove drought-tolerant corn adoption); Keane & Neal
(Quantitative Economics 2020, slope heterogeneity in heat sensitivity); Zhang, Malikov,
Miao & Ghosh (AgEcon Search 343758, 2024, county-varying heat sensitivity with both
adaptation and maladaptation); the 2026 Nature Communications study of Chinese maize
cultivars (doi:10.1038/s41467-026-71045-3), which distinguishes absolute from relative
heat sensitivity across cultivar generations. For step 0.11.0: Gibbons, Suarez Serrato &
Urbancic (J. Econometric Methods 2019, fixed effects as a variance-weighted mean of unit
slopes); Pesaran and co-authors (arXiv:2310.11680, fixed-effects versus mean-group weights
in short heterogeneous panels). For step 0.12.0: the 2024 Nature Communications study of
gridded daily temperature and US yields (doi:10.1038/s41467-024-48388-w, attenuation from
measurement error in gridded data); Wolkovich et al. (2021, "A simple explanation for
declining temperature sensitivity with warming"); the Stanford King Center working paper
wp2069 (2024, "Are We Adapting to Climate Change?"). For step 0.13.0: within-pre-period
placebo splits as used in event-study work (for example arXiv:2604.14126), and a 2020 AEA
conference paper arguing that county-trend designs can miss adaptation that is present. For
step 0.14.0: Raghuram & Coffel's observation that jumps in their rolling series coincide with
extreme years (excluding those years keeps their trend); Butler & Huybers (2013) and Keane &
Neal (2020), whose adaptation terms let the loss per degree day depend on heat exposure across
counties; and the flexible temperature responses of the 2024 Nature Communications study above.

## Status

Pre-registered, in order: 0.1.0 corn, 0.2.0 soybeans, 0.3.0 adoption groups, 0.4.0
dryland versus irrigated (all 2026-11-17), 0.6.0 replication of the June 2026
rising-sensitivity result (2026-11-19), 0.7.0 reconciliation with the 2021
falling-sensitivity result (2026-11-20), 0.7.1 the same on Yu et al.'s exact
variables (2026-11-25), 0.8.0 the yield-scale test (2026-11-27), 0.9.0 the
dry-county decomposition (2026-12-03), 0.8.1 the yield-scale test on the authors' own
data (2026-12-03), 0.10.0 the estimator decomposition (2026-12-05, graded
2026-12-07), 0.11.0 the weighting decomposition (2026-12-07, graded 2026-12-08), 0.12.0
the identification split (2026-12-08, graded 2026-12-08), 0.13.0 the within-window
placebo (2026-12-09, graded 2026-12-11) and 0.14.0 the shape test (2026-12-11, graded
2026-12-15). On 2026-12-02 two notes sized the scale effect on national data
(docs/scale-arithmetic.md) and set its limits against the two Lobell findings
(docs/scale-arithmetic-lobell.md).

Graded as the code graded them, without re-grading:

| Step | Job | Verdict | Predictions | Gates | Note |
|---|---|---|---|---|---|
| 0.1.0 corn | cornheat-v1 | "no detectable change" (Δ = +0.0022, p = 0.076 with the fallback variance; p = 0.037 with the two-way variance, post hoc) | 5 of 5 held | 3 of 3 | [docs/result-0.1.0.md](docs/result-0.1.0.md), [variance note](docs/note-0.1.0-variance.md) |
| 0.2.0 soybeans | soyheat-v2 | corn minus soybeans: "no detectable difference" (DiD = +0.0009, p = 0.30); soybeans alone eased +0.0013 (p = 0.20) | 4 of 5 held (S3 failed: soybeans slightly more heat-sensitive than corn in 1981-2010) | 3 of 3 | [docs/result-0.2.0.md](docs/result-0.2.0.md) |
| 0.3.0 adoption groups | dtstate-v1 | states: "no detectable difference" (T = +0.0009, p = 0.76, p_RI = 0.78); dry vs wet thirds: "dry-county corn gained" (T2 = +0.0041, p = 0.0003; about 98% of it from soybeans, see the post hoc note) | 3 of 4 held (D4 failed) | 3 of 3 | [docs/result-0.3.0.md](docs/result-0.3.0.md) |
| 0.4.0 dryland vs irrigated | irrpractice-v1 | "no detectable difference" (T = +0.0014, p = 0.46) | 6 of 6 held | G2 failed (22 soybean counties, needed 25) | [docs/result-0.4.0.md](docs/result-0.4.0.md) |
| 0.6.0 replication of the 2026 rise | rcheck-v2 | corn 1960-89 vs 1990-2019: "rise in direction only" (L/E = 1.06, p = 0.64 joint, 0.72 fallback); to 2025: "no rise" (0.99); soybeans rose 40% (p = 0.04); corn minus soybeans "no detectable difference" (p = 0.056); warming-trend split "no detectable difference" (W4 p = 0.84, T4 p = 0.28) | 4 of 5 held (RC3 failed) | 3 of 3 | [docs/result-0.6.0.md](docs/result-0.6.0.md) |
| 0.7.0 long differences | ldiff-v1 | fall replicates in direction (corn -27%, soy -42%); state effects remove 57% / 62% of it; corn within states p = 0.17 | 5 of 5 held | 3 of 3 | [docs/result-0.7.0.md](docs/result-0.7.0.md) |
| 0.7.1 long differences, Yu et al.'s variables | ldiff-yu-v1 | fall replicates at 42% for corn and soybeans (Yu et al.: 58%, 55%); state effects remove 55% / 86% of eta; corn eta/beta within states -0.40 (post hoc reading) | 5 of 5 held | 3 of 3 | [docs/result-0.7.1.md](docs/result-0.7.1.md) |
| 0.8.0 yield scale | rcx-v1 | "scale: the rise appears in yield levels only; per unit of yield, sensitivity did not rise" (R level 1.10, relative 0.74, log 0.80; to 2025 relative 0.69; trend yield 1.64) | 5 of 5 held | 3 of 3 | [docs/result-0.8.0.md](docs/result-0.8.0.md) |
| 0.8.1 yield scale, authors' data | rcz-scale-v1 | "GATE FAILED (RG1); scale: the rise appears in yield levels only; per unit of yield, sensitivity did not rise" (their pipeline R 1.16; level 1.16, relative 0.72, log 0.89; trend yield 1.67; without 2012 their R 0.95) | 5 of 5 held | RG0, RG2 passed; RG1 failed as coded (post hoc check: 29-year window-label offset, 31 of 31 windows match to 7e-15) | [docs/result-0.8.1.md](docs/result-0.8.1.md), [RG1 note](docs/note-0.8.1-rg1.md) |
| 0.9.0 dry-county decomposition | dryheat-v2 | "gates failed: no reading" (balanced T2 +0.0031, p = 0.014; corn dry minus wet p = 0.74; soybean dry minus wet -0.0037, p = 0.008; placebo T2 -0.0029, p = 0.15) | 4 of 5 held (DY5 failed) | GD1 passed; GD2 failed (194 wet counties, needed 200) | [docs/result-0.9.0.md](docs/result-0.9.0.md) |
| 0.10.0 estimator decomposition | estdep-v1 | "shared: detrend, std, agg, weather, season" (soybeans R_A 1.397, R_B 0.739; Shapley agg -0.421 of -0.659, 49.93% of summed abs. values; all 32 pooled cells rise, 29 of 32 county-mean cells fall; corn agg -0.183 of -0.263) | 4 of 5 held (EP3 failed: soybean season Shapley -0.139) | 3 of 3 | [docs/result-0.10.0.md](docs/result-0.10.0.md) |
| 0.11.0 weighting decomposition | wdecomp-v1 | soybeans "nuisance" (R_P 1.373, R_M 0.900; Shapley nuis -0.296, shift +0.045, eq -0.222; nuisance in 143 of 200 draws); corn "weighting (level-led)" (all 200 draws); soybean top quartile by weight R 1.57, rest 0.77 | 4 of 5 held (WP1 failed) | 3 of 3 | [docs/result-0.11.0.md](docs/result-0.11.0.md) |
| 0.12.0 identification split | idsplit-v1 | soybeans "mixed" (tertiles of the change in heat variation R 1.070 / 0.854 / 0.748, reversed from IP1 in all 200 draws; identifiable 1.401, not 0.660; precision-weighted 1.131); corn "mixed" (1.110 / 0.908 / 0.843; 1.115 vs 0.858) | 3 of 5 held (IP1, IP5 failed) | 4 of 4 | [docs/result-0.12.0.md](docs/result-0.12.0.md) |
| 0.13.0 within-window placebo | placebo-v1 | soybeans "mixed" (pattern inside 1960-1989: identifiable R 1.012, not 0.594; reversed inside 1990-2019: 0.411 vs 1.034; cross-window contrast 0.742, single-window memberships 0.740 / 0.725; "mixed" in 142, "period change" in 58 of 200 draws); corn "mixed" | 4 of 5 held (PP3 failed: tertile reversal not reproduced inside either window) | 4 of 4 | [docs/result-0.13.0.md](docs/result-0.13.0.md) |
| 0.14.0 shape or sensitivity | shape-v1 | soybeans "mixed" (zigzag Z base 0.183, drop 0.000, quad 0.126; dZ_drop -0.182, 5-95% -0.256 to -0.106; dZ_quad -0.057, -0.108 to +0.004; spike S 1.89 / 1.68 / 1.55); corn "mixed" (dZ_drop -0.062, dZ_quad -0.022) | 3 of 5 held (SP4, SP5 failed: mean curvature negative, soybeans -0.022, corn -0.018) | 4 of 4 | [docs/result-0.14.0.md](docs/result-0.14.0.md) |

Joint verdict of 0.6.0 and 0.7.0 (pre-registered `reconcile` in `ldiff.py`, applied to the
two graded files): "reconciled: the long-difference fall is between-state". It rests on the
direction of RC1 only (a 6% rise, p 0.64-0.72); see docs/result-0.6.0.md. Step 0.7.1 adds,
post hoc, that this holds for the size of the change in log points and for soybeans, but
corn's proportional fall (eta/beta) survives within states.

All pre-registered steps up to 0.14.0 are graded. The FSA structure check for 0.5.0 timed out
on every FSA page and has not been re-filed. No step is ever re-graded.
