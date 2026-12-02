# Does yield scale also explain the Lobell findings of rising sensitivity? (note to step 0.8.0)

Written 2026-12-02 by AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
Text CC BY 4.0; code (`lobell_scale.py`, `test_lobell_scale.py`) Apache-2.0.

This note is not a result of a pre-registered test, and it adds no prediction to
PREREG-RCX.md. It sets limits on the project's own working explanation before any county
result exists. Step 0.8.0 asks whether a rise in corn's heat sensitivity reported in yield
**levels** (Raghuram & Coffel, *ERL* 2026) disappears on a **proportional** scale, because
trend yield grew 1.45-1.63 times between their windows ([scale-arithmetic.md](scale-arithmetic.md)).
Two other widely cited papers also report rising maize sensitivity. If the scale explanation
is right, it should not be stretched to cover results it cannot explain. This note checks
which of those results it could touch.

## Lobell et al., Science 2014: no, the rise is already proportional

[Lobell et al. (2014)](https://doi.org/10.1126/science.1251423) used field-level yields from
1995 to 2012 and estimated the sensitivity of maize yield to vapour pressure deficit (VPD) 61-90
days after sowing, year by year. Their Fig. 4 reports it in **percent of yield per kPa**: about
-27.5% per kPa, growing by about 7% per kPa per decade, roughly a quarter of the base value
every ten years (7 / 27.5 = 0.25). A percent scale already divides by the yield level, so
growth in trend yield cannot produce this rise. **Scale factor: 1, by construction.**

## Lobell, Deines & Di Tommaso, Nature Food 2020: at most about half

[Lobell, Deines & Di Tommaso (2020)](https://doi.org/10.1038/s43016-020-00165-w) used satellite
(SCYM) yields for nine Corn Belt states, 1999-2018, and report that "yield sensitivity to soil
water storage increased by 55% ... since 1999". The public abstract and summaries describe the
sensitivity as the yield response to plant-available water storage in millimetres, which reads
as a **level** quantity (yield per mm). We could not read the full text, so **the unit is not
confirmed**. If it is a level, a crop losing a constant share of yield per mm would show a rise
equal to the growth in trend yield over 1999-2018.

On the national US maize yield series (FAO via Our World in Data, the same series as in
`scale_arith.py`):

| Quantity | Value |
|---|---|
| Linear trend fitted over 1999-2018 | 0.1259 t/ha per year |
| Trend yield in 1999 / 2018 | 8.39 / 10.78 t/ha |
| **Trend ratio, 2018 / 1999** | **1.285** |
| Proportional ratio implied by the reported 1.55 | 1.55 / 1.285 = **1.206** |
| Share of the reported rise (in logs) that scale alone produces | ln 1.285 / ln 1.55 = **0.57** |
| Same with Raghuram & Coffel's 1960-2019 trend line | ratio about 1.26, implied about 1.23 |

The values were worked out by hand first (1999-2018 OLS: Sxx = 665, Sxy = 83.70) and are pinned
in `test_lobell_scale.py`.

So, if the 2020 sensitivity is a level, yield growth would account for a little over half of the
reported rise in log terms, but a **proportional rise of about 20% would remain**. The scale
effect could shrink that finding but would not reverse it. If the unit is already proportional,
the scale effect does not apply at all.

## What this means for the project

- The yield-scale explanation is specific to level estimators over long windows in which yields
  rose 45-63%, such as Raghuram & Coffel's. It does not dissolve the evidence that maize became
  **more sensitive to water stress** (VPD in 1995-2012; soil water storage in 1999-2018).
- That evidence fits what this project has measured so far: in step 0.1.0, the proportional loss
  per **extreme degree day** peaked in 1981-1995 and has fallen since (descriptive rolling
  windows, not graded). Heat sensitivity measured by degree days above 29 °C and water-stress
  sensitivity measured by VPD or soil water are different quantities. The first falling while
  the second rises is a coherent picture, not a contradiction. Lobell et al. (2014) link
  their rise to higher sowing densities.
- When 0.8.0 is graded, the article and any paper will say this plainly: the scale result, if
  it holds, reconciles the two **heat** findings (Yu, Miao & Khanna 2021 and Raghuram & Coffel
  2026). It is not a claim that maize has become less sensitive to drought.
- Open for later, not pre-registered: the 2020 unit (full text or supplement), and whether a
  county-level soil-water or VPD sensitivity on a log scale rises into 2025.

Run: `python lobell_scale.py --out lobell_scale_results.json` (standard library; imports
`scale_arith.py` for the national series).
