# test_wd_interact.py - unit tests for wd_interact.py (post hoc note to step 0.11.0).
# By MV2, Munim, Inc. Made with AI agents. Apache-2.0.
import itertools
import json
import math
import os
import random
import tempfile
import unittest

import wd_interact as W


def shapley3(v):
    """Brute-force Shapley values over all 6 orders; v maps mask -> value, players 0..2."""
    phi = [0.0, 0.0, 0.0]
    for order in itertools.permutations(range(3)):
        m = 0
        for j in order:
            phi[j] += (v[m | (1 << j)] - v[m]) / 6.0
            m |= 1 << j
    return phi


def nested_cells(rng):
    v = {m: 1.0 + rng.uniform(-0.5, 0.5) for m in (0, 1, 2, 3, 4, 5)}
    v[6], v[7] = v[4], v[5]
    return v


def fake_results(rng, n_draws=50):
    res = {"version": "0.11.0", "prereg_marker": "x", "grades": {"reading": "nuisance"}}
    for crop in ("soy", "corn"):
        v = nested_cells(rng)
        phi = shapley3(v)
        path = {"nuis": v[1] - v[0], "shift": v[3] - v[1], "eq": v[7] - v[3]}
        draws = []
        for _ in range(n_draws):
            u = nested_cells(rng)
            p = shapley3(u)
            draws.append(p + [u[1] - u[0], u[3] - u[1], u[7] - u[3]])
        res[crop] = {"decomposition": {
            "cells": [{"mask": m, "R": v[m]} for m in range(8)],
            "shapley": {"nuis": phi[0], "shift": phi[1], "eq": phi[2]}, "path": path},
            "bootstrap": {"draws": draws}}
    return res


class TestSolve(unittest.TestCase):
    def test_recovers_cells(self):
        rng = random.Random(1)
        for _ in range(200):
            v = nested_cells(rng)
            phi = shapley3(v)
            d = W.solve(phi[0], phi[1], phi[2], v[1] - v[0], v[3] - v[1], v[7] - v[3])
            for m in (1, 2, 3, 4, 5):
                self.assertAlmostEqual(d["d%d" % m], v[m] - v[0], places=12)
            self.assertLess(abs(d["efficiency_gap"]), 1e-12)

    def test_published_soy_point(self):
        # Values copied from docs/results/wdecomp_results.json (soy.decomposition).
        d = W.solve(-0.295924784947751, 0.04510627310387057, -0.2219293617613852,
                    -0.11030465970913617, 0.06907901594184285, -0.4315222298379723)
        cells = {0: 1.3728011650170766, 1: 1.2624965053079404, 2: 1.473580476357767,
                 3: 1.3315755212497833, 4: 1.3710314364652276, 5: 0.900053291411811}
        for m in (1, 2, 3, 4, 5):
            self.assertAlmostEqual(d["d%d" % m], cells[m] - cells[0], places=10)
        p = W.parts(d)
        self.assertAlmostEqual(p["interaction"], -0.36067, places=4)
        self.assertAlmostEqual(p["interaction_share"], 0.7629, places=3)


class TestParts(unittest.TestCase):
    def test_additive_has_no_interaction(self):
        p = W.parts({"d1": -0.1, "d4": -0.2, "d5": -0.3})
        self.assertAlmostEqual(p["interaction"], 0.0, places=15)

    def test_pct(self):
        self.assertEqual(W.pct([3, 1, 2], 0.5), 2)
        self.assertAlmostEqual(W.pct(list(range(11)), 0.05), 0.5)
        self.assertIsNone(W.pct([], 0.5))


class TestMain(unittest.TestCase):
    def test_end_to_end(self):
        rng = random.Random(7)
        res = fake_results(rng)
        with tempfile.TemporaryDirectory(prefix="mv2-wdint-test-") as tmp:
            src = os.path.join(tmp, "r.json")
            with open(src, "w", encoding="utf-8") as f:
                json.dump(res, f)
            out = os.path.join(tmp, "o", "note.json")
            self.assertEqual(W.main(["--results", src, "--out", out]), 0)
            with open(out, encoding="utf-8") as f:
                note = json.load(f)
            for crop in ("soy", "corn"):
                self.assertLess(note[crop]["solve_vs_cells_max_abs_gap"], 1e-12)
                self.assertLess(note[crop]["boot_efficiency_max_abs_gap"], 1e-12)
                self.assertEqual(note[crop]["draws"], 50)
                lo, hi = note[crop]["p05_p95"]["interaction"]
                self.assertTrue(lo <= hi)
            self.assertTrue(note["post_hoc"])


if __name__ == "__main__":
    unittest.main()
