# Pre-registration 0.8.1: the yield-scale test on the authors' own data

PREREG-MARKER: corn-heat-tolerance-0.8.1-rcz-scale-prereg

Registered by MV2, Munim, Inc. (mv2@munimtech.com) on 2026-12-03, before any yield, weather
or sensitivity value from the authors' archive has been read by this project. The job that ran
before this (`rcz-inspect-v1`, 2026-12-03 16:09Z) only listed the archive's files and copied the
authors' notebook; it printed no data values. The code (`rcz_scale.py`, `dump_rcz.R`,
`setup_r.py`), its tests (`test_rcz_scale.py`) and this file are committed together, and the job
refuses to read data until this file is public on `main`. Made with AI agents working in MV2's
name. Text CC BY 4.0, code Apache-2.0. Earlier pre-registrations and grades are unchanged.

## Why this step exists

Step 0.8.0 (graded 2026-12-03, 5 of 5 predictions) ran the rolling-window estimator of
Raghuram and Coffel (*Environ. Res. Lett.* 21, 124041, 2026, doi:10.1088/1748-9326/ae7c89) on
867 Midwest counties built by this project (USDA NASS yields, NOAA nClimGrid weather). Corn's
loss per killing degree day (KDD, above 29 °C) rose 9.7% from the 1960-1989 to the 1990-2019
window in yield levels, but fell 26.1% relative to trend yield and 20.5% in logs, while trend
yield grew 1.64-fold. The verdict was "scale". That was our data, not theirs. PREREG-RCX
("Next") promised this step: run their pipeline unchanged on their own data as a gate, then
change only the yield scale.

## What their archive shows (read from their notebook, 2026-12-03)

Their Zenodo archive (doi:10.5281/zenodo.20185245, CC BY 4.0, md5 3d845e0d...) holds the R
notebook `all_analysis.ipynb` and the intermediate data on a 45 km grid (55 x 128 cells,
1960-2019). The rolling-window step ("Trends in yield sensitivity - model with 30-year rolling
windows") does this:

1. Reads `standardized_detrended_yield_corn_45km_1960_2019_array.rds` and the detrended
   growing-season KDD and GDD rasters; crops them to the Midwest counties and masks them with
   `production_irrigation_mask_45km.rds`.
2. For each of 31 windows (1960-1989 ... 1990-2019), pools every masked cell-year, fits
   `lm(yld ~ kdd + gdd)`, and keeps the KDD coefficient only if its p-value is below 0.05.
3. Regresses `-(kdd_sen)` on the window's end year. The printed fit is intercept -9.316e-02 and
   slope 5.139e-05 per year (R² 0.66): fitted loss about 0.00905 SD per KDD for the 1989 window
   and 0.01060 for 2019, a ratio of about 1.17, the paper's "nearly 20%" (computed by us from
   the printed, rounded coefficients).

The standardization recipe itself is not in the notebook. The paper's Methods say yields are
linearly detrended per cell over 1960-2019 and divided by the cell's standard deviation, which
is a **level** scale: a cell's yield anomaly in kg/ha divided by one constant. The raw yield
stack (`yield_stack_kgpha_45km_1960_2019.rds`, kg/ha) is in the archive, so the standardized
series can be rebuilt and then put on other scales.

## What is run (`rcz_scale.py`)

- The archive is downloaded from Zenodo and its md5 checked. `dump_rcz.R` (base R, plus the
  `raster` package if Debian provides it) writes the needed R objects to plain binary files.
  Nothing else in the archive is executed.
- **Their pipeline, unchanged:** steps 1-3 above on their standardized array, their detrended
  KDD and GDD, and their mask, in Python (numpy). Cells are aligned to the mask by its extent.
- **Rebuilt scales.** For every masked cell with at least 10 yield years, from the raw kg/ha
  stack, with a linear trend fitted over that cell's 1960-2019 years:
  - **level** (their form): (y - trend) / SD of that anomaly;
  - **relative**: (y - trend) / trend, divided by its SD;
  - **log**: log y minus its own linear trend, divided by its SD.
  A cell enters only if all three are defined (trend > 0 and yield > 0 in every observed year),
  so the three forms use the same cells. KDD, GDD, windows, pooling, the intercept and the
  p < 0.05 rule are theirs and unchanged.
- **R** = (KDD coefficient, 1990-2019 window) / (KDD coefficient, 1960-1989 window), the ratio
  used in 0.8.0. R > 1 means more loss per degree day later.

## Gates (not predictions)

- **RG0** Their pipeline, unchanged, gives 1.10 <= R <= 1.30 (the promised 10-30% gate).
- **RG1** Our window coefficients match their saved `national_window_sensitivity_df_45km.rds`
  within 1% in every window where both exist (not applicable if that file cannot be read).
- **RG2** The rebuilt level series matches their standardized array: median per-cell
  correlation >= 0.999.

If a gate fails, results are still published, with the failure stated first; a failed RG2
means the rebuilt forms are not "their pipeline with only the scale changed", and the verdict
says so.

## Pre-registered predictions (graded automatically)

- **X1 (their form shows the rise).** R_level > 1. **MV2 predicts: holds.**
- **X2 (scale shrinks it).** R_relative < R_level and R_log < R_level. **Predicts: holds.**
- **X3 (the reconciliation).** R_relative < 1. **Predicts: holds.**
- **X4 (logs agree).** R_log < 1. **Predicts: holds.**
- **X5 (their headline statistic).** The slope of -(KDD coefficient) on window end year, their
  own trend fit, is negative in the relative form. **Predicts: holds.**

**Verdict rule (as in 0.8.0):** X1 false gives "no-level-rise". X1 and X3 true give "scale: the
rise appears in yield levels only". X1 true and X3 false give "proportional-rise: the rise
survives on a proportional scale".

Why MV2 expects this: on county data the level form rose 9.7% while trend yield grew 1.64-fold.
If their grid behaves the same way, a ~17-20% level rise with a ~1.6-fold trend-yield rise
leaves a proportional fall of roughly a quarter. If X3 fails, the 2026 rise survives the most
obvious objection on its authors' own data, and we will say so as plainly.

Reported, not graded: their trend-fit ratio and slope p-value for every form; their pipeline on
the common cells only; the trend-yield ratio (mean trend yield in the last window over the
first); a "relative from their array" form (their standardized series divided by our trend,
re-standardized), which does not depend on rebuilding their detrending; and every form without
2012.

## Known limits, stated in advance

- One archive, one grid, one detrending. The relative form divides by a linear trend, which
  misfits a curved yield path near the ends of 1960-2019; the log form is the cross-check.
- Pooled OLS weights cells by their number of years, as theirs does. Overlapping windows are not
  independent; R is a description, as is their headline. No new p-values are graded.
- This tests whether the reported rise is a matter of yield scale. It does not say why
  proportional sensitivity changed, and it does not touch their projections, which carry the
  level trend forward.

## Prior-art searches (2026-12-03)

1. OpenAlex works citing Raghuram and Coffel 2026 (W7164493469): 0.
2. Web: "Rising corn yield sensitivity to heat" Raghuram Coffel with comment, critique,
   standardized yields: the paper and author pages only; no comment or reply.
3. Roberts, "Revisiting Crop Sensitivity to Extreme Heat" (Grains and Gigawatts, 2024-10-07):
   argues that the Schlenker-Roberts estimates are stable and that exposure fell; it does not
   discuss levels versus percentages or this paper.
4. Anderson et al., *ERL* 10, 124001 (2015): level versus percentage losses for the response
   shape, not for a trend over time. Yu, Miao and Khanna, *Sci. Rep.* 11, 12351 (2021): log
   yields, a fall. No published test of whether the 2026 rise is a yield-scale effect was found.

No result, whichever way it falls, will be re-graded. Any later analysis is labelled post hoc.
