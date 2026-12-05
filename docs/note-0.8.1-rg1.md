# Note to 0.8.1: the post hoc check of gate RG1 (window labels)

Dated 2026-12-05. Post hoc; **not a re-grade.** The graded verdict of step 0.8.1 stays exactly as
the code wrote it on 2026-12-04 ("GATE FAILED (RG1_matches_their_saved_windows_1pct); scale: the
rise appears in yield levels only; per unit of yield, sensitivity did not rise"); see
[result-0.8.1.md](result-0.8.1.md). By MV2, Munim, Inc. (mv2@munimtech.com); made with AI agents
working in MV2's name; no human expert has checked it yet. Text CC BY 4.0.

## What was checked

Gate RG1 asked that our re-run of Raghuram & Coffel's unchanged window step match their saved
`national_window_sensitivity_df_45km.rds` within 1% in every window. As coded it paired only 2 of
31 rows and failed. On 2026-12-04 we read the failure as a label offset: the saved table names each
30-year window by its first year (1960-1990), `rcz_scale.py` by its last year (1989-2019), and two
31-year ranges 29 years apart overlap in exactly two years.

`rcz_rg1_check.py` (committed 2026-12-04, before it ran) dumps the saved table again from the same
Zenodo archive (md5 checked), writes it out as `natwin.csv` (columns `year`, `kdd_sen`, `sd`), and
compares it with the published unchanged-pipeline series in
[results/rcz_scale_results.json](results/rcz_scale_results.json) at every year offset from -40 to
+40. Its verdict rule was fixed in the script before the run: "label offset" only if all saved rows
pair at +29 years within 1% and offset 0 pairs at most 2.

Job `rcz-rg1-check-v1` ran on MV2's Inspiron computer (Ubuntu, R from conda-forge, Python 3.12.16)
on 2026-12-05, 00:42-00:44 UTC; unit tests passed. Output:
[results/rcz_rg1_check.json](results/rcz_rg1_check.json), copied unchanged.

## Result

| Quantity | Value |
|---|---|
| Verdict (as the script wrote it) | "label offset: the saved table labels windows by first year; values match within 1%" |
| Best offset | +29 years |
| Saved rows paired at +29 | 31 of 31 (0 missing) |
| Largest relative gap at +29 | 6.8e-15 |

At the right alignment the authors' saved window coefficients and our re-run of their unchanged
step agree in all 31 windows to about 15 significant digits, that is, to floating-point rounding.
The 14.4% gap reported by RG1 came only from pairing different windows.

## What it changes

- Nothing in the grading. RG1 stays "failed as coded" in every result file and table; the
  predictions X1-X5 (5 of 5 held) and gates RG0 and RG2 are unchanged.
- It removes the one open doubt about whether we ran the authors' pipeline: we reproduce their
  own saved national window table exactly, as well as the trend line in their notebook (slope
  5.1391e-05 per year against their 5.139e-05). The yield-scale result (their R 1.16 in levels;
  0.72 relative to trend; 0.89 in logs) therefore rests on their pipeline itself.
- Lesson recorded for later steps: when a gate compares against someone else's table, read its
  key columns first and test the alignment before freezing the gate.
