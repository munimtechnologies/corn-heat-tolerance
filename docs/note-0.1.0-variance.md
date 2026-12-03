# Post hoc note to result 0.1.0: the corn verdict rests on a fallback variance

NOTE-MARKER: cornheat-0.1.0-variance-note

Dated 2026-12-03. By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in
MV2's name; no human expert has checked it. Text CC BY 4.0. This note is post hoc. It does
**not** re-grade step 0.1.0, whose verdict stays as the pre-registered code graded it:
"no detectable change" (+0.002197, se 0.001237, p 0.076).
[result-0.1.0.md](result-0.1.0.md) is left unchanged; this note is its dated addendum.

## What we found

Step 0.2.0 ([result-0.2.0.md](result-0.2.0.md)) fits corn and soybeans jointly. Its corn
coefficients are identical to 0.1.0's to at least nine digits (era B -0.006751, era C
-0.004555), yet its standard errors are smaller:

| | 0.1.0 corn-only fit | 0.2.0 joint fit |
|---|---|---|
| se of corn beta_EDD,B | 0.000986 | 0.000928 |
| se of corn beta_EDD,C | 0.001314 | 0.001192 |
| corn C minus B | +0.002197, se 0.001237, **p 0.076** | +0.002197, se 0.001054, **p 0.037** |
| variance used | fallback: state + year one-way sum | two-way (Cameron-Gelbach-Miller) |

## Why

`cornheat_model.ols_twoway` computes the two-way clustered variance as
V = V_state + V_year - V_state-by-year. If **any** diagonal entry of V is not positive,
it replaces the **whole** matrix by the conservative sum V_state + V_year and sets
`"fallback": true`. The 0.1.0 corn fit has `"fallback": true`
([results/cornheat_results.json](results/cornheat_results.json), `main.fallback`), and its
reported standard errors are exactly the one-way sums (era B:
sqrt(0.000756^2 + 0.000634^2) = 0.000986).

The joint fit first partials the state-by-era trend columns out of the weather variables
(Frisch-Waugh-Lovell). That leaves the weather coefficients and their cluster scores
unchanged, so its weather block of V is the same two-way variance the corn-only fit would
have had for those coefficients. In the joint fit no diagonal is negative
(`joint.fallback` false). The non-positive diagonal that triggered the fallback in 0.1.0
was therefore on a nuisance column (a state-by-era trend term), not on any weather
coefficient. The fallback discarded a valid two-way variance for the coefficients the test
is about.

## What it means

- Under the pre-registered code, 0.1.0 is "no detectable change", and that stands.
- Under the two-way variance the pre-registration names, applied only to the
  coefficients being tested, corn's easing from 1981-2010 to 2011-2025 is significant at
  5% (p 0.037). Without 2012 it was already significant in 0.1.0 (p 0.026).
- So the fair reading of 0.1.0 is: **corn lost about a third less log yield per extreme
  degree day in 2011-2025 than in 1981-2010, with p between 0.04 and 0.08 depending on a
  variance choice**, not a firm "no change".
- Step 0.2.0 adds the context that matters more: soybeans eased too, and the
  corn-minus-soybean difference is not detectable (p 0.30; 0.19 to 0.90 across the
  reported variants). In the county-eras that grew both crops, corn's easing is only
  +0.00097 (p 0.41).

## What we will do

- No result is re-graded. Future write-ups of 0.1.0 will quote both p-values and this
  note.
- The fallback rule stays in the code for steps already pre-registered, because changing
  it now would change their tests after the fact. A later step that uses `ols_twoway` will
  be pre-registered with the fallback applied per coefficient (or with trends partialled
  out first), and that change will be stated in its pre-registration.
- We checked the other graded steps on 2026-12-03: no fit in the results of 0.3.0
  (`dtstate_results.json`) or 0.4.0 (`irrpractice_results.json`) is flagged
  `"fallback": true`, and 0.7.0 (`ldiff_results.json`) uses one-way state-clustered errors
  with no fallback rule, so their verdicts are unaffected. In 0.2.0 only the
  soybeans-alone fit is flagged; its prediction S4 holds under both variances. Results
  still to come will be checked the same way.
