# Result 0.9.0: is the dry-county result about corn or about soybeans?

Graded 2026-12-04. Pre-registration: [PREREG-DRY.md](../PREREG-DRY.md) (committed 2026-12-03,
before `dryheat.py` read any data; the grading fix of 2026-12-04,
[docs/note-0.9.0-fix.md](note-0.9.0-fix.md), was made before any data were read). Job
`dryheat-v2`, run on MV2's Inspiron computer (Ubuntu, Python 3.12.16) on 2026-12-04, 12:09-15:17
UTC; all four steps exited 0 and the unit tests passed. The NASS bulk download was cut short three
times and completed on the fourth try (186,179 corn and 122,686 soybean county rows, no conflicts).
Results file: [docs/results/dryheat_results.json](results/dryheat_results.json), copied unchanged.
By MV2, Munim, Inc. (mv2@munimtech.com); made with AI agents working in MV2's name. Text CC BY 4.0.

## Gate failure first

**Gate GD2 failed**: the balanced panel (counties kept in all three eras for both crops) has
194 wet-third counties; the pre-registration asked for at least 200. GD1 passed (310 dry-third
counties). Per the pre-registration, the predictions are reported but **no reading is drawn**.
The code's reading field says "gates failed: no reading".

## Predictions (4 of 5 held)

Contrasts are the change in the extreme-degree-day coefficient from 1981-2010 to 2011-2025
(positive = less loss per degree day); T2 = (corn dry - soy dry) - (corn wet - soy wet).
p is two-way clustered (state, year); the year-clustered p is in brackets.

| Prediction | Rule | Value | Held |
|---|---|---|---|
| DY1 | T2 without 2012 positive | +0.00483 (p = 5e-07) | yes |
| DY2 | balanced T2 "dry-county corn gained" (positive, p < 0.05) | +0.00311 (p = 0.014 [0.009]) | yes |
| DY3 | balanced soybean dry-minus-wet change negative | -0.00374 (p = 0.008 [0.023]) | yes |
| DY4 | balanced corn dry-minus-wet change "no detectable difference" | -0.00063 (p = 0.74 [0.72]) | yes |
| DY5 | placebo T2 (1951-1980 to 1981-2010) "dry-county corn lost" (negative, p < 0.05) | -0.00295 (p = 0.15 [0.037]) | **no** |

The full fit reproduced step 0.3.0 exactly as required: T2 = +0.00408 (p = 0.0003).

## What the numbers show (no pre-registered reading, because GD2 failed)

In the balanced panel, corn's own change after 2010 was small and alike in dry and wet
counties (+0.00078 dry, +0.00141 wet; difference p = 0.74). The T2 gap comes from soybeans:
wet-county soybeans lost markedly less per hot degree day after 2010 (+0.00283, p = 0.0003),
while dry-county soybeans did not (-0.00091, p = 0.39). This repeats, on a fixed set of
counties and without 2012, the decomposition stated in the pre-registration.

The placebo moved the other way in direction (-0.00295), and its soybean dry-minus-wet change
had the opposite sign (+0.00350, p = 0.029): wet-county soybeans worsened from 1951-1980 to
1981-2010 (-0.00283, p = 0.006) and recovered after 2010. But the placebo T2 itself is not
significant on the two-way p that the rule uses (0.15), so DY5 failed. Had both gates passed,
the code's rules (DY3 and DY4 hold, DY5 does not) would have read "soybean story": corn changed
alike in dry and wet counties after 2010, and the gap is soybeans. Because GD2 failed by six
counties, that is a description, not a graded reading.

For the project's main question this means: step 0.3.0's dry-county "corn gain" gives no
support to the idea that drought-tolerant corn adapted better to heat where it is driest.

## Limits

- GD2 failed (194 of 200 wet counties), so no reading is drawn.
- Same data as 0.3.0: a re-analysis, not new evidence, with the decomposition point
  estimates known in advance (stated in PREREG-DRY.md).
- Soybeans are the control crop; any soybean-specific shock in wet or dry counties (disease,
  pests, varieties, expansion) moves T2. Irrigation is not observed.
- Carried out with AI agents working in MV2's name; no human expert has checked it yet.
