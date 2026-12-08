# Pre-registration: step 0.12.0, does soybeans' county-average fall track the heat variation that identifies it?

PREREG-MARKER: corn-heat-tolerance-0.12.0-idsplit-prereg

Written 2026-12-08 (UTC) by AI agents working in MV2's name (MV2, Munim, Inc.), before any value of
this step was computed. Code: `idsplit.py`, tests: `test_idsplit.py`, dependencies: `fetch_deps_id.py`
(it refuses to run until this file, with the marker above, is public on `main`; it fetches `wdecomp.py`
at the v0.17.0 commit `a2a69722` and `estdep.py` with the six modules it imports at the v0.16.0 commit
`1c1d650c`, checking each file's git blob sha and size). Code Apache-2.0, text CC BY 4.0. No human
expert has checked this design.

## The question

Step 0.11.0 (`PREREG-WDECOMP.md`, graded in `docs/result-0.11.0.md`) found that soybeans' heat trend
flips from a rise (pooled panel, R = 1.373, loss per hot degree day 1990-2019 over 1960-1989) to a fall
(mean of county slopes, R = 0.900) only when each county gets its own weather coefficients AND an equal
vote; the quarter of counties carrying most of the pooled weight rose (R = 1.574) and the other three
quarters fell (R = 0.771). A county's pooled weight is its share of residual heat (KDD) variation.

So the fall lives in counties whose heat barely varies from year to year. Is that adaptation, or is it
what weak identification produces? Two well-known mechanisms make a county's fitted heat slope depend on
how much its heat varies, with no change in true sensitivity:

1. **Classical measurement error in KDD** (gridded weather is not field weather). The fitted slope is
   attenuated by \(\lambda_i = \sigma^2_{x,i} / (\sigma^2_{x,i} + \sigma^2_u)\). If a county's true heat
   variation falls between windows, \(\lambda_i\) falls and its slope shrinks: an apparent fall in
   sensitivity.
2. **A convex response** beyond the linear KDD term: fewer extreme years flatten the fitted slope.

Real adaptation has no reason to line up with the change in a county's own heat variation. Grouping
counties by a function of their own regressors does not bias a group's mean OLS slope when the model is
right, so a contrast along heat variation is a test of the two mechanisms against adaptation.

## Design

Sample, specification and windows exactly as step 0.11.0 (estdep's balanced county set; county-by-window
fixed effects and state-by-window quadratic trends partialled out; log yield on GDD(10..b), KDD(>b), P,
P^2, March-August; b = 30 C soybeans, 29 C corn; 1960-1989 and 1990-2019). For every county \(i\) and
window \(w \in \{E, L\}\), from the county's own unit-demeaned regression:

- \(b_{iw}\): the own KDD slope (identical to `wdecomp.own_slopes`);
- \(S_{iw}\): the own residual KDD sum of squares (KDD residualised on the county's other weather
  columns); \(sd_{iw} = \sqrt{S_{iw}/n_{iw}}\);
- \(s^2_{iw}\): the residual variance (\(n_{iw} - 5\) degrees of freedom); precision
  \(\pi_{iw} = S_{iw}/s^2_{iw}\);
- \(\rho_i = \log(sd_{iL}^2 / sd_{iE}^2)\): the change in identifying heat variation.

Statistics (each a ratio of a group's mean own slopes, \(R_g = \bar b_{L,g} / \bar b_{E,g}\), the
county-mean estimator of 0.11.0 restricted to the group):

- **tertiles of \(\rho\)**: T1 = the third whose heat variation fell most, T3 = the third whose rose
  most (sizes n//3, 2n//3 - n//3, n - 2n//3);
- **identifiable** counties: \(sd_{iE}\) above its median AND \(sd_{iL}\) above its median; the rest are
  "non-identifiable";
- **precision-weighted ratio** with fixed weights \(v_i = (\pi_{iE}/\sum\pi_E + \pi_{iL}/\sum\pi_L)/2\)
  used in both windows (reported also with each window's own precision weights);
- links to 0.11.0: the share of identifiable counties in its top weight quartile and in the rest, and
  the median \(\rho\) of each;
- a county (cluster) bootstrap, 200 draws, seed 20261208, the balanced set held fixed: 5th-95th
  percentiles of every statistic and of the contrasts, and the share of draws in which each prediction
  holds and each reading results. Reported, not gated.

The per-county file `idsplit_counties_<crop>.csv` lists every term.

## Gates (no reading unless all pass)

- G1 (both crops): own slopes identical to `wdecomp`'s (scaled max gap <= 1e-9); Frisch-Waugh-Lovell
  slopes equal the multiple-regression slopes (<= 1e-6); the all-county equal-weight ratio equals
  0.11.0's cell (1,1,1) in the same run (<= 1e-9 relative). `test_idsplit.py` demands 1e-12, 1e-8 and
  1e-12 on synthetic panels.
- G2 (both crops): no county dropped or skipped; every \(S\) and \(s^2\) finite and positive.
- G3: the conflict is present in this run: soybeans' pooled R > 1 and county-mean R < 1.
- G4 (both crops): every group's early-window mean slope (each tertile, identifiable, non-identifiable,
  all, precision-weighted) is negative, so every ratio compares losses.

## Predictions (graded mechanically by `grade()`)

- IP1 (soybeans): \(R_{T1} < R_{T3}\): the fall is larger where identifying heat variation fell most.
- IP2 (soybeans): \(R_{ident} > R_{nonident}\).
- IP3 (soybeans): \(R_{ident} > 1\): among well-identified counties the equal-weight ratio rises.
- IP4 (soybeans): the fixed precision-weighted ratio > 1.
- IP5 (corn): \(R_{T1} < R_{T3}\).

Honest guesses, not results. IP4 is informed by 0.11.0, where own slopes under pooled variance weights
gave R = 1.263; precision weights also divide by each county's residual variance, which 0.11.0 did not.
The 0.11.0 county file (public since v0.18.0) holds pooled-residual sums of squares and own slopes; no
grouping, tertile or median statistic of this step was computed from it before this file was written.

## Reading rule (soybeans; applied by `reading()`)

- "variance-linked" if IP1 and IP3 both hold: the county-average fall sits where heat variation fell and
  vanishes among well-identified counties, which is what measurement error or a convex response
  produces, not what adaptation predicts.
- "adaptation-compatible" if neither holds: the fall does not track heat variation and persists among
  well-identified counties.
- "mixed" otherwise.
- Rankings and signs only, no round cuts or significance tests (lesson of steps 0.4.0, 0.9.0 and
  0.10.0). If any gate fails: "gates failed: no reading". Corn's reading is reported, not graded.

## Prior work and what would be new

Burke & Emerick (AEJ: Economic Policy 2016) raise attenuation from weather measurement error as a reason
panel and long-difference estimates could differ and test it with random effects; a 2024 Nature
Communications study of ERA5-Land and GMFD (doi 10.1038/s41467-024-48388-w) discusses how measurement
error in gridded daily data attenuates nonlinear heat effects; Ghanem, Pretis & Schuurman (arXiv
2607.22028) relate long-differencing to classical measurement error; Wolkovich et al. (2021, "A simple
explanation for declining temperature sensitivity with warming") show warming alone lowers measured
temperature sensitivity under a nonlinear response; a 2024 Stanford King Center working paper (wp2069, "Are We Adapting to
Climate Change?") finds mostly stable or rising sensitivities. We found no test that splits a trend in
county heat sensitivity by the change in each county's own identifying heat variation. If
"variance-linked" holds, part of the published evidence of soybean heat adaptation from county-average
slopes would be a measurement artefact of declining heat variability; if "adaptation-compatible", the
county-average fall survives this check and the 0.11.0 contrast between heavy and light counties is a
substantive difference between places.

## Limits stated in advance

Two windows, one balanced sample, one specification; \(\rho\) is estimated with sampling noise (about 27
residual degrees of freedom per window), which blurs the tertiles toward each other; measurement error
and convexity are not told apart here; a county-level change in heat variation can coincide with other
regional changes (the US "warming hole", irrigation, variety shifts), so a variance-linked pattern is
evidence against reading the fall as adaptation, not proof of an artefact; the bootstrap holds the
balanced set fixed.
