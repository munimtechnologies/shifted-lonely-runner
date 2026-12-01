# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Checks of the route-19z helpers (PREREG_rules_an.md) that can be verified by hand."""
import random
import unittest
from fractions import Fraction as F

import probe_y4_lib as y


class TestExact(unittest.TestCase):
    def setUp(self):
        y.set_K(25920)

    def test_cert_on_grid(self):
        rs = y.cert79()
        self.assertEqual(len(rs), 79)
        self.assertIsNone(y.exact_first_gap(rs, F(1, 80)))
        self.assertIsNotNone(y.exact_first_gap(rs, F(1, 81)))

    def test_cover_range_by_hand(self):
        # speed 2, time 0: shifts j with ||j/25920|| < 1/80, i.e. |j| < 324
        self.assertEqual(y.cover_range(2, 0.0, F(0), 1.0 / 80, F(1, 80)), (-323, 323))

    def test_cyc(self):
        self.assertEqual(y.cyc(-323, 323), [(0, 323), (25597, 25919)])
        self.assertEqual(y.cyc(5, 10), [(5, 10)])
        self.assertEqual(y.cyc(10, 5), [])

    def test_centre_and_endpoint(self):
        R = F(1, 80)
        for v, j in y.cert79():
            t = (1 - F(j, y.K)) / v  # centre of an arc: v t + j/K = 1
            lo, hi = y.cover_range(v, float(t), t, 1.0 / 80, R)
            self.assertTrue(any(lo <= j + m * y.K <= hi for m in (-1, 0, 1)), (v, j))
            e = t + R / v  # endpoint of that arc: not covered (open arcs)
            lo, hi = y.cover_range(v, float(e), e, 1.0 / 80, R)
            self.assertFalse(any(lo <= j + m * y.K <= hi for m in (-2, -1, 0, 1)), (v, j))

    def test_covers_exact(self):
        self.assertTrue(y.covers_exact(2, 0, F(0), F(1, 80)))
        self.assertFalse(y.covers_exact(2, 0, F(1, 160), F(1, 80)))

    def test_perturbed_same_as_y1_y2(self):
        pert, moved = y.perturbed79()
        self.assertEqual([y.cert79()[q][0] for q in moved], [9, 136, 30])
        self.assertEqual(len(pert), 79)

    def test_parse_strings(self):
        obj = {"velocities": [v for v, _ in y.CERT79], "shifts": [s for _, s in y.CERT79]}
        rs, desc = y.parse_cert(obj)
        self.assertEqual(len(rs), 79)
        self.assertIn("str", desc)

    def test_grid_for(self):
        self.assertEqual(y.grid_for([F(1, 520)]), 24960)


@unittest.skipIf(y.np is None, "numpy missing")
class TestFloat(unittest.TestCase):
    def setUp(self):
        y.set_K(25920)

    def test_cover_float(self):
        a, b = y.gap_list(y.cert79(), 1.0 / 80)
        self.assertEqual(y.real_count(a, b), 0)

    def test_deletion_leaves_gaps(self):
        rs = [x for x in y.cert79() if x[0] != 9]
        a, b = y.gap_list(rs, 1.0 / 79)
        self.assertGreater(y.real_count(a, b), 0)

    def test_choose_free(self):
        pert, moved = y.perturbed79()
        a, b = y.gap_list(pert, 1.0 / 80)
        priv = y.private_meas(pert, 1.0 / 80)
        free = y.choose_free(pert, 1.0 / 80, a, b, 12, random.Random(1), priv, force=(5,))
        self.assertEqual(len(free), 12)
        self.assertEqual(len(set(free)), 12)
        self.assertEqual(free[0], 5)
        self.assertTrue(all(0 <= q < 79 for q in free))


if __name__ == "__main__":
    unittest.main()
