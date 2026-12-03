# Pre-registration 0.9.0: is the dry-county result about corn or about soybeans?

PREREG-MARKER: corn-heat-tolerance-0.9.0-dry-prereg

Committed 2026-12-03, before `dryheat.py` has been run on any data. By MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name. Code Apache-2.0, text CC BY 4.0.

## Why this step

Step 0.3.0 ([result](docs/result-0.3.0.md)) found that the corn-minus-soybean change in extreme-heat
loss from 1981-2010 to 2011-2025 was larger in the driest third of eastern US counties than in the
wettest third: T2 = +0.00408 (two-way p = 0.0003). We had predicted no difference (D4 failed).

**What we already know from the published 0.3.0 coefficients** ([note](docs/note-0.3.0-decomposition.md)):
corn's own change was almost the same in both thirds (+0.00235 dry, +0.00229 wet; difference
+0.00007). The gap is soybeans: they worsened in dry counties (-0.00132) and improved in wet ones
(+0.00270). About 98% of T2 comes from the soybean side. The same coefficients also imply that the
identical contrast one era earlier (1951-1980 to 1981-2010) is about **-0.0030**, mostly because
wet-county soybeans worsened then (-0.00283) and recovered after 2010. We state these numbers here
because the predictions below are made knowing them; what is not known is how they hold without
2012, on a fixed set of counties, and with their own uncertainty.

## Data and model (unchanged)

Same as 0.3.0: USDA NASS county yields for corn and soybeans 1951-2025, nClimGrid daily county
weather, counties east of 100 W, March-August season, extreme degree days above 29 C (corn) and
30 C (soybeans), county-by-era fixed effects, state-by-era quadratic trends, precipitation and its
square, two-way (state, year) clustered errors with the year-clustered version reported. The dry
and wet thirds are exactly those of 0.3.0 (`dtstate.precip_terciles`, 1981-2010 mean March-August
rain of the corn era-B sample). Eras A 1951-1980, B 1981-2010, C 2011-2025. Modules reused
unchanged from commit 6771a70f; soyheat.py from commit c609cb8a (adds only a restart of the NASS
download).

## Fits

1. **full**: the 0.3.0 four-block fit (corn/soy x dry/wet), reproduced (must give T2 = +0.00408).
2. **no2012**: the same without the year 2012.
3. **balanced**: only counties that `run_cornheat.era_filter` keeps (at least 2/3 of years) in
   all three eras for BOTH crops, so land moving into or out of either crop cannot drive the result.
4. **placebo**: the same four blocks on 1951-1980 versus 1981-2010.

Contrasts in each fit (C minus B change of the extreme-degree-day coefficient; positive = less loss):
T2 = (corn dry - soy dry) - (corn wet - soy wet); corn dry minus wet; soy dry minus wet.

## Gates

- GD1: at least 200 dry-third counties in the balanced panel.
- GD2: at least 200 wet-third counties in the balanced panel.
If a gate fails, predictions are still reported but no reading is drawn.

## Predictions (graded by `grade_dry`, never re-graded)

- **DY1**: T2 without 2012 has a positive point estimate.
- **DY2**: In the balanced panel, T2 is "dry-county corn gained" (positive, two-way p < 0.05).
- **DY3**: In the balanced panel, soybeans' dry-minus-wet change is negative.
- **DY4**: In the balanced panel, corn's dry-minus-wet change is "no detectable difference"
  (two-way p >= 0.05).
- **DY5**: The placebo T2 (1951-1980 to 1981-2010) is "dry-county corn lost" (negative, two-way
  p < 0.05), i.e. the dry-wet soybean gap moved the other way before 2011.

## Pre-registered reading (applied by the code)

- Gates failed: no reading.
- DY3 and DY4 hold, and DY5 holds: **"soybean see-saw"** - the 0.3.0 dry-county result is a soybean
  pattern that also moved, reversed, before 2011; it is not evidence of a corn gain in dry counties.
- DY3 and DY4 hold, DY5 does not: **"soybean story"** - corn changed alike in dry and wet counties
  after 2010; the gap is soybeans.
- DY2 holds and DY4 fails: **"corn story"** - dry-county corn itself gained more than wet-county corn.
- Otherwise: "unresolved".

## Reported, not graded

Balanced panel without 2012; April-September season; corn and soybean changes and their
difference in each fifth of counties by 1981-2010 rain (`precip_groups`, k = 5).

## Limits known in advance

Same data as 0.3.0, so this is a re-analysis, not new evidence; the decomposition point estimates
are known in advance (above). Irrigation is not observed. Soybeans are the control crop, so any
soybean-specific shock in dry counties (disease, pests, expansion onto poor land, varieties) moves
T2; the balanced panel addresses only the expansion part.
