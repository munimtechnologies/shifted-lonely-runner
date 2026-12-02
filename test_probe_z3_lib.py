# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for probe_z3_lib (route 19v, PREREG_rules_aq.md). Standard library only, seconds."""
import itertools
import random
import unittest
from fractions import Fraction as F

import probe_z2_lib as z2
import probe_z3_lib as z


def brute(cons):
    nodes = sorted(set().union(*[set(a) | set(b) for a, b in cons])) if cons else []
    for perm in itertools.permutations(nodes):
        if z.order_ok(cons, list(perm)):
            return True
    return False


class Ordering(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(z.order_fix([]), ([], "ok"))

    def test_two_cycle(self):
        order, st = z.order_fix([([1], [2]), ([2], [1])])
        self.assertEqual(st, "impossible")
        self.assertEqual(z.find_cycle([([1], [2]), ([2], [1])])[0],
                         z.find_cycle([([1], [2]), ([2], [1])])[-1])

    def test_greedy_trap(self):
        # placing 3 first (unblocked) would fail; the valid order is 2 < 1 < 3
        cons = [([1], [3, 2]), ([2], [1])]
        order, st = z.order_fix(cons)
        self.assertEqual(st, "ok")
        self.assertTrue(z.order_ok(cons, order))

    def test_against_brute_force(self):
        rnd = random.Random(11)
        for _ in range(300):
            cons = []
            for _ in range(rnd.randrange(1, 6)):
                nodes = rnd.sample(range(1, 6), rnd.randrange(2, 5))
                k = rnd.randrange(1, len(nodes))
                cons.append((nodes[:k], nodes[k:]))
            order, st = z.order_fix(cons)
            self.assertNotEqual(st, "budget")
            self.assertEqual(st == "ok", brute(cons), cons)
            if st == "ok":
                self.assertTrue(z.order_ok(cons, order), (cons, order))


class Geometry(unittest.TestCase):
    def test_cells(self):
        cs = z.cells((F(1, 10), F(3, 10)), [(F(2, 10), F(4, 10))])
        self.assertEqual(cs, [F(3, 20), F(1, 4)])
        cs = z.cells(None, [(F(9, 10), F(11, 10))])
        self.assertEqual(sorted(cs), [F(0), F(1, 2)])

    def test_in_arc(self):
        self.assertTrue(z.in_arc(F(1, 20), (F(9, 10), F(11, 10))))
        self.assertFalse(z.in_arc(F(1, 10), (F(9, 10), F(11, 10))))

    def test_build(self):
        rs = z.build([(2, F(0)), (3, F(1, 2))], [3, 2], 5, F(1, 7), F(1, 100))
        self.assertEqual(rs, [(2, F(2, 100)), (3, F(1, 2)), (5, F(1, 7))])

    def test_touchers_cert79_top(self):
        r = z2.runners_fr(z2.CERT79)
        R = F(82, 6561)
        p = F(6479, 13122)
        self.assertTrue(z2.is_uncovered_point(r, p, R))
        a, b = z.touchers(r, p, R)
        self.assertTrue(a and b, (a, b))


class Toys(unittest.TestCase):
    def test_sanity_tiers(self):
        ok, lines = z.sanity()
        self.assertTrue(ok, "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
