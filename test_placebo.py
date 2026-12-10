# test_placebo.py - unit tests for step 0.13.0 (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Needs numpy, estdep.py, wdecomp.py and idsplit.py (fetched by fetch_deps_pl.py).
# The synthetic panels are the dry run of the design. Half of the counties have large
# year-to-year heat variation (they are the "identifiable" group), half small. In the
# "step" world true heat sensitivity changes once, at 1990, in opposite directions for
# the two groups and is constant inside each window: the cross-window convergence must
# appear and the within-window placebos must not ("period change"). In the "geometric"
# world the two groups' sensitivities drift apart by the same factor every 15 years: the
# pattern must appear in both placebo windows with contrasts smaller than the cross-window
# one ("continuing").
import math
import unittest

import numpy as np

import estdep as ED
import idsplit as ID
import placebo as PL

HIGH_SD, LOW_SD = 20.0, 8.0
BOUNDARIES = (1975, 1990, 2005)


def slope_step(high, yr):
    if high:
        return -0.006 if yr < 1990 else -0.009
    return -0.010 if yr < 1990 else -0.006


def slope_geometric(high, yr, g=1.25):
    k = sum(1 for b in BOUNDARIES if yr >= b)
    return -0.006 * (g ** k) if high else -0.010 * (g ** -k)


def is_high(fips):
    return ((int(fips[2:]) - 1) // 2) % 2 == 0


def make_rows(slope, seed=5, states=("17", "20", "29"), per_state=12, drop=None):
    rng = np.random.default_rng(seed)
    rows = []
    for s in states:
        for c in range(per_state):
            f = "%s%03d" % (s, 2 * c + 1)
            high = (c % 2) == 0
            a = rng.normal(0, 0.1)
            for yr in range(1960, 2020):
                if drop and f == drop[0] and yr in drop[1]:
                    continue
                x = 200.0 + rng.normal(0, HIGH_SD if high else LOW_SD)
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
                # the slope acts on the deviation of heat from its mean, so a slope change inside a
                # window moves no level (the machinery, not level jumps, is what is dry-run here)
                logy = 4 + a + 0.015 * (yr - 1960) + slope(high, yr) * (x - 200.0) + rng.normal(0, 0.03)
                rows.append({"fips": f, "state": s, "year": yr, "logy": float(logy), "dd": dd, "P": P})
    return rows


def run_rows(rows):
    blocks = ED.county_blocks(rows, 29)
    units = [blocks[f] for f in sorted(blocks)]
    A = PL.analyse_units(units, set(blocks), check_full=True)
    A["blocks"] = blocks
    A["summary"] = PL.summary(A)
    A["fips"] = [units[int(u)]["fips"] for u in A["T"]["units"]]
    return A


class TestStepWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.A = run_rows(make_rows(slope_step))

    def test_full_span_identity(self):
        """pair_window on 1960-1989-2019 rebuilds prep_sample's sample exactly (gate G1)."""
        self.assertLessEqual(self.A["full_gap"], 1e-9)
        self.assertLessEqual(self.A["ck0"]["own_vs_wdecomp_max"], 1e-12)
        self.assertEqual(self.A["ck0"]["dropped"], 0)
        self.assertEqual(self.A["ck0"]["skipped"], 0)

    def test_groups_are_the_high_variation_counties(self):
        ident = {f for f, i in zip(self.A["fips"], self.A["ident30"]) if i}
        self.assertEqual(ident, {f for f in self.A["fips"] if is_high(f)})
        self.assertEqual(len(ident), 18)
        self.assertTrue(np.array_equal(self.A["identE"], self.A["ident30"]))
        self.assertTrue(np.array_equal(self.A["identL"], self.A["ident30"]))

    def test_cross_window_convergence(self):
        sm = self.A["summary"]
        self.assertTrue(self.A["cross"]["both"]["pattern"])
        self.assertGreater(sm["C30"], 0.5)                      # expected 1.5 - 0.6 = 0.9
        self.assertGreater(sm["C30_E_only"], 0.5)
        self.assertGreater(sm["C30_L_only"], 0.5)
        self.assertGreater(sm["C_bridge"], 0.5)                 # 1975-89 vs 1990-2004 straddles the step
        self.assertTrue(sm["pattern_bridge"])

    def test_placebos_show_no_convergence(self):
        sm = self.A["summary"]
        for w in ("E", "L"):
            self.assertLess(abs(sm["C_" + w]), 0.12)
            self.assertLess(abs(sm["R_all_" + w] - 1.0), 0.10)
            self.assertLess(abs(sm["R_ident_" + w] - 1.0), 0.12)
            self.assertLess(abs(sm["R_nonident_" + w] - 1.0), 0.12)
            sp = self.A["spans"][w]
            self.assertEqual(sp["n_ok"], 36)
            self.assertEqual(sp["units_kept"], 36)
            self.assertEqual([g["n"] for g in sp["tertiles"]], [12, 12, 12])
            self.assertTrue(sp["denominators_negative"])
            self.assertTrue(sp["finite"])
        self.assertIn(sm["reading"], ("period change", "mixed"))
        h = PL.holds(sm)
        self.assertTrue(h["PP1"])
        self.assertTrue(h["PP4"])

    def test_bootstrap_small(self):
        bt = PL.bootstrap(self.A["blocks"], set(self.A["blocks"]), B=3, seed=1)
        self.assertEqual(bt["draws_ok"] + bt["failed"], 3)
        self.assertEqual(sum(bt["reading_counts"].values()), bt["draws_ok"])
        for key in ("C30", "C_E", "C_L", "D_E", "D_L"):
            self.assertIn(key, bt["p05_p95"])
        self.assertIn("PP2", bt["share_holds"])


class TestGeometricWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.A = run_rows(make_rows(slope_geometric, seed=11))

    def test_pattern_in_every_window_and_smaller(self):
        sm = self.A["summary"]
        self.assertTrue(sm["pattern_E"])
        self.assertTrue(sm["pattern_L"])
        self.assertTrue(self.A["cross"]["both"]["pattern"])
        for w in ("E", "L"):                                    # expected 1.25 - 0.80 = 0.45
            self.assertLess(abs(sm["C_" + w] - 0.45), 0.15)
            self.assertLess(sm["C_" + w], sm["C30"])
        self.assertEqual(sm["reading"], "continuing")
        self.assertTrue(PL.holds(sm)["PP1"])
        self.assertFalse(PL.holds(sm)["PP2"])


class TestDroppedHalf(unittest.TestCase):
    def test_county_short_in_one_half_is_left_out_of_that_placebo(self):
        A = run_rows(make_rows(slope_step, drop=("17001", set(range(1960, 1971)))))
        i = A["fips"].index("17001")
        self.assertEqual(A["spans"]["E"]["units_kept"], 35)
        self.assertEqual(A["spans"]["E"]["n_ok"], 35)
        self.assertFalse(A["hs"]["E"]["ok"][i])
        self.assertTrue(math.isnan(A["hs"]["E"]["1"]["b"][i]))
        self.assertEqual(A["spans"]["L"]["n_ok"], 36)
        self.assertTrue(A["hs"]["L"]["ok"][i])
        self.assertEqual(A["ck0"]["dropped"], 0)              # 19 rows in 1960-1989 still give a 30-year slope
        self.assertLessEqual(A["full_gap"], 1e-9)


class TestPieces(unittest.TestCase):
    def test_group_pair(self):
        b1 = np.array([-2.0, -2.0, -2.0, -2.0])
        b2 = np.array([-3.0, -3.0, -1.0, -1.0])
        m = np.array([True, True, False, False])
        g = PL.group_pair(b1, b2, m, ~m)
        self.assertAlmostEqual(g["ident"]["R"], 1.5, places=12)
        self.assertAlmostEqual(g["nonident"]["R"], 0.5, places=12)
        self.assertAlmostEqual(g["contrast"], 1.0, places=12)
        self.assertTrue(g["pattern"])
        g = PL.group_pair(b1, b2, m, np.zeros(4, dtype=bool))
        self.assertIsNone(g["contrast"])
        self.assertFalse(g["pattern"])

    def test_reading(self):
        def sp(cE, pE, cL, pL):
            return {"E": {"contrast": cE, "pattern": pE}, "L": {"contrast": cL, "pattern": pL}}
        cross = {"both": {"contrast": 0.74}}
        self.assertEqual(PL.reading(sp(0.05, False, -0.1, False), cross), "period change")
        self.assertEqual(PL.reading(sp(0.3, True, 0.2, True), cross), "continuing")
        self.assertEqual(PL.reading(sp(0.8, True, 0.2, True), cross), "mechanical")
        self.assertEqual(PL.reading(sp(0.3, True, 0.2, False), cross), "mixed")
        self.assertEqual(PL.reading(sp(0.3, False, 0.2, True), cross), "mixed")
        self.assertEqual(PL.reading(sp(None, False, 0.2, False), cross), "undefined")

    def test_holds(self):
        sm = {"C30": 0.7, "C_E": 0.1, "C_L": 0.2, "pattern_E": True, "pattern_L": False,
              "D_E": -0.1, "D_L": -0.2, "C30_E_only": 0.5, "C30_L_only": 0.6}
        h = PL.holds(sm)
        self.assertEqual([h[k] for k in ("PP1", "PP2", "PP3", "PP4")], [True, True, True, True])
        sm.update({"pattern_L": True, "D_L": 0.0, "C30_L_only": None})
        h = PL.holds(sm)
        self.assertEqual([h[k] for k in ("PP1", "PP2", "PP3", "PP4")], [True, False, False, False])


class TestGrade(unittest.TestCase):
    def fake(self, C30=0.74, CE=0.05, CL=-0.1, pE=False, pL=False, DE=-0.1, DL=-0.2, CEo=0.6, CLo=0.5,
             cpE=False, cpL=True, gap=0.0, pub=0.0, ming=150, finite=True, dneg=True, RP=1.37, RM=0.9,
             pat30=True, reading="period change"):
        def crop(pE_, pL_):
            sm = {"C30": C30, "C30_E_only": CEo, "C30_L_only": CLo, "C_E": CE, "C_L": CL, "C_bridge": 0.3,
                  "pattern_E": pE_, "pattern_L": pL_, "pattern_bridge": True, "D30": -0.3, "D_E": DE,
                  "D_L": DL, "reading": reading}
            ck = {"own_vs_wdecomp_max": 0.0, "fwl_max": 0.0, "full_span_gap": gap, "vs_published_0120_rel": {},
                  "vs_published_max_rel": pub, "dropped": 0, "skipped": 0, "min_group_n": ming,
                  "finite": finite, "denominators_negative": dneg, "R_P": RP, "R_M": RM, "pattern30": pat30}
            return {"checks": ck, "summary": sm}
        return {"soy": crop(pE, pL), "corn": crop(cpE, cpL)}

    def test_all_hold(self):
        g = PL.grade(self.fake())
        self.assertTrue(g["gates_passed"])
        self.assertEqual(g["predictions_held"], 5)
        self.assertEqual(g["reading"], "period change")
        self.assertEqual(g["corn_reading_reported"], "period change")

    def test_failures(self):
        g = PL.grade(self.fake(CE=0.8, pE=True, pL=True, DE=0.1, CEo=-0.1, cpE=True, cpL=True, reading="mechanical"))
        self.assertTrue(g["gates_passed"])
        self.assertEqual(g["predictions_held"], 0)
        self.assertEqual(g["reading"], "mechanical")
        g = PL.grade(self.fake(CE=None))
        self.assertFalse(g["PP1_holds_placebo_contrasts_smaller_soy"])
        self.assertEqual(g["predictions_held"], 4)

    def test_gates(self):
        g = PL.grade(self.fake(gap=1e-6))
        self.assertFalse(g["G1_reproduces_0120_soy"])
        self.assertEqual(g["reading"], "gates failed: no reading")
        g = PL.grade(self.fake(pub=1e-3))
        self.assertFalse(g["G1_reproduces_0120_corn"])
        g = PL.grade(self.fake(gap=None))
        self.assertFalse(g["G1_reproduces_0120_soy"])
        g = PL.grade(self.fake(ming=50))
        self.assertFalse(g["G2_group_sizes_soy"])
        g = PL.grade(self.fake(dneg=False))
        self.assertFalse(g["G4_loss_denominators_corn"])
        g = PL.grade(self.fake(pat30=False))
        self.assertFalse(g["G3_soy_pattern_present"])
        g = PL.grade(self.fake(RM=1.01))
        self.assertFalse(g["G3_soy_pattern_present"])
        self.assertFalse(g["gates_passed"])


if __name__ == "__main__":
    unittest.main()
