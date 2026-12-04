# test_dryheat.py - hand-checked tests for step 0.9.0 (MV2, Munim, Inc.)
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name.
import unittest

import dryheat as DH

try:
    import numpy as np
except ImportError:  # numpy-only tests skip cleanly
    np = None


class TestWeights(unittest.TestCase):
    def test_contrasts(self):
        t2 = DH.CONTRASTS["T2"]
        self.assertEqual(t2, {"cornD:EDD_C": 1.0, "cornD:EDD_B": -1.0, "soyD:EDD_C": -1.0, "soyD:EDD_B": 1.0,
                              "cornW:EDD_C": -1.0, "cornW:EDD_B": 1.0, "soyW:EDD_C": 1.0, "soyW:EDD_B": -1.0})
        self.assertEqual(DH.CONTRASTS["corn_dry_minus_wet"],
                         {"cornD:EDD_C": 1.0, "cornD:EDD_B": -1.0, "cornW:EDD_C": -1.0, "cornW:EDD_B": 1.0})
        self.assertEqual(DH.CONTRASTS["soy_dry"], {"soyD:EDD_C": 1.0, "soyD:EDD_B": -1.0})
        # T2 = did_dry - did_wet = corn_dry_minus_wet - soy_dry_minus_wet
        a = DH.add_w(DH.CONTRASTS["corn_dry_minus_wet"], DH.neg_w(DH.CONTRASTS["soy_dry_minus_wet"]))
        self.assertEqual(a, t2)
        b = DH.add_w(DH.CONTRASTS["did_dry"], DH.neg_w(DH.CONTRASTS["did_wet"]))
        self.assertEqual(b, t2)

    def test_eras(self):
        self.assertEqual([e[0] for e in DH.PLACEBO], ["B", "C"])
        self.assertEqual(DH.PLACEBO[0][1:], (1951, 1980))
        self.assertEqual(DH.PLACEBO[1][1:], (1981, 2010))
        self.assertEqual([e[0] for e in DH.ERAS], ["A", "B", "C"])

    def test_sig_class(self):
        self.assertEqual(DH.sig_class({"diff": 0.004, "p": 0.001}, "up", "down"), "up")
        self.assertEqual(DH.sig_class({"diff": -0.004, "p": 0.001}, "up", "down"), "down")
        self.assertEqual(DH.sig_class({"diff": 0.004, "p": 0.2}, "up", "down"), "no detectable difference")
        self.assertEqual(DH.sig_class({"diff": 0.004, "p": float("nan")}, "up", "down"),
                         "no detectable difference")

    def _res(self, t2_no2012=0.003, bal_cls="dry-county corn gained", soy=-0.003,
             corn_cls="no detectable difference", pl_cls="dry-county corn lost", nd=250, nw=260):
        return {"balanced_info": {"dry": nd, "wet": nw},
                "no2012": {"T2": {"diff": t2_no2012}},
                "balanced": {"T2_class": bal_cls, "soy_dry_minus_wet": {"diff": soy}, "corn_class": corn_cls},
                "placebo": {"T2_class": pl_cls}}

    def test_grade(self):
        g = DH.grade_dry(self._res())
        self.assertEqual(g["predictions_held"], 5)
        self.assertTrue(g["gates_passed"])
        self.assertTrue(g["reading"].startswith("soybean see-saw"))
        g = DH.grade_dry(self._res(pl_cls="no detectable difference"))
        self.assertEqual(g["predictions_held"], 4)
        self.assertTrue(g["reading"].startswith("soybean story"))
        g = DH.grade_dry(self._res(corn_cls="dry corn gained more", pl_cls="no detectable difference"))
        self.assertTrue(g["reading"].startswith("corn story"))
        g = DH.grade_dry(self._res(t2_no2012=-0.001, bal_cls="no detectable difference", soy=0.001,
                                   corn_cls="dry corn gained more", pl_cls="dry-county corn gained", nd=150))
        self.assertEqual(g["predictions_held"], 0)
        self.assertFalse(g["gates_passed"])
        self.assertEqual(g["reading"], "gates failed: no reading")
        self.assertEqual(g["DY4_class"], "dry corn gained more")

    def test_grade_gate_wet_only(self):
        # 2026-12-04: regression test for the KeyError fix; a failed wet gate alone
        # also blocks the reading, and the predictions are still counted.
        g = DH.grade_dry(self._res(nw=199))
        self.assertTrue(g["GD1_balanced_dry_ge_200"])
        self.assertFalse(g["GD2_balanced_wet_ge_200"])
        self.assertFalse(g["gates_passed"])
        self.assertEqual(g["reading"], "gates failed: no reading")
        self.assertEqual(g["predictions_held"], 5)


def _rows():
    """27 counties in 3 states (9 each), 1951-2025. County c (0-8) has mean
    March-August rain 300 + 60c mm, so the driest third is c <= 2 and the wettest
    c >= 6 in every state. Corn loses 0.006 log yield per extreme degree day
    before 2011 and 0.004 after, everywhere. Soybeans lose 0.005 before 2011;
    after, 0.007 in dry counties, 0.003 in wet ones, 0.005 in the middle. County
    31001 (dry) has no soybean yields after 2010."""
    rng = np.random.default_rng(11)
    rows = {"corn": [], "soy": []}
    dry, wet = set(), set()
    for s in ("17", "19", "31"):
        for c in range(9):
            f = s + "%03d" % (2 * c + 1)
            if c <= 2:
                dry.add(f)
            if c >= 6:
                wet.add(f)
            pm = 300.0 + 60.0 * c
            alpha = {"corn": rng.normal(4.0, 0.1), "soy": rng.normal(3.0, 0.1)}
            for y in range(1951, 2026):
                t = (y - 1990) / 10.0
                for crop, b in (("corn", 29), ("soy", 30)):
                    if crop == "soy" and f == "31001" and y >= 2011:
                        continue
                    if crop == "corn":
                        beta = -0.004 if y >= 2011 else -0.006
                    elif y < 2011:
                        beta = -0.005
                    else:
                        beta = -0.007 if c <= 2 else (-0.003 if c >= 6 else -0.005)
                    g = rng.uniform(1000, 1600)
                    e = rng.uniform(0, 120)
                    p = pm + rng.uniform(-50, 50)
                    ly = (alpha[crop] + 0.01 * int(s) * t + 0.0003 * g + beta * e
                          + 0.08 * (p / 100.0) - 0.006 * (p / 100.0) ** 2
                          + rng.normal(0, 0.005))
                    dd = np.zeros(41)
                    dd[0] = 184.0 * (15.0 + rng.uniform(-1.0, 1.0))
                    dd[b] = e
                    dd[10] = g + e
                    rows[crop].append({"fips": f, "state": s, "year": y, "logy": ly,
                                       "dd": {"MarAug": dd, "AprSep": dd},
                                       "P": {"MarAug": p, "AprSep": p}})
    return rows, dry, wet


@unittest.skipIf(np is None, "numpy not installed")
class TestSynthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.dry, cls.wet = _rows()
        cls.main = {c: DH.R.era_filter(cls.rows[c], DH.ERAS) for c in ("corn", "soy")}

    def test_terciles_and_groups(self):
        dry, wet, info = DH.DT.precip_terciles(self.main["corn"])
        self.assertEqual(dry, self.dry)
        self.assertEqual(wet, self.wet)
        gs = DH.precip_groups(self.main["corn"], 5)
        sizes = [len(x["fips"]) for x in gs]
        self.assertEqual(sum(sizes), 27)
        self.assertLessEqual(max(sizes) - min(sizes), 1)
        self.assertLess(gs[0]["mm_max"], gs[4]["mm_min"])
        self.assertTrue(gs[0]["fips"] <= self.dry)

    def test_balanced(self):
        bal = DH.balanced_counties(self.main["corn"], self.main["soy"])
        self.assertEqual(len(bal), 26)
        self.assertNotIn("31001", bal)
        self.assertEqual(len(bal & self.dry), 8)

    def test_quad_fit(self):
        q = DH.quad_fit(self.main["corn"], self.main["soy"], self.dry, self.wet)
        self.assertAlmostEqual(q["T2"]["diff"], 0.004, places=3)
        self.assertAlmostEqual(q["corn_dry_minus_wet"]["diff"], 0.0, places=3)
        self.assertAlmostEqual(q["soy_dry_minus_wet"]["diff"], -0.004, places=3)
        self.assertAlmostEqual(q["corn_dry"]["diff"], 0.002, places=3)
        self.assertAlmostEqual(q["soy_wet"]["diff"], 0.002, places=3)
        self.assertAlmostEqual(q["coef"]["cornD:EDD_B"], -0.006, places=4)
        self.assertAlmostEqual(q["coef"]["soyD:EDD_C"], -0.007, places=4)
        self.assertEqual(q["T2_class"], "dry-county corn gained")
        self.assertEqual(q["counties"]["soyD"]["C"], 8)
        self.assertEqual(q["counties"]["cornD"]["C"], 9)
        self.assertIn("year", q["T2"])

    def test_placebo(self):
        pl = {c: DH.R.era_filter(self.rows[c], DH.PLACEBO) for c in ("corn", "soy")}
        q = DH.quad_fit(pl["corn"], pl["soy"], self.dry, self.wet, eras=DH.PLACEBO)
        self.assertAlmostEqual(q["T2"]["diff"], 0.0, places=3)
        self.assertAlmostEqual(q["coef"]["cornW:EDD_B"], -0.006, places=4)

    def test_pair_fit(self):
        pf = DH.pair_fit(self.main["corn"], self.main["soy"], self.wet)
        self.assertAlmostEqual(pf["corn_change"]["diff"], 0.002, places=3)
        self.assertAlmostEqual(pf["soy_change"]["diff"], 0.002, places=3)
        self.assertAlmostEqual(pf["did"]["diff"], 0.0, places=3)


if __name__ == "__main__":
    unittest.main()
