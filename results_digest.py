# results_digest.py - derived numbers for the graded results of steps 0.1.0 and 0.4.0
# (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# The graded results live in docs/results/cornheat_results.json (step 0.1.0, job
# cornheat-v1, finished 2026-12-02T14:30Z) and docs/results/irrpractice_results.json
# (step 0.4.0, job irrpractice-v1, finished 2026-12-02T14:28Z). This module holds the
# handful of raw numbers that the result notes and the article quote, computes every
# derived figure from them (percent per degree day, ratios between eras, the means of
# the rolling windows inside Raghuram & Coffel's two 30-year windows) and, when given
# the results files, refuses to run if any embedded constant differs from the file.
# Standard library only. Nothing here is graded: the grades are in the results files
# and were produced by run_cornheat.py / irrpractice.py before anyone read the data.

import argparse
import json
import sys

# --- step 0.1.0: era coefficients on EDD (log yield per degree day above 29 C) -------
ERA_EDD = {
    "A": (-0.006675023650506082, 0.0009481269928603392),   # 1951-1980 (b, two-way se)
    "B": (-0.006751374723385244, 0.000986452068324182),    # 1981-2010
    "C": (-0.004554727977354674, 0.0013143372303981219),   # 2011-2025
}
DIFF_C_MINUS_B = (0.00219664674603057, 0.0012367361476402073, 0.0757058203147215)  # diff, se, p
DIFF_B_MINUS_A = (-7.635107287916245e-05, 0.0011908031807027427, 0.9488768347375559)
NO2012_C_MINUS_B = (0.002665229939005931, 0.0011984822503620979, 0.02615936995028689)
APRSEP_C_MINUS_B = (0.0015898742755904322, 0.0013537167043825003, 0.24021432760917594)
OOS_LAMBDA = (0.8313614319877005, 0.21519019746588613)
# 15-year rolling windows, each fitted alone: (first year, EDD coefficient, two-way se)
ROLLING = [
    (1951, -0.0068740147242287225, 0.0013644122167807931),
    (1956, -0.004870260356236042, 0.0006702744639759627),
    (1961, -0.005873749094144235, 0.000810673742008557),
    (1966, -0.0065645946437342196, 0.0009894365126455616),
    (1971, -0.007401338074201779, 0.0012721738570611123),
    (1976, -0.007678543096756889, 0.001020776234820143),
    (1981, -0.0079414880738479, 0.001009857807580557),
    (1986, -0.007178966719243639, 0.0008221466434839166),
    (1991, -0.006785595944059692, 0.0010911595816124014),
    (1996, -0.0051871117599968115, 0.0009147260695237341),
    (2001, -0.005310949143139107, 0.0010644777273975926),
    (2006, -0.005115740834894644, 0.0009644989191668403),
    (2011, -0.004554727978563593, 0.001328455670986575),
]
WIN = 15
# Windows wholly or almost wholly inside Raghuram & Coffel's first (1960-1989) and last
# (1990-2019) 30-year windows: the 1976 window ends in 1990 and the 2006 window in 2020,
# one year over each boundary.
EARLY_STARTS = (1961, 1966, 1971, 1976)
LATE_STARTS = (1991, 1996, 2001, 2006)
# National trend-yield ratio between the midpoints of those two windows, from
# scale_arith.py / docs/scale-arithmetic.md (its test pins 1.625-1.640).
TREND_RATIO_MIDPOINTS = 1.63

# --- step 0.4.0: dryland (H) and irrigated (L) EDD coefficients, 1981-2010 (era B) ----
IRR_EDD_B = {
    "cornH": -0.007681665801636931, "cornL": -0.002191564612595112,
    "soyH": -0.009476281459862124, "soyL": -0.0025490301040775715,
}
IRR_T = (0.001415197023830556, 0.0019304504759642994, 0.46350256442946824)  # T, year se, p
IRR_PLACEBO_T = (0.00013990155400416893, 0.001612957012157984, 0.9308813038983782)


def pct_per_dd(b):
    """Log-yield coefficient as (approximate) percent of yield per degree day."""
    return -100.0 * b


def ratio(a, b):
    if b == 0:
        raise ValueError("division by zero")
    return a / b


def pct_change(a, b):
    """Percent change going from b to a (negative = smaller loss)."""
    return 100.0 * (ratio(a, b) - 1.0)


def window_mean(rolling, starts):
    vals = [b for (s, b, _se) in rolling if s in starts]
    if len(vals) != len(starts):
        raise ValueError("missing windows: %s" % (sorted(set(starts) - {s for s, _, _ in rolling}),))
    return sum(vals) / float(len(vals))


def extreme_windows(rolling):
    """(window with the most negative EDD coefficient, window with the least negative)."""
    most = min(rolling, key=lambda r: r[1])
    least = max(rolling, key=lambda r: r[1])
    return most, least


def summarize():
    bA, bB, bC = ERA_EDD["A"][0], ERA_EDD["B"][0], ERA_EDD["C"][0]
    early = window_mean(ROLLING, EARLY_STARTS)
    late = window_mean(ROLLING, LATE_STARTS)
    most, least = extreme_windows(ROLLING)
    lam, lse = OOS_LAMBDA
    out = {
        "step_0_1_0": {
            "pct_yield_lost_per_edd": {k: round(pct_per_dd(v[0]), 3) for k, v in ERA_EDD.items()},
            "ratio_C_over_B": round(ratio(bC, bB), 3),
            "pct_change_C_vs_B": round(pct_change(bC, bB), 1),
            "ratio_B_over_A": round(ratio(bB, bA), 3),
            "pct_change_B_vs_A": round(pct_change(bB, bA), 1),
            "diff_C_minus_B": {"diff": DIFF_C_MINUS_B[0], "se": DIFF_C_MINUS_B[1],
                               "p": round(DIFF_C_MINUS_B[2], 3)},
            # percent reduction of the loss per degree day, C relative to B, with its
            # 95% band (positive = smaller loss in 2011-2025)
            "pct_reduction_C_vs_B": round(100.0 * DIFF_C_MINUS_B[0] / abs(bB), 1),
            "pct_reduction_C_vs_B_ci95": [
                round(100.0 * (DIFF_C_MINUS_B[0] - 1.96 * DIFF_C_MINUS_B[1]) / abs(bB), 1),
                round(100.0 * (DIFF_C_MINUS_B[0] + 1.96 * DIFF_C_MINUS_B[1]) / abs(bB), 1)],
            "diff_B_minus_A_p": round(DIFF_B_MINUS_A[2], 3),
            "no2012_C_minus_B_p": round(NO2012_C_MINUS_B[2], 3),
            "aprsep_C_minus_B_p": round(APRSEP_C_MINUS_B[2], 3),
            "oos_lambda": round(lam, 3),
            "oos_lambda_ci95": [round(lam - 1.96 * lse, 3), round(lam + 1.96 * lse, 3)],
        },
        "rolling_post_hoc": {
            "note": ("Post hoc, not pre-registered: means of the 15-year windows inside "
                     "Raghuram & Coffel's 1960-1989 and 1990-2019 windows, and the ratio "
                     "a level estimator would show with the national trend-yield ratio."),
            "early_starts": list(EARLY_STARTS),
            "late_starts": list(LATE_STARTS),
            "early_mean_edd": round(early, 6),
            "late_mean_edd": round(late, 6),
            "ratio_late_over_early": round(ratio(late, early), 3),
            "pct_change_late_vs_early": round(pct_change(late, early), 1),
            "trend_ratio_midpoints": TREND_RATIO_MIDPOINTS,
            "implied_level_ratio": round(ratio(late, early) * TREND_RATIO_MIDPOINTS, 3),
            "most_sensitive_window": [most[0], most[0] + WIN - 1, most[1]],
            "least_sensitive_window": [least[0], least[0] + WIN - 1, least[1]],
            "ratio_2011_window_over_peak": round(ratio(ROLLING[-1][1], most[1]), 3),
            "pct_change_2011_window_vs_peak": round(pct_change(ROLLING[-1][1], most[1]), 1),
        },
        "step_0_4_0": {
            "irrigated_over_dryland_corn_B": round(ratio(IRR_EDD_B["cornL"], IRR_EDD_B["cornH"]), 3),
            "irrigated_over_dryland_soy_B": round(ratio(IRR_EDD_B["soyL"], IRR_EDD_B["soyH"]), 3),
            "pct_yield_lost_per_edd_B": {k: round(pct_per_dd(v), 3) for k, v in IRR_EDD_B.items()},
            "T": IRR_T[0], "T_se_year": IRR_T[1], "T_p_year": round(IRR_T[2], 3),
            "placebo_T_p_year": round(IRR_PLACEBO_T[2], 3),
        },
    }
    return out


def check_against(results, irr):
    """Raise if an embedded constant differs from the results files."""
    def close(a, b, tol=1e-12):
        return abs(float(a) - float(b)) <= tol
    for L, (b, se) in ERA_EDD.items():
        c = results["main"]["coef"]["EDD_%s" % L]
        if not (close(c["b"], b) and close(c["se2way"], se)):
            raise SystemExit("ERA_EDD[%s] differs from results file" % L)
    d = results["main"]["EDD_C_minus_B"]
    if not (close(d["diff"], DIFF_C_MINUS_B[0]) and close(d["p"], DIFF_C_MINUS_B[2])):
        raise SystemExit("DIFF_C_MINUS_B differs from results file")
    if not close(results["robustness"]["no2012"]["C_minus_B"]["p"], NO2012_C_MINUS_B[2]):
        raise SystemExit("NO2012_C_MINUS_B differs from results file")
    roll = results["rolling"]
    if len(roll) != len(ROLLING):
        raise SystemExit("rolling window count differs")
    for (s, b, se), r in zip(ROLLING, roll):
        if r["years"][0] != s or not close(r["EDD"], b):
            raise SystemExit("ROLLING window %d differs from results file" % s)
    if not close(results["oos_lambda"]["lambda"], OOS_LAMBDA[0]):
        raise SystemExit("OOS_LAMBDA differs from results file")
    if irr is not None:
        for k, b in IRR_EDD_B.items():
            if not close(irr["primary"]["coef"]["%s:EDD_B" % k]["b"], b):
                raise SystemExit("IRR_EDD_B[%s] differs from results file" % k)
        if not close(irr["primary"]["T"], IRR_T[0]):
            raise SystemExit("IRR_T differs from results file")
        if not close(irr["placebo"]["T_year"]["p"], IRR_PLACEBO_T[2]):
            raise SystemExit("IRR_PLACEBO_T differs from results file")
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description="derived numbers for results 0.1.0 and 0.4.0")
    ap.add_argument("--results", default="", help="docs/results/cornheat_results.json")
    ap.add_argument("--irr", default="", help="docs/results/irrpractice_results.json")
    ap.add_argument("--out", default="", help="write the digest JSON here")
    a = ap.parse_args(argv)
    if a.results:
        with open(a.results, encoding="utf-8") as fh:
            res = json.load(fh)
        irr = None
        if a.irr:
            with open(a.irr, encoding="utf-8") as fh:
                irr = json.load(fh)
        check_against(res, irr)
        print("embedded constants match the results files")
    text = json.dumps(summarize(), indent=1, sort_keys=True)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
