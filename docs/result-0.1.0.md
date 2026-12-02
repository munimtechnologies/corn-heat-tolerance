# Result 0.1.0: has US corn's sensitivity to extreme heat changed in 2011-2025?

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name. Text and
tables CC BY 4.0; code Apache-2.0. Pre-registration: [PREREG.md](../PREREG.md) (committed
2026-11-17, before any data were read). Job `cornheat-v1` ran 2026-12-02 14:10-14:30 UTC
(`python run_cornheat.py`, NASS bulk file `qs.crops_20261202.txt.gz`). Results file:
[results/cornheat_results.json](results/cornheat_results.json); derived figures in
[results/cornheat_digest.json](results/cornheat_digest.json) (`results_digest.py`, pinned by
`test_results_digest.py`). The grades below were produced by the code, not by reading them.

RESULT-MARKER: corn-heat-tolerance-0.1.0-result

## Gates and predictions first

| Gate | Rule | Value | Pass |
|---|---|---|---|
| G1 | at least 1,000 counties in era C | 1,312 | yes |
| G2 | at least 90% of NASS counties matched to weather | 100% | yes |
| G3 | at least 500 county yields for 2025 | 1,133 | yes |

| Prediction | Rule | Outcome | Held |
|---|---|---|---|
| P1 (primary) | class of Δ = β_EDD,C − β_EDD,B is not "improved" | **"no detectable change"**: Δ = +0.00220 (se 0.00124, z 1.78, p 0.076) | yes |
| P2 | β_EDD,B more negative than β_EDD,A | −0.006751 vs −0.006675 (by 1.1%) | yes |
| P3 | β_EDD,B in [−0.012, −0.003] | −0.006751 | yes |
| P4 | era-C best threshold in 27-32 °C and within 2 °C of era B | C 29 °C, B 27 °C | yes |
| P5 | out-of-sample slope λ in [0.8, 1.3] | 0.831 (se 0.215) | yes |

**5 of 5 predictions held.** MV2 predicted "not improved", and the primary test came out
"no detectable change".

## Sample

2,299 counties east of 100° W with corn yields, 133,431 county-years 1951-2025 (122,359 in
the model after the era filter), 30 states, 75 years. Era A (1951-1980): 54,682 rows,
1,964 counties; B (1981-2010): 50,177 rows, 1,743 counties; C (2011-2025): 17,500 rows,
1,312 counties. 1,133 counties report a 2025 yield.

## The era coefficients

Log yield on growing degree days (10-29 °C), extreme degree days (above 29 °C, "EDD"),
March-August precipitation and its square, with county-by-era fixed effects, state-by-era
quadratic trends and two-way (state, year) clustered errors.

| Era | β_EDD (log yield per degree day) | two-way se | ≈ % of yield lost per degree day |
|---|---|---|---|
| A 1951-1980 | −0.006675 | 0.000948 | 0.668 |
| B 1981-2010 | −0.006751 | 0.000986 | 0.675 |
| C 2011-2025 | −0.004555 | 0.001314 | 0.455 |

- C versus B: the loss per degree day is 32.5% smaller in the point estimate (ratio 0.675),
  but the difference is not significant at the pre-registered 5% level (p = 0.076).
- B versus A: no change (ratio 1.011, p = 0.949). The "post-1960 decline" that P2 was written
  to repeat is a hair's breadth in these data.
- Out of sample: era-B weather coefficients applied to era-C county-years predict era-C log
  yields with slope λ = 0.831 (95% band 0.41-1.25): era-C corn responds to the same weather
  index about 17% less strongly, within the pre-registered [0.8, 1.3].

## Robustness (reported, not graded)

| Variant | Δ (C − B) | p |
|---|---|---|
| Primary (March-August, all years) | +0.00220 | 0.076 |
| April-September season | +0.00159 | 0.240 |
| **Without 2012** | +0.00267 | **0.026** |

Dropping 2012, the hottest and driest year of era C, makes the fall in heat sensitivity
significant. This was a listed robustness check, not the primary test, so the verdict stays
"no detectable change". It says that the era-C estimate is pulled toward the old sensitivity
by one year.

Threshold scan (each era alone, 24-36 °C): best threshold 30 °C in A, 27 °C in B, 29 °C in C.

## Rolling 15-year windows (reported, not graded)

| Window | β_EDD | se |
|---|---|---|
| 1951-1965 | −0.00687 | 0.00136 |
| 1956-1970 | −0.00487 | 0.00067 |
| 1961-1975 | −0.00587 | 0.00081 |
| 1966-1980 | −0.00656 | 0.00099 |
| 1971-1985 | −0.00740 | 0.00127 |
| 1976-1990 | −0.00768 | 0.00102 |
| 1981-1995 | −0.00794 | 0.00101 |
| 1986-2000 | −0.00718 | 0.00082 |
| 1991-2005 | −0.00679 | 0.00109 |
| 1996-2010 | −0.00519 | 0.00091 |
| 2001-2015 | −0.00531 | 0.00106 |
| 2006-2020 | −0.00512 | 0.00096 |
| 2011-2025 | −0.00455 | 0.00133 |

Sensitivity in log yields rose from the 1950s to a peak in 1981-1995 and has fallen since;
the 2011-2025 window is the least sensitive of the thirteen, 42.6% below the peak.

### Post hoc (not pre-registered; labelled as such)

Raghuram & Coffel (ERL 2026) report that the loss per killing degree day, in yield levels,
rose about 20% from their 1960-1989 window to their 1990-2019 window. In our log-yield
windows, the mean of the four windows inside 1960-1989 is −0.00688 and the mean of the four
inside 1990-2019 is −0.00560: an 18.6% fall in the share of the crop lost per degree day
(ratio 0.814). With the national trend-yield ratio of 1.63 between those windows' midpoints
(docs/scale-arithmetic.md), a level estimator applied to the same response would show a rise
of about 1.33. The sign and rough size of their rise are therefore what a constant or
falling proportional sensitivity looks like on a growing crop. This is an observation on a
different sample and estimator, not the pre-registered replication (step 0.6.0) or the
scale test (step 0.8.0), which are still queued.

## Limits

- The two-way variance has 30 state clusters and 75 year clusters; the era-C contrast
  rests on 15 years, 2012 among them. The result is "no detectable change", not "no change".
- Weather is nClimGrid-Daily county means with the single-sine degree-day method; yields are
  NASS county survey yields for all practices combined. Irrigation is treated in step 0.4.0.
- Era C mixes drought-tolerant hybrids with every other change since 2011; this step does
  not attribute anything to hybrids. Steps 0.2.0-0.4.0 are the attribution tests.
- The work was carried out with AI agents working in MV2's name; no human expert has checked
  it yet. The grading code is public and ran before anyone saw the numbers.
