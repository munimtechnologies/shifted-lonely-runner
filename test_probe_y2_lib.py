# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Checks of the route-19y2 helpers (PREREG_rules_am.md) on the published 79-runner certificate."""
import unittest
from fractions import Fraction as F

import probe_y2_lib as y


class TestExact(unittest.TestCase):
    def setUp(self):
        y.set_K(25920)

    def test_cert_on_grid(self):
        rs = y.cert79()
        self.assertEqual(len(rs), 79)
        self.assertIsNone(y.exact_first_gap(rs, F(1, 80)))
        self.assertIsNotNone(y.exact_first_gap(rs, F(1, 81)))

    def test_best78_y1(self):
        rs = y.parse_runners(y.BEST78_Y1)
        self.assertEqual(len(rs), 78)
        self.assertEqual(len(set(v for v, _ in rs)), 78)
        self.assertNotIn(3, [v for v, _ in rs])
        self.assertTrue(all(0 <= j < y.K for _, j in rs))

    def test_parse_strings(self):
        obj = {"velocities": [v for v, _ in y.CERT79], "shifts": [s for _, s in y.CERT79]}
        rs, desc = y.parse_cert(obj)
        self.assertEqual(len(rs), 79)
        self.assertIn("str", desc)

    def test_parse_int_numerators(self):
        pairs = [[v, int(F(s) * 324)] for v, s in y.CERT79]
        obj = {"n": 79, "denominator": 324, "runners": pairs}
        rs, desc = y.parse_cert(obj)
        self.assertEqual(len(rs), 79)
        self.assertIn("int/324", desc)

    def test_grid_for(self):
        self.assertEqual(y.grid_for([F(1, 520)]), 24960)
        self.assertEqual(y.grid_for([F(83, 324), F(1, 4)]), 324 * 77)


@unittest.skipIf(y.np is None, "numpy missing")
class TestFloat(unittest.TestCase):
    def setUp(self):
        y.set_K(25920)

    def test_owned_gaps_match(self):
        rs = [x for x in y.cert79() if x[0] != 45]
        r = 1.0 / 80
        Ls = y.np.concatenate([y.arcs(v, j, r)[0] for v, j in rs])
        Rs = y.np.concatenate([y.arcs(v, j, r)[1] for v, j in rs])
        own = y.np.concatenate([y.np.full(len(y.arcs(v, j, r)[0]), q) for q, (v, j) in enumerate(rs)])
        a, g = y.gaps_of(Ls, Rs)
        a2, g2, left, right = y.gaps_owned(Ls, Rs, own)
        self.assertGreater(len(a), 0)
        self.assertEqual(len(a), len(a2))
        self.assertTrue(all(0 <= int(q) < len(rs) for q in left))
        self.assertTrue(all(0 <= int(q) < len(rs) for q in right))

    def test_cover_float(self):
        self.assertEqual(y.float_gaps(y.cert79(), 1.0 / 80)[0], 0)


if __name__ == "__main__":
    unittest.main()
