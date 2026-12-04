# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Exact checks of MV2's shifted Lonely Runner certificates from route 24 (gadget.py):
cover_n082.json and cover_n083.json.

Two independent exact methods, standard library only, every number a Fraction:

1. verify_cover.first_gap / check_certificate: the sweep over sorted open intervals.
2. pointwise_cover (written fresh, shares no code with verify_cover): the set of uncovered times
   in [0, 1] is closed. If it is not empty, its smallest element u is 0 or the right end of some
   arc (the points just left of u are covered by finitely many open arcs, so one arc (a, b) has
   a < u <= b, and b > u would cover u). So the circle is covered iff 0 and every right arc end
   in [0, 1] is strictly closer than R to an integer for some runner, checked at each such point.

Each certificate is also checked to have the route-24 shape: the even speeds 2, 4, ..., 2(n + 1)
without D = {4, 16, 20, 40, 96, 120}, plus A = {3, 5, 9, 15, 45}.
"""
import json
import math
import os
import random
import unittest
from fractions import Fraction as F

import verify_cover

HERE = os.path.dirname(os.path.abspath(__file__))
D = {4, 16, 20, 40, 96, 120}
A = {3, 5, 9, 15, 45}
# n -> (file, exact margin radius asserted, a little weaker than the bound md80.finish found)
COVERS = {
    82: ("cover_n082.json", F(5, 418)),      # 1/83.6  (bound found: 1/83.613)
    83: ("cover_n083.json", F(50, 4219)),    # 1/84.38 (bound found: 1/84.386)
}


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        c = json.load(f)
    return c, [int(a) for a, _ in c["runners"]], [F(str(b)) for _, b in c["runners"]]


def shape(n):
    return sorted((set(range(2, 2 * (n + 1) + 1, 2)) - D) | A)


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


class Shape(unittest.TestCase):
    def test_shape_sizes(self):
        for n in (79, 80, 82, 83):
            self.assertEqual(len(shape(n)), n)

    def test_known_covers_have_the_shape(self):
        for name, n in (("cover_n079.json", 79), ("cover_n080.json", 80)):
            _, v, _ = load(name)
            self.assertEqual(sorted(v), shape(n), name)


class Covers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {n: load(name) for n, (name, _) in COVERS.items()}

    def test_runners(self):
        for n, (c, v, s) in self.data.items():
            self.assertEqual(c["n"], n)
            self.assertEqual(c["R"], "1/%d" % (n + 1))
            self.assertEqual(len(v), n)
            self.assertEqual(len(set(v)), n)
            self.assertTrue(all(w >= 1 for w in v))
            self.assertEqual(sorted(v), shape(n))
            for x in s:
                self.assertTrue(0 <= x < 1)
                self.assertEqual((10 ** 8) % x.denominator, 0)

    def test_verify_cover(self):
        for n, (c, v, s) in self.data.items():
            facts = verify_cover.check_certificate(c)
            self.assertTrue(facts["counterexample"], (n, facts))

    def test_verify_cover_margin(self):
        for n, (c, v, s) in self.data.items():
            r = COVERS[n][1]
            self.assertLess(r, F(1, n + 1))
            self.assertIsNone(verify_cover.first_gap(v, s, r), n)

    def test_pointwise(self):
        for n, (c, v, s) in self.data.items():
            self.assertIsNone(pointwise_cover(v, s, F(1, n + 1)), n)
            self.assertIsNone(pointwise_cover(v, s, COVERS[n][1]), n)


class Method(unittest.TestCase):
    def test_pointwise_finds_the_79_hole(self):
        _, v, s = load("cover_n079.json")
        self.assertIsNone(pointwise_cover(v, s, F(1, 80)))
        hole = pointwise_cover(v, s, F(1, 81))
        self.assertIsNotNone(hole)
        self.assertFalse(covered_at(v, s, F(1, 81), hole))

    def test_small_cases_by_hand(self):
        # speeds 1 and 2 at shift 0. R = 9/20 covers (speed 1 leaves [0.45, 0.55] open, where 2t
        # is within 0.1 of 1); R = 1/10 does not (t = 1/4).
        self.assertIsNone(pointwise_cover([1, 2], [F(0), F(0)], F(9, 20)))
        self.assertIsNotNone(pointwise_cover([1, 2], [F(0), F(0)], F(1, 10)))

    def test_methods_agree_on_random_instances(self):
        rng = random.Random(82)
        for _ in range(300):
            n = rng.randint(2, 7)
            v = rng.sample(range(1, 19), n)
            s = [F(rng.randrange(97), 97) for _ in v]
            R = F(rng.randint(30, 300), 1000)
            self.assertEqual(pointwise_cover(v, s, R) is None,
                             verify_cover.first_gap(v, s, R) is None, (v, s, R))


if __name__ == "__main__":
    unittest.main()
