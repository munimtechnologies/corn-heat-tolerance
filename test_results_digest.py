# test_results_digest.py - tests for results_digest.py, MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Synthetic checks use exact numbers. The real-data checks pin the figures quoted in
# docs/result-0.1.0.md, docs/result-0.4.0.md and the article, which were first computed
# by hand from docs/results/*.json; the bands are wide enough for rounding in the hand
# calculation and narrow enough to catch an arithmetic slip.
import json
import unittest

import results_digest as G


class Synthetic(unittest.TestCase):
    def test_pct_per_dd(self):
        self.assertAlmostEqual(G.pct_per_dd(-0.005), 0.5, places=12)

    def test_ratio_and_change(self):
        self.assertAlmostEqual(G.ratio(-0.004, -0.008), 0.5, places=12)
        self.assertAlmostEqual(G.pct_change(-0.004, -0.008), -50.0, places=9)
        with self.assertRaises(ValueError):
            G.ratio(1.0, 0.0)

    def test_window_mean(self):
        roll = [(1961, -2.0, 0.1), (1966, -4.0, 0.1), (1991, -1.0, 0.1), (1996, -3.0, 0.1)]
        self.assertAlmostEqual(G.window_mean(roll, (1961, 1966)), -3.0)
        self.assertAlmostEqual(G.window_mean(roll, (1991, 1996)), -2.0)
        with self.assertRaises(ValueError):
            G.window_mean(roll, (1961, 1971))

    def test_extremes(self):
        roll = [(1961, -2.0, 0.1), (1966, -4.0, 0.1), (1991, -1.0, 0.1)]
        most, least = G.extreme_windows(roll)
        self.assertEqual(most[0], 1966)
        self.assertEqual(least[0], 1991)

    def test_check_against_detects_change(self):
        res = _fake_results()
        irr = _fake_irr()
        self.assertTrue(G.check_against(res, irr))
        res["main"]["coef"]["EDD_C"]["b"] += 1e-6
        with self.assertRaises(SystemExit):
            G.check_against(res, irr)


def _fake_results():
    return {
        "main": {
            "coef": {"EDD_%s" % L: {"b": b, "se2way": se} for L, (b, se) in G.ERA_EDD.items()},
            "EDD_C_minus_B": {"diff": G.DIFF_C_MINUS_B[0], "p": G.DIFF_C_MINUS_B[2]},
        },
        "robustness": {"no2012": {"C_minus_B": {"p": G.NO2012_C_MINUS_B[2]}}},
        "rolling": [{"years": [s, s + 14], "EDD": b} for (s, b, _se) in G.ROLLING],
        "oos_lambda": {"lambda": G.OOS_LAMBDA[0]},
    }


def _fake_irr():
    return {
        "primary": {"coef": {"%s:EDD_B" % k: {"b": b} for k, b in G.IRR_EDD_B.items()},
                    "T": G.IRR_T[0]},
        "placebo": {"T_year": {"p": G.IRR_PLACEBO_T[2]}},
    }


class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = G.summarize()
        cls.s = cls.r["step_0_1_0"]
        cls.w = cls.r["rolling_post_hoc"]
        cls.i = cls.r["step_0_4_0"]

    def test_pct_per_edd(self):
        p = self.s["pct_yield_lost_per_edd"]
        self.assertTrue(0.665 < p["A"] < 0.670)
        self.assertTrue(0.672 < p["B"] < 0.678)
        self.assertTrue(0.453 < p["C"] < 0.458)

    def test_era_ratios(self):
        self.assertTrue(0.672 < self.s["ratio_C_over_B"] < 0.678)
        self.assertTrue(-33.0 < self.s["pct_change_C_vs_B"] < -32.0)
        self.assertTrue(1.009 < self.s["ratio_B_over_A"] < 1.014)
        self.assertTrue(0.9 < self.s["pct_change_B_vs_A"] < 1.3)

    def test_reduction_band(self):
        self.assertTrue(32.0 < self.s["pct_reduction_C_vs_B"] < 33.0)
        lo, hi = self.s["pct_reduction_C_vs_B_ci95"]
        self.assertTrue(-3.6 < lo < -3.2)
        self.assertTrue(68.0 < hi < 68.8)

    def test_p_values(self):
        self.assertTrue(0.074 < self.s["diff_C_minus_B"]["p"] < 0.078)
        self.assertTrue(0.94 < self.s["diff_B_minus_A_p"] < 0.96)
        self.assertTrue(0.024 < self.s["no2012_C_minus_B_p"] < 0.028)
        self.assertTrue(0.23 < self.s["aprsep_C_minus_B_p"] < 0.25)

    def test_lambda(self):
        self.assertTrue(0.829 < self.s["oos_lambda"] < 0.834)
        lo, hi = self.s["oos_lambda_ci95"]
        self.assertTrue(0.40 < lo < 0.42)
        self.assertTrue(1.24 < hi < 1.26)

    def test_rolling_means(self):
        self.assertTrue(-0.006900 < self.w["early_mean_edd"] < -0.006860)
        self.assertTrue(-0.005620 < self.w["late_mean_edd"] < -0.005580)
        self.assertTrue(0.810 < self.w["ratio_late_over_early"] < 0.818)
        self.assertTrue(-19.0 < self.w["pct_change_late_vs_early"] < -18.2)
        self.assertTrue(1.32 < self.w["implied_level_ratio"] < 1.335)

    def test_rolling_extremes(self):
        self.assertEqual(self.w["most_sensitive_window"][:2], [1981, 1995])
        self.assertEqual(self.w["least_sensitive_window"][:2], [2011, 2025])
        self.assertTrue(0.570 < self.w["ratio_2011_window_over_peak"] < 0.577)
        self.assertTrue(-43.0 < self.w["pct_change_2011_window_vs_peak"] < -42.3)

    def test_irrigation(self):
        self.assertTrue(0.283 < self.i["irrigated_over_dryland_corn_B"] < 0.288)
        self.assertTrue(0.266 < self.i["irrigated_over_dryland_soy_B"] < 0.272)
        self.assertTrue(0.46 < self.i["T_p_year"] < 0.47)
        self.assertTrue(0.92 < self.i["placebo_T_p_year"] < 0.94)
        p = self.i["pct_yield_lost_per_edd_B"]
        self.assertTrue(0.765 < p["cornH"] < 0.771)
        self.assertTrue(0.217 < p["cornL"] < 0.222)

    def test_json(self):
        json.dumps(self.r)


if __name__ == "__main__":
    unittest.main()
