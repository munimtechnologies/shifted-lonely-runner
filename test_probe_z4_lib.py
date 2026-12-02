# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for probe_z4_lib (PREREG_rules_ar.md). Standard library only, seconds."""
import itertools
import random
import unittest
from fractions import Fraction as F

import probe_z2_lib as z2
import probe_z4_lib as z


def brute(cons):
    nodes = sorted(set().union(*[set(a) | set(b) for a, b in cons])) if cons else []
    for perm in itertools.permutations(nodes):
        rank = {r: i for i, r in enumerate(perm)}
        if all(min(rank[x] for x in a) < max(rank[y] for y in b) for a, b in cons):
            return True
    return False


def order_ok(cons, order):
    rank = {r: i for i, r in enumerate(order)}
    return all(min(rank[x] for x in a) < max(rank[y] for y in b) for a, b in cons)


class Ordering(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(z.order_fix2([]), ([], "ok"))

    def test_two_cycle(self):
        self.assertEqual(z.order_fix2([([1], [2]), ([2], [1])]), (None, "impossible"))

    def test_greedy_trap(self):
        cons = [([1], [3, 2]), ([2], [1])]
        order, st = z.order_fix2(cons)
        self.assertEqual(st, "ok")
        self.assertTrue(order_ok(cons, order))

    def test_long_chain(self):
        cons = [([i], [i + 1]) for i in range(1, 61)]
        order, st = z.order_fix2(cons)
        self.assertEqual(st, "ok")
        self.assertEqual(order, list(range(1, 62)))

    def test_cycle_hidden_among_many(self):
        # 120 harmless constraints plus one two-cycle: decided at once, no budget
        cons = [([i], [i + 1]) for i in range(1, 61)]
        cons += [([i], [i + 1, i + 2]) for i in range(1, 60)]
        cons += [([70], [71]), ([71], [70])]
        self.assertEqual(z.order_fix2(cons, node_budget=5000), (None, "impossible"))

    def test_against_brute_force(self):
        rnd = random.Random(11)
        for _ in range(400):
            cons = []
            for _ in range(rnd.randrange(1, 7)):
                nodes = rnd.sample(range(1, 6), rnd.randrange(2, 5))
                k = rnd.randrange(1, len(nodes))
                cons.append((nodes[:k], nodes[k:]))
            order, st = z.order_fix2(cons)
            self.assertIn(st, ("ok", "impossible"))
            self.assertEqual(st == "ok", brute(cons), cons)
            if st == "ok":
                self.assertTrue(order_ok(cons, order), (cons, order))


class Bounds(unittest.TestCase):
    def test_vbound(self):
        self.assertEqual(z.vbound(F(1, 10), F(1, 4), 100), (4, False))   # 2R/L = 5 -> 4
        self.assertEqual(z.vbound(F(1, 11), F(1, 4), 100), (5, False))   # 5.5 -> 5
        self.assertEqual(z.vbound(F(0), F(1, 4), 100), (100, True))
        self.assertEqual(z.vbound(F(1, 10 ** 6), F(1, 4), 100), (100, True))

    def test_meet_all(self):
        a = (F(1, 10), F(2, 10))
        self.assertEqual(z.meet_all(z.ALL, a), a)
        self.assertEqual(z.meet_all(a, z.ALL), a)
        self.assertIsNone(z.meet_all(None, a))
        self.assertEqual(z.meet_all(a, (F(11, 10), F(13, 10))), (F(1, 10), F(2, 10)))


class Toys(unittest.TestCase):
    def test_toy_p_base(self):
        rs, R = z.TOY_P
        base = [(1, F(0)), (2, F(0)), (3, F(0))]
        self.assertFalse(z2.covers(base, R))
        self.assertTrue(z2.covers(base + [(4, F(0))], R))

    def test_sanity_pairs(self):
        ok, lines = z.sanity_pairs()
        self.assertTrue(ok, "\n".join(lines))

    def test_sanity2(self):
        ok, lines = z.sanity2()
        self.assertTrue(ok, "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
