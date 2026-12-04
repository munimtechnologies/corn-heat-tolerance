# Copyright 2026 MV2, Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name.
import unittest

import rcz_rg1_check as rg


def ours_series():
    return {e: -0.009 - 0.00005 * (e - 1989) for e in range(1989, 2020)}


class TestRG1Check(unittest.TestCase):
    def test_start_year_labels_match_at_29(self):
        ours = ours_series()
        saved = [{"year": y, "kdd_sen": ours[y + 29]} for y in range(1960, 1991)]
        at0 = rg.compare(saved, ours, 0)
        at29 = rg.compare(saved, ours, 29)
        self.assertEqual(at0["n_compared"], 2)
        self.assertEqual(at0["missing"], 29)
        self.assertEqual(at29["n_compared"], 31)
        self.assertEqual(at29["missing"], 0)
        self.assertAlmostEqual(at29["max_rel_diff"], 0.0)
        allk, best = rg.scan(saved, ours)
        self.assertEqual(best["offset_years"], 29)
        self.assertEqual(len(allk), 81)
        self.assertTrue(rg.verdict(at0, at29, 31).startswith("label offset"))

    def test_reproduces_the_graded_signature(self):
        # rcz_scale.compare_saved saw n_compared 2, na_mismatch 29 and a 14.4% gap when the
        # saved values equal ours shifted by 29 years; offset 0 here gives the same numbers.
        ours = ours_series()
        saved = [{"year": y, "kdd_sen": ours[y + 29]} for y in range(1960, 1991)]
        at0 = rg.compare(saved, ours, 0)
        expect = abs(ours[1989] - ours[2018]) / abs(ours[2018])
        self.assertAlmostEqual(at0["max_rel_diff"], expect)

    def test_end_year_labels(self):
        ours = ours_series()
        saved = [{"year": y, "kdd_sen": ours[y] * 1.05} for y in range(1989, 2020)]
        at0 = rg.compare(saved, ours, 0)
        at29 = rg.compare(saved, ours, 29)
        self.assertEqual(at0["n_compared"], 31)
        self.assertAlmostEqual(at0["max_rel_diff"], 0.05 / 1.05)
        self.assertEqual(rg.verdict(at0, at29, 31), "not explained by a 29-year label offset")

    def test_missing_values(self):
        ours = ours_series()
        saved = [{"year": 1960, "kdd_sen": None}, {"year": 1961, "kdd_sen": ours[1990]}]
        r = rg.compare(saved, ours, 29)
        self.assertEqual(r["missing"], 1)
        self.assertEqual(r["n_compared"], 1)

    def test_ours_by_end_year(self):
        res = {"theirs_unchanged": {"windows": [{"end_year": 1989, "sen": -0.01},
                                                {"end_year": 1990, "sen": None}]}}
        self.assertEqual(rg.ours_by_end_year(res), {1989: -0.01})


if __name__ == "__main__":
    unittest.main()
