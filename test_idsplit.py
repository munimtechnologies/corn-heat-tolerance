# test_idsplit.py - unit tests for step 0.12.0 (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Needs numpy, estdep.py and wdecomp.py (fetched by fetch_deps_id.py).
# The synthetic panels are the dry run of the design: true heat sensitivity is the same
# in both windows everywhere, and half of the counties lose most of their heat variation
# in the late window. With classical measurement error in KDD those counties' own slopes
# shrink (a fall that is not adaptation), and the tertile and identification contrasts
# must show it; without measurement error they must not.
import math
import unittest

import numpy as np

import estdep as ED
import wdecomp as WD
import idsplit as ID

FALLER_CODES = {1, 5, 9, 13, 17, 21}     # county c even -> fips number 2c + 1


def make_rows(seed=3, states=("17", "20", "29"), per_state=12, err_sd=6.0, fall_sd=6.0):
    rng = np.random.default_rng(seed)
    rows = []
    for s in states:
        for c in range(per_state):
            f = "%s%03d" % (s, 2 * c + 1)
            faller = (c % 2) == 0
            a = rng.normal(0, 0.1)
            for yr in range(1960, 2020):
                sd = fall_sd if (faller and yr >= 1990) else 20.0
                x_true = 200.0 + rng.normal(0, sd)
                x_meas = x_true + (rng.normal(0, err_sd) if err_sd > 0 else 0.0)
                dd, P = {}, {}
                for season in ("MarAug", "AprSep"):
                    v = np.zeros(41)
                    v[0] = 3500 + rng.normal(0, 100)
                    v[9] = 2600 + rng.normal(0, 300)
                    v[10] = v[9] - 150 + rng.normal(0, 10)
                    v[29] = x_meas
                    v[30] = 0.7 * x_meas
                    dd[season] = v
                    P[season] = 450 + rng.normal(0, 90)
                logy = 4 + a + 0.015 * (yr - 1960) - 0.008 * x_true + rng.normal(0, 0.03)
                rows.append({"fips": f, "state": s, "year": yr, "logy": float(logy), "dd": dd, "P": P})
    return rows


def run_rows(rows):
    blocks = ED.county_blocks(rows, 29)
    units = [blocks[f] for f in sorted(blocks)]
    p, _d = WD.prep_sample(units, set(blocks))
    T = WD.terms(p)
    dec, _w, top = WD.decompose(T)
    tab = ID.county_table(p, T)
    a, ter, ident = ID.analyse(tab, top)
    fips = [units[int(u)]["fips"] for u in T["units"]]
    return {"blocks": blocks, "T": T, "dec": dec, "tab": tab, "a": a, "ter": ter,
            "ident": ident, "fips": fips, "ck": ID.checks(T, tab, dec, a)}


class TestSynthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.err = run_rows(make_rows(err_sd=6.0))
        cls.null = run_rows(make_rows(err_sd=0.0))

    def test_identities(self):
        """Own slopes identical to wdecomp's, FWL equal to the multiple regression, the
        equal-weight ratio equal to wdecomp's cell 7 (sizes gate G1)."""
        for case in (self.err, self.null):
            ck = case["ck"]
            self.assertLessEqual(ck["own_vs_wdecomp_max"], 1e-12)
            self.assertLessEqual(ck["fwl_max"], 1e-8)
            self.assertLessEqual(ck["R_all_vs_cell7_rel"], 1e-12)
            self.assertEqual(ck["dropped"], 0)
            self.assertEqual(ck["skipped"], 0)
            self.assertTrue(ck["finite"])
            self.assertEqual(case["a"]["n"], 36)
            self.assertEqual([g["n"] for g in case["a"]["tertiles"]], [12, 12, 12])
            self.assertTrue(case["a"]["denominators_negative"])

    def test_measurement_error_shows(self):
        a = self.err["a"]
        t1 = [f for f, t in zip(self.err["fips"], self.err["ter"]) if t == 0]
        self.assertTrue(all(int(f[2:]) in FALLER_CODES for f in t1))
        self.assertLess(a["tertiles"][0]["R"], a["tertiles"][2]["R"] - 0.2)
        self.assertGreaterEqual(a["ident"]["n"], 1)
        self.assertGreater(a["ident"]["R"], a["nonident"]["R"] + 0.1)
        self.assertGreater(a["rho"]["share_negative"], 0.5)

    def test_no_error_no_contrast(self):
        a = self.null["a"]
        self.assertLess(abs(a["tertiles"][0]["R"] - a["tertiles"][2]["R"]), 0.2)
        self.assertLess(abs(a["all"]["R"] - 1.0), 0.15)

    def test_bootstrap_small(self):
        bt = ID.bootstrap(self.err["blocks"], set(self.err["blocks"]), B=3, seed=1)
        self.assertEqual(bt["draws_ok"] + bt["failed"], 3)
        self.assertEqual(sum(bt["reading_counts"].values()), bt["draws_ok"])
        for key in ("T3_minus_T1", "R_ident", "R_prec_fixed"):
            self.assertIn(key, bt["p05_p95"])


class TestPieces(unittest.TestCase):
    def test_tertiles(self):
        lab = ID.tertiles(np.array([5, 4, 3, 2, 1, 0, 9, 8, 7, 6], dtype=float))
        self.assertEqual(lab.tolist(), [1, 1, 1, 0, 0, 0, 2, 2, 2, 2])

    def test_unit_stats_skip_and_fwl(self):
        rng = np.random.default_rng(7)
        W = rng.normal(size=(14, 4))
        y = W @ np.array([0.3, -0.8, 0.1, 0.05]) + rng.normal(0, 0.1, 14)
        units = np.array([0] * 10 + [1] * 4)
        st = ID.unit_stats(W, y, units)
        self.assertTrue(math.isfinite(st["b"][0]))
        self.assertTrue(math.isnan(st["b"][1]))
        self.assertEqual(st["n"].tolist(), [10.0, 4.0])
        self.assertLess(abs(st["b_fwl"][0] - st["b"][0]), 1e-10 * max(1.0, abs(st["b"][0])))
        self.assertGreater(st["S"][0], 0)
        self.assertGreater(st["s2"][0], 0)
        b_wd, skipped = WD.own_slopes(W, y, units)
        self.assertEqual(skipped, 1)
        self.assertEqual(b_wd[0], st["b"][0])

    def test_analyse_by_hand(self):
        tab = {"E": {"b": np.full(6, -2.0), "sd": np.array([1, 2, 3, 4, 5, 6], dtype=float),
                     "prec": np.ones(6)},
               "L": {"b": np.array([-1, -1, -2, -2, -3, -3], dtype=float),
                     "sd": np.array([1, 1, 1, 5, 5, 5], dtype=float), "prec": np.ones(6)},
               "rho": np.array([-2, -1, 0, 0.5, 1, 2], dtype=float)}
        top = np.array([False, False, False, True, True, True])
        a, ter, ident = ID.analyse(tab, top)
        self.assertEqual(ter.tolist(), [0, 0, 1, 1, 2, 2])
        self.assertEqual(ident.tolist(), [False, False, False, True, True, True])
        self.assertAlmostEqual(a["tertiles"][0]["R"], 0.5, places=12)
        self.assertAlmostEqual(a["tertiles"][1]["R"], 1.0, places=12)
        self.assertAlmostEqual(a["tertiles"][2]["R"], 1.5, places=12)
        self.assertAlmostEqual(a["ident"]["R"], 4.0 / 3.0, places=12)
        self.assertAlmostEqual(a["nonident"]["R"], 2.0 / 3.0, places=12)
        self.assertAlmostEqual(a["R_prec_fixed"], 1.0, places=12)
        self.assertAlmostEqual(a["all"]["R"], 1.0, places=12)
        self.assertTrue(a["denominators_negative"])
        self.assertEqual(ID.reading(a), "variance-linked")
        self.assertEqual(a["link_0110"]["top_share_ident"], 1.0)
        self.assertEqual(a["link_0110"]["rest_share_ident"], 0.0)
        self.assertAlmostEqual(a["link_0110"]["top_median_rho"], 1.0, places=12)
        self.assertAlmostEqual(a["link_0110"]["rest_median_rho"], -1.0, places=12)


class TestGrade(unittest.TestCase):
    def fake(self, t1=0.8, t3=1.2, ident=1.1, nonident=0.8, prec=1.05, dneg=True, own=0.0,
             dropped=0, RP=1.37, RM=0.90, ct1=0.9, ct3=1.0):
        def crop(a1, a3):
            a = {"tertiles": [{"R": a1}, {"R": 1.0}, {"R": a3}], "ident": {"R": ident},
                 "nonident": {"R": nonident}, "R_prec_fixed": prec, "denominators_negative": dneg}
            ck = {"own_vs_wdecomp_max": own, "fwl_max": 0.0, "R_all_vs_cell7_rel": 0.0,
                  "dropped": dropped, "skipped": 0, "finite": True, "R_P": RP, "R_M": RM}
            return {"checks": ck, "analysis": a}
        return {"soy": crop(t1, t3), "corn": crop(ct1, ct3)}

    def test_all_hold(self):
        g = ID.grade(self.fake())
        self.assertTrue(g["gates_passed"])
        self.assertEqual(g["predictions_held"], 5)
        self.assertEqual(g["reading"], "variance-linked")
        self.assertEqual(g["corn_reading_reported"], "variance-linked")

    def test_other_readings(self):
        g = ID.grade(self.fake(t1=1.3, t3=1.0, ident=0.9))
        self.assertEqual(g["reading"], "adaptation-compatible")
        self.assertEqual(g["predictions_held"], 3)
        self.assertFalse(g["IP1_holds_heat_variation_tertiles_soy"])
        self.assertTrue(g["IP2_holds_ident_above_nonident_soy"])
        self.assertFalse(g["IP3_holds_ident_rise_soy"])
        g = ID.grade(self.fake(t1=1.3, t3=1.0, ident=1.1))
        self.assertEqual(g["reading"], "mixed")
        g = ID.grade(self.fake(ident=None, prec=None))
        self.assertFalse(g["IP2_holds_ident_above_nonident_soy"])
        self.assertFalse(g["IP3_holds_ident_rise_soy"])
        self.assertFalse(g["IP4_holds_precision_rise_soy"])

    def test_gates(self):
        g = ID.grade(self.fake(own=1e-6))
        self.assertFalse(g["G1_identities_soy"])
        self.assertEqual(g["reading"], "gates failed: no reading")
        g = ID.grade(self.fake(dneg=False))
        self.assertFalse(g["G4_loss_denominators_corn"])
        self.assertFalse(g["gates_passed"])
        g = ID.grade(self.fake(RM=1.01))
        self.assertFalse(g["G3_soy_conflict_present"])
        g = ID.grade(self.fake(dropped=1))
        self.assertFalse(g["G2_same_counties_soy"])


if __name__ == "__main__":
    unittest.main()
