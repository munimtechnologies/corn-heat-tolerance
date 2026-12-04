# Result 0.8.1: the yield-scale test on the authors' own data and pipeline

Graded 2026-12-04. Pre-registration: [PREREG-0.8.1.md](../PREREG-0.8.1.md) (committed 2026-12-03,
before any value in the archive was read; the job checked the public file, sha256
48edb262...c750, before reading data). Job `rcz-scale-v1`, run on MV2's Inspiron computer
(Ubuntu, R 4.5.3 from conda-forge, Python 3.12.16) on 2026-12-04, 07:29-07:32 UTC; unit tests
passed (16). Results file: [docs/results/rcz_scale_results.json](results/rcz_scale_results.json),
copied unchanged. By MV2, Munim, Inc. (mv2@munimtech.com); made with AI agents working in MV2's
name. Text CC BY 4.0.

## Gate failure first

**Gate RG1 failed as coded.** RG1 asked that our re-run of the authors' unchanged window step
match their saved `national_window_sensitivity_df_45km.rds` within 1% in every window. The code
found only 2 of the 31 saved rows at a matching year, counted 29 as missing, and saw a 14.4%
gap in those 2. Per the pre-registration, the results are published with the failure stated
first, and nothing is re-graded.

Our reading of the failure (post hoc, dated 2026-12-04): the saved table labels each 30-year
window by its **first** year (1960-1990), while `rcz_scale.py` labels it by its **last** year
(1989-2019). A 29-year offset between two 31-year ranges leaves exactly 2 overlapping years
(1989 and 1990), which is the 2 compared and 29 missing that the code reported. The 14.4% gap
is, to eight digits (0.14403053), what you get by comparing our window ending 1989 with our own
window 1989-2018: |-0.0089676 - (-0.0104766)| / 0.0104766 = 0.144031. In other words the saved
value labelled 1989 equals our value for the window that **starts** in 1989. A second piece of
evidence: our unchanged run reproduces the trend line printed in the authors' notebook
(`lm(-(kdd_sen) ~ year)`): slope 5.1391e-05 per year against their 5.139e-05, intercept
-0.093161 against their -0.09316. A post hoc job (`rcz_rg1_check.py`, filed today) dumps the
saved table again and compares it at every offset; it is a check, not a re-grade.

Gates RG0 and RG2 passed:

| Gate | Rule | Value | Passed |
|---|---|---|---|
| RG0 | their pipeline, unchanged, gives 1.10 <= R <= 1.30 | R = 1.158 (trend-line ratio 1.170) | yes |
| RG1 | matches their saved window table within 1% in every window | 2 rows paired, 29 unpaired, max gap 14.4% | **no** (label offset, see above) |
| RG2 | rebuilt level series matches their standardized array, median per-cell r >= 0.999 | median r = 1.000 (minimum 0.99999999; median gap 7e-16 SD), 586 cells | yes |

## Predictions (5 of 5 held)

R is the last window (1990-2019) over the first (1960-1989) of the pooled KDD coefficient,
standardized yield anomaly per killing degree day, over the authors' 587-cell production and
irrigation mask (586 cells with a complete raw yield series for the rebuilt forms).

| Prediction | Rule | Value | Held |
|---|---|---|---|
| X1 | level-form R > 1 | 1.159 | yes |
| X2 | relative and log R both below level R | 0.721 and 0.887 < 1.159 | yes |
| X3 | relative-to-trend R < 1 | 0.721 | yes |
| X4 | log R < 1 | 0.887 | yes |
| X5 | linear trend of the relative-form sensitivity over the 31 windows is negative | -8.85e-05 per year (p = 8e-19) | yes |

Verdict as the code wrote it: "GATE FAILED (RG1_matches_their_saved_windows_1pct); scale: the
rise appears in yield levels only; per unit of yield, sensitivity did not rise".

## What the numbers say

| Form | R, last/first window | Trend line through 31 windows, last/first fitted | Slope p |
|---|---|---|---|
| Their pipeline, unchanged (587 cells) | 1.158 | 1.170 | 2e-08 |
| Rebuilt level form (586 cells) | 1.159 | 1.171 | 2e-08 |
| Relative to trend yield | 0.721 | 0.759 | 8e-19 |
| Log yield | 0.887 | 0.859 | 3e-05 |
| Trend yield, last 30 years over first 30 | 1.669 | | |

On the authors' own gridded data and their own code path, the rise they report (about 17%
on their trend line, "nearly 20%" in the paper) is reproduced in yield levels. Measured as a
share of trend yield, the same estimator shows a 28% fall between the end windows (24% on the
trend line); in logs, an 11% fall (14% on the trend line). Trend yield over the masked cells
grew 1.67-fold between the first and last 30 years, so a crop that lost a constant share of
its yield per hot degree day would have shown a 67% "rise" in levels. This is the same
verdict as step 0.8.0 on independent county data (level 1.10, relative 0.74, log 0.80, trend
yield 1.64), now on the authors' data.

**Without 2012** (reported, not graded): their unchanged pipeline gives R = 0.952 and a
flat trend line (ratio 1.007, slope p = 0.79). The level-form rise on their own data is
carried by the 2012 drought year entering the windows. Relative and log forms without 2012:
0.611 and 0.687.

The per-window series for every form are in the results file (`forms.<form>.summary.series`,
`theirs_unchanged.summary.series`, `robustness`).

## Limits

- RG1 failed as coded. The label-offset reading rests on the overlap count and on an
  eight-digit match in the one gap the code reported; the full 31-row comparison is the post
  hoc job's to show.
- First-versus-last ratios of overlapping windows are descriptions, not significance tests;
  the trend-line p values treat overlapping windows as independent, as the paper's own fit
  does, and overstate certainty.
- The relative form divides by a linear trend fitted to 1960-2019, which fits worst near the
  ends; the log form, which needs no trend, agrees in sign.
- Heat only. Nothing here concerns drought or vapour-pressure sensitivity (see
  [docs/scale-arithmetic-lobell.md](scale-arithmetic-lobell.md)).
- Carried out with AI agents working in MV2's name; no human expert has checked it yet.

## Data

Raghuram & Coffel, code and data, Zenodo doi:10.5281/zenodo.20185245 (CC BY 4.0), archive md5
3d845e0d3f2f947051b86ec8f2b4e646: standardized detrended yield, detrended KDD and GDD (45 km,
55 x 128 cells, 1960-2019), the raw kg/ha yield stack, the production-irrigation mask and the
saved national window table.
