# test_estdep.py - unit tests for step 0.10.0 (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Needs numpy and the published modules fetched by fetch_deps_ed.py
# (cornheat_model, run_cornheat, rcx), which the corner tests compare against.
import math
import unittest

import numpy as np

import estdep as ED


def make_rows(seed=1, states=("17", "19"), per_state=5, gaps=None):
    """Synthetic rows in the soyheat.load_panels format (years 1955-2022, so the
    1960-2019 filter is exercised). Corn-like truth: KDD>29 costs 0.006 log points
    per degree day before 1990 and 0.008 after."""
    rng = np.random.default_rng(seed)
    gaps = gaps or {}
    rows = []
    for s in states:
        for c in range(per_state):
            f = "%s%03d" % (s, 2 * c + 1)
            a = rng.normal(0, 0.1)
            for yr in range(1955, 2023):
                if yr in gaps.get(f, ()):
                    continue
                dd, P = {}, {}
                for season in ("MarAug", "AprSep"):
                    v = np.zeros(41)
                    v[0] = 3500 + rng.normal(0, 100)
                    v[9] = 2600 + rng.normal(0, 120)
                    v[10] = v[9] - 150 + rng.normal(0, 10)
                    v[29] = max(1.0, 40 + rng.normal(0, 20))
                    v[30] = v[29] * 0.7 + abs(rng.normal(0, 3))
                    dd[season] = v
                    P[season] = 450 + rng.normal(0, 90)
                b = -0.006 if yr < 1990 else -0.008
                kd = dd["MarAug"][29]
                logy = (4 + a + 0.015 * (yr - 1960) + b * kd
                        + 0.0002 * (dd["MarAug"][10] - kd) + rng.normal(0, 0.05))
                rows.append({"fips": f, "state": s, "year": yr, "logy": float(logy), "dd": dd, "P": P})
    return rows


GAPS = {"17001": set(range(1955, 1976))}     # 14 years in 1960-1989: out of E and of the balanced set


class TestAlgebra(unittest.TestCase):
    def test_shapley_efficiency_and_additivity(self):
        rng = np.random.default_rng(3)
        vals = {m: float(rng.normal()) for m in range(1 << ED.K)}
        phi = ED.shapley(vals)
        self.assertAlmostEqual(sum(phi), vals[ED.FULL] - vals[0], places=12)
        c = [0.5, -0.2, 0.0, 1.5, -0.7, 0.3]
        add = {m: 2.0 + sum(c[j] for j in range(ED.K) if (m >> j) & 1) for m in range(1 << ED.K)}
        for j, x in enumerate(ED.shapley(add)):
            self.assertAlmostEqual(x, c[j], places=12)
        # a pure interaction (only when both 0 and 1 are on) is split equally
        inter = {m: 1.0 if (m & 3) == 3 else 0.0 for m in range(1 << ED.K)}
        phi = ED.shapley(inter)
        self.assertAlmostEqual(phi[0], 0.5, places=12)
        self.assertAlmostEqual(phi[1], 0.5, places=12)
        self.assertAlmostEqual(phi[2], 0.0, places=12)

    def test_spec_corners(self):
        a, b = ED.spec_of(0), ED.spec_of(ED.FULL)
        self.assertEqual(a, {"detrend": "sq", "std": "no", "agg": "pooled", "weather": "project",
                             "season": "MarAug", "sample": "unbal"})
        self.assertEqual(b, {"detrend": "lin", "std": "yes", "agg": "mean", "weather": "paper",
                             "season": "AprSep", "sample": "bal"})

    def test_keep_mask(self):
        blocks = ED.county_blocks(make_rows(gaps=GAPS), 29)
        blk = blocks["17001"]
        self.assertEqual(int(blk["year"].min()), 1976)
        self.assertEqual(int(blk["year"].max()), 2019)
        m = ED.keep_mask(blk, "unbal", set())
        self.assertEqual(int(m.sum()), 30)                       # only 1990-2019 (14 < 20 in E)
        self.assertTrue(np.all(blk["year"][m] >= 1990))
        self.assertEqual(int(ED.keep_mask(blk, "bal", set()).sum()), 0)
        self.assertEqual(int(ED.keep_mask(blocks["17003"], "unbal", set()).sum()), 60)
        self.assertEqual(int(ED.keep_mask(blocks["17003"], "bal", {"17003"}).sum()), 60)

    def test_detrend_lin_vs_polyfit(self):
        blocks = ED.county_blocks(make_rows(), 29)
        units = [blocks[f] for f in sorted(blocks)]
        d = ED.assemble(units, "unbal", "MarAug", "project", set())
        y, W = ED.detrend_lin(d)
        for u in (0, 3):
            m = d["unit"] == u
            t = d["year"][m]
            for v, got in ((d["y"][m], y[m]), (d["W"][m][:, 1], W[m][:, 1])):
                p = np.polyfit(t, v, 1)
                np.testing.assert_allclose(got, v - np.polyval(p, t), atol=1e-8)

    def test_estimate_exact_slope(self):
        # y = -0.01 KDD + 0.002 GDD exactly: every estimator returns -0.01 in both windows
        rng = np.random.default_rng(5)
        n = 60
        year = np.arange(1960, 2020, dtype=float)
        W = np.column_stack([rng.normal(2500, 100, n), rng.normal(40, 15, n)])
        y = -0.01 * W[:, 1] + 0.002 * W[:, 0]
        d = {"unit": np.zeros(n, dtype=np.int64), "state": np.array(["17"] * n), "year": year,
             "era": (year > 1989).astype(np.int64), "y": y, "W": W}
        for detrend in ("lin", "sq"):
            p = ED.prep(d, detrend)
            for std in ("no", "yes"):
                for agg in ("pooled", "mean"):
                    est = ED.estimate(p, std, agg)
                    scale = p["scale"][0] if std == "yes" else 1.0
                    for lab in ("E", "L"):
                        self.assertAlmostEqual(est[lab]["b"] * scale, -0.01, places=8)

    def test_decompose_and_split(self):
        cells = {m: {"R": 1.4 - 0.6 * ((m >> 2) & 1) - 0.05 * (m & 1)} for m in range(1 << ED.K)}
        dec = ED.decompose(cells)
        self.assertEqual(dec["top"], "agg")
        self.assertAlmostEqual(dec["shapley"]["agg"], -0.6, places=12)
        self.assertAlmostEqual(dec["total"], -0.65, places=12)
        self.assertEqual(dec["sign_split"]["agg"], {"A_side_rise": 1.0, "B_side_fall": 1.0})
        self.assertEqual(dec["sign_split"]["season"], {"A_side_rise": 0.5, "B_side_fall": 0.5})
        self.assertAlmostEqual(dec["from_A"]["agg"], -0.6, places=12)
        self.assertAlmostEqual(dec["to_B"]["detrend"], -0.05, places=12)

    def test_pct(self):
        self.assertEqual(ED.pct([3, 1, 2], 0.5), 2)
        self.assertAlmostEqual(ED.pct([0, 10], 0.05), 0.5)
        self.assertIsNone(ED.pct([], 0.5))


class TestCorners(unittest.TestCase):
    """Corner A must equal cornheat_model.fit and corner B rcx's log pipeline."""

    @classmethod
    def setUpClass(cls):
        import cornheat_model as M
        import rcx as X
        import run_cornheat as R
        cls.rows = make_rows(gaps=GAPS)
        cls.ref_A, cls.ref_B, cls.bal = ED.anchors(cls.rows, 29, M, R, X)
        blocks = ED.county_blocks(cls.rows, 29)
        cls.blocks = blocks
        cls.cells = ED.all_cells([blocks[f] for f in sorted(blocks)], cls.bal)

    def test_balanced_set(self):
        self.assertNotIn("17001", self.bal)
        self.assertEqual(len(self.bal), 9)

    def test_corner_A(self):
        c = self.cells[0]
        self.assertLess(ED.rel(c["E"]["b"], self.ref_A[0]), ED.RUN_TOL)
        self.assertLess(ED.rel(c["L"]["b"], self.ref_A[1]), ED.RUN_TOL)
        self.assertEqual(c["E"]["units"], 9)
        self.assertEqual(c["L"]["units"], 10)
        self.assertLess(abs(c["R"] - 0.008 / 0.006), 0.15)

    def test_corner_B(self):
        c = self.cells[ED.FULL]
        self.assertLess(ED.rel(c["E"]["b"], self.ref_B[0]), ED.RUN_TOL)
        self.assertLess(ED.rel(c["L"]["b"], self.ref_B[1]), ED.RUN_TOL)
        self.assertEqual(c["E"]["units"], 9)
        self.assertEqual(c["E"]["skipped"], 0)

    def test_all_cells_defined(self):
        self.assertEqual(len(self.cells), 64)
        for c in self.cells.values():
            self.assertTrue(c["R"] is not None and math.isfinite(c["R"]))

    def test_bootstrap_small(self):
        bt = ED.bootstrap(self.blocks, self.bal, B=3, seed=1)
        self.assertEqual(bt["draws_ok"] + bt["failed"], 3)
        self.assertIn("shapley_agg", bt["p05_p95"])
        self.assertEqual(sum(bt["top_counts"].values()), bt["draws_ok"])


class TestGrade(unittest.TestCase):
    def fake(self, gap=0.0, boot_ok=200):
        cells = {m: {"R": 1.4 - 0.6 * ((m >> 2) & 1) - 0.05 * (m & 1)} for m in range(1 << ED.K)}
        dec = ED.decompose(cells)
        iv = {"shapley_" + s: [-0.1, 0.1] for s in ED.SWITCHES}
        iv["shapley_agg"] = [-0.7, -0.5]
        crop = {"anchors": {"A_rel_gap": gap, "B_rel_gap": 0.0}, "decomposition": dec,
                "bootstrap": {"B": 200, "draws_ok": boot_ok, "p05_p95": iv}}
        return {"soy": crop, "corn": dict(crop)}

    def test_reading_decisive(self):
        g = ED.grade(self.fake())
        self.assertTrue(g["gates_passed"])
        self.assertEqual(g["predictions_held"], 5)
        self.assertEqual(g["reading"], "decisive: agg")
        self.assertEqual(g["switches_excluding_zero"], ["agg"])

    def test_gates_fail_no_reading(self):
        g = ED.grade(self.fake(gap=1e-3))
        self.assertFalse(g["gates_passed"])
        self.assertEqual(g["reading"], "gates failed: no reading")
        self.assertEqual(g["predictions_held"], 5)

    def test_bootstrap_incomplete(self):
        g = ED.grade(self.fake(boot_ok=100))
        self.assertEqual(g["reading"], "unresolved: bootstrap incomplete")


if __name__ == "__main__":
    unittest.main()
