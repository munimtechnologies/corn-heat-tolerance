# Pre-registration: step 0.13.0, is the convergence between well- and poorly identified counties a change between the periods, or does it appear inside any window?

PREREG-MARKER: corn-heat-tolerance-0.13.0-placebo-prereg

Written 2026-12-09 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.), before any value of
this step was computed. Code: `placebo.py`, tests: `test_placebo.py`, dependencies: `fetch_deps_pl.py`
(it refuses to run until this file, with the marker above, is public on `main`; it fetches `idsplit.py`
at the v0.19.0 commit `98025f6e`, `wdecomp.py` at the v0.17.0 commit `a2a69722` and `estdep.py` with
the six modules it imports at the v0.16.0 commit `1c1d650c`, checking each file's git blob sha and
size). Code Apache-2.0, text CC BY 4.0. No human expert has checked this design.

## The question

Step 0.12.0 (`PREREG-IDSPLIT.md`, graded in `docs/result-0.12.0.md`) sorted the 788 balanced soybean
counties by how well their own heat (KDD) slope is identified: 368 counties with residual KDD standard
deviation above the median in both 30-year windows ("identifiable") and 420 others. Between 1960-1989
and 1990-2019 the identifiable counties' loss per hot degree day rose (R = 1.401, from 0.54% to 0.75%
of yield per degree day above 30 C) and the others' fell (R = 0.660, from 0.98% to 0.65%): the two
groups converged and slightly crossed. Corn shows the same at a smaller size (1.115 against 0.858).
Step 0.12.0 also found, against its prediction IP1, that the counties whose identifying heat variation
fell most between the windows show the highest R (tertiles 1.070, 0.854, 0.748; reversed in 0 of 200
bootstrap draws).

Both patterns compare one 30-year window with the next. Are they a change between the periods, or
something that comparing any two sub-periods of this panel produces? Three readings are possible:

1. **Period change**: the convergence is specific to the move from 1960-1989 to 1990-2019. Inside a
   window, comparing its first 15 years with its second, the two groups do not converge.
2. **Continuing trend**: the groups have been drifting apart or together steadily for sixty years, so
   every pair of adjacent sub-periods shows the same ordering, each at a smaller size than the
   30-year comparison.
3. **Mechanical**: the ordering appears whenever two sub-periods are compared, at the full size,
   whatever the years. Then it is a property of how group-mean own slopes respond to a sub-period's
   heat distribution (a non-linear response, or a dependence of the fitted slope on the sample of
   hot years), not a change in the crop, and the convergence of 0.12.0 should not be read as one.

## Design

Sample, specification and windows exactly as steps 0.11.0 and 0.12.0 (estdep's balanced county set;
log yield on GDD(10..b), KDD(>b), P, P^2, March-August; b = 30 C soybeans, 29 C corn; county-by-window
fixed effects and state-by-window quadratic trends partialled out; own KDD slope per county from its
unit-demeaned multiple regression). The 30-year analysis of 0.12.0 is recomputed with its own code
(`idsplit.analyse`) and must reproduce the published values (gate G1).

**Halves.** Each window is split into two 15-year halves: E1 = 1960-1974, E2 = 1975-1989; L1 =
1990-2004, L2 = 2005-2019. For a window, the balanced counties with at least 6 rows (k + 2, estdep's
own-slope rule) in each half form the placebo sample; county-by-half fixed effects and state-by-half
quadratic trends are partialled out of yield and weather over the two halves (`estdep.prep`, the same
function that builds the 30-year windows; `test_placebo.py` checks that applied to the full span
1960-1989 / 1990-2019 it rebuilds the 30-year sample exactly, and gate G1 checks it on the real data),
and each county's own KDD slope, residual KDD sum of squares \(S\), residual variance \(s^2\) and
\(sd = \sqrt{S/n}\) are computed per half exactly as in 0.12.0 (`idsplit.unit_stats`). Counties
whose own regression is rank-deficient in a half are left out of that window's placebo and counted.

**Groups for a placebo** are built from years disjoint from the slopes they sort: for the placebo
inside window E, "identifiable" means residual KDD sd above the median in the 30-year window L; for
the placebo inside L, above the median in E. (Grouping by regressor variation does not bias a group's
mean OLS slope under the model; the separation guards against any dependence of the sorting on the
same years' hot-year draws.) The 0.12.0 two-window grouping is also reported for each placebo.
Tertiles of \(\rho^w_i = \log(sd^2_{i,h2} / sd^2_{i,h1})\), the within-window change in identifying
heat variation, are formed as in 0.12.0 (T1 = fell most, T3 = fell least or rose).

**Statistics.** For a window \(w\) and a group \(g\), \(R^w_g = \bar b_{h2,g} / \bar b_{h1,g}\), the
ratio of the group's mean own slopes in the second half over the first. Then:

- the placebo contrast \(C^w = R^w_{ident} - R^w_{nonident}\), and whether the 0.12.0 pattern
  \(R^w_{ident} > 1 > R^w_{nonident}\) holds in window \(w\);
- the tertile contrast \(D^w = R^w_{T3} - R^w_{T1}\);
- the cross-window contrast \(C_{30} = R_{ident} - R_{nonident}\) of 0.12.0 (ident = above median in
  both windows), and the same contrast with membership built from one window only
  (\(C_{30,E}\): sd above its median in 1960-1989; \(C_{30,L}\): in 1990-2019), so that the
  convergence can be checked with groups that use no late data;
- a bridge, E2 = 1975-1989 against L1 = 1990-2004 with the 0.12.0 grouping: reported, not graded (its
  membership years overlap its slopes);
- a county (cluster) bootstrap, 200 draws, seed 20261209, the balanced set held fixed: 5th-95th
  percentiles of every contrast and ratio, the share of draws in which each prediction holds, in which
  the pattern holds in each window, and each reading's count. Reported, not gated.

The per-county file `placebo_counties_<crop>.csv` lists every slope, sd, \(\rho\) and membership.

## Gates (no reading unless all pass)

- G1 (both crops): own 30-year slopes identical to `wdecomp`'s (scaled max gap <= 1e-9); no county
  dropped or skipped in the 30-year windows; the all-county, identifiable, non-identifiable, T1 and T3
  ratios of 0.12.0 recomputed here equal the published `docs/results/idsplit_results.json` values
  (relative gap <= 1e-6); the half-window machinery applied to the span 1960-1989-2019 rebuilds the
  30-year sample exactly (max abs gap <= 1e-9).
- G2 (both crops): in each placebo window, every graded group (identifiable, non-identifiable, T1, T3)
  has at least 100 counties with slopes in both halves, and every such county's \(S\) and \(s^2\) are
  finite and positive in both halves.
- G3: the thing being tested is present in this run: soybeans' pooled R > 1 > county-mean R, and
  \(R_{ident} > 1 > R_{nonident}\) across the 30-year windows.
- G4 (both crops): every group mean in a ratio's denominator (first half, or early window) is
  negative, so every ratio compares losses.

## Predictions (soybeans unless said; graded mechanically by `grade()`)

- PP1: \(C^E < C_{30}\) and \(C^L < C_{30}\): each placebo contrast is smaller than the cross-window
  contrast.
- PP2: the pattern \(R_{ident} > 1 > R_{nonident}\) holds in at most one of the two placebo windows.
- PP3: \(R^E_{T1} > R^E_{T3}\) and \(R^L_{T1} > R^L_{T3}\): the reversed tertile ordering of 0.12.0
  (losses grew where identifying heat variation fell most) reproduces inside both windows.
- PP4: \(C_{30,E} > 0\) and \(C_{30,L} > 0\): the cross-window convergence appears with membership
  built from the early window alone and from the late window alone.
- PP5 (corn): PP2.

Honest guesses, not results. PP1 and PP2 say the convergence is a change between the periods (or at
most a trend), not a mechanical feature; the 0.12.0 finding that the fall does not follow the change
in heat variation already argued against a mechanical link, and the heavy counties (Kansas, Missouri)
have regional histories (soybean expansion onto new land, aquifer decline) on that time scale. PP3
says the tertile reversal, by contrast, IS generic: a dependence of the change in a county's fitted
slope on the change in its heat variation is what a non-linear response produces in any two
sub-periods. PP4 says the grouping is not an artefact of using late years.

**What the opposite outcomes would mean.** If PP2 fails (the pattern holds inside both windows) and
at least one placebo contrast is as large as the cross-window one, the convergence is mechanical and
the 0.11.0 / 0.12.0 account of heavy and light counties diverging over decades falls; the right
description would be a property of the estimator on this panel. If PP2 fails but both placebo
contrasts are smaller than \(C_{30}\), the groups have been moving steadily for sixty years, which is
a stronger claim about the crop than a one-time change. If PP3 fails, the tertile reversal is also
period-specific, and the two 0.12.0 findings are one change rather than one change plus one
mechanical feature. If PP4 fails, the convergence depends on using late data to pick the groups.

## Reading rule (soybeans; applied by `reading()`)

- "period change" if the pattern \(R_{ident} > 1 > R_{nonident}\) holds in neither placebo window;
- "continuing" if it holds in both and \(C^E < C_{30}\) and \(C^L < C_{30}\);
- "mechanical" if it holds in both and at least one placebo contrast is >= \(C_{30}\);
- "mixed" if it holds in exactly one window;
- "undefined" if any contrast is undefined (an empty group).

Rankings and signs only, no round cuts or significance tests (lesson of steps 0.4.0, 0.9.0 and
0.10.0). If any gate fails: "gates failed: no reading". Corn's reading is reported, not graded.

## Dry run

`test_placebo.py` builds synthetic panels (36 counties, 60 years, no measurement error) in which half
the counties have large heat variation and half small. In the "step" world the two groups' true
sensitivities change once, at 1990, in opposite directions and are constant inside each window: the
tests demand the cross-window pattern with \(C_{30} > 0.5\), both placebo contrasts within 0.12 of
zero, and a reading of "period change" or "mixed". In the "geometric" world both sensitivities change
by the same factor at 1975, 1990 and 2005: the tests demand the pattern in both placebo windows,
contrasts near 1.25 - 0.80 = 0.45 and below \(C_{30}\), and the reading "continuing". A county
with too few rows in one half must be left out of that placebo only. The identity of the half-window
machinery with the 30-year sample on the full span is tested to 1e-9.

## Prior work and what would be new

Burke & Emerick (AEJ: Economic Policy 2016) compare panel and long-difference estimates to test
adaptation; a 2020 AEA conference paper argues that county-trend designs can miss adaptation that is
present; Gibbons, Suarez Serrato & Urbancic (2019) and Pesaran and co-authors (arXiv 2310.11680)
treat fixed effects as a variance-weighted mean of unit slopes; Keane & Neal (QE 2020) and Zhang,
Malikov, Miao & Ghosh (2024) estimate county-varying heat sensitivities; Wolkovich et al. (2021) show
how a non-linear response makes measured temperature sensitivity depend on the sample of years.
Within-pre-period placebo splits that ask whether a "change" appears inside the earlier period too
are standard in event-study work (for example arXiv 2604.14126). We found no study that splits a
trend in county heat-sensitivity slopes into within-window placebos by identification group, or that
tests whether a reported convergence between county groups survives such a split. If "period
change" holds, the convergence between high- and low-heat-variation counties in soybeans' heat
sensitivity is a feature of the decades, not of the estimator; if "mechanical", a widely used way of
reading county-level adaptation (comparing group means of county slopes between periods) produces
convergence on its own in this panel.

## Limits stated in advance

Fifteen-year halves give each county's own slope about 10 residual degrees of freedom, so single
ratios are noisy and only group means and their bootstrap intervals are read; a 15-year contrast under
a steady trend is expected to be smaller than a 30-year one, which the "continuing" reading allows for
only by ranking; the halves fall at round years (1974/1975, 2004/2005), not at any agronomic event;
the state-by-half quadratic trends partial out more of a 15-year series than the state-by-window
trends do of a 30-year one; identifiability sorts on the other window's heat variation, which is
correlated with the same window's (geography); a change in the response's shape between the periods
would appear as "period change" here and is not told apart from a change in sensitivity; the bridge is
reported only; the bootstrap holds the balanced set fixed; one specification, one balanced sample.
