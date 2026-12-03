# Result 0.7.1: the 2021 long-difference fall on Yu, Miao & Khanna's exact variables

RESULT-MARKER: corn-heat-tolerance-0.7.1-result

Pre-registration: [PREREG-LD-YU.md](../PREREG-LD-YU.md) (marker corn-heat-tolerance-0.7.1-yu-prereg, filed
2026-11-25, before any result of this project existed).
Graded by: `ldiff_yu.py` (job ldiff-yu-v1, host tango, started 2026-12-03 08:52Z, finished 08:56Z, exit 0; the
unit tests in `test_ldiff_yu.py` passed first). Shared modules fetched at commit 6771a70f and `ldiff.py` from main
by `fetch_deps_yu.py`, which first confirmed that the pre-registration was public.
Results file: [docs/results/ldiff_yu_results.json](results/ldiff_yu_results.json), copied unchanged from the
job's output. Graded on 2026-12-03 by the pre-registered code. Nothing below re-grades it. Text marked "post hoc"
was written after the result was known.

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked
it yet. Code Apache-2.0, text CC BY 4.0.

## What was tested

Yu, Miao & Khanna (*Sci. Rep.* 11, 12351, 2021, doi:10.1038/s41598-021-91192-5) report that the loss of log
yield per degree day above 29 °C fell by 58% for corn and 55% for soybeans between 1958-62 and 2013-17, from a
"flexible long difference": the change in county mean log yield regressed on the change in weather (beta) and on
the starting weather (eta). Their "change in responsiveness" is eta / beta (negative = a fall). Step 0.7.0 tested
this with this project's weather variables. This step uses their own definitions: April-September, degree days
0-29 °C and above 29 °C for both crops, rainfall as a shortfall below and an excess above 42 cm, and counties kept
if present in both periods. Model A has one intercept (theirs); model B adds state fixed effects, so counties are
compared only within their own state. Unweighted, state-clustered errors, counties east of 100° W.

## Gates (stated first)

| Gate | Rule | Value | Pass |
|---|---|---|---|
| YG1 | corn counties >= 800 | 1,622 | yes |
| YG2 | soybean counties >= 400 | 1,140 | yes |
| YG3 | corn model B state clusters >= 15 | 28 | yes |

## Predictions

| # | Prediction (pre-registered) | Value | Held |
|---|---|---|---|
| YX1 | corn model A: beta < 0, eta > 0, eta/beta in [-0.90, -0.30] | beta -0.01274, eta +0.00532 (p 0.0001), eta/beta **-0.417** | **yes** |
| YX2 | soybeans, the same | beta -0.00673, eta +0.00279 (p 0.003), eta/beta **-0.415** | **yes** |
| YX3 | corn: state effects remove at least half of eta | eta(B) +0.00236 (p 0.031) = 0.45 x eta(A) | **yes** |
| YX4 | soybeans, the same | eta(B) +0.00039 (p 0.65) = 0.14 x eta(A) | **yes** |
| YX5 | corn, mean over four 20-year pairs: mean A < 0 and mean B > 0.5 x mean A | A -0.326, B -0.158 (> -0.163) | **yes** (by 0.005) |

**Predictions held: 5 of 5.** Gates 3 of 3.

On their variables, the fall replicates at **42%** for both crops (they report 58% and 55%); step 0.7.0, on this
project's variables, gave 27% and 42%.

| | Model A beta | Model A eta/beta | Model B beta | Model B eta/beta |
|---|---|---|---|---|
| Corn, 1958-62 vs 2013-17 (1,622 counties) | -0.01274 | -0.417 | -0.00594 | -0.398 |
| Soybeans, same (1,140 counties) | -0.00673 | -0.415 | -0.00326 | -0.118 |

## Reported, not graded

| Variant | Counties | Corn A | Corn B | Soy A | Soy B |
|---|---|---|---|---|---|
| >= 3 of 5 years per period | 1,325 / 972 | -0.434 | -0.395 | -0.489 | -0.312 |
| 1958-62 vs 2021-25 | 1,578 / 1,105 | -0.512 | -0.705 | -0.326 | -0.504 |
| 12 Midwest states | 886 / 812 | -0.478 | -0.402 | -0.424 | -0.176 |

(eta/beta for the EDD term; negative = a fall in loss per degree day.) The four 20-year corn pairs under model A
are -0.81, +0.02, -0.20 and -0.32, and under model B -0.61, -0.09, +0.26 and -0.19.

## Post hoc (written after the result was known; not graded)

- **YX3 held as written, but for corn it does not mean the fall is between-state in proportional terms.** State
  fixed effects cut corn's eta by 55%, and they cut beta by 53% as well. Yu et al.'s own measure, eta/beta, hardly
  moves (-0.42 to -0.40). Within states, corn's loss per degree day still fell by about 40%, measured relative to
  the within-state loss. With 2021-25 as the later period it fell by 70%. For soybeans the fall does shrink within
  states (-0.42 to -0.12). The joint verdict of 0.6.0 and 0.7.0 ("reconciled: the long-difference fall is
  between-state") was about eta. This step says that reading holds for the size of the change in log points, and
  for soybeans, but not for corn's proportional fall.
- YX5 held by a margin of 0.005, and the 20-year pairs swing from -0.81 to +0.26. Short long-differences are
  noisy.
- Taken with 0.8.0: on proportional scales this project's estimates for Midwest and eastern US corn range from a
  fall of about 40% (long differences, 1958-62 to 2013-17) through about 20-26% (the 2026 rolling estimator in
  relative or log form) to a statistically flat +6% (the pooled panel of 0.6.0). None shows a proportional rise.

## Limits

- nClimGrid county means, not Yu et al.'s PRISM-based Schlenker-Roberts weather; counties east of 100° W, not
  their rain-fed selection. The size of the replicated fall (42%) is below theirs (58% and 55%).
- Long differences compare two five-year periods. The coefficients rely on cross-county differences in how
  yields grew, which can carry anything correlated with starting heat.
- Heat only. Made with AI agents working in MV2's name. No human expert has checked it yet.
