# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for pair58.py v1 (standard library only, under a minute). PREREG_rules_ax.md."""
import random
import time
import unittest

import anneal58 as A
import pair58 as P


class Geometry(unittest.TestCase):
    def test_arcs_hitting_matches_definition(self):
        rng = random.Random(1)
        for _ in range(40):
            w = rng.randint(1, 60)
            s = rng.random()
            R = rng.uniform(0.01, 0.2)
            g0 = rng.random()
            g1 = g0 + rng.uniform(0.0, 0.1)
            arcs = P.arcs_hitting(w, s, R, g0, g1)
            for k in range(201):
                t = g0 + (g1 - g0) * k / 200
                d = A.dist(w * t + s)
                if abs(d - R) < 1e-9:
                    continue
                self.assertEqual(d < R, any(a < t < b for a, b in arcs))

    def test_residual_matches_definition(self):
        rng = random.Random(2)
        for _ in range(40):
            w = rng.randint(1, 60)
            s = rng.random()
            R = rng.uniform(0.005, 0.1)
            gaps = []
            for _ in range(5):
                g0 = rng.random()
                gaps.append((g0, g0 + rng.uniform(0.0, 0.05)))
            res = P.residual(gaps, w, s, R)
            for g0, g1 in gaps:
                for k in range(101):
                    t = g0 + (g1 - g0) * k / 100
                    d = A.dist(w * t + s)
                    if abs(d - R) < 1e-9:
                        continue
                    inside = any(p0 - 1e-15 <= t <= p1 + 1e-15 for p0, p1 in res)
                    self.assertEqual(d >= R, inside)

    def test_make_pairs(self):
        pairs = P.make_pairs([3, 1], 5, 100)
        self.assertEqual(pairs[0], (1, 3))
        self.assertEqual(len(pairs), 7)
        self.assertEqual(len(set(pairs)), 7)
        self.assertTrue(all(i < j for i, j in pairs))
        self.assertEqual(len(P.make_pairs([3, 1], 5, 4)), 4)

    def test_critical_runners_below_gamma(self):
        rng = random.Random(3)
        for _ in range(5):
            v = rng.sample(range(1, 30), 9)
            s = [rng.random() for _ in v]
            g = A.gamma_float(v, s)
            crit, gaps = P.critical_runners(v, s, g * (1 - 1e-4))
            self.assertTrue(gaps)
            self.assertGreaterEqual(len(crit), 1)
            self.assertTrue(all(0 <= i < 9 for i in crit))


class PairMove(unittest.TestCase):
    def test_split_case_found_and_covers(self):
        rep = P.split_case()
        self.assertIsNotNone(rep)
        i, j, w1, s1, w2, s2, slack, tested = rep
        self.assertEqual((i, j), (1, 2))
        self.assertNotEqual(w1, w2)
        self.assertTrue(set([w1, w2]) <= {2, 3, 4})
        self.assertGreater(slack, 0)
        self.assertTrue(A.covers_float([1, w1, w2], [0.0, s1, s2], 0.32))

    def test_impossible_case_refused(self):
        self.assertIsNone(P.impossible_case())

    def test_trivial_when_rest_covers(self):
        # runner 0 alone (speed 1, radius 0.6 > 1/2) covers the circle, so any pair is free
        rep = P.pair_repair([1, 2, 3], [0.0, 0.1, 0.2], 0.6, 4, [(1, 2)], random.Random(0))
        self.assertIsNotNone(rep)
        self.assertEqual(rep[6], 1.0)

    def test_pair_repair_result_is_legal(self):
        rng = random.Random(4)
        for _ in range(4):
            v = rng.sample(range(1, 31), 10)
            s = [rng.random() for _ in v]
            g = A.gamma_float(v, s)
            R = g * (1 - 1e-3)
            crit, _ = P.critical_runners(v, s, R)
            rep = P.pair_repair(v, s, R, 30, P.make_pairs(crit, 10, 15), rng,
                                deadline=time.time() + 3.0)
            if rep is None:
                continue
            i, j, w1, s1, w2, s2, slack, tested = rep
            v2, s2l = list(v), list(s)
            v2[i], s2l[i], v2[j], s2l[j] = w1, s1, w2, s2
            self.assertEqual(len(set(v2)), 10)
            self.assertTrue(all(1 <= x <= 30 for x in v2))
            self.assertTrue(A.covers_float(v2, s2l, R))


class Ratchet2(unittest.TestCase):
    def test_ratchet2_never_raises_and_stays_legal(self):
        rng = random.Random(21)
        for _ in range(3):
            v = rng.sample(range(1, 31), 10)
            s = [rng.random() for _ in v]
            g0 = A.gamma_float(v, s)
            v2, s2, g2, info = P.ratchet2(v, s, 30, time.time() + 3.0, pair_seconds=1.0,
                                          max_pairs=10)
            self.assertLessEqual(g2, g0 * (1 + 1e-12))
            self.assertEqual(len(v2), 10)
            self.assertEqual(len(set(v2)), 10)
            self.assertTrue(all(1 <= w <= 30 for w in v2))
            self.assertTrue(A.covers_float(v2, s2, g2 * (1 + 1e-9)))
            self.assertAlmostEqual(g2, A.gamma_float(v2, s2), delta=1e-12)
            self.assertEqual(info["single_steps"] + info["pair_steps"] == 0, g2 == g0)


if __name__ == "__main__":
    unittest.main()
