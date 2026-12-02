# lobell_scale.py - does the yield-scale effect also touch the two Lobell findings of
# RISING maize sensitivity? (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Step 0.8.0 of this project asks whether Raghuram & Coffel's (2026) reported ~20% rise
# in corn's heat sensitivity is a matter of yield scale: their yields are in levels, and
# a crop that loses a constant SHARE per degree day shows a level "rise" as large as the
# growth in trend yield (docs/scale-arithmetic.md: 1.45-1.63 for their windows).
#
# Two other well-known results also report rising maize sensitivity, so the same question
# applies to them before anyone leans on the scale explanation:
#   * Lobell et al., Science 344:516 (2014), doi:10.1126/science.1251423: field-level
#     yields 1995-2012; sensitivity to vapour pressure deficit 61-90 days after sowing is
#     reported in PERCENT of yield per kPa (about -27.5% per kPa, growing by about
#     7% per kPa per decade, Fig. 4). A percent scale is already proportional, so the
#     yield-scale effect cannot produce that rise: scale factor 1 by construction.
#   * Lobell, Deines & Di Tommaso, Nature Food 1:729 (2020), doi:10.1038/s43016-020-00165-w:
#     satellite (SCYM) yields 1999-2018; "yield sensitivity to soil water storage increased
#     by 55% ... since 1999". The public abstract and summaries describe the sensitivity as
#     the effect of soil water storage (mm) on yield, which reads as a LEVEL quantity; the
#     full text was not readable to us, so the unit is UNCONFIRMED. If it is a level, a
#     constant-share crop would show a rise equal to the trend-yield ratio 2018/1999.
#
# This module computes that ratio on the national US maize yield series (embedded in
# scale_arith.py; FAO via Our World in Data, CC BY 4.0) and the proportional change it
# leaves, so the claim is fixed before any county test is run. Standard library only.
# It is arithmetic on national data, not a test: SCYM covers nine Corn Belt states.

import argparse
import json
import math
import sys

import scale_arith as S

L2020_WINDOW = (1999, 2018)       # SCYM years in Lobell, Deines & Di Tommaso (2020)
L2020_REPORTED_RATIO = 1.55       # "increased by 55% ... since 1999"
L2014_WINDOW = (1995, 2012)       # field-level data in Lobell et al. (2014)
L2014_BASE_PCT_PER_KPA = -27.5    # constant-sensitivity projection, Fig. 4
L2014_TREND_PCT_PER_KPA_DECADE = 7.0


def window_trend_ratio(series, y0, y1):
    """Fit a straight line to series over y0..y1; return (fit, trend(y1) / trend(y0))."""
    fit = S.fit_series(series, y0, y1)
    return fit, S.trend_at(fit, y1) / S.trend_at(fit, y0)


def share_of_log_rise(reported_ratio, t_ratio):
    """Fraction of a reported rise (in log terms) that yield scale alone would produce."""
    if reported_ratio <= 1.0:
        raise ValueError("reported ratio must be a rise (> 1)")
    return math.log(t_ratio) / math.log(reported_ratio)


def summarize(series=None):
    series = S.US_MAIZE_T_HA if series is None else series
    y0, y1 = L2020_WINDOW
    fit, ratio = window_trend_ratio(series, y0, y1)
    long_fit = S.fit_series(series)          # Raghuram & Coffel's 1960-2019 line
    long_ratio = S.trend_at(long_fit, y1) / S.trend_at(long_fit, y0)
    return {
        "source": S.SOURCE,
        "lobell_2020": {
            "window": list(L2020_WINDOW),
            "reported_ratio": L2020_REPORTED_RATIO,
            "unit_status": "unconfirmed; read as a level (yield per mm of soil water storage)",
            "trend_slope_t_ha_per_year": fit[1],
            "trend_start_t_ha": S.trend_at(fit, y0),
            "trend_end_t_ha": S.trend_at(fit, y1),
            "trend_ratio": ratio,
            "implied_proportional_ratio": S.implied_relative_change(L2020_REPORTED_RATIO, ratio),
            "share_of_log_rise_from_scale": share_of_log_rise(L2020_REPORTED_RATIO, ratio),
            "trend_ratio_with_1960_2019_line": long_ratio,
            "implied_proportional_ratio_with_1960_2019_line":
                S.implied_relative_change(L2020_REPORTED_RATIO, long_ratio),
        },
        "lobell_2014": {
            "window": list(L2014_WINDOW),
            "unit": "percent of yield per kPa (already proportional)",
            "scale_factor": 1.0,
            "base_pct_per_kpa": L2014_BASE_PCT_PER_KPA,
            "trend_pct_per_kpa_per_decade": L2014_TREND_PCT_PER_KPA_DECADE,
            "relative_rise_per_decade": L2014_TREND_PCT_PER_KPA_DECADE / abs(L2014_BASE_PCT_PER_KPA),
        },
        "note": ("National arithmetic, not a test. If Lobell 2020's sensitivity is a level, "
                 "yield growth accounts for part of the 55% rise but leaves a proportional "
                 "rise of about a fifth; Lobell 2014's rise is already proportional. The "
                 "yield-scale explanation is specific to level estimators such as "
                 "Raghuram & Coffel's and does not dissolve rising water-stress sensitivity."),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Yield-scale arithmetic for Lobell 2014 and 2020")
    ap.add_argument("--out", default="", help="write the summary JSON here")
    args = ap.parse_args(argv)
    res = summarize()
    text = json.dumps(res, indent=1, sort_keys=True)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
