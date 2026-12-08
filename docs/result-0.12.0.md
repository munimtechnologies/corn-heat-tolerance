# Result of step 0.12.0: does soybeans' county-average fall track the heat variation that identifies it?

Graded 2026-12-08 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com), from the output of job idsplit-v1 exactly as the code graded it. No human
expert has checked this result. Text CC BY 4.0; code Apache-2.0.

- Pre-registration: [PREREG-IDSPLIT.md](../PREREG-IDSPLIT.md) (marker
  `corn-heat-tolerance-0.12.0-idsplit-prereg`, public on `main` and in release v0.19.0 before the
  job started; `fetch_deps_id.py` refused to run until it was).
- Code: `idsplit.py`, `test_idsplit.py`, `fetch_deps_id.py` (`wdecomp.py` pinned at the v0.17.0
  commit, `estdep.py` and its modules at the v0.16.0 commit, git blob shas and sizes checked).
- Job: idsplit-v1 on MV2's Inspiron (Ubuntu, Python 3.12.16), started 2026-12-08 09:29:25Z,
  finished 10:19:19Z; all four steps exit 0, unit tests passed (including the synthetic
  measurement-error dry run). NASS file `qs.crops_20261208.txt.gz` (a newer release than step
  0.11.0's; the pooled and county-mean ratios still match the published 0.11.0 values to 2.3e-15).
- Output, copied unchanged: [results/idsplit_results.json](results/idsplit_results.json),
  [results/idsplit_counties_soy.csv](results/idsplit_counties_soy.csv),
  [results/idsplit_counties_corn.csv](results/idsplit_counties_corn.csv),
  [results/idsplit_nass2_meta.json](results/idsplit_nass2_meta.json).

## Gates

| Gate | Soybeans | Corn |
|---|---|---|
| G1: own slopes = wdecomp's (1e-9); FWL = multiple regression (1e-6); all-county ratio = 0.11.0 cell (1,1,1) (1e-9) | passed: 0.0; 3.6e-13; 0.0 | passed: 0.0; 2.6e-13; 2.3e-16 |
| G2: no county dropped or skipped, every S and s^2 finite | passed, 788 of 788 | passed, 867 of 867 |
| G3: soybeans' conflict present, R_P > 1 > R_M | passed, 1.3728 > 1 > 0.9001 | - |
| G4: every group's early-window mean slope negative | passed | passed |

## Predictions, as graded by the code

| | Prediction | Outcome | Held |
|---|---|---|---|
| IP1 | Soybeans: R_T1 < R_T3 (the fall is larger where identifying heat variation fell most) | R_T1 = 1.0701, R_T3 = 0.7484 | **no** |
| IP2 | Soybeans: R_ident > R_nonident | 1.4013 > 0.6595 | yes |
| IP3 | Soybeans: R_ident > 1 | 1.4013 | yes |
| IP4 | Soybeans: fixed precision-weighted ratio > 1 | 1.1311 | yes |
| IP5 | Corn: R_T1 < R_T3 | R_T1 = 1.1099, R_T3 = 0.8426 | **no** |

**Three of five held. The pre-registered reading for soybeans is "mixed"** (IP3 holds, IP1 does
not). Corn's reported reading is also "mixed". Both readings were "mixed" in all 200 bootstrap
draws.

## Soybeans (788 balanced counties, KDD above 30 C)

R = mean own county slope 1990-2019 / mean own county slope 1960-1989 (below 1 = a smaller loss
per hot degree day in the later window). 5-95% intervals from 200 county draws (seed 20261208).

| Group | Counties | Mean slope 1960-89 | Mean slope 1990-2019 | R | 5-95% |
|---|---|---|---|---|---|
| All (= 0.11.0's county mean) | 788 | -0.00771 | -0.00694 | 0.900 | 0.845 to 0.951 |
| T1: heat variation fell most (rho -2.00 to -0.81) | 262 | -0.00854 | -0.00914 | 1.070 | 0.980 to 1.166 |
| T2 (rho -0.81 to -0.47) | 263 | -0.00729 | -0.00622 | 0.854 | 0.775 to 0.941 |
| T3: heat variation fell least or rose (rho -0.47 to +0.58) | 263 | -0.00731 | -0.00547 | 0.748 | 0.653 to 0.834 |
| Identifiable (sd above median in both windows) | 368 | -0.00536 | -0.00751 | 1.401 | 1.322 to 1.473 |
| Not identifiable (the rest) | 420 | -0.00978 | -0.00645 | 0.660 | 0.591 to 0.729 |
| Fixed precision weights | 788 | -0.00537 | -0.00608 | 1.131 | 1.078 to 1.186 |
| Each window's own precision weights (reported) | 788 | -0.00566 | -0.00590 | 1.043 | - |

Contrasts: R_T3 - R_T1 = -0.322 (-0.439 to -0.224); R_ident - R_nonident = +0.742 (+0.636 to
+0.833). IP1's direction held in 0 of 200 draws; IP2, IP3 and IP4 held in 200 of 200.

The change in identifying heat variation: median rho = -0.653 (interquartile -0.914 to -0.382);
rho < 0 in 94.5% of counties. Median residual KDD standard deviation 7.90 in 1960-1989 and 6.18
in 1990-2019. Link to 0.11.0: all 197 counties of its top weight quartile are identifiable here
(28.9% of the rest are); their median rho is -0.802 (rest -0.589).

## Corn (867 balanced counties, KDD above 29 C)

| Group | Counties | R | 5-95% |
|---|---|---|---|
| All | 867 | 0.959 | 0.921 to 0.997 |
| T1 (rho -1.73 to -0.74) | 289 | 1.110 | 1.049 to 1.182 |
| T2 | 289 | 0.908 | 0.839 to 0.959 |
| T3 (rho -0.43 to +0.54) | 289 | 0.843 | 0.792 to 0.900 |
| Identifiable | 406 | 1.115 | 1.078 to 1.153 |
| Not identifiable | 461 | 0.858 | 0.808 to 0.920 |
| Fixed precision weights | 867 | 0.994 | 0.962 to 1.026 |

R_T3 - R_T1 = -0.267 (-0.352 to -0.186); R_ident - R_nonident = +0.257 (+0.187 to +0.316).
Median rho -0.589; rho < 0 in 92.4% of counties; median residual KDD sd 10.07 then 8.03. All 217
counties of 0.11.0's top quartile are identifiable (29.1% of the rest); median rho -0.742 (rest
-0.535).

## Post hoc reading (not pre-registered, not a re-grade)

The following is arithmetic on the graded numbers above, done after grading. It changes no grade
or reading.

1. **The tertile contrast runs the wrong way for both mechanisms.** Classical measurement error of
   constant variance and a convex response both predict that a county's slope shrinks where its
   identifying heat variation fell, so T1 should show the lowest R. In both crops T1 shows the
   highest R and T3 the lowest, monotonically across the three tertiles, in every bootstrap draw.
   As tested here, neither mechanism is the main source of the county-average fall. Error whose
   variance changed between windows, or other forms of misspecification, are not tested.
2. **Year-to-year heat variation fell almost everywhere.** After county-window effects, state
   quadratic trends and the other weather terms, the residual KDD standard deviation of the
   median county fell by about 28% for soybeans (exp(-0.653/2) = 0.72) and 25% for corn between
   1960-1989 and 1990-2019, in more than nine counties out of ten.
3. **The fall sits where heat varies little, and there it looks like convergence.** In the
   1960-1989 window, counties that are not identifiable lost about 0.98% of soybean yield per
   degree day above 30 C and identifiable ones about 0.54% (log points x 100). By 1990-2019 the
   two were 0.65% and 0.75%: the gap closed and slightly reversed. Corn shows the same pattern at
   a smaller size (1.06% to 0.91% against 0.78% to 0.87%). Whether that is real convergence
   between places or a property of slopes estimated from little heat variation is not tested.
4. Under fixed precision weights, which give less say to noisily estimated county slopes, the
   soybean ratio is a 13% rise (IP4), and corn's is flat (0.99). With each window's own precision
   weights the soybean ratio is 1.04.

Taken with steps 0.10.0 and 0.11.0: whether a county panel shows soybeans adapting to heat
depends on which counties carry the estimate. The heavy, well-identified counties (mostly Kansas
and Missouri, where heat varies most) show a rise in loss per hot degree day; the fall comes from
counties with little heat variation and does not follow the change in that variation.

## Limits

Two 30-year windows, one balanced sample, one specification; rho is estimated with about 25
residual degrees of freedom per county and window, which blurs the tertiles toward each other;
measurement error and convexity are not told apart; rho and identifiability are tied to geography
(the US "warming hole", irrigation and variety shifts are regional), so the groups also differ in
place and climate; the bootstrap holds the balanced set fixed. The post hoc reading is post hoc. A
ratio of two window coefficients describes a change, not adaptation. The work was carried out
with AI agents working in MV2's name, and no human expert has checked it yet.
