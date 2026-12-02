# The yield-scale arithmetic, on national data (note to step 0.8.0)

Written 2026-12-02 by AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
Text CC BY 4.0; code (`scale_arith.py`, `test_scale_arith.py`) Apache-2.0.

This note is not a result of the pre-registered test. The county jobs of steps 0.6.0 to 0.8.0
have not run yet. The note adds no prediction and changes nothing in PREREG-RCX.md. It works out,
on the public national yield series, how big the yield-scale effect behind step 0.8.0 is. It is
dated so that anyone can check what was claimed before the county results exist.

## The question

Two published estimates of how US corn's sensitivity to extreme heat has changed point in
opposite directions:

- Raghuram & Coffel, *Environ. Res. Lett.* 21:124041 (2026), doi:10.1088/1748-9326/ae7c89:
  the loss per killing degree day rose by "nearly 20%" from the 1960-1989 window to the
  1990-2019 window. Their yields are in **levels**: each cell's yield is detrended once
  (linear, 1960-2019) and divided by its full-series standard deviation. The paper never uses
  log or percentage yields.
- Yu, Miao & Khanna, *Sci. Rep.* 11:12351 (2021), doi:10.1038/s41598-021-91192-5: in **log**
  yields, the loss per overheating degree day fell (corn by about 58% between 1958-62 and
  2013-17).

If a hot degree day costs the same **share** of the crop in every decade, a level estimator
does not stay flat. The loss per degree day in tonnes grows with trend yield, so the level
estimator "rises" by about the ratio of trend yield at the two window midpoints (1974.5 and
2004.5), even though the crop has not changed at all.

## The arithmetic

`scale_arith.py` takes the national US maize yield series (FAO, as processed by Our World in
Data, CC BY 4.0; the same NASS survey totals) and applies Raghuram & Coffel's detrend, a
straight line fitted over 1960-2019. The values below were first worked out by hand.
`test_scale_arith.py` checks them in narrow bands, so this file is only committed if the code
agrees with them.

| Quantity | Value |
|---|---|
| Trend slope, 1960-2019 | 0.117 t/ha per year (about 1.86 bu/acre) |
| Trend yield at 1974.5 (first window midpoint) | 5.55 t/ha |
| Trend yield at 2004.5 (last window midpoint) | 9.06 t/ha |
| **Trend ratio, last / first midpoint** | **1.63** |
| Proportional ratio implied by a level ratio of 1.20 | 1.20 / 1.63 = **0.73** |

So a constant-share crop would show a **63%** rise in Raghuram & Coffel's level estimator. A
reported rise of about 20% therefore means a **fall of about a quarter** in the share of the crop
lost per degree day, provided that the level estimator scales with trend yield as described.
That fall points the same way as Yu, Miao & Khanna's.

A least-squares coefficient inside a window gives most weight to the years with the largest
heat anomalies, not to the midpoint. The same calculation using only the great heat-and-drought
years gives the trend ratio of 2012 to the mean of 1983 and 1988: **1.45**. On that weighting a
reported level rise of 1.20 implies a proportional ratio of **0.83**, a fall of about a sixth.
The implied fall therefore lies roughly between 17% and 27%.

## The three great heat-and-drought years

Measured against the same 1960-2019 trend line:

| Year | Yield (t/ha) | Trend (t/ha) | Level loss (t/ha) | Share of trend lost |
|---|---|---|---|---|
| 1983 | 5.09 | 6.54 | -1.45 | -22.2% |
| 1988 | 5.31 | 7.13 | -1.82 | -25.5% |
| 2012 | 7.73 | 9.94 | -2.21 | -22.2% |

In 1983 and 2012 the crop lost the same share of its trend yield, yet 2012's loss in tonnes is
52% larger. Raghuram & Coffel write that their largest jump in sensitivity comes with the window
that first includes 2012. On a level scale, 2012 enters as the biggest loss on record. On a share
scale, it looks like 1983. These are national yields and include drought, not heat alone. Whether
2012 also had more killing degree days than 1983 or 1988 in the Midwest is what the county data
in step 0.8.0 measure; this note does not.

## What this does and does not show

- It shows that the yield-scale effect is large enough to turn a constant or falling
  proportional sensitivity into the reported 20% rise. The effect is 1.45 to 1.63 against a
  reported 1.20.
- It does not show that the proportional sensitivity fell. That needs the estimator itself run
  on the same cells in level, relative and log form. Step 0.8.0 (`rcx.py`, graded X1-X5) does
  this on Midwest county data, and step 0.8.1 will do it on the authors' own published data
  (doi:10.5281/zenodo.20185245). Standardising by the full-series SD, the KDD trend, regional
  differences in trend growth, and the per-cell averaging can all move the real number.
- Prior work: as of 2026-12-02 no published paper, preprint or comment tests the reported rise
  on a proportional scale. Searches: OpenAlex and Semantic Scholar citations of Raghuram & Coffel
  (none), OpenAlex citations of Yu et al. since 2026-05 (six; none on yield scale), and web
  searches for the paper title and for relative versus absolute heat sensitivity of corn. Anderson
  et al. (*ERL* 10:124001, 2015) compare level and percentage yield losses for the *shape* of the
  heat response, not for its trend.

Run: `python scale_arith.py --out scale_arith_results.json` (standard library only).
