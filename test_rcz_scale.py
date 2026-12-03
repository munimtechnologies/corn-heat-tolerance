# test_rcz_scale.py - tests for step 0.8.1 (rcz_scale.py); synthetic data only.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name (MV2, Munim, Inc.).
import json
import math
import os
import tempfile
import unittest

import numpy as np

import rcz_scale as S


def synthetic(rows=4, cols=5, seed=7, share=-0.002):
    """Cells whose trend yield grows 2.5-fold while each KDD costs the same SHARE of yield."""
    rng = np.random.default_rng(seed)
    years = S.YEARS
    T = len(years)
    u = (years - years[0]) / (years[-1] - years[0])
    yraw = np.full((rows, cols, T), np.nan)
    K = np.full((rows, cols, T), np.nan)
    G = np.full((rows, cols, T), np.nan)
    for r in range(rows):
        for c in range(cols):
            trend = (3500.0 + 50.0 * (r + c)) * (1.0 + 1.5 * u)
            k = rng.normal(0.0, 40.0, T)
            g = rng.normal(0.0, 100.0, T)
            e = share * k + 0.0002 * g + rng.normal(0.0, 0.02, T)
            yraw[r, c, :] = trend * (1.0 + e)
            K[r, c, :] = k
            G[r, c, :] = g
    return yraw, K, G


class TestStats(unittest.TestCase):
    def test_t_pvalue(self):
        self.assertAlmostEqual(S.t_pvalue(2.042272, 30), 0.05, delta=0.0005)
        self.assertAlmostEqual(S.t_pvalue(0.0, 10), 1.0, places=12)
        self.assertAlmostEqual(S.t_pvalue(1.959964, 20000), 0.05, delta=0.0005)
        self.assertAlmostEqual(S.t_pvalue(1.959964, 10 ** 6), 0.05, delta=0.0005)
        self.assertEqual(S.t_pvalue(float("inf"), 5), 0.0)

    def test_ols_recovers(self):
        x1 = np.arange(20, dtype=float)
        x2 = (np.arange(20) ** 2 % 7).astype(float)
        y = 1.0 + 2.0 * x1 - 3.0 * x2 + 0.01 * np.sin(np.arange(20))
        beta, se, p, df = S.ols(np.column_stack([np.ones(20), x1, x2]), y)
        self.assertEqual(df, 17)
        np.testing.assert_allclose(beta, [1.0, 2.0, -3.0], atol=0.05)
        self.assertLess(p[1], 1e-6)


class TestForms(unittest.TestCase):
    def setUp(self):
        t = np.arange(60, dtype=float)
        self.y = 3000.0 + 120.0 * t + 400.0 * np.sin(1.3 * t)
        self.y[[3, 40]] = np.nan
        self.ok = np.isfinite(self.y)

    def test_definitions_match_polyfit(self):
        years, y, ok = S.YEARS, self.y, self.ok
        out = S.cell_forms(y, years)
        tr = np.polyval(np.polyfit(years[ok], y[ok], 1), years)
        lv = (y - tr) / np.std((y - tr)[ok], ddof=1)
        rel = (y - tr) / tr
        rel = rel / np.std(rel[ok], ddof=1)
        ly = np.log(np.where(ok, y, 1.0))
        tl = np.polyval(np.polyfit(years[ok], ly[ok], 1), years)
        lg = (ly - tl) / np.std((ly - tl)[ok], ddof=1)
        np.testing.assert_allclose(out["level"][ok], lv[ok], atol=1e-7)
        np.testing.assert_allclose(out["relative"][ok], rel[ok], atol=1e-7)
        np.testing.assert_allclose(out["log"][ok], lg[ok], atol=1e-7)
        for f in S.FORMS:
            self.assertTrue(np.isnan(out[f][~ok]).all())

    def test_undefined_forms(self):
        y = self.y.copy()
        y[10] = 0.0
        out = S.cell_forms(y, S.YEARS)
        self.assertIsNone(out["log"])
        self.assertIsNotNone(out["level"])
        short = np.full(60, np.nan)
        short[:5] = [1.0, 2.0, 3.0, 5.0, 4.0]
        out = S.cell_forms(short, S.YEARS)
        self.assertTrue(all(out[f] is None for f in S.FORMS))


class TestWindows(unittest.TestCase):
    def test_constant_share_shows_level_rise_only(self):
        yraw, K, G = synthetic()
        M = np.ones(yraw.shape[:2], dtype=bool)
        Z, TR, common = S.build_forms(yraw, M, S.YEARS)
        self.assertEqual(int(common.sum()), 20)
        ratios = {}
        for f in S.FORMS:
            s = S.summarise(S.window_series(Z[f], K, G, common, S.YEARS))
            self.assertEqual(s["n_windows"], 31)
            self.assertEqual(s["n_windows_defined"], 31)
            ratios[f] = s["ratio_last_first"]
        self.assertGreater(ratios["level"], 1.3)
        self.assertTrue(0.85 < ratios["relative"] < 1.15, ratios)
        self.assertTrue(0.85 < ratios["log"] < 1.15, ratios)
        self.assertGreater(S.trend_yield_ratio(TR, common), 1.4)

    def test_p_rule(self):
        rng = np.random.default_rng(3)
        shape = (3, 3, 60)
        Z, K, G = rng.normal(size=shape), rng.normal(size=shape), rng.normal(size=shape)
        M = np.ones((3, 3), dtype=bool)
        for rec in S.window_series(Z, K, G, M, S.YEARS):
            self.assertEqual(rec["n"], 270)
            if rec["p"] < S.P_CUT:
                self.assertEqual(rec["sen"], rec["beta"])
            else:
                self.assertIsNone(rec["sen"])

    def test_drop_year(self):
        rng = np.random.default_rng(4)
        shape = (2, 2, 60)
        Z, K, G = rng.normal(size=shape), rng.normal(size=shape), rng.normal(size=shape)
        M = np.ones((2, 2), dtype=bool)
        s = S.window_series(Z, K, G, M, S.YEARS, drop_years=(2012,))
        self.assertEqual(s[0]["n"], 120)          # 1960-1989 has no 2012
        self.assertEqual(s[-1]["n"], 116)         # 1990-2019 loses 2012 in 4 cells

    def test_summarise(self):
        series = [{"end_year": 1989 + i, "sen": -(0.01 + 0.002 * i / 30.0)} for i in range(31)]
        s = S.summarise(series)
        self.assertAlmostEqual(s["ratio_last_first"], 1.2, places=9)
        self.assertAlmostEqual(s["trend_slope"], 0.002 / 30.0, places=9)
        self.assertAlmostEqual(s["trend_ratio"], 1.2, places=6)
        series[5]["sen"] = None
        self.assertEqual(S.summarise(series)["n_windows_defined"], 30)


class TestIO(unittest.TestCase):
    def test_manifest_roundtrip(self):
        arr = np.arange(24, dtype=float).reshape(2, 3, 4)
        pm = np.array([[1.0, np.nan, 0.0], [np.nan, 1.0, 1.0]]).reshape(2, 3, 1)
        with tempfile.TemporaryDirectory(prefix="mv2-rcz-test-") as d:
            arr.ravel(order="F").astype("<f8").tofile(os.path.join(d, "ystd.bin"))
            pm.ravel(order="F").astype("<f8").tofile(os.path.join(d, "pimask.bin"))
            with open(os.path.join(d, "manifest.tsv"), "w") as fh:
                fh.write("ystd\tok\tarray\t2,3,4\tNA\tystd.bin\n")
                fh.write("pimask\tok\tRasterLayer\t2,3,1\t0,3,0,2\tpimask.bin\n")
                fh.write("natwin\terror\tcannot open\tNA\tNA\tNA\n")
            man = S.load_manifest(d)
            self.assertTrue(np.array_equal(S.load_array(man["ystd"]), arr))
            back = S.load_array(man["pimask"])
            self.assertTrue(np.array_equal(np.isnan(back), np.isnan(pm)))
            self.assertEqual(man["pimask"]["ext"], [0.0, 3.0, 0.0, 2.0])
            self.assertEqual(man["natwin"]["status"], "error")
            self.assertIsNone(man["ystd"]["ext"])

    def test_load_saved(self):
        with tempfile.TemporaryDirectory(prefix="mv2-rcz-test-") as d:
            p = os.path.join(d, "natwin.csv")
            with open(p, "w") as fh:
                fh.write('"year","kdd_sen","sd"\n1989,-0.0089,0.0003\n1990,NA,NA\n')
            rows = S.load_saved(p)
        self.assertEqual(rows, [{"year": 1989, "kdd_sen": -0.0089}, {"year": 1990, "kdd_sen": None}])
        self.assertEqual(S.load_saved(None), [])

    def test_align_mask(self):
        pm = np.full((10, 20, 1), np.nan)
        pm[2, 3, 0] = 1.0
        pm[5, 7, 0] = 0.0
        M, r0, c0 = S.align_mask(pm, [-100.0, -80.0, 40.0, 50.0], (55, 128), [-128.0, 0.0, 20.0, 75.0])
        self.assertEqual((r0, c0), (25, 28))
        self.assertEqual(int(M.sum()), 2)
        self.assertTrue(M[27, 31] and M[30, 35])
        with self.assertRaises(ValueError):
            S.align_mask(pm, [-100.0, -80.0, 70.0, 80.0], (55, 128), [-128.0, 0.0, 20.0, 75.0])

    def test_compare_saved(self):
        series = [{"end_year": 1989, "sen": -0.01}, {"end_year": 1990, "sen": None}]
        saved = [{"year": 1989, "kdd_sen": -0.0101}, {"year": 1990, "kdd_sen": None},
                 {"year": 1991, "kdd_sen": -0.01}]
        c = S.compare_saved(series, saved)
        self.assertEqual(c["n_compared"], 1)
        self.assertEqual(c["na_mismatch"], 1)
        self.assertAlmostEqual(c["max_rel_diff"], 0.0001 / 0.0101, places=9)
        self.assertFalse(S.compare_saved(series, [])["available"])

    def test_clean(self):
        out = S.clean({"a": float("nan"), "b": [np.float64(1.5), np.int64(2), np.bool_(True)]})
        self.assertEqual(out, {"a": None, "b": [1.5, 2, True]})
        json.dumps(out)


class TestGrading(unittest.TestCase):
    def res(self, corr=0.9995):
        def summ(r, slope):
            return {"ratio_last_first": r, "trend_slope": slope, "trend_ratio": r}
        return {"theirs_unchanged": {"summary": summ(1.18, 5e-5)},
                "forms": {"level": {"summary": summ(1.15, 4e-5)},
                          "relative": {"summary": summ(0.75, -1e-5)},
                          "log": {"summary": summ(0.80, -8e-6)}},
                "saved_match": {"available": False, "max_rel_diff": None, "n_compared": 0,
                                "na_mismatch": 0},
                "reconstruction": {"median_corr": corr}, "trend_yield_ratio": 1.6}

    def test_scale_verdict(self):
        g = S.grade(self.res())
        self.assertEqual(g["predictions_held"], 5)
        self.assertTrue(g["RG0_their_pipeline_rise_10_to_30pct"])
        self.assertIsNone(g["RG1_matches_their_saved_windows_1pct"])
        self.assertTrue(g["verdict"].startswith("scale"))

    def test_gate_failure_is_stated_first(self):
        g = S.grade(self.res(corr=0.9))
        self.assertFalse(g["RG2_level_reconstruction_corr_0_999"])
        self.assertTrue(g["verdict"].startswith("GATE FAILED"))

    def test_stage_end_to_end(self):
        yraw, K, G = synthetic()
        M = np.ones(yraw.shape[:2], dtype=bool)
        Z, _TR, _common = S.build_forms(yraw, M, S.YEARS)
        res = S.stage(Z["level"], K, G, yraw, M, [])
        g = res["grades"]
        self.assertTrue(g["RG2_level_reconstruction_corr_0_999"])
        self.assertTrue(g["X1_holds_level_rise"])
        self.assertTrue(g["X3_holds_relative_no_rise"] or g["ratio_relative"] < 1.15)
        self.assertEqual(res["cells_common"], 20)
        json.dumps(S.clean(res))


if __name__ == "__main__":
    unittest.main()
