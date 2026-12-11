# test_shape.py - unit tests for step 0.14.0 (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Needs numpy, estdep.py, wdecomp.py, idsplit.py and placebo.py (fetched by fetch_deps_sh.py).
# The synthetic panels are the dry run of the design. Every county gets three extreme years
# (1983 and 1988 in H2, 2012 in H4: KDD 300 degree days above normal).
#   "saturation" world: one response for all years, log yield = -0.008 d + 8e-6 d^2
#     (d = KDD - 200), which flattens at high KDD. The linear half slopes zigzag (H2 and H4
#     look flatter); dropping each county's two hottest years per half, or evaluating a
#     quadratic at a common point, must remove the zigzag ("shape").
#   "sensitivity" world: a linear response whose slope really alternates (-0.009 in H1 and
#     H3, -0.006 in H2 and H4). Both arms must leave the zigzag where it is.
import math
import unittest

import numpy as np

import estdep as ED
import idsplit as ID
import placebo as PL
import shape as SH

HIGH_SD, LOW_SD = 20.0, 8.0
EXTREME = {1983: 300.0, 1988: 300.0, 2012: 300.0}


def f_saturation(yr, dev):
    return -0.008 * dev + 8e-6 * dev * dev


def f_sensitivity(yr, dev):
    low = (1975 <= yr <= 1989) or (yr >= 2005)
    return (-0.006 if low else -0.009) * dev


def make_rows(world, seed, states=("17", "20", "29"), per_state=20, noise=0.02):
    rng = np.random.default_rng(seed)
    rows = []
    for s in states:
        for c in range(per_state):
            f = "%s%03d" % (s, 2 * c + 1)
            high = (c % 2) == 0
            a = rng.normal(0, 0.1)
            for yr in range(1960, 2020):
                dev = rng.normal(0, HIGH_SD if high else LOW_SD) + EXTREME.get(yr, 0.0)
                x = 200.0 + dev
                dd, P = {}, {}
                for season in ("MarAug", "AprSep"):
                    v = np.zeros(41)
                    v[0] = 3500 + rng.normal(0, 100)
                    v[9] = 2600 + rng.normal(0, 300)
                    v[10] = v[9] - 150 + rng.normal(0, 10)
                    v[29] = x
                    v[30] = 0.7 * x
                    dd[season] = v
                    P[season] = 450 + rng.normal(0, 90)
                logy = 4 + a + 0.015 * (yr - 1960) + world(yr, dev) + rng.normal(0, noise)
                rows.append({"fips": f, "state": s, "year": yr, "logy": float(logy), "dd": dd, "P": P})
    return rows


def build(world, seed):
    blocks = ED.county_blocks(make_rows(world, seed), 29)
    units = [blocks[f] for f in sorted(blocks)]
    bal = set(blocks)
    S = SH.analyse_shape(units, bal)
    sm, paths = SH.summarise(S)
    return {"blocks": blocks, "units": units, "bal": bal, "S": S, "sm": sm, "paths": paths}


class TestSaturationWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = build(f_saturation, 7)

    def test_base_arm_is_placebo(self):
        """Base-arm half slopes equal placebo.py's on the same sample (gate G1)."""
        R = self.R
        A = PL.analyse_units(R["units"], R["bal"], check_full=False)
        gap, same = SH.identity_vs_placebo(R["S"], A)
        self.assertLessEqual(gap, 1e-12)
        self.assertTrue(same)

    def test_common_set(self):
        for w in SH.WINDOWS:
            self.assertEqual(int(self.R["S"]["common"][w].sum()), 60)
            self.assertEqual(self.R["sm"]["n_lost_from_base"][w], 0)
            self.assertEqual(self.R["sm"]["group_n"][w]["all"], 60)

    def test_dropped_years_are_the_extremes(self):
        S = self.R["S"]
        yE = S["arms"]["E"]["drop"]["dropped_years"]
        yL = S["arms"]["L"]["drop"]["dropped_years"]
        self.assertEqual(len(yE), 240)
        self.assertEqual(len(yL), 240)
        cE = SH.dropped_counts(yE, PL.SPANS["E"])
        cL = SH.dropped_counts(yL, PL.SPANS["L"])
        self.assertEqual(cE[1][:2], [[1983, 60], [1988, 60]])
        self.assertEqual(dict((y, n) for y, n in cL[1])[2012], 60)

    def test_zigzag_is_removed_by_both_arms(self):
        sm = self.R["sm"]
        self.assertGreater(sm["Z_base"], 0.06)                   # about 0.17 expected
        self.assertLess(sm["Z_drop"], sm["Z_base"] - 0.05)       # about 0 expected
        self.assertLess(sm["Z_quad"], sm["Z_base"] - 0.05)       # about 0 expected
        self.assertLess(abs(sm["Z_drop"]), 0.06)
        self.assertLess(abs(sm["Z_quad"]), 0.06)
        h = SH.holds(sm)
        self.assertTrue(h["SP1"])
        self.assertTrue(h["SP2"])

    def test_curvature_recovered(self):
        sm = self.R["sm"]
        c = sm["curv_halves"]
        self.assertGreater(c[1], 0.0005)                         # true value 0.0008
        self.assertLess(c[1], 0.0011)
        self.assertGreater(sm["curv_mean"], 0.0)
        self.assertTrue(SH.holds(sm)["SP4"])

    def test_spike_from_shape_alone(self):
        """A flattening response alone makes H3 / H2 look like a rise; the arms remove it."""
        sm = self.R["sm"]
        for key in ("S_base", "S_drop", "S_quad"):
            self.assertIsNotNone(sm[key])
            self.assertTrue(math.isfinite(sm[key]))
        self.assertGreater(sm["S_base"], 1.15)
        self.assertLess(abs(sm["S_drop"] - 1.0), 0.10)

    def test_descriptives(self):
        S = self.R["S"]
        hot = SH.hottest_years(S["d"], S["uref"])
        self.assertEqual(sorted(r["year"] for r in hot["H2"]), [1983, 1988])
        self.assertEqual(hot["H4"][0]["year"], 2012)
        paths = self.R["paths"]["mean"]
        for arm in SH.ARMS:
            self.assertTrue(all(v < 0 for v in paths[arm]["all"]))


class TestSensitivityWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = build(f_sensitivity, 11)

    def test_zigzag_survives_both_arms(self):
        sm = self.R["sm"]
        self.assertGreater(sm["Z_base"], 0.15)                   # (0.018 - 0.012) / 0.030 = 0.2
        self.assertLess(sm["Z_base"], 0.25)
        self.assertLess(abs(sm["Z_drop"] - sm["Z_base"]), 0.05)
        self.assertLess(abs(sm["Z_quad"] - sm["Z_base"]), 0.06)
        self.assertLess(abs(sm["curv_halves"][1]), 0.0003)       # no curvature in this world

    def test_bootstrap_small(self):
        R = self.R
        bt = SH.bootstrap(R["blocks"], R["bal"], B=2, seed=1)
        self.assertEqual(bt["draws_ok"] + bt["failed"], 2)
        for key in SH.BOOT_KEYS:
            self.assertIn(key, bt["p05_p95"])
        if bt["draws_ok"]:
            self.assertIn("SP1", bt["share_holds"])


class TestPieces(unittest.TestCase):
    def test_drop_top(self):
        years = np.arange(1960, 1991).astype(float)
        W = np.zeros((len(years), 4))
        for yr, v in ((1965, 9.0), (1970, 8.0), (1971, 8.0), (1980, 7.0), (1988, 10.0), (1990, 50.0)):
            W[int(yr - 1960), 1] = v
        d = {"unit": np.zeros(len(years), dtype=np.int64), "state": np.array(["17"] * len(years)),
             "year": years, "y": np.zeros(len(years)), "W": W}
        out, dropped = SH.drop_top(d, (1960, 1974, 1989))
        self.assertEqual([int(v) for v in dropped], [1965, 1970, 1980, 1988])
        self.assertEqual(len(out["y"]), len(years) - 4)
        self.assertIn(1990.0, out["year"].tolist())
        self.assertIn(1971.0, out["year"].tolist())
        self.assertEqual(out["W"].shape, (len(years) - 4, 4))

    def test_add_square(self):
        W = np.array([[1.0, 10.0, 2.0, 4.0], [2.0, 30.0, 3.0, 9.0]])
        d = {"unit": np.array([0, 0]), "state": np.array(["17", "17"]), "year": np.array([1960.0, 1961.0]),
             "y": np.zeros(2), "W": W}
        out = SH.add_square(d)
        self.assertEqual(out["W"].shape, (2, 5))
        self.assertAlmostEqual(out["W"][0, 4], 1.0, places=12)
        self.assertAlmostEqual(out["W"][1, 4], 9.0, places=12)
        self.assertTrue(np.array_equal(out["W"][:, :4], W))

    def test_county_mean_kdd(self):
        W = np.zeros((6, 4))
        W[:, 1] = [1.0, 3.0, 5.0, 2.0, 4.0, 6.0]
        d = {"unit": np.array([0, 0, 1, 2, 2, 2]), "W": W}
        m = SH.county_mean_kdd(d, [2, 0])
        self.assertAlmostEqual(m[0], 4.0, places=12)
        self.assertAlmostEqual(m[1], 2.0, places=12)

    def test_unit_betas_match_idsplit(self):
        rng = np.random.default_rng(3)
        units = np.array([0] * 10 + [1] * 12 + [2] * 5 + [3] * 13)
        W = rng.normal(size=(len(units), 4))
        y = rng.normal(size=len(units))
        ub = SH.unit_betas(W, y, units)
        st = ID.unit_stats(W, y, units)
        np.testing.assert_array_equal(ub["beta"][:, ED.KDD], st["b"])
        self.assertTrue(np.all(np.isnan(ub["beta"][2])))
        self.assertTrue(np.all(np.isfinite(ub["beta"][[0, 1, 3]])))

    def test_zig(self):
        self.assertAlmostEqual(SH.zig([-1.0, -0.5, -1.0, -0.5]), 1.0 / 3.0, places=12)
        self.assertAlmostEqual(SH.zig([-1.0, -1.0, -1.0, -1.0]), 0.0, places=12)
        self.assertIsNone(SH.zig([-1.0, None, -1.0, -1.0]))
        self.assertIsNone(SH.zig([1.0, -1.0, 1.0, -1.0]))

    def test_reading(self):
        def bt(d, q, ok=200):
            return {"B": 200, "draws_ok": ok, "p05_p95": {"dZ_drop": d, "dZ_quad": q}}
        self.assertEqual(SH.reading(bt([-0.2, -0.01], [-0.3, -0.02])), "shape")
        self.assertEqual(SH.reading(bt([-0.2, -0.01], [-0.1, 0.05])), "mixed")
        self.assertEqual(SH.reading(bt([-0.1, 0.02], [-0.3, -0.02])), "mixed")
        self.assertEqual(SH.reading(bt([-0.1, 0.02], [0.01, 0.2])), "sensitivity")
        self.assertEqual(SH.reading(bt([-0.2, -0.01], [-0.3, -0.02], ok=100)), "unresolved: bootstrap incomplete")
        self.assertEqual(SH.reading(None), "unresolved: bootstrap incomplete")


class TestGrade(unittest.TestCase):
    SHAPE_BT = {"B": 200, "draws_ok": 200, "p05_p95": {"dZ_drop": [-0.2, -0.05], "dZ_quad": [-0.2, -0.04]}}

    def fake(self, Zb=0.18, Zd=0.05, Zq=0.06, Sd=1.5, Sq=1.4, cs=0.001, cc=0.0005, gap=0.0, same=True,
             pub=0.0, nm=True, ming=300, finite=True, dneg=True, bt=None):
        def crop(curv):
            sm = {"Z_base": Zb, "Z_drop": Zd, "Z_quad": Zq, "S_base": 1.9, "S_drop": Sd, "S_quad": Sq,
                  "curv_mean": curv}
            ck = {"base_vs_placebo_max": gap, "ident_same": same, "vs_published_max_rel": pub,
                  "n_ok_match": nm, "min_group_n": ming, "finite": finite, "denominators_negative": dneg}
            out = {"checks": ck, "summary": sm}
            if bt is not None:
                out["bootstrap"] = bt
            return out
        return {"soy": crop(cs), "corn": crop(cc)}

    def test_all_hold(self):
        g = SH.grade(self.fake(bt=self.SHAPE_BT))
        self.assertTrue(g["gates_passed"])
        self.assertEqual(g["predictions_held"], 5)
        self.assertEqual(g["reading"], "shape")
        self.assertEqual(g["corn_reading_reported"], "shape")
        g = SH.grade(self.fake())
        self.assertEqual(g["reading"], "unresolved: bootstrap incomplete")

    def test_failures(self):
        g = SH.grade(self.fake(Zd=0.2, Zq=None, Sd=0.9, cs=-0.001, cc=None))
        self.assertTrue(g["gates_passed"])
        self.assertEqual(g["predictions_held"], 0)
        g = SH.grade(self.fake(Sq=None))
        self.assertFalse(g["SP3_holds_ident_spike_survives_soy"])
        self.assertEqual(g["predictions_held"], 4)

    def test_gates(self):
        for kw, key in (({"gap": 1e-6}, "G1_reproduces_0130_soy"), ({"pub": 1e-3}, "G1_reproduces_0130_corn"),
                        ({"same": False}, "G1_reproduces_0130_soy"), ({"nm": False}, "G1_reproduces_0130_soy"),
                        ({"ming": 50}, "G2_group_sizes_soy"), ({"finite": False}, "G2_group_sizes_corn"),
                        ({"dneg": False}, "G4_loss_denominators_corn"), ({"Zb": -0.1}, "G3_soy_zigzag_present")):
            g = SH.grade(self.fake(bt=self.SHAPE_BT, **kw))
            self.assertFalse(g[key], kw)
            self.assertFalse(g["gates_passed"], kw)
            self.assertEqual(g["reading"], "gates failed: no reading")


if __name__ == "__main__":
    unittest.main()
