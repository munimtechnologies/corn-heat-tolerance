# test_scale_arith.py - tests for scale_arith.py, MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Synthetic checks use an exact straight line, so every value is known in closed form.
# The real-data checks pin the numbers quoted in docs/scale-arithmetic.md, which were
# first computed by hand; the bands are wide enough for rounding in the hand
# calculation and narrow enough to catch an arithmetic slip.
import json
import unittest

import scale_arith as S


def line(y0=1960, y1=2025, a0=2.0, slope=0.1):
    return {t: a0 + slope * (t - y0) for t in range(y0, y1 + 1)}


class Synthetic(unittest.TestCase):
    def test_linfit_exact(self):
        a, b = S.fit_series(line())
        self.assertAlmostEqual(b, 0.1, places=9)
        self.assertAlmostEqual(a, 2.0 - 196.0, places=6)

    def test_fit_uses_1960_2019_only(self):
        ser = line()
        for t in range(2020, 2026):
            ser[t] = 1000.0          # must be ignored by the 1960-2019 fit
        a, b = S.fit_series(ser)
        self.assertAlmostEqual(b, 0.1, places=9)

    def test_trend_ratio_midpoints(self):
        fit = S.fit_series(line())
        self.assertAlmostEqual(S.midpoint(1960), 1974.5)
        self.assertAlmostEqual(S.midpoint(1990), 2004.5)
        self.assertAlmostEqual(S.trend_ratio(fit), 6.45 / 3.45, places=9)

    def test_residual_share(self):
        fit = (-194.0, 0.1)          # trend 7.2 in 2012
        ser = {2012: 5.76}           # 20% below trend
        lev, share = S.residual(fit, ser, 2012)
        self.assertAlmostEqual(lev, -1.44, places=9)
        self.assertAlmostEqual(share, -0.2, places=9)

    def test_implied(self):
        self.assertAlmostEqual(S.implied_relative_change(1.2, 1.6), 0.75)
        self.assertAlmostEqual(S.implied_relative_change(1.5, 1.5), 1.0)

    def test_linfit_rejects_degenerate(self):
        with self.assertRaises(ValueError):
            S.linfit([1.0], [2.0])
        with self.assertRaises(ValueError):
            S.linfit([3.0, 3.0], [1.0, 2.0])


class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = S.summarize()

    def test_data_complete(self):
        self.assertEqual(sorted(S.US_MAIZE_T_HA), list(range(1960, 2026)))
        self.assertAlmostEqual(S.US_MAIZE_T_HA[2012], 7.7260685)

    def test_slope(self):
        self.assertTrue(0.1160 < self.r["trend_slope_t_ha_per_year"] < 0.1180)

    def test_midpoint_trends(self):
        self.assertTrue(5.50 < self.r["trend_at_first_mid_1974_5"] < 5.60)
        self.assertTrue(9.00 < self.r["trend_at_last_mid_2004_5"] < 9.11)

    def test_trend_ratio(self):
        self.assertTrue(1.625 < self.r["trend_ratio_midpoints"] < 1.640)
        self.assertTrue(0.730 < self.r["implied_relative_ratio_midpoints"] < 0.740)

    def test_hot_year_ratio(self):
        self.assertTrue(1.445 < self.r["trend_ratio_2012_vs_1983_1988"] < 1.462)
        self.assertTrue(0.820 < self.r["implied_relative_ratio_hot_years"] < 0.831)

    def test_events(self):
        e = self.r["events"]
        self.assertTrue(-1.50 < e["1983"]["level_loss_t_ha"] < -1.40)
        self.assertTrue(-1.87 < e["1988"]["level_loss_t_ha"] < -1.77)
        self.assertTrue(-2.26 < e["2012"]["level_loss_t_ha"] < -2.16)
        self.assertTrue(-0.230 < e["1983"]["share_of_trend"] < -0.215)
        self.assertTrue(-0.265 < e["1988"]["share_of_trend"] < -0.245)
        self.assertTrue(-0.230 < e["2012"]["share_of_trend"] < -0.215)

    def test_json(self):
        json.dumps(self.r)


if __name__ == "__main__":
    unittest.main()
