# scale_arith.py - the yield-scale arithmetic behind step 0.8.0, on national data
# (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Raghuram & Coffel (Environ. Res. Lett. 21, 124041, 2026) report that Midwest corn's
# yield loss per killing degree day rose "nearly 20%" from the 1960-1989 to the
# 1990-2019 rolling window. Their yields are in LEVELS: detrended once (linear,
# 1960-2019) and divided by one full-series standard deviation. If a hot degree day
# costs the same SHARE of the crop in every decade, the level loss per degree day grows
# with trend yield, so the level estimator rises by about the ratio of trend yield at
# the two window midpoints (1974.5 and 2004.5) with no change in the crop.
#
# This module does that arithmetic on the national US maize yield series (FAO, as
# processed by Our World in Data; CC BY 4.0), with the same linear 1960-2019 detrend:
#   1. the trend-yield ratio between the window midpoints;
#   2. the proportional change implied by a reported level ratio (level / trend ratio);
#   3. the level loss and the share of trend yield lost in the three great heat-and-
#      drought years 1983, 1988 and 2012.
# It is an illustration on national data, not the pre-registered test: rcx.py runs the
# real estimator on Midwest county data in level, relative and log form and grades
# X1-X5. Standard library only.

import argparse
import json
import sys

SOURCE = ("FAO (2025), processed by Our World in Data, 'Maize yields' (tonnes per "
          "hectare), United States; https://ourworldindata.org/grapher/maize-yields "
          "(CC BY 4.0); values read 2026-12-02")

# United States maize yield, tonnes per hectare, as published in the source above.
US_MAIZE_T_HA = {
    1960: 3.433111, 1961: 3.9163826, 1962: 4.060736, 1963: 4.2615767, 1964: 3.947764,
    1965: 4.650704, 1966: 4.5879416, 1967: 5.0272794, 1968: 4.989622, 1969: 5.391302,
    1970: 4.544008, 1971: 5.52938, 1972: 6.0879664, 1973: 5.7302203, 1974: 4.5126266,
    1975: 5.4226837, 1976: 5.5231037, 1977: 5.6988387, 1978: 6.3390164, 1979: 6.872498,
    1980: 5.711391, 1981: 6.834841, 1982: 7.104719, 1983: 5.090042, 1984: 6.696763,
    1985: 7.4059796, 1986: 7.4938474, 1987: 7.5189524, 1988: 5.309711, 1989: 7.2992835,
    1990: 7.4373612, 1991: 6.816012, 1992: 8.253274, 1993: 6.3201876, 1994: 8.698889,
    1995: 7.1235485, 1996: 7.977119, 1997: 7.9520135, 1998: 8.435285, 1999: 8.397628,
    2000: 8.592192, 2001: 8.673783, 2002: 8.115196, 2003: 8.924833, 2004: 10.060836,
    2005: 9.282579, 2006: 9.357895, 2007: 9.458315, 2008: 9.621497, 2009: 10.318161,
    2010: 9.577564, 2011: 9.213541, 2012: 7.7260685, 2013: 9.922758, 2014: 10.732394,
    2015: 10.569211, 2016: 10.95834, 2017: 11.083865, 2018: 11.071312, 2019: 10.512726,
    2020: 10.757499, 2021: 11.09014, 2022: 10.883024, 2023: 11.127799, 2024: 11.253324,
    2025: 11.705214,
}

FIT = (1960, 2019)            # Raghuram & Coffel detrend once over 1960-2019
WIN = 30
FIRST_START, LAST_START = 1960, 1990
RC_REPORTED_RATIO = 1.2       # "nearly 20%" first -> last window
EVENT_YEARS = (1983, 1988, 2012)


def linfit(xs, ys):
    """OLS of y on x with intercept; returns (a, b) for y = a + b x."""
    n = len(xs)
    if n < 2:
        raise ValueError("need at least two points")
    mx = sum(xs) / float(n)
    my = sum(ys) / float(n)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        raise ValueError("x has no spread")
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    return my - b * mx, b


def fit_series(series, y0=FIT[0], y1=FIT[1]):
    years = [t for t in sorted(series) if y0 <= t <= y1]
    return linfit(years, [series[t] for t in years])


def trend_at(fit, year):
    a, b = fit
    return a + b * year


def midpoint(start, win=WIN):
    return start + (win - 1) / 2.0


def trend_ratio(fit, first_start=FIRST_START, last_start=LAST_START, win=WIN):
    """Trend yield at the last window's midpoint over that at the first window's:
    the rise a level estimator shows when every degree day costs a constant share."""
    return trend_at(fit, midpoint(last_start, win)) / trend_at(fit, midpoint(first_start, win))


def implied_relative_change(level_ratio, t_ratio):
    """Proportional (share-of-trend) ratio implied by a level ratio, if the level
    estimator scales with trend yield."""
    return level_ratio / t_ratio


def residual(fit, series, year):
    """(level residual, share of trend yield) for one year."""
    tr = trend_at(fit, year)
    lev = series[year] - tr
    return lev, lev / tr


def summarize(series=None):
    series = US_MAIZE_T_HA if series is None else series
    fit = fit_series(series)
    tr = trend_ratio(fit)
    events = {}
    for y in EVENT_YEARS:
        lev, share = residual(fit, series, y)
        events[str(y)] = {"yield": series[y], "trend": trend_at(fit, y),
                          "level_loss_t_ha": lev, "share_of_trend": share}
    hot_first = (trend_at(fit, 1983) + trend_at(fit, 1988)) / 2.0
    hot_ratio = trend_at(fit, 2012) / hot_first
    return {
        "source": SOURCE,
        "fit_years": list(FIT),
        "trend_intercept": fit[0],
        "trend_slope_t_ha_per_year": fit[1],
        "trend_at_first_mid_1974_5": trend_at(fit, midpoint(FIRST_START)),
        "trend_at_last_mid_2004_5": trend_at(fit, midpoint(LAST_START)),
        "trend_ratio_midpoints": tr,
        "rc_reported_level_ratio": RC_REPORTED_RATIO,
        "implied_relative_ratio_midpoints": implied_relative_change(RC_REPORTED_RATIO, tr),
        "trend_ratio_2012_vs_1983_1988": hot_ratio,
        "implied_relative_ratio_hot_years": implied_relative_change(RC_REPORTED_RATIO, hot_ratio),
        "events": events,
        "note": ("Illustration on national FAO/NASS yields with Raghuram & Coffel's "
                 "linear 1960-2019 detrend; not the pre-registered county test (rcx.py)."),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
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
