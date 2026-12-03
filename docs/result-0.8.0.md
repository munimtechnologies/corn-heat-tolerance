# Result 0.8.0: is corn's reported rise in heat sensitivity a matter of yield scale?

RESULT-MARKER: corn-heat-tolerance-0.8.0-result

Pre-registration: [PREREG-RCX.md](../PREREG-RCX.md) (marker corn-heat-tolerance-0.8.0-rcx-prereg, filed
2026-11-27, before any result of this project existed).
Graded by: `rcx.py` (job rcx-v1, host blade, started 2026-12-03 09:49Z, finished 10:04Z, exit 0; the unit tests
in `test_rcx.py` passed first). Shared modules fetched at commit 6771a70f with their SHA-256 checked by
`fetch_deps_rcx.py`; the pre-registration was confirmed public before any data were read.
Results file: [docs/results/rcx_results.json](results/rcx_results.json), copied unchanged from the job's output.
Graded on 2026-12-03 by the pre-registered code. Nothing below re-grades it. Text marked "post hoc" was written
after the result was known.

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked
it yet. Code Apache-2.0, text CC BY 4.0.

## What was tested

Raghuram & Coffel (*Environ. Res. Lett.* 21, 124041, 2026, doi:10.1088/1748-9326/ae7c89) report that Midwest
corn's yield sensitivity to killing degree days (KDD, above 29 °C) rose by nearly 20% from 1960-1989 to
1990-2019. Their yields are in **levels**: detrended once over 1960-2019 and divided by one full-series standard
deviation per grid cell, then regressed on KDD and GDD anomalies in 31 rolling 30-year windows and averaged over
cells. If heat costs the same **share** of the crop in every decade, a level estimator shows a rise as large as
the growth in trend yield. This step runs their estimator on this project's county data (USDA NASS yields,
nClimGrid-Daily weather, 12 Census Midwest states east of 100° W, April-September) and changes **only the yield
scale**: level (their form), relative (detrended yield divided by its own trend value) and log. The same 867
counties are used for all three forms.

## Gates (stated first)

| Gate | Rule | Value | Pass |
|---|---|---|---|
| XG1 | corn counties in the primary sample >= 300 | 867 | yes |
| XG2 | level-form first-window coefficient < 0 | -0.04443 | yes |
| XG3 | relative-form first-window coefficient < 0 | -0.05137 | yes |

All three gates pass.

## Predictions

R = mean county KDD coefficient in the last window / the same in the first window. R > 1 means more loss per
degree day later (a "rise"). Units: standardized yield anomaly per KDD.

| # | Prediction (pre-registered) | Value | Held |
|---|---|---|---|
| X1 | their form replicates a rise: R_level > 1 | 1.097 | **yes** |
| X2 | scale shrinks the rise: R_relative < R_level and R_log < R_level | 0.739 and 0.795 < 1.097 | **yes** |
| X3 | per unit of yield, no rise: R_relative < 1 | 0.739 | **yes** |
| X4 | the same in logs: R_log < 1 | 0.795 | **yes** |
| X5 | to 2025 (1960-2025, last window 1996-2025): R_relative < 1 | 0.686 | **yes** |

**Predictions held: 5 of 5.** Gates 3 of 3. Verdict (rule fixed in PREREG-RCX.md): **"scale: the rise appears in
yield levels only; per unit of yield, sensitivity did not rise"**.

| Primary, 1960-2019 (867 counties) | First window 1960-89 | Last window 1990-2019 | R (last/first) | Trend-based change |
|---|---|---|---|---|
| Level (their form) | -0.04443 | -0.04873 | 1.097 (+9.7%) | +9.9% |
| Relative to trend | -0.05137 | -0.03794 | 0.739 (-26.1%) | -23.6% |
| Log | -0.04805 | -0.03822 | 0.795 (-20.5%) | -23.1% |

| Extended, 1960-2025 (842 counties) | First window 1960-89 | Last window 1996-2025 | R | Trend-based change |
|---|---|---|---|---|
| Level | -0.04524 | -0.04933 | 1.091 | +5.2% |
| Relative | -0.05368 | -0.03681 | 0.686 | -37.0% |
| Log | -0.04924 | -0.03790 | 0.770 | -38.3% |

The trend-based change is the linear slope over all windows times their span, divided by the first window; the
paper reports a figure of this kind too. It agrees in sign and roughly in size with the endpoint ratio.

**Trend yield** (mean fitted linear trend, midpoint of the last window over the first): **1.636** (primary) and
1.789 (extended). A crop losing a constant share per degree day would show R_level of about that size. The
level form shows 1.097, far below it, so the share lost per degree day fell.

Paired county bootstrap (500 draws; it ignores weather shared between counties, so these intervals are too
narrow and were not used for grading): R_level 1.05-1.14, R_relative 0.71-0.77, R_log 0.76-0.83 (5th-95th
percentiles). The gap log R_level - log R_relative is 0.38-0.41 in every draw.

## Robustness (reported, not graded)

| Variant | Counties | R level | R relative | R log | Trend yield |
|---|---|---|---|---|---|
| Primary, Midwest-12, Apr-Sep | 867 | 1.097 | 0.739 | 0.795 | 1.636 |
| Extended to 2025 | 842 | 1.091 | 0.686 | 0.770 | 1.789 |
| March-August season | 867 | 1.176 | 0.802 | 0.841 | 1.636 |
| Without 2012 | 866 | 0.969 | 0.668 | 0.653 | 1.656 |
| All counties east of 100° W (30 states) | 1,528 | 1.227 | 0.840 | 0.876 | 1.675 |
| Soybeans (30 °C), Midwest-12 | 788 | 1.006 | 0.707 | 0.739 | 1.497 |
| Soybeans, extended to 2025 | 776 | 1.034 | 0.697 | 0.762 | 1.616 |

In every variant the level form shows the largest ratio, and the relative and log forms are below 1. The
level-form "rise" itself is fragile on this data: about 10% in the Midwest-12 (the paper reports about 20%), 18%
with a March-August season, 23% across all eastern counties, and none without 2012.

## How it reads

The pre-registered verdict is "scale". On this data, the estimator of the 2026 study reproduces a rise when
yields are in levels, and the same estimator on the same counties shows a **fall of about 20-26%** when yields
are measured relative to trend or in logs. Trend yield grew 1.64-fold between the window midpoints. A level
estimator inflates the later windows by about that factor if the share lost per degree day stays constant, and the
level form rose only 1.10-fold.

## Post hoc (written after the result was known; not graded)

- **The last two windows matter.** The relative and log coefficients drop sharply in the windows that start in
  1989 and 1990. Those are the first windows without the 1988 drought year. The trend-based change over all 31
  windows (-23.6% relative, -23.1% log) is close to the endpoint ratios, so the reading does not rest on those
  two windows alone.
- **Two log-scale estimators disagree on the size, not the sign of a rise.** Step 0.6.0 used a pooled panel
  in log yields (county fixed effects, state quadratic trends, rainfall terms) and found Midwest corn's
  coefficient 6% larger in 1990-2019 than in 1960-1989 (p 0.64; 95% interval about -19% to +31%). The per-county
  rolling estimator here, in logs, gives -20%. The two differ in detrending (one linear trend over 1960-2019
  here, state quadratic trends per window there), in rainfall controls (none here), in season and in weighting.
  Neither shows a proportional rise that can be told apart from zero. Whether proportional sensitivity actually
  **fell** depends on the estimator.
- Soybeans show the same pattern (level 1.01, relative 0.71). In step 0.6.0's pooled log panel, soybeans' coefficient
  grew 40%. So for soybeans the per-county rolling estimator and the pooled panel disagree in sign. We do not
  resolve that here.
- Step 0.8.1 (the same scale change applied to the authors' own published code and data,
  doi:10.5281/zenodo.20185245) is still waiting for its structure check (job rcz-inspect-v1). Until it runs, this
  result is about the authors' **estimator** on independent data, not about their data.

## Limits

- County NASS yields and nClimGrid weather, not the paper's 0.45° ERA5 grid of rainfed cells. All counties in
  the 12 states are used. The season is a fixed April-September, not the Sacks calendar. Our level-form rise
  (about 10%) is half the paper's (about 20%).
- The relative form divides by a linear trend, which misfits a curved yield path near the ends of the series.
  The log form is the cross-check and agrees.
- Overlapping windows are not independent. First-versus-last is a description, not a test with a p-value, as in
  the paper. The bootstrap ignores shared weather.
- Heat only. Nothing here is about sensitivity to drought or vapour pressure deficit
  (see [scale-arithmetic-lobell.md](scale-arithmetic-lobell.md)).
- Made with AI agents working in MV2's name. No human expert has checked it yet.
