# Result 0.3.0: where drought-tolerant corn was adopted most

RESULT-MARKER: corn-heat-tolerance-0.3.0-result

Graded on 2026-12-02 by `dtstate.py` exactly as pre-registered in [PREREG-DT.md](../PREREG-DT.md)
(committed 2026-11-17, before any data were read). Job `dtstate-v1`, finished 2026-12-02 22:36 UTC.
Results file, copied unchanged: [results/dtstate_results.json](results/dtstate_results.json).
By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this result yet. Text CC BY 4.0.

## Verdict

- **Primary test (states with high versus low drought-tolerant adoption): "no detectable difference".**
  T = +0.00094 log yield per degree day (year-clustered se 0.00311, p = 0.76; two-way p = 0.73;
  randomization p = 28/36 = 0.78).
- **Secondary test (driest versus wettest third of counties): "dry-county corn gained".**
  T2 = +0.00408 (two-way clustered se 0.00113, p = 0.0003; year-clustered p = 0.0009). MV2
  predicted no detectable difference here, so prediction D4 **failed**.
- Predictions: **3 of 4 held** (D1, D2, D3 held; D4 failed). Gates: 3 of 3 passed (High-state corn
  counties in 2011-2025: 108, needed 80; High-state soybean counties: 113, needed 60; Low-state corn
  counties: 543, needed 300).

## Gates and predictions

| ID | Prediction | Result | Holds |
|---|---|---|---|
| G1 | >= 80 High-state corn counties in era C | 108 | gate passed |
| G2 | >= 60 High-state soybean counties in era C | 113 | gate passed |
| G3 | >= 300 Low-state corn counties in era C | 543 | gate passed |
| D1 | T is "no detectable difference" | p_year 0.76, p_RI 0.78 | **held** |
| D2 | point estimate of T > 0 | +0.00094 | **held** |
| D3 | 1981-2010 corn less heat-sensitive in High than Low states | -0.00476 vs -0.00896 | **held** |
| D4 | T2 (dry vs wet thirds) is "no detectable difference" | +0.00408, p = 0.0003 | **failed** |

## The primary test in numbers

Corn and soybean loss per extreme-heat degree day (log yield; corn above 29 °C, soybeans above 30 °C),
by era, from the one stacked regression (year-clustered standard errors in the results file):

| Block | 1951-1980 | 1981-2010 | 2011-2025 |
|---|---|---|---|
| Corn, High (Nebraska, Kansas) | -0.00403 | -0.00476 | -0.00710 |
| Soybeans, High | -0.00480 | -0.00734 | -0.00903 |
| Corn, Low (seven Corn Belt states) | -0.00572 | -0.00896 | -0.01010 |
| Soybeans, Low | -0.00608 | -0.00724 | -0.00679 |

The corn-minus-soybean change from 1981-2010 to 2011-2025 is -0.00065 in the High states and -0.00159 in
the Low states; their difference is T. Among the 36 ways to label two of the nine states "High", the real
split is not extreme: the placebo values of T run from -0.00485 (Illinois + Minnesota) to +0.00705
(Michigan + Minnesota). The two single states with the largest corn-minus-soybean gain are Michigan
(+0.0087, p = 0.02) and Minnesota (+0.0077, p = 0.02), both in the lowest adoption group (14-20% of corn
acres in 2016). Nebraska (+0.0014, p = 0.35) and Kansas (-0.0019, p = 0.37), the two highest-adoption
states, show nothing.

Reported, not graded: T without 2012 is -0.0036 (year p = 0.09, two-way p = 0.15); April-September
+0.0009 (p = 0.75); era C limited to 2016-2025 +0.0003 (p = 0.86); Middle (South Dakota, Texas) against
Low +0.0044 (p = 0.22).

## The secondary test in numbers

Counties of the corn 1981-2010 sample were ranked by their mean March-August precipitation over
1981-2010: 1,743 counties, 581 per third; the driest third receives at most 572 mm, the wettest at least
631 mm.

| Block | 1951-1980 | 1981-2010 | 2011-2025 | change B to C |
|---|---|---|---|---|
| Corn, driest third | -0.00552 | -0.00501 | -0.00266 | +0.00235 (loss 47% smaller) |
| Soybeans, driest third | -0.00678 | -0.00610 | -0.00742 | -0.00132 (loss 22% larger) |
| Corn, wettest third | -0.00707 | -0.00710 | -0.00482 | +0.00229 (loss 32% smaller) |
| Soybeans, wettest third | -0.00478 | -0.00760 | -0.00490 | +0.00270 (loss 36% smaller) |

The corn-minus-soybean change is +0.00367 in the driest third (year p = 0.002) and -0.00042 in the
wettest third (p = 0.70). In words: after 2010, corn lost less yield per extreme-heat degree day in
both dry and wet counties. In wet counties soybeans improved just as much, so nothing is specific to
corn there. In dry counties soybeans did not improve, so the gain is specific to corn. Before 2011,
corn's heat loss in both thirds had been flat for sixty years (1951-1980 vs 1981-2010).

## What it means

1. The pre-registered state-level test cannot tie any change in corn's heat response to the states
   where drought-tolerant hybrids were planted most. Within this sample, which covers only the eastern
   parts of Nebraska and Kansas, the high-adoption states look like the rest.
2. Along the rainfall gradient, though, there is a clear corn-specific gain after 2010 in the driest
   third of eastern US counties. USDA's ERS (McFadden, Smith & Wallander, NBER w30121, 2022) found that
   drought-tolerant adoption in 2016 followed long-run drought risk and temperature, and that it was
   less likely on irrigated fields, so dry counties are a plausible proxy for adoption. The state result
   in point 1, where the largest gains are in two low-adoption states, warns against reading the dry-county
   gain as proof that the hybrids caused it.
3. Combined with 0.1.0 ("no detectable change" nationally), the picture is a corn-specific improvement
   concentrated in drier counties, too small or too spread out to move the national estimate.

## Limits

- D4 failed, and the explanation in "What it means" is written after the result was seen. It is post
  hoc and untested. Irrigation growth, the spread of corn onto drier land, changes in planting dates,
  and soybean-specific problems in dry counties (soybeans got worse there) could each produce the same
  pattern. Statistics for the terciles without 2012 were not part of the registered output.
- County yields mix irrigated and dryland fields. Step 0.4.0 found no detectable dryland-versus-irrigated
  difference in Nebraska and Kansas, but that covers only those states and only up to 2018.
- The adoption groups come from one year (2016) and are published ranges.
- Every limit of 0.1.0 and 0.2.0 applies. Nothing here has been re-graded, and nothing will be.
