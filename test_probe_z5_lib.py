# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for probe_z5_lib (PREREG_rules_as.md). Standard library only, under a minute."""
import unittest
from fractions import Fraction as F

import probe_z2_lib as z2
import probe_z5_lib as z


def near(v, s, t, R):
    x = (v * t + s) % 1
    return min(x, 1 - x) < R


def covers_comps_sampled(comps, runners, R, k=400):
    for c, d in comps:
        for i in range(k + 1):
            t = c + (d - c) * F(i, k)
            if not any(near(v, s, t, R) for v, s in runners):
                return False
    return True


class Cert63(unittest.TestCase):
    def test_embedded_cover(self):
        rs = z2.runners_fr(z.CERT63S)
        self.assertEqual(len(rs), 63)
        self.assertEqual(len(set(v for v, _ in rs)), 63)
        self.assertTrue(z2.covers(rs, F(1, 64)))


class Cover2(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(z.cover2([], 3, 5, F(1, 10))[0], True)

    def test_interval_too_long(self):
        # inside [0, 1/2] speed 1 covers at most 0.3 and speed 2 at most 0.15 (one arc)
        self.assertEqual(z.cover2([(F(0), F(1, 2))], 1, 2, F(3, 20)), (False, None))

    def test_interval_split(self):
        comps = [(F(0), F(2, 5))]
        R = F(3, 20)
        st, (s1, s2) = z.cover2(comps, 1, 2, R)
        self.assertTrue(st)
        self.assertTrue(covers_comps_sampled(comps, [(1, s1), (2, s2)], R))
        st, (s1, s2) = z.cover2(comps, 2, 1, R)
        self.assertTrue(st)
        self.assertTrue(covers_comps_sampled(comps, [(2, s1), (1, s2)], R))

    def test_points_need_both(self):
        # points 0 and 1/2 at R = 1/10: speed 1 covers one of them, speed 3 the other
        comps = [(F(0), F(0)), (F(1, 2), F(1, 2))]
        st, (s1, s2) = z.cover2(comps, 1, 3, F(1, 10))
        self.assertTrue(st)
        self.assertTrue(covers_comps_sampled(comps, [(1, s1), (3, s2)], F(1, 10), k=1))

    def test_toy_base(self):
        rs = [(1, F(0)), (2, F(0)), (3, F(0)), (4, F(0))]
        R = F(1, 7) + F(1, 1000)
        comps = z2.order_comps(z2.uncovered(rs, R))
        self.assertTrue(comps)
        st, (s1, s2) = z.cover2(comps, 5, 6, R)
        self.assertTrue(st)
        self.assertTrue(z2.covers(rs + [(5, s1), (6, s2)], R))

    def test_against_grid(self):
        ok, lines = z.sanity_cover2()
        self.assertTrue(ok, "\n".join(lines))


class Windows(unittest.TestCase):
    def test_two_points(self):
        wins, maxpop, q = z.point_windows([F(0), F(1, 2)], F(1, 10), 3)
        self.assertEqual(q, 2)
        self.assertEqual(maxpop[1], 1)
        self.assertEqual(maxpop[2], 2)
        self.assertEqual(maxpop[3], 1)
        self.assertIn(3, wins[2])


class D1a2(unittest.TestCase):
    def test_toy(self):
        ok, lines = z.sanity_d1a2()
        self.assertTrue(ok, "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
