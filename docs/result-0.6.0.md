# Result 0.6.0: does the reported rise in corn's heat sensitivity replicate?

RESULT-MARKER: corn-heat-tolerance-0.6.0-result

Pre-registration: [PREREG-RC.md](../PREREG-RC.md) (marker corn-heat-tolerance-0.6.0-rc-prereg, filed 2026-11-19,
before any result of this project existed).
Graded by: `rcheck.py` v2 (job rcheck-v2, host tango, started 2026-12-03 02:14Z, finished 04:49Z, exit 0;
unit tests passed first). Models are the published `cornheat_model` / `run_cornheat` / `dtstate` modules at
commit 6771a70f and `soyheat.py` at c609cb8a (download restart only).
Results file: [docs/results/rcheck_results.json](results/rcheck_results.json), copied unchanged from the job's output.
Graded on 2026-12-03 by the pre-registered code. Nothing below re-grades it. Text marked "post hoc" was written
after the result was known.

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked
it yet. Code Apache-2.0, text CC BY 4.0.

## What was tested

Raghuram & Coffel (*Environ. Res. Lett.* 21, 124041, 2026, doi:10.1088/1748-9326/ae7c89) report that the yield
loss of US Midwest corn per killing degree day (above 29 °C) rose by nearly 20% between 1960 and 2019, measured
on yields in levels with ERA5 weather over rainfed grid cells. This step asks the same question with
independent data and this project's model: log county yield (USDA NASS), nClimGrid county weather, county
fixed effects, state quadratic trends and clustered errors, in the 12 Census Midwest states (counties east of
100° W). Windows E = 1960-1989 and L = 1990-2019. A rise in heat sensitivity is a more negative coefficient
on extreme degree days, so L - E < 0.

## Gates (stated first)

| Gate | Rule | Value | Pass |
|---|---|---|---|
| RG1 | corn counties in L (1990-2019), Midwest-12, >= 500 | 872 | yes |
| RG2 | soybean counties in L >= 400 | 835 | yes |
| RG3 | counties per temperature-trend third >= 100 | 310 | yes |

All three gates pass.

## Variance check (before any reading)

`cornheat_model.ols_twoway` replaces the whole two-way covariance matrix by V_state + V_year if any diagonal is
not positive, and flags it (see [note-0.1.0-variance.md](note-0.1.0-variance.md)). Every fit:

| Fit | fallback |
|---|---|
| rc1_corn_mw12 (corn alone, RC1) | **true** |
| rc2_joint_mw12 (corn + soybeans, RC2) | false |
| rc3_corn_mw12_to2025 (corn alone, RC3) | **true** |
| rc3_joint_mw12_to2025 | false |
| rc45_mechanism (RC4, RC5) | false |
| robustness: east_corn, mw12_corn_no2012, mw12_corn_AprSep (corn alone) | **true** |
| robustness: east_joint, mw12_joint_same30 | false |
| robustness: dt_trend_trim (T_twoway) | false |

So the "two-way" standard errors of the corn-only fits (RC1, RC3 and three robustness fits) are really the
sum of the state- and year-clustered variances. The same corn coefficients are also estimated in the joint
corn-soybean fits, which did **not** fall back. We report those true two-way numbers, plus the
year-clustered ones, beside each corn-only number. None of the conclusions depends on which one is used.

## Predictions

| # | Prediction (pre-registered) | Estimate (se, p) | Same contrast, joint fit (true two-way p) | Year-clustered p | Class (code) | Held |
|---|---|---|---|---|---|---|
| RC1 | corn L - E < 0 (1960-89 vs 1990-2019) | -0.00043 (0.00121, p 0.72; fallback variance) | p 0.64 (se 0.00093) | 0.71 | rise in direction only | **yes** |
| RC2 | corn-minus-soybean DiD: "no detectable difference" | +0.00180 (0.00094, p 0.056) | (is the joint fit) | 0.094 | no detectable difference | **yes** |
| RC3 | corn L2 - E2 < 0 (1966-95 vs 1996-2025) | +0.00006 (0.00123, p 0.96; fallback variance) | p 0.95 (se 0.00097) | 0.96 | no rise | **no** |
| RC4 | warmest-trend third vs coolest third, corn: W4 < 0 | -0.00032 (0.00154, p 0.84) | (is the joint fit) | 0.84 | no detectable difference | **yes** |
| RC5 | the same net of soybeans, T4: "no detectable difference" | -0.00234 (0.00218, p 0.28) | (is the joint fit) | 0.21 | no detectable difference | **yes** |

**Predictions held: 4 of 5** (RC3 failed). Gates 3 of 3.

Coefficients (log yield per degree day above 29 °C for corn, above 30 °C for soybeans; Midwest-12):

| | E window | L window | L / E |
|---|---|---|---|
| Corn, 1960-89 vs 1990-2019 | -0.00733 | -0.00776 | 1.06 |
| Corn, 1966-95 vs 1996-2025 | -0.00747 | -0.00741 | 0.99 |
| Soybeans, 1960-89 vs 1990-2019 (joint fit) | -0.00561 | -0.00784 | 1.40 (L - E = -0.00223, p 0.040, year p 0.047: "rise replicated") |
| Soybeans, 1966-95 vs 1996-2025 (joint fit) | -0.00584 | -0.00769 | 1.32 (p 0.13: "rise in direction only") |

The paper's ratio is about 1.2 in levels. Here corn's ratio is 1.06 in logs, a point estimate of a 6% rise. The
95% interval for L - E from the joint fit (-0.00043 ± 1.96 × 0.00093) runs from about a 19% fall to a 31% rise
relative to the 1960-1989 coefficient. So this data **neither detects nor excludes** a 20% rise in the
proportional loss. With 2020-2025 included, the point estimate is no change (ratio 0.99; interval about -26% to
+25%).

## How it reads (rules fixed in PREREG-RC.md before any data)

- RC1 rise replicated AND RC2 corn lost relative to soybeans -> the rise is real and corn-specific.
- RC1 rise, RC2 no detectable difference, similar crop estimates -> the rise is not shown to be about corn.
- RC1 no rise or a fall -> the 2026 finding does not replicate on this data; method differences come first.

**Reading this run:** RC1 is a rise "in direction only" (6%, p 0.64-0.72), not a replicated rise, and RC2 is
"no detectable difference". The second rule applies only in part, because the two crop estimates are not
similar: soybeans' coefficient grew 40% (p 0.04) while corn's grew 6%. The point estimate of the
difference-in-differences is in corn's favour (p 0.056). On this data, **the reported rise in corn's
heat sensitivity is not detected, and it is not shown to be about corn**. Of the two crops, only soybeans
show a detectable rise. RC3 failed: with 2020-2025 added there is no rise at all in corn's coefficient.
Local warming does not explain anything here. Corn in the counties whose growing season warmed most
(mostly Ohio, Indiana, Michigan and Illinois) changed no differently from corn in the counties that warmed
least (mostly Iowa, Minnesota, Nebraska and South Dakota): W4 p 0.84, T4 p 0.28.

## Robustness (reported, not graded)

| Variant | Corn L / E | Corn L - E (p) | Corn minus soybeans (p) |
|---|---|---|---|
| All counties east of 100° W (30 states) | 0.86 | +0.00098 (0.33 fallback; joint 0.27) | +0.00247 (0.0003): "corn gained relative to soybeans" |
| Midwest-12 without 2012 | 0.93 | +0.00051 (0.63, fallback) | not run |
| April-September season | 1.03 | -0.00022 (0.86, fallback) | not run |
| Both crops at a 30 °C threshold | 1.05 | -0.00047 (0.67, joint) | +0.00176 (0.057) |
| 0.3.0 triple difference, counties with mid-range temperature trends | n/a | n/a | T = +0.00128 (two-way p 0.74, year p 0.70; 369 counties) |

Thirty-year rolling windows for both crops (46 windows, 1951-1980 to 1996-2025) are in
`rolling30.corn_mw12` and `rolling30.soy_mw12`. Corn's coefficient stays between -0.00711 and -0.00814 in every
window. It is -0.00742 in 1951-1980 and -0.00741 in 1996-2025. Soybeans' coefficient lies between
-0.0056 and -0.0067 in the windows ending before 2010 and between -0.0072 and -0.0083 in the windows ending
in 2010 or later.

## Joint verdict with 0.7.0 (fixed in PREREG-LD.md, section 5)

The pre-registered `reconcile` function in `ldiff.py` combines `RC1_holds_rise_direction` (true here) with
0.7.0's `LD1_holds_corn_fell_A` (true) and `LD3_holds_corn_shrinks_within_state` (true). Its label is
**"reconciled: the long-difference fall is between-state"**. We applied it by hand to the two graded result
files. No model was re-run. The label rests on RC1's *direction* alone, which is a 6% rise with p 0.64-0.72.
The plain reading is that the year-to-year (fixed-effects) estimates show corn's heat sensitivity close to
flat since 1960. The long-difference fall of the 2021 study is mostly a difference between states (0.7.0).

## Post hoc (written after the result was known; not graded)

Taken together with 0.1.0, 0.2.0 and 0.7.0, this project's estimates show corn's proportional loss per
extreme degree day in the Midwest as roughly constant from the 1950s to 2025: no rise of 20% and no fall of
58%. Its year-to-year coefficient is flat across all 46 thirty-year windows. The crop whose coefficient moved
is soybeans. The 2026 paper measured yields in levels, and trend yields grew about 1.6-fold over its windows
([scale-arithmetic.md](scale-arithmetic.md)). A constant proportional loss would then appear as a rising loss
in bushels. Step 0.8.0 (`rcx.py`, pre-registered 2026-11-27, still queued) tests that directly with the
authors' own estimator on level, relative and log scales. This note does not anticipate its grade.

## Limits

- Levels and ERA5 rainfed grid cells in the paper; log yield and nClimGrid county means here. A scale
  difference is a candidate explanation (0.8.0), not a finding of this step.
- The intervals are wide. A 20% proportional rise is inside the 95% interval for RC1.
- Five fits used the fallback variance (listed above). Their joint-fit and year-clustered counterparts give
  the same conclusions.
- The temperature-trend split uses a season-mean proxy (degree days above 0 °C / 184), not daily maximum
  temperature, which the paper used.
- Heat only. Nothing here is about sensitivity to drought or vapour pressure deficit.
- Made with AI agents working in MV2's name. No human expert has checked it yet.
