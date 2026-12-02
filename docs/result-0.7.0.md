# Result 0.7.0: the long-difference "fall" in corn's heat sensitivity, within and across states

RESULT-MARKER: corn-heat-tolerance-0.7.0-result

Graded on 2026-12-02 by `ldiff.py` exactly as pre-registered in [PREREG-LD.md](../PREREG-LD.md)
(committed 2026-11-20, before any data were read). Job `ldiff-v1`, finished 2026-12-02 22:36 UTC.
Results file, copied unchanged: [results/ldiff_results.json](results/ldiff_results.json).
By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this result yet. Text CC BY 4.0.

## Verdict

- **5 of 5 predictions held; 3 of 3 gates passed** (1,325 corn counties in 27 states; 972 soybean
  counties in 21 states).
- Yu, Miao & Khanna's (Sci. Rep. 2021) fall in heat sensitivity from 1958-62 to 2013-17 **replicates in
  direction** on independent weather data, at about half their size for corn: the loss per extreme-heat
  degree day is 27% smaller in the later period (they report 58%), and 42% smaller for soybeans (they
  report 55%).
- Comparing counties only within their own state **removes more than half** of the estimated change
  (corn 57%, soybeans 62%), and the corn change within states is not detectable (p = 0.17).
- The joint verdict with step 0.6.0 (`reconcile`) waits for job `rcheck-v1`, which is still running.

## Gates and predictions

| ID | Prediction | Result | Holds |
|---|---|---|---|
| LG1 | >= 800 corn counties | 1,325 | gate passed |
| LG2 | >= 400 soybean counties | 972 | gate passed |
| LG3 | >= 15 state clusters, corn model B | 27 | gate passed |
| LD1 | corn, model A: beta_EDD < 0 and eta_EDD > 0 | -0.01524 and +0.00411 (p = 0.027) | **held** |
| LD2 | soybeans, model A: same | -0.01231 and +0.00513 (p = 0.003) | **held** |
| LD3 | corn: eta(B) < 0.5 x eta(A) | 0.00175 vs 0.5 x 0.00411 = 0.00205 | **held** |
| LD4 | soybeans: same | 0.00197 vs 0.5 x 0.00513 = 0.00257 | **held** |
| LD5 | corn, model B: no significant fall | eta +0.00175, p = 0.17 | **held** |

Model: dy_c = delta + beta . dw_c + eta . w1_c + e_c (county means over the two periods; dw = change in
GDD, EDD, P, P^2; w1 = their later-period means). Model A has one intercept (as in Yu et al.); model B
has state fixed effects. Standard errors are clustered by state.

## The numbers that matter

| Specification | Corn eta/beta, A | Corn eta/beta, B | Soy eta/beta, A | Soy eta/beta, B |
|---|---|---|---|---|
| Primary (1958-62 vs 2013-17, Mar-Aug) | -0.269 | -0.278 | -0.417 | -0.255 |
| Yu-match season (Apr-Sep, 29 °C both crops) | -0.365 | -0.298 | -0.443 | -0.257 |
| Later period 2021-25 | -0.344 | -0.463 | -0.430 | -0.397 |
| 12 Midwest states | -0.410 | -0.312 | -0.427 | -0.251 |
| Counties with both crops (880) | -0.476 | -0.304 | -0.429 | -0.261 |
| Model A plus initial log yield | +0.034 | - | -0.180 | - |

(eta/beta is the proportional change in the loss per degree day; -0.27 means 27% smaller in the later
period.)

## What it means

1. **The absolute signal is mostly regional catch-up.** Yu et al.'s long difference infers a fall in
   heat sensitivity from the fact that counties with more heat in the later period saw faster yield
   growth. Within states that link is less than half as strong, and adding each county's 1958-62 yield
   (reported, not graded) removes it entirely for corn: eta becomes -0.00025 (p = 0.89), while initial
   yield itself is strongly negative (-0.61, p < 1e-40). Counties that started low grew fastest, and they
   are also the hot ones.
2. **The proportional picture is not settled.** Model B shrinks the base heat loss as well (beta from
   -0.0152 to -0.0063), so the *proportional* fall within states stays near 28% for corn. It is not
   detectable in the primary periods (eta p = 0.17), but with 2021-25 as the later period the within-state
   fall is larger (46%) and detectable (eta +0.00327, p = 0.004). For this reason we do not claim that
   there was no fall within states.
3. The pre-registered expectation in section 7 of the pre-registration ("LD1 and LD3 hold: the published
   55-year fall is mostly regional catch-up") is met as graded. Point 2 is a material qualification, and
   we report it next to the grade rather than after it.

## Other reported rows

- Standard long difference without w1 (Burke & Emerick style), corn: dEDD -0.0172 (A) and -0.0054 (B).
- Four 20-year pairs, corn, mean eta/beta: -0.10 (A), -0.17 (B). Only the first pair (1958-62 vs
  1978-82) has a detectable within-state change (eta_B +0.0045, p = 0.02); the three later pairs are
  close to zero.
- Mean change in EDD between the primary periods: +0.92 degree days (corn season), +0.33 (soybeans).

## Limits

- Our weather (nClimGrid county means), season and county rule differ from Yu et al.'s. Step 0.7.1
  (`ldiff-yu-v1`, still queued) repeats the test with their exact variables.
- State fixed effects also absorb real state-level adaptation (irrigation, state-specific hybrid
  adoption). A shrink under model B does not prove that no adaptation happened.
- The initial-yield row and the 2021-25 row are reported, not graded. Points 1 and 2 above interpret
  them after the result was seen.
- Made with AI agents; no human expert has checked it. No re-grading, now or later.
