# Result 0.2.0: soybeans as the comparison crop

RESULT-MARKER: cornheat-0.2.0-result

By MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no
human expert has checked this yet. Text CC BY 4.0; code Apache-2.0.

- Pre-registration: [PREREG-SOY.md](../PREREG-SOY.md), committed on 2026-11-17 before any
  soybean yield was read and before any corn result existed.
- Job: `soyheat-v2` (compete id f5d31c75302f), run 2026-12-02 23:56Z to 2026-12-03 00:36Z,
  `soyheat.py` from commit c609cb8a (the only change from the pre-registered version is a
  restart of the NASS download when the stream is cut off; `soyheat-v1` died that way
  before any model ran).
- Results file, unchanged from the job: [results/soyheat_results.json](results/soyheat_results.json).
- Graded by the code on 2026-12-03, as the code graded it. Nothing here is re-graded.

## Gates (all three passed)

| Gate | Needed | Got | Passed |
|---|---|---|---|
| SG1 soybean counties in era C (2011-2025) | >= 800 | 1,257 | yes |
| SG2 NASS soybean counties matched to weather | >= 90% | 100% | yes |
| SG3 soybean county yields for 2025 | >= 400 | 1,052 | yes |

Sample: 107,791 soybean county-years in 2,100 counties (93,908 in the era model) and
133,431 corn county-years in 2,299 counties; the joint model has 216,267 rows, 30 states
and 75 years (1951-2025).

## Predictions (4 of 5 held)

Coefficients are log yield per extreme degree day (above 29 °C for corn, 30 °C for
soybeans, March-August), from the joint corn-soybean fit unless stated.

| | Prediction | Result | Held |
|---|---|---|---|
| S1 (primary) | corn-minus-soybean change B->C is "no detectable difference" | DiD = +0.000902 (se 0.000869, z 1.04, p 0.30): "no detectable difference" | yes |
| S2 | soybean beta_EDD,B in [-0.012, -0.002] | -0.007062 | yes |
| S3 | soybeans less heat-sensitive than corn in 1981-2010 | soy -0.007062 vs corn -0.006751: soybeans slightly **more** sensitive per degree day | **no** |
| S4 | soybeans alone, B->C "no detectable change" | +0.001295 (se 0.001003, p 0.197): "no detectable change" | yes |
| S5 | best soybean threshold for 1981-2010 in 28-33 °C | 29 °C | yes |

S3 failed. At each crop's own threshold, a soybean degree day above 30 °C cost slightly
more of the crop than a corn degree day above 29 °C in 1981-2010 (about 0.70% against
0.67%). With both crops at 30 °C (reported, not graded) corn is the more sensitive
(-0.007837 against -0.007062), so the failure depends on the thresholds being different
and is small either way.

## Era coefficients

| Era | Corn | Soybeans |
|---|---|---|
| A 1951-1980 | -0.006675 | -0.005219 |
| B 1981-2010 | -0.006751 | -0.007062 |
| C 2011-2025 | -0.004555 | -0.005767 |
| C minus B | +0.002197 (se 0.001054, p 0.037) | +0.001295 (se 0.000849, p 0.127) |

Both crops lost less per extreme degree day in 2011-2025 than in 1981-2010: corn about
33% less, soybeans about 18% less. The primary test asks whether corn's easing exceeded
soybeans', and it did not detectably. Soybeans alone became **more** sensitive from era A
to era B (-0.001843, se 0.000846, p 0.029), in line with Roberts & Schlenker's finding of
no gain in heat tolerance to 2005.

## Reported robustness (not graded)

| Version | Corn C-B (p) | Soy C-B (p) | DiD (p) | DiD class |
|---|---|---|---|---|
| Main | +0.002197 (0.037) | +0.001295 (0.127) | +0.000902 (0.30) | no detectable difference |
| County-eras with both crops | +0.000971 (0.41) | +0.001285 (0.157) | -0.000314 (0.71) | no detectable difference |
| Without 2012 | +0.002665 (0.0089) | +0.001570 (0.088) | +0.001096 (0.19) | no detectable difference |
| April-September | +0.001590 (0.164) | +0.001730 (0.020) | -0.000141 (0.90) | no detectable difference |
| Both crops at 30 °C | +0.002585 (0.053) | +0.001295 (0.127) | +0.001290 (0.25) | no detectable difference |
| Both crops at 29 °C | +0.002197 (0.037) | +0.001049 (0.136) | +0.001148 (0.19) | no detectable difference |

Every version gives "no detectable difference" between the crops. In the 3,743
county-eras that grew both crops, corn's own easing shrinks to +0.00097 (p 0.41) and is
smaller than soybeans'. Best-fitting soybean thresholds: 30 °C in era A, 29 °C in B,
30 °C in C.

Soybean rolling 15-year windows (each window fitted alone): the loss per degree day
grows from -0.00564 (1951-1965) to its largest, -0.00744 (1991-2005), then shrinks to
-0.00577 (2011-2025), about 22.5% below that peak.

## What it means

The easing of corn's heat losses after 2010 is shared by soybeans, a crop with no widely
sold drought-tolerant trait. Whatever drove it (weather in the recent era, management,
breeding in both crops, or sample changes) is not specific to corn, so this test gives no
sign of a drought-tolerant-hybrid effect at national scale. This is the outcome MV2
predicted. It also does not support a recent **rise** in corn's heat sensitivity in
proportional (log) terms; see step 0.8.0 for the test of yield scale.

## Post hoc (not pre-registered): why corn's p differs from step 0.1.0

The corn point estimate here (+0.002197) is identical to step 0.1.0's, but its standard
error is smaller (0.001054 against 0.001237) and p is 0.037 instead of 0.076. The reason
is in the code, and it matters for how 0.1.0 is read; see
[note-0.1.0-variance.md](note-0.1.0-variance.md). In short: the corn-only fit fell back to
a conservative variance because of a nuisance trend column, while the joint fit did not.

## Limits

- The work was carried out by AI agents working in MV2's name; no human expert has
  checked it yet.
- Soybeans have a later critical period and their own breeding and management changes;
  they are a comparison crop, not a placebo.
- Thirty state clusters and a 15-year era C limit the power; a corn-minus-soybean
  difference of about 0.0017 log yield per degree day would have been needed for
  significance.
- Drought-tolerant corn covered about 22% of US corn acres around 2016, mostly in the
  west, so a national estimate dilutes any effect; step 0.3.0 looks where adoption was
  highest.
- The soybeans-alone fit (used for S4) also used the conservative fallback variance; S4
  holds under both variances (p 0.197 alone, 0.127 joint).
