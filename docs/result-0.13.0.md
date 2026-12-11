# Result of step 0.13.0: is the convergence between well- and poorly identified counties a change between the periods, or does it appear inside any window?

Graded 2026-12-11 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com), from the output of job placebo-v1 exactly as the code graded it. No human
expert has checked this result. Text CC BY 4.0; code Apache-2.0.

- Pre-registration: [PREREG-PLACEBO.md](../PREREG-PLACEBO.md) (marker
  `corn-heat-tolerance-0.13.0-placebo-prereg`, public on `main` and in release v0.21.0 before the
  job started; `fetch_deps_pl.py` refused to run until it was).
- Code: `placebo.py`, `test_placebo.py`, `fetch_deps_pl.py` (`idsplit.py` pinned at the v0.19.0
  commit, `wdecomp.py` at v0.17.0, `estdep.py` and its modules at v0.16.0, git blob shas and sizes
  checked).
- Job: placebo-v1 on MV2's Inspiron (Ubuntu, Python 3.12.16), started 2026-12-10 04:47:45Z,
  finished 08:15:55Z; all four steps exit 0, unit tests passed (including the synthetic "step"
  and "geometric" dry runs). NASS file `qs.crops_20261209.txt.gz`.
- Output, copied unchanged: [results/placebo_results.json](results/placebo_results.json),
  [results/placebo_counties_soy.csv](results/placebo_counties_soy.csv),
  [results/placebo_counties_corn.csv](results/placebo_counties_corn.csv),
  [results/placebo_nass2_meta.json](results/placebo_nass2_meta.json).

## Gates

| Gate | Soybeans | Corn |
|---|---|---|
| G1: own 30-year slopes = wdecomp's; FWL; 0.12.0 ratios (all, ident, nonident, T1, T3) = published values (1e-6); half-window machinery on the full span = 30-year sample (1e-9) | passed: 0.0; 3.6e-13; max relative gap 0.0; 0.0 | passed: 0.0; 2.6e-13; 0.0; 0.0 |
| G2: every graded group >= 100 counties in each placebo window, S and s^2 finite | passed, smallest group 262 | passed, smallest group 287 |
| G3: soybeans' conflict present (R_P > 1 > R_M; R_ident > 1 > R_nonident) | passed, 1.3728 > 1 > 0.9001; 1.4013 > 1 > 0.6595 | - |
| G4: every denominator group mean negative | passed | passed |

## Predictions, as graded by the code

| | Prediction | Outcome | Held | Share of 200 draws |
|---|---|---|---|---|
| PP1 | Soybeans: C_E < C30 and C_L < C30 | C_E = 0.418, C_L = -0.623, C30 = 0.742 | yes | 1.00 |
| PP2 | Soybeans: pattern R_ident > 1 > R_nonident in at most one placebo window | early window yes, late window no | yes | 1.00 |
| PP3 | Soybeans: R_T1 > R_T3 inside both windows (the 0.12.0 tertile reversal reproduces) | D_E = R_T3 - R_T1 = +0.285, D_L = +0.088 | **no** | 0.005 |
| PP4 | Soybeans: C30 > 0 with membership from the early window alone and from the late window alone | 0.740 and 0.725 | yes | 1.00 |
| PP5 | Corn: PP2 | early window yes, late window no | yes | 0.99 |

**Four of five held. The pre-registered reading for soybeans is "mixed"** (the pattern holds in
exactly one placebo window). Over 200 county bootstrap draws (seed 20261209) the soybean reading
was "mixed" in 142 and "period change" in 58, never "continuing" or "mechanical". Corn's reported
reading is also "mixed" (draws: 91 mixed, 107 period change, 1 continuing, 1 mechanical).

## Soybeans (788 balanced counties, KDD above 30 C)

R = mean own county slope in the second half / mean own slope in the first half (below 1 = a smaller
loss per hot degree day later). Identifiable for a placebo window = residual KDD sd above the median
in the OTHER 30-year window. 5-95% intervals from 200 county draws.

| Window (halves) | Group | Counties | R | 5-95% |
|---|---|---|---|---|
| Early (1960-74 vs 1975-89) | All | 788 | 0.728 | 0.667 to 0.807 |
| | Identifiable (by 1990-2019) | 394 | 1.012 | 0.957 to 1.102 |
| | Not identifiable | 394 | 0.594 | 0.512 to 0.694 |
| | Contrast C_E | | +0.418 | +0.318 to +0.532 |
| Late (1990-2004 vs 2005-19) | All | 786 | 0.655 | 0.585 to 0.719 |
| | Identifiable (by 1960-1989) | 393 | 0.411 | 0.352 to 0.450 |
| | Not identifiable | 393 | 1.034 | 0.867 to 1.272 |
| | Contrast C_L | | -0.623 | -0.905 to -0.479 |
| Bridge (1975-89 vs 1990-2004, reported only) | All | 788 | 1.384 | - |
| | Identifiable (0.12.0 grouping) | 368 | 1.895 | 1.794 to 2.004 |
| | Not identifiable | 420 | 1.022 | 0.817 to 1.213 |
| | Contrast C_bridge | | +0.873 | +0.675 to +1.075 |
| Across windows (0.12.0) | Contrast C30 | 788 | +0.742 | +0.627 to +0.818 |
| | C30, membership from 1960-1989 only | 788 | +0.740 | +0.629 to +0.826 |
| | C30, membership from 1990-2019 only | 788 | +0.725 | +0.621 to +0.810 |

Tertiles of the within-window change in identifying heat variation (rho): early window R 0.672 /
0.617 / 0.956 (T1 fell most ... T3), D_E = +0.285 (+0.075 to +0.442); late window 0.602 / 0.682 /
0.690, D_L = +0.088 (-0.085 to +0.289). Across the 30-year windows (0.12.0) the ordering is the
reverse, D30 = -0.322 (-0.461 to -0.217). Median rho inside the early window +1.20 (heat variation
rose from 1960-74 to 1975-89 in 97% of counties); inside the late window -0.002 (fell in 50%).

## Corn (867 balanced counties, KDD above 29 C)

| Window | Identifiable R | Not identifiable R | Contrast | 5-95% of contrast | Pattern |
|---|---|---|---|---|---|
| Early (1960-74 vs 1975-89) | 1.010 | 0.981 | +0.030 | -0.081 to +0.140 | yes (42% of draws) |
| Late (1990-2004 vs 2005-19) | 0.959 | 0.894 | +0.065 | -0.079 to +0.161 | no (5.5% of draws) |
| Bridge (reported) | 1.170 | 0.884 | +0.286 | +0.205 to +0.378 | yes (99.5% of draws) |
| Across windows (0.12.0) | 1.115 | 0.858 | +0.257 | +0.194 to +0.317 | yes |

Corn's single-window contrasts are +0.268 (early membership) and +0.224 (late membership). Tertile
contrasts D_E = +0.387, D_L = +0.167 (both positive, as for soybeans), against D30 = -0.267.

## Post hoc reading (not pre-registered, not a re-grade)

The following is arithmetic on the graded output above, done after grading. It changes no grade
or reading.

1. **The four 15-year halves give one consistent path per group.** Each half is partialled on its
   own (county-by-half effects, state-by-half quadratic trends), so a half's slope is the same in
   every span that contains it (1975-1989 matches to 1e-15 between the early window and the
   bridge). Mean own slopes, in % of yield per degree day above 30 C (log points x 100), with the
   0.12.0 two-window grouping:

   | Soybeans | 1960-74 | 1975-89 | 1990-2004 | 2005-19 |
   |---|---|---|---|---|
   | Identifiable (368) | 0.54 | 0.56 | 1.06 | 0.42 |
   | Not identifiable (420) | 1.15 | 0.69 | 0.71 | 0.70 |
   | All (788) | 0.86 | 0.63 | 0.87 | 0.57 |

   (1990-2004 and 2005-19 from the late-window placebo, 786 counties with full rank there.)
2. **The 0.12.0 convergence is two separate episodes, not one trend and not a mechanical
   feature.** The poorly identified counties' fall happened inside the early window (1960-74 to
   1975-89, R 0.59) and stayed flat afterwards (R 1.02, 1.03). The well-identified counties' rise
   is a single 1990-2004 episode: their loss per hot degree day nearly doubled from 1975-89 (bridge
   R 1.89, 1.79 to 2.00) and then fell in 2005-19 below any earlier half (R 0.41, 0.35 to 0.45).
   Inside the late window the 0.12.0 ordering reverses outright (C_L = -0.62), so comparing two
   sub-periods does not produce it on its own.
3. **The all-county soybean slope alternates**: lower in 1975-89 and 2005-19 than in the half
   before each. Those two halves contain the large Corn Belt droughts of 1980, 1983, 1988 and
   2012. A response that flattens in the most extreme years (losses per degree day smaller when
   many very hot days occur together) would produce this, but this step does not test it.
4. **The 0.12.0 tertile reversal does not reproduce inside either window** (PP3 failed in 199 of
   200 draws). Inside a window the ordering is the one attenuation predicts (R highest where heat
   variation fell least or rose), clearly in the early window and weakly in the late one. As the
   pre-registration put it, the 0.12.0 reversal is then period-specific too: the two 0.12.0
   findings belong to the change between the decades rather than to the estimator.
5. Corn's convergence is smaller and smoother: its poorly identified counties' loss fell in each
   later half (1.08, 1.05, 0.92, 0.83) while the identifiable ones rose a little to 1990-2004
   (0.73, 0.75, 0.88, 0.85).

Taken with steps 0.10.0 to 0.12.0: soybeans' apparent adaptation in county panels (a fall in the
county-average loss per hot degree day) and the opposite rise in the heavy, well-identified
counties are both specific to particular decades. The rise in the well-identified counties, which
carry most of the pooled coefficient's weight (pooled R 1.37 in 0.11.0), sits in 1990-2004 and has
since reversed.

## Limits

Fifteen-year halves give each county's own slope about 10 residual degrees of freedom, so only
group means and their bootstrap intervals are read; the halves fall at round years, not at any
agronomic event; state-by-half quadratic trends remove more of a 15-year series than the 30-year
trends do; identifiability sorts on the other window's heat variation, which is tied to geography,
so the groups also differ in place and climate; a change in the response's shape between periods
is not told apart from a change in sensitivity (point 3 above is only a hypothesis); the bridge is
reported, not graded, and its membership years overlap its slopes; the bootstrap holds the
balanced set fixed; one specification, one balanced sample. The post hoc reading is post hoc. The
work was carried out with AI agents working in MV2's name, and no human expert has checked it yet.
