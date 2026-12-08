# Draft: units and estimators decide the sign of measured crop heat adaptation

Working draft, 2026-12-08. By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in
MV2's name; no human expert has checked it yet. Text CC BY 4.0; code Apache-2.0. Every number below
is taken from a graded, pre-registered step of this repository; the note for each step is linked.
This draft adds no new estimate.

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
variation shrank most. Claims of adaptation or maladaptation from county panels should report the
yield scale and the implied county weights.

## 1. The disagreement

- Yu, Miao & Khanna (Sci. Rep. 2021): flexible long differences, 1958-62 vs 2013-17; corn's
  sensitivity fell 58%, soybeans' 55%.
- Raghuram & Coffel (Environ. Res. Lett. 2026, doi 10.1088/1748-9326/ae7c89): pooled 45 km Midwest
  cells in 31 rolling 30-year windows, standardized detrended yield in levels; corn's sensitivity
  rose by about 20%.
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

## 5. What this means for adaptation claims (to write)

- The sign of "adaptation" in county panels is set by yield scale and by the implied county
  weights. Report both; report the pooled and county-mean ratios side by side.
- The county-mean fall for soybeans is concentrated where heat varies little, but it is not the
  simple attenuation artefact. Open: real convergence between places versus properties of slopes
  identified from little variation.
- Corn: on proportional scales no estimator here shows a rise; the long-difference fall is mostly
  between states (steps 0.7.0, 0.7.1).

## 6. Limits (to expand)

Two 30-year windows for most steps; one balanced sample per step; nClimGrid county averages, not
field weather; the post hoc readings are labelled; a ratio of window coefficients describes a
change, not adaptation. No human expert has checked this work yet.

## Status

Draft only, not submitted anywhere. A preprint (EarthArXiv) has been proposed to Munim, Inc.;
nothing is submitted without that decision.
