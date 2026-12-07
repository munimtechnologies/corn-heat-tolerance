# test_wdecomp.py - unit tests for step 0.11.0 (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
#
# Needs numpy and estdep.py (fetched by fetch_deps_wd.py). The reconstruction test is
# the structure-only dry run that sizes gate G1: on synthetic data with the full
# four-column weather set, cells 0 and 7 must match estdep.estimate to 1e-8 relative;
# the gate in PREREG-WDECOMP.md is a hundred times looser (1e-6).
import math
import unittest

import numpy as np

import estdep as ED
import wdecomp as WD


def make_rows(seed=1, states=("17", "20"), per_state=8, heavy_every=4, gaps=None):
    """Synthetic rows in the soyheat.load_panels format, 1955-2022. Every fourth county
    is 'heavy' (KDD swings four times as much) and its heat sensitivity RISES from
    -0.005 to -0.009 between the windows; the others FALL from -0.009 to -0.005. A
    variance-weighted mean therefore rises while an equal-weighted mean falls."""
    rng = np.random.default_rng(seed)
    gaps = gaps or {}
    rows = []
    for s in states:
        for c in range(per_state):
            f = "%s%03d" % (s, 2 * c + 1)
            heavy = (c % heavy_every) == 0
            sd = 32.0 if heavy else 8.0
            bE, bL = (-0.005, -0.009) if heavy else (-0.009, -0.005)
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
                    v[29] = max(1.0, 60 + rng.normal(0, sd))
                    v[30] = v[29] * 0.7 + abs(rng.normal(0, 3))
                    dd[season] = v
                    P[season] = 450 + rng.normal(0, 90)
                b = bE if yr < 1990 else bL
                kd = dd["MarAug"][29]
                logy = (4 + a + 0.015 * (yr - 1960) + b * kd
                        + 0.0002 * (dd["MarAug"][10] - kd) + rng.normal(0, 0.03))
                rows.append({"fips": f, "state": s, "year": yr, "logy": float(logy), "dd": dd, "P": P})
    return rows


class TestAlgebra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = make_rows()
        blocks = ED.county_blocks(cls.rows, 29)
        cls.blocks = blocks
        cls.bal = set(blocks)
        cls.units = [blocks[f] for f in sorted(blocks)]
        cls.p, cls.d = WD.prep_sample(cls.units, cls.bal)
        cls.T = WD.terms(cls.p)
        cls.dec, cls.wbar, cls.top = WD.decompose(cls.T)

    def test_spec_of(self):
        self.assertEqual(WD.spec_of(0), {"nuis": 0, "shift": 0, "eq": 0})
        self.assertEqual(WD.spec_of(WD.FULL), {"nuis": 1, "shift": 1, "eq": 1})
        self.assertEqual(WD.spec_of(3), {"nuis": 1, "shift": 1, "eq": 0})

    def test_residualise_orthogonal(self):
        idx = np.flatnonzero(self.p["era"] == 0)
        W = self.p["W"][idx]
        xt = WD.residualise_kdd(W)
        Z = np.delete(W, ED.KDD, axis=1)
        np.testing.assert_allclose(Z.T @ xt, np.zeros(Z.shape[1]), atol=1e-6 * np.abs(W).sum())
        self.assertEqual(len(xt), len(idx))

    def test_reconstruction_full_regressors(self):
        """Cell 0 is the pooled OLS and cell 7 the mean of own slopes, to 1e-8 (sizes G1)."""
        est_pool = ED.estimate(self.p, "no", "pooled")
        est_mean = ED.estimate(self.p, "no", "mean")
        c0, c7 = self.dec["cells"][0], self.dec["cells"][WD.FULL]
        for lab, key in (("E", "bE"), ("L", "bL")):
            self.assertLess(ED.rel(c0[key], est_pool[lab]["b"]), 1e-8)
            self.assertLess(ED.rel(c7[key], est_mean[lab]["b"]), 1e-8)
            self.assertLess(ED.rel(self.T[lab]["recon_all"], self.T[lab]["b_pool"]), 1e-8)
        self.assertEqual(self.T["dropped"], 0)
        self.assertEqual(self.T["E"]["skipped"], 0)
        self.assertEqual(self.T["n"], 16)
        self.assertEqual(est_mean["E"]["units"], 16)

    def test_weights_sum_to_one(self):
        for lab in ("E", "L"):
            self.assertAlmostEqual(float(self.T[lab]["w"].sum()), 1.0, places=12)
            self.assertTrue(np.all(self.T[lab]["w"] > 0))

    def test_telescoping(self):
        dec = self.dec
        self.assertAlmostEqual(sum(dec["shapley"].values()), dec["total"], places=12)
        self.assertAlmostEqual(sum(dec["path"].values()), dec["total"], places=12)
        self.assertAlmostEqual(dec["R_own_variance_weighted"], dec["cells"][1]["R"], places=12)
        self.assertAlmostEqual(dec["R_own_E_weights"], dec["cells"][3]["R"], places=12)
        # eq makes shift moot: cells 4 and 6, 5 and 7 coincide
        self.assertAlmostEqual(dec["cells"][4]["R"], dec["cells"][6]["R"], places=12)
        self.assertAlmostEqual(dec["cells"][5]["R"], dec["cells"][7]["R"], places=12)

    def test_simpson_synthetic(self):
        dec = self.dec
        self.assertGreater(dec["R_P"], 1.0)
        self.assertLess(dec["R_M"], 1.0)
        self.assertTrue(WD.reading(dec).startswith("weighting"))
        self.assertGreater(dec["groups"]["top"]["R"], 1.0)
        self.assertLess(dec["groups"]["rest"]["R"], 1.0)
        self.assertEqual(dec["groups"]["top"]["n"], 4)
        self.assertEqual(dec["groups"]["rest"]["n"], 12)
        self.assertGreater(dec["groups"]["top"]["weight_share_L"], 0.6)
        # the heavy counties are 17001, 17009, 20001, 20009
        heavy = {self.units[int(u)]["fips"] for u, t in zip(self.T["units"], self.top) if t}
        self.assertEqual(heavy, {"17001", "17009", "20001", "20009"})

    def test_state_ranking(self):
        states = [self.units[int(u)]["state"] for u in self.T["units"]]
        rk = WD.state_ranking(self.wbar, states, min_n=8)
        self.assertEqual(len(rk), 2)
        self.assertGreaterEqual(rk[0]["mean_w"], rk[1]["mean_w"])
        self.assertEqual({r["state"] for r in rk}, {"IL", "KS"})
        self.assertEqual(sum(r["n"] for r in rk), 16)
        self.assertAlmostEqual(sum(r["weight_share"] for r in rk), 1.0, places=12)
        self.assertEqual(WD.state_ranking(self.wbar, states, min_n=9), [])

    def test_terms_drops_one_window_units(self):
        """A county with rows only in the late window is dropped and counted."""
        rows = make_rows(gaps={"17003": set(range(1955, 1990))})
        blocks = ED.county_blocks(rows, 29)
        units = [blocks[f] for f in sorted(blocks)]
        p, _d = WD.prep_sample(units, set(blocks))
        T = WD.terms(p)
        self.assertEqual(T["dropped"], 1)
        self.assertEqual(T["n"], 15)
        self.assertEqual(T["L"]["n_window"], 16)
        self.assertEqual(T["E"]["n_window"], 15)
        # the pooled reconstruction over the selected units no longer equals the pooled L fit
        self.assertGreater(ED.rel(T["L"]["recon_sel"], T["L"]["b_pool"]), 0)

    def test_bootstrap_small(self):
        bt = WD.bootstrap(self.blocks, self.bal, B=3, seed=1)
        self.assertEqual(bt["draws_ok"] + bt["failed"], 3)
        self.assertIn("shapley_eq", bt["p05_p95"])
        self.assertIn("path_shift", bt["p05_p95"])
        self.assertEqual(sum(bt["reading_counts"].values()), bt["draws_ok"])
        self.assertEqual(len(bt["draws"][0]), 6)


class TestGrade(unittest.TestCase):
    def fake(self, gap=0.0, dropped=0, phi=(-0.05, -0.2, -0.3), top=(1.3, 0.8), top4=("KS", "NE", "MO", "IA")):
        dec = {"R_P": 1.37, "R_M": 0.90, "total": -0.47,
               "shapley": dict(zip(WD.SWITCHES, phi)),
               "weighting_abs": abs(phi[1]) + abs(phi[2]), "nuis_abs": abs(phi[0]),
               "path": dict(zip(WD.SWITCHES, phi)), "R_own_variance_weighted": 1.2,
               "R_own_E_weights": 1.05,
               "groups": {"top": {"R": top[0]}, "rest": {"R": top[1]}}}
        crop = {"recon": {"max_rel_gap": gap, "dropped": dropped, "skipped_E": 0, "skipped_L": 0},
                "decomposition": dec, "states": [{"state": s} for s in top4]}
        return {"soy": crop, "corn": dict(crop)}

    def test_all_hold(self):
        g = WD.grade(self.fake())
        self.assertTrue(g["gates_passed"])
        self.assertEqual(g["predictions_held"], 5)
        self.assertEqual(g["reading"], "weighting (level-led)")

    def test_shift_led_and_nuisance(self):
        g = WD.grade(self.fake(phi=(-0.05, -0.3, -0.2)))
        self.assertEqual(g["reading"], "weighting (shift-led)")
        g = WD.grade(self.fake(phi=(-0.4, -0.05, -0.1)))
        self.assertEqual(g["reading"], "nuisance")
        self.assertFalse(g["WP1_holds_weighting_soy"])
        self.assertFalse(g["WP5_holds_weighting_corn"])
        self.assertEqual(g["predictions_held"], 3)

    def test_gates(self):
        g = WD.grade(self.fake(gap=1e-3))
        self.assertFalse(g["G1_recon_soy"])
        self.assertEqual(g["reading"], "gates failed: no reading")
        self.assertEqual(g["predictions_held"], 5)
        g = WD.grade(self.fake(dropped=2))
        self.assertFalse(g["G2_same_units_corn"])
        self.assertFalse(g["gates_passed"])

    def test_wp3_wp4(self):
        g = WD.grade(self.fake(top=(0.95, 0.8)))
        self.assertFalse(g["WP3_holds_top_rise_rest_fall_soy"])
        g = WD.grade(self.fake(top4=("KS", "NE", "IA", "IL")))
        self.assertFalse(g["WP4_holds_heavy_states_soy"])
        self.assertEqual(g["WP4_soy_top4_states"], ["KS", "NE", "IA", "IL"])


if __name__ == "__main__":
    unittest.main()
