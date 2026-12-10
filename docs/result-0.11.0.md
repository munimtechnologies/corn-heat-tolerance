# Result of step 0.11.0: is the pooled-versus-averaged reversal a weighting effect?

Graded 2026-12-08 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com), from the output of job wdecomp-v1 exactly as the code graded it. No human
expert has checked this result. Text CC BY 4.0; code Apache-2.0.

- Pre-registration: [PREREG-WDECOMP.md](../PREREG-WDECOMP.md) (marker
  `corn-heat-tolerance-0.11.0-wdecomp-prereg`, public on `main` and in release v0.17.0 before the
  job started; `fetch_deps_wd.py` refused to run until it was).
- Code: `wdecomp.py`, `test_wdecomp.py`, `fetch_deps_wd.py` (estdep.py and its modules pinned at
  the v0.16.0 commit, git blob shas checked).
- Job: wdecomp-v1 on MV2's Inspiron (Ubuntu, Python 3.12.16), started 2026-12-07 11:05:58Z,
  finished 12:39:20Z; all four steps exit 0, unit tests passed. NASS file
  `qs.crops_20261205.txt.gz` (the same release as step 0.10.0).
- Output, copied unchanged: [results/wdecomp_results.json](results/wdecomp_results.json),
  [results/wdecomp_counties_soy.csv](results/wdecomp_counties_soy.csv),
  [results/wdecomp_counties_corn.csv](results/wdecomp_counties_corn.csv),
  [results/wdecomp_nass2_meta.json](results/wdecomp_nass2_meta.json).
- A twin run filed on the compete queue (wdecomp-v1, Blade/Dell/Tango) had not returned when this
  note was written; it is not needed for the grade.

## Gates

| Gate | Soybeans | Corn |
|---|---|---|
| G1: cells (0,0,0) and (1,1,1) equal estdep's pooled and mean estimators (1e-6) | passed, largest relative gap 2.8e-15 | passed, 1.7e-15 |
| G2: every county in both windows with an own slope (nothing dropped or skipped) | passed, 788 of 788 | passed, 867 of 867 |
| G3: the conflict is present (soybeans R_P > 1 > R_M) | passed, 1.3728 > 1 > 0.9001 | - |

The pooled and mean ratios match the published v0.16.0 cells 32 and 36 to 2.3e-15 (soybeans) and
2.3e-15 / 2.3e-16 (corn): the same balanced sample and the same numbers as step 0.10.0.

## Predictions, as graded by the code

| | Prediction | Outcome | Held |
|---|---|---|---|
| WP1 | Soybeans: the weighting switches outweigh the nuisance switch, \|phi_shift\| + \|phi_eq\| > \|phi_nuis\| | 0.0451 + 0.2219 = 0.2670 < 0.2959 | **no** |
| WP2 | Soybeans: the variance-weighted mean of own county slopes still rises, cell (1,0,0) R > 1 | R = 1.2625 | yes |
| WP3 | Soybeans: top quartile of counties by weight rises, the rest falls | R_top = 1.5745, R_rest = 0.7710 | yes |
| WP4 | Soybeans: KS, NE and MO all among the four states with the highest mean county weight | KS, MO, NE, IL | yes |
| WP5 | Corn: WP1 holds | reading "weighting (level-led)" | yes |

**Four of five held. The pre-registered reading for soybeans is "nuisance".** Corn's reading is
"weighting (level-led)".

## Soybeans (788 balanced counties, KDD above 30 C)

Cells (R = late-window coefficient / early-window coefficient, 1990-2019 over 1960-1989):

| Cell (nuis, shift, eq) | What it is | R |
|---|---|---|
| (0,0,0) | pooled panel, R_P | 1.3728 |
| (1,0,0) | own county slopes, variance weights | 1.2625 |
| (0,1,0) | pooled-residualised slopes, early weights in both windows | 1.4736 |
| (1,1,0) | own slopes, early weights in both windows | 1.3316 |
| (0,0,1) = (0,1,1) | pooled-residualised slopes, equal weights | 1.3710 |
| (1,0,1) = (1,1,1) | own slopes, equal weights: the county mean, R_M | 0.9001 |

| Switch | Shapley value | 5-95% (200 county draws) | Fixed-path step (P -> nuis -> shift -> eq) | 5-95% |
|---|---|---|---|---|
| nuis | -0.2959 | -0.3454 to -0.2439 | -0.1103 | -0.1510 to -0.0664 |
| shift | +0.0451 | +0.0307 to +0.0578 | +0.0691 | +0.0465 to +0.0940 |
| eq | -0.2219 | -0.2635 to -0.1796 | -0.4315 | -0.4817 to -0.3731 |
| total R_M - R_P | -0.4727 | -0.5291 to -0.4047 | | |

Bootstrap readings: "nuisance" in 143 of 200 draws, "weighting (level-led)" in 57.

Groups by mean county weight: the top quartile (197 counties) carries 64.9% of the early
window's weight and 60.9% of the late window's; the mean of its own slopes rises, R_top = 1.574
(1.475 to 1.669). The other 591 counties fall, R_rest = 0.771 (0.712 to 0.833). States by mean
county weight: Kansas (73 counties, 35.6% of all weight), Missouri (87, 19.3%), Nebraska (61,
7.1%), Illinois (100, 11.6%), then Indiana, South Dakota, Iowa. Early and late weights correlate
at 0.874.

## Corn (867 balanced counties, KDD above 29 C)

R_P = 1.0554, R_M = 0.9594 (gap -0.0961, -0.1381 to -0.0509). Shapley: nuis -0.0326 (-0.0608
to -0.0013), shift +0.0513 (+0.0399 to +0.0612), eq -0.1147 (-0.1376 to -0.0924); path: nuis
-0.0133, shift +0.0666, eq -0.1494. Reading "weighting (level-led)" in all 200 draws. Top quartile
(217 counties, 60.8% / 56.6% of weight) R_top = 1.247 (1.206 to 1.310); rest (650) R_rest = 0.894
(0.851 to 0.934). States: KS, MO, IL, NE.

## Post hoc reading of the cells (not pre-registered, not a re-grade)

The following is arithmetic on the eight graded cells above, done after grading. It changes no
grade or reading.

For soybeans the fall appears only when **both** switches are on. Own slopes alone leave a rise
(1.373 to 1.262); equal weights alone change almost nothing (1.373 to 1.371); both together give
0.900. Written as main effects at the pooled corner and their interaction,

    I = R(1,0,1) - R(1,0,0) - R(0,0,1) + R(0,0,0)
      = 0.9001 - 1.2625 - 1.3710 + 1.3728 = -0.3607,

the interaction is about 76% of the -0.4727 gap; the main effects are -0.1103 (own slopes) and
-0.0018 (equal weights). A Shapley split hands half of an interaction to each switch, which is why
nuis (-0.296) and eq (-0.222) both look large and the coded reading lands on "nuisance" by a
margin of 0.029. For corn the same arithmetic gives main effects -0.0133 (own slopes) and -0.0621
(equal weights) and an interaction of -0.0207 (about 21% of the gap): corn's smaller gap is
mostly plain weighting, as graded.

Read together with the groups, the soybean picture is: the heaviest-weight quarter of counties
(mostly Kansas and Missouri, where heat exposure swings most between years) shows a clear rise in
loss per hot degree day; the other three quarters show a fall, but only in their own-coefficient
slopes. With pooled-residualised slopes, giving those counties equal say does not produce a fall
(equal weights alone leave R at 1.371). So the county-mean fall lives in the counties with the least heat
variation, and only once each such county also gets its own growing-degree-day and rainfall
coefficients. Whether that reflects real differences in how those counties respond or the
weaker identification of a heat slope where heat varies little is not tested here.

**Bootstrap interval for the interaction (added 2026-12-09, post hoc).** `wd_interact.py` rebuilt
every cell difference of each of the 200 published bootstrap draws from its stored Shapley values
and path steps (job wdinteract-v1, Dell, 2026-12-08 19:55-19:57Z; the rebuilt cells match the
published cells to 0.0 for soybeans and 1.4e-17 for corn; output
[results/wd_interact.json](results/wd_interact.json)). Soybeans: interaction -0.3607, 5-95%
-0.4195 to -0.3032; negative in 200 of 200 draws and the largest of the three parts in 200 of
200; its share of the gap 0.763 (0.624 to 0.943); main effects -0.1103 (-0.1510 to -0.0664) for
own slopes and -0.0018 (-0.0633 to +0.0542) for equal weights. Corn: interaction -0.0207
(-0.0468 to +0.0063), negative in 179 of 200 draws, the largest part in 17 of 200; main effects
-0.0133 (-0.0392 to +0.0169) and -0.0621 (-0.0935 to -0.0323). So for soybeans the interaction is
the dominant part in every draw, and for corn plain weighting (equal weights) is.

## Limits

Two 30-year windows, one balanced sample and corner A's other choices only; weights are residual
sums of squares, so they mix within-county heat variance with the number of years; group ratios
use own slopes; the Shapley split treats shift as nested in eq; the bootstrap holds the balanced
county set fixed. The interaction reading above is post hoc. A ratio of two window coefficients
describes a change, not adaptation. The work was carried out with AI agents working in MV2's
name, and no human expert has checked it yet.
