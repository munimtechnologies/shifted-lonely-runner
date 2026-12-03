# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Exact checks of cover_n080.json, MV2's 80-runner shifted Lonely Runner certificate.

Two independent exact methods, standard library only, every number a Fraction:

1. verify_cover.first_gap: the sweep over sorted open intervals (MV2's stand-alone checker).
2. pointwise_cover (written fresh here, shares no code with verify_cover): the set of uncovered
   times in [0, 1] is closed (the complement of a union of open intervals). If it is not empty,
   its smallest element u is 0 or the right end of some arc: the points just left of u are covered
   by finitely many open arcs, so one arc (a, b) contains points arbitrarily close to u from the
   left; then a < u <= b, and b > u would cover u, so b = u. Hence the circle is covered iff 0 and
   every right arc end in [0, 1] is closer than R to an integer for some runner, which is checked
   directly at each such point.

The second method is first validated on MV2's published 79-runner certificate (covered at 1/80,
not covered at 1/81) and against verify_cover on random small instances.
"""
import json
import math
import os
import random
import unittest
from fractions import Fraction as F

import verify_cover

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        c = json.load(f)
    return c, [int(a) for a, _ in c["runners"]], [F(str(b)) for _, b in c["runners"]]


def covered_at(speeds, shifts, R, x):
    """Exact: is some runner strictly closer than R to an integer at time x?"""
    for w, a in zip(speeds, shifts):
        y = w * x + a
        f = y - math.floor(y)
        if f < R or 1 - f < R:
            return True
    return False


def pointwise_cover(speeds, shifts, R):
    """None if the open arcs of radius R cover the circle, else an uncovered time (exact)."""
    R = F(R)
    cands = {F(0)}
    for w, a in zip(speeds, shifts):
        a = F(a) % 1
        for j in range(-1, w + 2):
            b = (j - a + R) / w
            if 0 <= b <= 1:
                cands.add(b)
    for x in sorted(cands):
        if not covered_at(speeds, shifts, R, x):
            return x
    return None


class Cover80(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c80, cls.v80, cls.s80 = load("cover_n080.json")
        cls.c79, cls.v79, cls.s79 = load("cover_n079.json")

    def test_runners(self):
        self.assertEqual(self.c80["n"], 80)
        self.assertEqual(self.c80["R"], "1/81")
        self.assertEqual(len(self.v80), 80)
        self.assertEqual(len(set(self.v80)), 80)
        self.assertTrue(all(w >= 1 for w in self.v80))
        # the 79 speeds of the published certificate plus one new speed, 162
        self.assertEqual(sorted(self.v80), sorted(self.v79 + [162]))
        # every shift is a multiple of 1/10^8 in [0, 1)
        for x in self.s80:
            self.assertTrue(0 <= x < 1)
            self.assertEqual((10 ** 8) % x.denominator, 0)

    def test_verify_cover_at_1_81(self):
        facts = verify_cover.check_certificate(self.c80)
        self.assertTrue(facts["counterexample"], facts)

    def test_verify_cover_margin(self):
        r = F(25, 2036)  # = 1/81.44
        self.assertLess(r, F(1, 81))
        self.assertIsNone(verify_cover.first_gap(self.v80, self.s80, r))

    def test_pointwise_80(self):
        self.assertIsNone(pointwise_cover(self.v80, self.s80, F(1, 81)))
        self.assertIsNone(pointwise_cover(self.v80, self.s80, F(25, 2036)))

    def test_pointwise_on_published_79(self):
        self.assertIsNone(pointwise_cover(self.v79, self.s79, F(1, 80)))
        hole = pointwise_cover(self.v79, self.s79, F(1, 81))
        self.assertIsNotNone(hole)
        self.assertFalse(covered_at(self.v79, self.s79, F(1, 81), hole))
        self.assertIsNotNone(verify_cover.first_gap(self.v79, self.s79, F(1, 81)))

    def test_small_cases_by_hand(self):
        # speeds 1 and 2 at shift 0. R = 9/20: speed 1 leaves only [0.45, 0.55] open, where
        # 2t lies in [0.9, 1.1], within 0.1 of 1, so the circle is covered.
        self.assertIsNone(pointwise_cover([1, 2], [F(0), F(0)], F(9, 20)))
        self.assertIsNone(verify_cover.first_gap([1, 2], [F(0), F(0)], F(9, 20)))
        # R = 1/10: at t = 1/4 the runners are 1/4 and 1/2 from an integer, so not covered.
        self.assertIsNotNone(pointwise_cover([1, 2], [F(0), F(0)], F(1, 10)))
        self.assertIsNotNone(verify_cover.first_gap([1, 2], [F(0), F(0)], F(1, 10)))

    def test_methods_agree_on_random_instances(self):
        rng = random.Random(80)
        for _ in range(300):
            n = rng.randint(2, 7)
            v = rng.sample(range(1, 19), n)
            s = [F(rng.randrange(97), 97) for _ in v]
            R = F(rng.randint(30, 300), 1000)
            a = pointwise_cover(v, s, R) is None
            b = verify_cover.first_gap(v, s, R) is None
            self.assertEqual(a, b, (v, s, R))


if __name__ == "__main__":
    unittest.main()
