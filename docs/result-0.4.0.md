# Result 0.4.0: dryland versus irrigated fields in the same Nebraska and Kansas counties

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name. Text and
tables CC BY 4.0; code Apache-2.0. Pre-registration: [PREREG-IRR.md](../PREREG-IRR.md)
(committed 2026-11-17, before any irrigated or non-irrigated yield was read). Job
`irrpractice-v1` ran 2026-12-02 14:15-14:29 UTC (`python irrpractice.py`). Results file:
[results/irrpractice_results.json](results/irrpractice_results.json); derived figures in
[results/cornheat_digest.json](results/cornheat_digest.json).

RESULT-MARKER: corn-heat-tolerance-0.4.0-result

## Gate failure first

**Gate G2 failed**: 22 paired soybean counties in era C, below the pre-registered minimum
of 25. The soybean side of the triple difference therefore rests on fewer counties than the
pre-registration required, and the results are published as the pre-registration says:
with the failure stated first. G1 (46 paired corn counties in era C, minimum 40), G3 (99
paired corn counties in era B, minimum 40) and G4 (NASS dryland and irrigated corn rows in
every year 2011-2018) passed.

## Predictions

T = DiD(dryland) − DiD(irrigated), where DiD(p) = (β_EDD,C − β_EDD,B)_corn,p −
(β_EDD,C − β_EDD,B)_soy,p; eras B = 1981-2010, C = 2011-2018; year-clustered variance.

| Prediction | Rule | Outcome | Held |
|---|---|---|---|
| I1 (primary) | T classed "no detectable difference" | T = +0.00142 (se 0.00193, p = 0.464) | yes |
| I2 | T positive | +0.00142 | yes |
| I3 | dryland corn more heat-sensitive than irrigated, era B | −0.00768 vs −0.00219 | yes |
| I4 | same for soybeans | −0.00948 vs −0.00255 | yes |
| I5 | irrigated corn loss under half of dryland | ratio 0.285 | yes |
| I6 | placebo (1981-1995 vs 1996-2010) p ≥ 0.10 | T′ = +0.00014, p = 0.931 | yes |

**6 of 6 predictions held**, with the G2 caveat above.

## Era-B coefficients by practice

| Series | β_EDD,B | ≈ % lost per degree day |
|---|---|---|
| corn, dryland | −0.007682 | 0.768 |
| corn, irrigated | −0.002192 | 0.219 |
| soybeans, dryland | −0.009476 | 0.948 |
| soybeans, irrigated | −0.002549 | 0.255 |

Irrigation removes about 72% of corn's and 73% of soybeans' extreme-heat loss per degree
day in 1981-2010 (irrigated/dryland ratios 0.285 and 0.269). Degree days above 29 °C (corn)
or 30 °C (soybeans) damage dryland fields mostly through water stress.

## Robustness (reported, not graded)

| Variant | T | p |
|---|---|---|
| Primary | +0.00142 | 0.464 |
| Unpaired counties | +0.00137 | 0.480 |
| Without 2012 | +0.00061 | 0.805 |
| April-September | −0.00090 | 0.676 |
| Late era C only (2014-2018) | −0.00552 | 0.167 |
| Nebraska only | +0.00336 | 0.086 |
| All seven states with practice yields | +0.00004 | 0.990 |
| Kansas only | not estimable (no irrigated soybean era-C rows) | - |

No variant reaches the 5% level; the sign flips across variants. Dryland corn in Nebraska
and Kansas did not detectably gain heat tolerance relative to irrigated corn after 2010,
net of soybeans.

### Post hoc (not pre-registered)

The irrigated-only difference-in-differences (corn minus soybeans) is −0.00211 with
p = 0.047: on irrigated land, soybeans' already small heat loss fell to about zero in
2011-2018 (+0.00006) while irrigated corn's stayed near −0.0017. With 22 irrigated soybean
counties in era C, we read nothing into this.

## Limits

- NASS stopped publishing county yields by practice after the 2018 crop, so era C is eight
  years, and 2012 is one of them.
- 22 paired soybean counties in era C (gate G2 failed). The corn side (46 counties) met its
  gate.
- Practice yields are survey estimates by county and practice; the pairing keeps a county-era
  only if both its dryland and irrigated series are present in two-thirds of the years.
- The work was carried out with AI agents working in MV2's name; no human expert has checked
  it yet.
