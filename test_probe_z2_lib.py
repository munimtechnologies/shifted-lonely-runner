# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for probe_z2_lib (route 19w, PREREG_rules_ap.md). Standard library only, a few seconds."""
import os
import random
import unittest
from fractions import Fraction as F

import probe_z2_lib as z


def in_comps(comps, t):
    for c, d in comps:
        if c <= t <= d or c <= t + 1 <= d:
            return True
    return False


class Sweeps(unittest.TestCase):
    def test_uncovered_matches_pointwise(self):
        rnd = random.Random(3)
        for _ in range(4):
            speeds = rnd.sample(range(1, 15), 4)
            rs = [(v, F(rnd.randrange(30), 30)) for v in speeds]
            R = F(1, 6) - F(rnd.randrange(1, 9), 300)
            comps = z.uncovered(rs, R)
            for c, d in comps:
                self.assertLessEqual(c, d)
                self.assertTrue(z.is_uncovered_point(rs, c, R))
                self.assertTrue(z.is_uncovered_point(rs, d % 1 if d > 1 else d, R))
            for k in range(1009):
                t = F(k, 1009)
                self.assertEqual(z.is_uncovered_point(rs, t, R), in_comps(comps, t), (rs, R, t))
            self.assertEqual(z.covers(rs, R), comps == [])

    def test_unshifted_tight_points(self):
        rs = [(v, F(0)) for v in range(1, 7)]
        comps = z.uncovered(rs, F(1, 7))
        for j in range(1, 7):
            self.assertTrue(in_comps(comps, F(j, 7)))
        # speeds 1..6 are loneliest exactly at 1/7 (touching, so not covered at radius 1/7);
        # speeds 1..7 are loneliest at 1/8 < 1/7, so they cover at radius 1/7.
        self.assertFalse(z.covers(rs, F(1, 7)))
        self.assertTrue(z.covers(rs + [(7, F(0))], F(1, 7)))
        arc = z.feasible_arc(z.order_comps(comps), 7, F(1, 7))
        self.assertIsNotNone(arc)
        self.assertTrue(any(arc[0] < k < arc[1] for k in (-1, 0, 1, 2)))

    def test_cert79(self):
        r = z.runners_fr(z.CERT79)
        self.assertEqual(len(r), 79)
        self.assertEqual(len(set(v for v, _ in r)), 79)
        self.assertTrue(z.covers(r, F(1, 80)))
        self.assertFalse(z.covers(r, F(82, 6561)))
        self.assertTrue(z.is_uncovered_point(r, F(6479, 13122), F(82, 6561)))
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cover_n079.json")
        if os.path.exists(p):
            self.assertEqual(sorted(z.load_cert(p)), sorted(r))


class OneRunner(unittest.TestCase):
    def test_meet(self):
        self.assertEqual(z.meet((F(0), F(1, 5)), (F(1, 10), F(3, 10))), (F(1, 10), F(1, 5)))
        self.assertEqual(z.meet((F(9, 10), F(11, 10)), (F(0), F(1, 20))), (F(1), F(21, 20)))
        self.assertIsNone(z.meet((F(0), F(1, 10)), (F(1, 2), F(6, 10))))

    def test_grid_bruteforce(self):
        bad, checked, pos = z.sanity_grid(trials=3, grid=41, vmax=10)
        self.assertEqual(bad, 0)
        self.assertGreater(pos, 0)
        self.assertGreater(checked, 500)

    def test_deletion_9_recovered(self):
        r = z.runners_fr(z.CERT79)
        res = z.sanity_deletions(r, F(1, 80), [9])
        self.assertTrue(res[0][1], res)


if __name__ == "__main__":
    unittest.main()
