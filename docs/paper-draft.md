# Draft: units and estimators decide the sign of measured crop heat adaptation

Working draft, updated 2026-12-15 (first version 2026-12-08). By MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has checked it yet.
Text CC BY 4.0; code Apache-2.0. Every number below is taken from a graded, pre-registered step of
this repository; the note for each step is linked. Readings added after grading are labelled post
hoc. This draft adds no new estimate.

## Abstract (draft)

Published county-panel studies disagree on whether US corn and soybeans became more or less
sensitive to extreme heat: a 2021 long-difference study reports that corn's loss per extreme-heat
degree day fell by more than half since 1960, and a 2026 rolling-window study reports that it rose
by about 20% between 1960-1989 and 1990-2019. In a sequence of pre-registered tests on public USDA
county yields and NOAA nClimGrid weather, and on the 2026 authors' own archive and pipeline, we find
that two analysis choices decide the sign. (1) Units: the 2026 rise is measured in yield levels;
per unit of yield it is a fall (authors' pipeline R = 1.16 in levels, 0.72 relative to trend, 0.89
in logs, while trend yield grew 1.67-fold). (2) Estimators: for soybeans, a pooled fixed-effects
panel shows a 37% rise and the mean of county slopes a 10% fall on the same data; the flip needs
both county-specific nuisance coefficients and equal county weights, and the fall comes from
counties with little year-to-year heat variation. A test of the obvious artefact, classical
measurement error in gridded heat, points the wrong way: the fall is smallest where identifying heat
variation shrank most. Splitting the 60 years into four 15-year halves shows that the soybean
convergence between well- and poorly identified counties is two separate episodes rather than a
trend: the poorly identified counties' loss fell once, between 1960-74 and 1975-89, and the
well-identified counties' loss nearly doubled in 1990-2004 and then fell below every earlier
half. The county-average soybean slope zigzags between halves; removing each county's two hottest
years per half removes the zigzag entirely, but the response does not flatten in hot years as we
expected: within counties, losses per degree day grow with heat. Claims of adaptation or
maladaptation from county panels should report the yield scale, the implied county weights, the
sub-periods that carry the change and how the change moves when each county's hottest years are
dropped.

## 1. The disagreement

- Yu, Miao & Khanna (Sci. Rep. 2021): flexible long differences, 1958-62 vs 2013-17; corn's
  sensitivity fell 58%, soybeans' 55%.
- Raghuram & Coffel (Environ. Res. Lett. 2026, doi 10.1088/1748-9326/ae7c89): pooled 45 km Midwest
  cells in 31 rolling 30-year windows, standardized detrended yield in levels; corn's sensitivity
  rose by about 20%. They also note that jumps in their rolling series coincide with extreme years,
  and that excluding those years keeps the trend.
- Earlier work (Schlenker & Roberts 2009; Roberts & Schlenker 2010; Annan & Schlenker 2015; Burke &
  Emerick 2016; Keane & Neal 2020) found roughly stable sensitivity or adaptation that stalled.

## 2. Units (steps 0.8.0 and 0.8.1)

- On independent county data with the 2026 estimator (per-county OLS, 31 windows, 867 counties),
  only the yield scale changed: R = 1.10 in levels, 0.74 relative to trend, 0.80 in logs; trend
  yield grew 1.64-fold ([result-0.8.0.md](result-0.8.0.md); 5 of 5 predictions; reading "scale").
- On the authors' own archive and unchanged pipeline: R = 1.16 (their rise reproduced), 0.72
  relative to trend, 0.89 in logs, trend yield 1.67-fold ([result-0.8.1.md](result-0.8.1.md);
  5 of 5; gate RG1 failed as coded, a 29-year window-label offset; aligned, all 31 saved windows
  match to 7e-15, [note-0.8.1-rg1.md](note-0.8.1-rg1.md)). Without 2012 their pipeline shows R 0.95.
- Arithmetic: if a hot degree day costs the same share of the crop in every decade, a level
  estimator shows a "rise" equal to trend-yield growth ([scale-arithmetic.md](scale-arithmetic.md)).
  This reconciles the heat findings only, not the rising drought sensitivity of Lobell et al.
  (2014) ([scale-arithmetic-lobell.md](scale-arithmetic-lobell.md)).

## 3. Estimators (steps 0.10.0 and 0.11.0)

- All 64 combinations of six choices between a pooled log panel (soybeans R 1.40) and per-county
  log regressions (R 0.74): aggregation is the largest switch for both crops (soybeans -0.42 of
  -0.66; corn -0.18 of -0.26); all 32 pooled cells rise and 29 of 32 county-mean cells fall for
  soybeans; registered reading "shared" ([result-0.10.0.md](result-0.10.0.md); 4 of 5).
- The pooled coefficient is an exact variance-weighted mean of county slopes (Gibbons, Suarez
  Serrato & Urbancic 2019). Between pooled (R 1.373) and county-mean (R 0.900) soybeans, own county
  nuisance coefficients alone give 1.262 and equal weights alone 1.371; both together give 0.900,
  an interaction of -0.361, about 76% of the gap (post hoc arithmetic on graded cells). The
  heaviest-weight quarter of counties (mostly Kansas and Missouri) rises (R 1.57), the rest fall
  (R 0.77). Registered reading "nuisance" for soybeans, "weighting (level-led)" for corn
  ([result-0.11.0.md](result-0.11.0.md); 4 of 5).

## 4. Identification (step 0.12.0)

- Residual year-to-year heat variation fell between the windows in 94.5% of soybean counties
  (median county about 28%).
- Measurement error of constant variance, or a convex response, predicts the fall where that
  variation fell most. By thirds of the change: soybeans R 1.070 (fell most), 0.854, 0.748 (fell
  least); corn 1.110, 0.908, 0.843; reversed in all 200 bootstrap draws (IP1, IP5 failed).
- Well identified in both windows: soybeans R 1.401 (the rest 0.660); corn 1.115 (0.858);
  precision-weighted soybeans 1.131. Registered reading "mixed"
  ([result-0.12.0.md](result-0.12.0.md); 3 of 5).
- Post hoc: poorly and well identified soybean counties lost 0.98% and 0.54% per hot degree day in
  1960-1989, and 0.65% and 0.75% in 1990-2019: the groups converged.

## 5. Timing: two episodes (step 0.13.0)

- Question: is that convergence a change between the two 30-year windows, or does the same
  pattern appear inside any window (which would point to the estimator rather than to history)?
  Placebo windows split each 30-year window into 15-year halves, with group membership taken from
  the OTHER window so that grouping and slopes use different years.
- Graded: 4 of 5 predictions held; registered reading "mixed" for both crops (the pattern holds in
  exactly one placebo window). Soybeans: early window (1960-74 vs 1975-89) contrast C_E = +0.418
  (0.318 to 0.532), the 0.12.0 ordering; late window (1990-2004 vs 2005-19) C_L = -0.623 (-0.905
  to -0.479), the ordering reversed. PP3 failed: the 0.12.0 tertile reversal does not reproduce
  inside either window, where the ordering is the one attenuation predicts
  ([result-0.13.0.md](result-0.13.0.md)).
- Post hoc, from the graded output: mean own soybean slopes in % of yield per degree day above
  30 C, by half (1960-74, 1975-89, 1990-2004, 2005-19): well identified (368 counties) 0.54, 0.56,
  1.06, 0.42; poorly identified (420) 1.15, 0.69, 0.71, 0.70; all (788) 0.86, 0.63, 0.87, 0.57.
  The poorly identified counties' fall is one early episode; the well-identified counties' rise is
  one 1990-2004 spike (bridge R 1.89, 1.79 to 2.00) that has since reversed. Corn's convergence is
  smaller and smoother (poorly identified 1.08, 1.05, 0.92, 0.83; identifiable 0.73, 0.75, 0.88,
  0.85).
- The all-county soybean slope zigzags: lower in 1975-89 and 2005-19, the halves that hold the
  droughts of 1980, 1983, 1988 and 2012. Step 0.14.0 tested whether a response that flattens in the
  most extreme years produces it.

## 6. Shape or sensitivity (step 0.14.0)

- [PREREG-SHAPE.md](../PREREG-SHAPE.md) (release v0.23.0): three arms on the same four halves and
  common county set: base (0.13.0, reproduced exactly), drop (each county's two hottest years per
  half removed before partialling) and quad (a squared KDD term, marginal effect at each county's
  1960-2019 mean KDD). Zigzag index Z = ((a1+a3)-(a2+a4))/sum.
- Graded ([result-0.14.0.md](result-0.14.0.md)): gates 4 of 4; 3 of 5 predictions held; registered
  reading "mixed" for soybeans (and corn). Soybeans: Z_base 0.183 (0.152 to 0.215); Z_drop 0.000
  (-0.081 to 0.086), paired change -0.182 (-0.256 to -0.106); Z_quad 0.126, paired change -0.057
  (-0.108 to +0.004). The well-identified counties' 1990-2004 spike survives both arms (S 1.68,
  1.55). SP4 and SP5 failed: mean own curvature is negative for both crops (soybeans -0.022,
  -0.032 to -0.016; corn -0.018, -0.020 to -0.016), so within counties the loss per degree day
  grows with heat rather than flattening.
- Post hoc: dropping the hottest years lowers mostly the steep halves without the big droughts
  (soybeans 1960-74 0.87 to 0.47, 1990-2004 0.87 to 0.59; 1975-89 0.63 to 0.54, 2005-19 0.58 to
  0.53), and own curvature is clearly negative in those halves and near zero in the drought halves,
  in both crops. Part of the drop-arm shrinkage can be measurement-error attenuation, since the
  steep halves had less heat variation to lose.

## 7. What this means for adaptation claims (to write)

- The sign of "adaptation" in county panels is set by yield scale and by the implied county
  weights. Report both; report the pooled and county-mean ratios side by side.
- The county-mean fall for soybeans is concentrated where heat varies little, but it is not the
  simple attenuation artefact, and it is not a steady trend: it is one change between 1960-74 and
  1975-89. The pooled rise rests on well-identified counties whose loss spiked in 1990-2004 and
  then fell. Two 30-year windows therefore compare episodes, and a different split of the years
  can give a different sign.
- A period's linear heat slope can rest on a few of each county's hottest years, and how much it
  does changes between periods. Split-period comparisons should report how they move when those
  years are dropped. The flattening-response explanation of the soybean zigzag failed.
- Corn: on proportional scales no estimator here shows a rise; the long-difference fall is mostly
  between states (steps 0.7.0, 0.7.1).

## 8. Limits (to expand)

Two 30-year windows for most steps, 15-year halves in 0.13.0 and 0.14.0 (about 9-10 residual
degrees of freedom per county slope, so only group means are read); one balanced sample per step;
nClimGrid county averages, not field weather; identifiability groups differ in place and climate as
well as in heat variation; one curvature form and one number of dropped years in 0.14.0, and drought
and heat coincide in the extreme years; the post hoc readings are labelled; a ratio of window
coefficients describes a change, not adaptation. The work was carried out with AI agents working in
MV2's name, and no human expert has checked it yet.

## Status

Draft only, not submitted anywhere. A preprint (EarthArXiv) has been proposed to Munim, Inc.;
nothing is submitted without that decision.
