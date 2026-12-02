# test_lobell_scale.py - tests for lobell_scale.py, MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Synthetic checks use an exact straight line. The real-data checks pin the numbers in
# docs/scale-arithmetic-lobell.md, first computed by hand (1999-2018 OLS: Sxx = 665,
# Sxy = 83.7033, slope 0.12587 t/ha/yr; trend 8.3871 in 1999 and 10.7787 in 2018).
import json
import math
import unittest

import lobell_scale as L


def line(y0=1990, y1=2025, a0=5.0, slope=0.2):
    return {t: a0 + slope * (t - y0) for t in range(y0, y1 + 1)}


class Synthetic(unittest.TestCase):
    def test_window_ratio_exact(self):
        fit, ratio = L.window_trend_ratio(line(), 1999, 2018)
        self.assertAlmostEqual(fit[1], 0.2, places=9)
        # trend 1999 = 5 + 0.2*9 = 6.8; 2018 = 5 + 0.2*28 = 10.6
        self.assertAlmostEqual(ratio, 10.6 / 6.8, places=9)

    def test_share_of_log_rise(self):
        self.assertAlmostEqual(L.share_of_log_rise(1.55, 1.55), 1.0)
        self.assertAlmostEqual(L.share_of_log_rise(4.0, 2.0), 0.5)
        with self.assertRaises(ValueError):
            L.share_of_log_rise(1.0, 1.2)


class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = L.summarize()
        cls.a = cls.r["lobell_2020"]
        cls.b = cls.r["lobell_2014"]

    def test_slope_and_trends(self):
        self.assertTrue(0.1255 < self.a["trend_slope_t_ha_per_year"] < 0.1263)
        self.assertTrue(8.37 < self.a["trend_start_t_ha"] < 8.40)
        self.assertTrue(10.76 < self.a["trend_end_t_ha"] < 10.80)

    def test_ratio_and_implied(self):
        self.assertTrue(1.280 < self.a["trend_ratio"] < 1.290)
        self.assertTrue(1.200 < self.a["implied_proportional_ratio"] < 1.212)
        self.assertTrue(0.56 < self.a["share_of_log_rise_from_scale"] < 0.58)

    def test_long_line_variant(self):
        self.assertTrue(1.24 < self.a["trend_ratio_with_1960_2019_line"] < 1.29)
        self.assertTrue(1.20 < self.a["implied_proportional_ratio_with_1960_2019_line"] < 1.25)

    def test_lobell_2014_is_proportional(self):
        self.assertEqual(self.b["scale_factor"], 1.0)
        self.assertTrue(0.25 < self.b["relative_rise_per_decade"] < 0.26)

    def test_json(self):
        json.dumps(self.r)
        self.assertTrue(math.isfinite(self.a["trend_ratio"]))


if __name__ == "__main__":
    unittest.main()
