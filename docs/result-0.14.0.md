# Result of step 0.14.0: is soybeans' half-to-half zigzag in heat sensitivity a change of shape or of sensitivity?

Graded 2026-12-15 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.,
mv2@munimtech.com), from the output of job shape-v1 exactly as the code graded it. No human
expert has checked this result. Text CC BY 4.0; code Apache-2.0.

- Pre-registration: [PREREG-SHAPE.md](../PREREG-SHAPE.md) (marker
  `corn-heat-tolerance-0.14.0-shape-prereg`, public on `main` and in release v0.23.0 before the
  job started; `fetch_deps_sh.py` refused to run until it was).
- Code: `shape.py`, `test_shape.py`, `fetch_deps_sh.py` (`placebo.py` pinned at the v0.21.0
  commit, `idsplit.py` at v0.19.0, `wdecomp.py` at v0.17.0, `estdep.py` and its modules at
  v0.16.0, git blob shas and sizes checked).
- Job: shape-v1 on MV2's Inspiron (Ubuntu, Python virtual environment), started 2026-12-11
  22:04:16Z, finished 2026-12-12 06:04:50Z; all four steps exit 0; 18 unit tests passed, including
  the synthetic "saturation" and "sensitivity" dry runs. NASS file `qs.crops_20261211.txt.gz`.
  The automatic copy to MV2's main machine failed (network), so the output was recovered from the
  Inspiron unchanged on 2026-12-15 (sha256 checked on both sides); nothing was re-run.
- Output, copied unchanged: [results/shape_results.json](results/shape_results.json),
  [results/shape_counties_soy.csv](results/shape_counties_soy.csv),
  [results/shape_counties_corn.csv](results/shape_counties_corn.csv),
  [results/shape_nass2_meta.json](results/shape_nass2_meta.json) (the job's `nass2_meta.json`).

## Gates

| Gate | Soybeans | Corn |
|---|---|---|
| G1: base-arm half slopes = `placebo.py` (1e-9); same groups; counties with slopes in both halves = 0.13.0; base group means = published 0.13.0 values (relative 1e-6) | passed: gap 0.0; groups identical; 788 / 786; max relative gap 0.0 | passed: 0.0; identical; 867 / 863; 0.0 |
| G2: every group on every common set >= 100 counties; all values finite | passed, smallest group 358 | passed, smallest group 393 |
| G3: soybean zigzag present on the common set (Z_base > 0) | passed, Z_base = 0.183 | - |
| G4: all-county half means and identifiable H2, H3 means negative in every arm | passed | passed |

Common sets (counties with own values in both halves in all three arms): soybeans 786 (early
window) and 777 (late window), 2 and 9 fewer than base; corn 867 and 847 (0 and 16 fewer).

## Predictions, as graded by the code

| | Prediction | Outcome | Held | Share of 200 draws |
|---|---|---|---|---|
| SP1 | Soybeans: Z_drop < Z_base | 0.0004 < 0.183 | yes | 1.00 |
| SP2 | Soybeans: Z_quad < Z_base | 0.126 < 0.183 | yes | 0.945 |
| SP3 | Soybeans: spike survives both arms, S_drop > 1 and S_quad > 1 | 1.684 and 1.553 | yes | 1.00 |
| SP4 | Soybeans: curv_mean > 0 (response flattens as heat rises) | -0.0222 | **no** | 0.00 |
| SP5 | Corn: curv_mean > 0 | -0.0176 | **no** | - |

**Three of five held. The pre-registered reading for soybeans is "mixed"**: the 95th percentile of
the paired change dZ_drop is below zero (-0.106) but that of dZ_quad is not (+0.004), so exactly one
arm shrinks the zigzag beyond the bootstrap noise. Corn's reported reading is also "mixed"
(dZ_drop 95th percentile -0.017; dZ_quad +0.002). 200 of 200 bootstrap draws completed for both
crops (seed 20261211).

## Soybeans (KDD above 30 C)

Z = ((a1 + a3) - (a2 + a4)) / (a1 + a2 + a3 + a4), a_h = minus the all-county mean own slope in half
h (H1 1960-74, H2 1975-89, H3 1990-2004, H4 2005-19). S = identifiable-group mean in H3 / in H2.
5-95% intervals from 200 paired county draws.

| Arm | Z | 5-95% | S | 5-95% |
|---|---|---|---|---|
| base (0.13.0) | 0.183 | 0.152 to 0.215 | 1.892 | 1.782 to 2.003 |
| drop (2 hottest years per county and half removed) | 0.0004 | -0.081 to 0.086 | 1.684 | 1.545 to 1.834 |
| quad (KDD^2/100 added; slope at the county's 1960-2019 mean KDD) | 0.126 | 0.068 to 0.189 | 1.553 | 1.454 to 1.653 |
| dZ_drop | -0.182 | -0.256 to -0.106 | | |
| dZ_quad | -0.057 | -0.108 to +0.004 | | |

Curvature (mean own coefficient on KDD^2/100, quad arm, all counties): by half -0.0353, +0.0039,
-0.0521, -0.0054; mean -0.0222 (5-95% -0.0325 to -0.0160). Negative means the loss per degree day
grows as heat rises, the opposite of the flattening that SP4 expected.

Mean own slopes on the common sets, in % of yield per degree day above 30 C (minus the mean, x 100):

| Soybeans, all counties | 1960-74 | 1975-89 | 1990-2004 | 2005-19 |
|---|---|---|---|---|
| base | 0.87 | 0.63 | 0.87 | 0.58 |
| drop | 0.47 | 0.54 | 0.59 | 0.53 |
| quad | 0.81 | 0.74 | 0.77 | 0.49 |

| Soybeans, by group | 1960-74 | 1975-89 | 1990-2004 | 2005-19 |
|---|---|---|---|---|
| Identifiable, base / drop / quad | 0.54 / 0.12 / 0.55 | 0.56 / 0.57 / 0.73 | 1.06 / 0.96 / 1.13 | 0.43 / 0.36 / 0.39 |
| Not identifiable, base / drop / quad | 1.16 / 0.78 / 1.05 | 0.69 / 0.51 / 0.75 | 0.71 / 0.28 / 0.46 | 0.70 / 0.67 / 0.57 |

Reported, not graded: Z_base medians 0.158 (drop 0.042, quad 0.166); zigzags by group: identifiable
0.234 / 0.078 / 0.201, not identifiable 0.150 / -0.055 / 0.064 (base / drop / quad). The two hottest
sample-mean years were 1964 and 1966 (H1), 1988 and 1980 (H2), 1991 and 2002 (H3), 2012 and 2011
(H4); the years counties dropped most often were 1964, 1988 and 1983, 1995 and 2002, and 2012.

## Corn (KDD above 29 C)

| Arm | Z | 5-95% | S | 5-95% |
|---|---|---|---|---|
| base | 0.023 | -0.000 to 0.046 | 1.172 | 1.119 to 1.228 |
| drop | -0.039 | -0.090 to 0.007 | 1.564 | 1.444 to 1.702 |
| quad | 0.001 | -0.026 to 0.031 | 1.428 | 1.340 to 1.545 |
| dZ_drop | -0.062 | -0.111 to -0.017 | | |
| dZ_quad | -0.022 | -0.046 to +0.002 | | |

Curvature by half -0.0281, +0.0029, -0.0392, -0.0062; mean -0.0176 (-0.0201 to -0.0156). All-county
mean own slopes (%/degree day above 29 C): base 0.92, 0.91, 0.91, 0.83; drop 0.58, 0.67, 0.63, 0.64;
quad 0.83, 1.01, 0.82, 0.63.

## Post hoc reading (not pre-registered, not a re-grade)

Arithmetic on the graded output above, done after grading. It changes no grade or reading.

1. **The saturation story is wrong.** The pre-registration expected a response that flattens in the
   hottest years, which would make the drought halves (1975-89, 2005-19) look less sensitive. Both
   crops show the opposite curvature: within each county and half, the loss per degree day grows
   with heat, and the bootstrap interval excludes zero for both crops. This is the third time a
   mechanism guess in this project was wrong (after 0.12.0's direction and 0.13.0's PP3).
2. **The zigzag still lives in each county's hottest years, but in the other halves.** Dropping
   each county's two hottest years per half removes soybeans' zigzag entirely (Z 0.183 to 0.000).
   It does so mostly by lowering the slopes of the halves without the big droughts: 1960-74 falls
   0.40 points (0.87 to 0.47) and 1990-2004 0.28 (0.87 to 0.59), against 0.09 for 1975-89 and 0.05
   for 2005-19. The drought halves' slopes barely depend on their extreme years. The steep halves
   are steep because of their own hottest years, which were only moderately hot but cost a lot.
3. **The curvature alternates with the zigzag.** Mean own curvature is clearly negative in the
   steep halves (soybeans -0.035 and -0.052; corn -0.028 and -0.039) and near zero in the drought
   halves (+0.004 and -0.005; corn +0.003 and -0.006). So the halves differ in the shape of the
   response at the top of each county's own heat range, not only in its linear slope. Per-half
   curvatures were reported, not graded, and have no bootstrap intervals.
4. **An artefact can do part of this.** Removing the top two years takes a larger share of the
   identifying heat variation from the halves where it was small (heat variation rose from 1960-74
   to 1975-89 in 97% of counties, step 0.13.0). With measurement error in gridded heat, that
   biases the drop arm toward smaller slopes in exactly the halves that fell most. The
   pre-registration named this limit; this step cannot separate it from a real difference in the
   top of the response.
5. **The 1990-2004 spike in well-identified soybean counties survives both arms** (S 1.68 and
   1.55, both intervals above 1), so it is not produced by 1975-89's extreme years. For corn, the
   corresponding ratio rises in both arms (1.17 to 1.56 and 1.43).

What this means for split-period studies of heat adaptation: a period's linear heat slope can
depend heavily on a handful of each county's hottest years, and how strongly it does changes from
period to period. Comparisons of linear heat slopes between periods (rolling windows, halves) should
report how the comparison moves when each county's hottest years are dropped.

## Limits

Fifteen-year halves leave about nine residual degrees of freedom per county in the quad arm, so own
curvatures are noisy and only group means are read; one curvature form (quadratic in KDD) and one N
(2 years dropped); dropping years also drops identifying variation, which with measurement error
biases the drop arm (point 4); drought and heat coincide in the extreme years, and this step cannot
separate the heat response from a drought interaction; the common set drops a few counties; round-year
halves; one specification and one balanced sample, as in 0.13.0. The post hoc reading is post hoc.
The work was carried out with AI agents working in MV2's name, and no human expert has checked it
yet.
