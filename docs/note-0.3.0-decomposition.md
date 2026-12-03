# Note to result 0.3.0: the dry-county gap is a soybean gap

NOTE-MARKER: corn-heat-tolerance-0.3.0-decomposition

Written 2026-12-03, after the result was seen. **Post hoc**: this note re-arranges coefficients
already in [results/dtstate_results.json](results/dtstate_results.json) (block "terciles") and does
not change any grade of [result 0.3.0](result-0.3.0.md). By MV2, Munim, Inc. (mv2@munimtech.com).
Made with AI agents working in MV2's name; no human expert has checked it. Text CC BY 4.0.

## What the secondary test measured

T2 = (corn dry - soy dry) - (corn wet - soy wet), each term being the change in the extreme-degree-day
coefficient of log yield from 1981-2010 (B) to 2011-2025 (C); positive means less loss per degree day.
The same quantity can be written as (corn dry - corn wet) - (soy dry - soy wet).

## The two halves

| | dry third | wet third | dry minus wet |
|---|---|---|---|
| Corn, change B to C | +0.002351 | +0.002285 | **+0.000066** |
| Soybeans, change B to C | -0.001318 | +0.002702 | **-0.004019** |
| T2 | | | **+0.004085** |

Coefficients from the results file: corn dry B -0.0050076, C -0.0026567; corn wet B -0.0071045,
C -0.0048191; soybeans dry B -0.0061035, C -0.0074210; soybeans wet B -0.0076044, C -0.0049029.

**About 98% of T2 (0.004019 of 0.004085) comes from soybeans.** Corn's heat loss eased by the same
absolute amount in dry and wet counties after 2010. The result note's wording "dry-county corn gained"
is the pre-registered name of the class; read with this table it means "corn gained relative to
soybeans in dry counties, because dry-county soybeans did not gain". It is not evidence that corn in
dry counties improved more than corn in wet counties. (In percent of each third's own 1981-2010
coefficient the corn gains are 47% and 32%, because dry-county corn started less heat-sensitive; on
the absolute log-yield scale used by the test they are equal.)

## One era earlier

The same arithmetic on eras A (1951-1980) to B gives corn dry +0.000516, corn wet -0.000033,
soybeans dry +0.000673, soybeans wet -0.002825, so the same contrast would be about **-0.0030**:
wet-county soybeans worsened before 1981-2010 and recovered after it. The dry-wet gap may be a
soybean see-saw rather than a post-2010 change. This point estimate comes from the three-era fit;
its own uncertainty has not been computed.

## What follows

Pre-registration 0.9.0 ([PREREG-DRY.md](../PREREG-DRY.md), committed with this note, before running)
tests this with its own fits: without 2012, on a balanced panel of counties that grew both crops in all
three eras, and the 1951-1980 to 1981-2010 placebo with its own standard errors. Until it is graded,
the 0.3.0 dry-county finding should be read as a soybean pattern, not as a corn improvement.
