# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for crossing.py v1 (route 26). Standard library only."""
import os
import time
import unittest
from fractions import Fraction as F

import anneal58 as A
import crossing as X

HERE = os.path.dirname(os.path.abspath(__file__))


class Arithmetic(unittest.TestCase):
    def test_the_two_walls(self):
        # 81: |41*86 - 22*160| = |3526 - 3520| = 6 and 2*(160 + 86) = 492; 6/492 = 1/82
        self.assertEqual(X.crossing_ratio(160, 86, 41, 22), F(1, 82))
        # 69: |44*26 - 10*114| = |1144 - 1140| = 4 and 2*(114 + 26) = 280; 4/280 = 1/70
        self.assertEqual(X.crossing_ratio(114, 26, 44, 10), F(1, 70))
        # the same identities written as in the notes: p/a - q/b = 2 R (1/a + 1/b)
        self.assertEqual(F(41, 160) - F(22, 86), 2 * F(1, 82) * (F(1, 160) + F(1, 86)))
        self.assertEqual(F(44, 114) - F(10, 26), 2 * F(1, 70) * (F(1, 114) + F(1, 26)))

    def test_symmetric(self):
        self.assertEqual(X.crossing_ratio(160, 86, 41, 22), X.crossing_ratio(86, 160, 22, 41))


class Cycles(unittest.TestCase):
    def test_two_node_cycle(self):
        # cycle 0 -> 1 -> 0 with sum C = -1 and sum H = 2: ratio 1/2
        cons = {(0, 1): (F(-1), F(1), None), (1, 0): (F(0), F(1), None)}
        cyc = X.neg_cycle(2, cons, F(1, 4))
        self.assertIsNotNone(cyc)
        self.assertEqual(sorted(cyc), [(0, 1), (1, 0)])
        self.assertEqual(X.cycle_ratio(cons, cyc), F(1, 2))
        self.assertIsNone(X.neg_cycle(2, cons, F(1, 2)))   # weight exactly 0: not negative
        self.assertIsNone(X.neg_cycle(2, cons, F(3, 4)))
        cyc, r, exact = X.max_ratio_cycle(2, cons, F(0))
        self.assertEqual((r, exact), (F(1, 2), True))

    def test_dinkelbach_finds_the_larger_ratio(self):
        # two cycles: 0-1 with ratio 1/2 and 1-2 with ratio 3/2; the max is 3/2
        cons = {(0, 1): (F(-1), F(1), None), (1, 0): (F(0), F(1), None),
                (1, 2): (F(-3), F(1), None), (2, 1): (F(0), F(1), None)}
        cyc, r, exact = X.max_ratio_cycle(3, cons, F(0))
        self.assertEqual(r, F(3, 2))
        self.assertTrue(exact)
        self.assertEqual(sorted(cyc), [(1, 2), (2, 1)])
        cyc2, r2, _ = X.max_ratio_cycle(3, cons, F(3, 2))
        self.assertIsNone(cyc2)

    def test_self_loop(self):
        cons = {(0, 0): (F(-1), F(2), None)}
        cyc = X.neg_cycle(1, cons, F(0))
        self.assertEqual(cyc, [(0, 0)])
        self.assertEqual(X.cycle_ratio(cons, cyc), F(1, 2))
        self.assertIsNone(X.neg_cycle(1, cons, F(1, 2)))


class OnTheEighty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n, cls.v, cls.s, cls.label = X.load_cfg(os.path.join(HERE, "cover_n080.json"))

    def test_load(self):
        self.assertEqual(self.n, 80)
        self.assertEqual(len(self.s), 80)
        self.assertTrue(all(0.0 <= x < 1.0 for x in self.s))
        self.assertTrue(self.label.startswith("cert:"))

    def test_edges_match_anneal58(self):
        g = A.gamma_float(self.v, self.s)
        chain = A.greedy_chain(self.v, self.s, g * (1.0 + 1e-9))
        self.assertIsNotNone(chain)
        mine = X.edges_with_arcs(self.v, chain)
        theirs = A.chain_edges(self.v, chain)
        self.assertEqual(set(mine), set(theirs))
        for key, (C, H) in theirs.items():
            self.assertEqual(mine[key][0], C)
            self.assertEqual(mine[key][1], H)

    def test_critical_cycle_is_below_gamma(self):
        g = A.gamma_float(self.v, self.s)
        cc = X.critical_cycle(self.v, self.s)
        self.assertIsNotNone(cc)
        self.assertIsNotNone(cc["cycle_speeds"])
        r = F(cc["ratio"])
        # the shifts themselves keep the chain overlapping at gamma (1 + 1e-9), so R* is at most that
        self.assertLessEqual(r, F(g * (1.0 + 1e-9)))
        self.assertLess(r, F(1, 81))
        self.assertTrue(cc["below"])
        self.assertFalse(cc["at_wall"])
        self.assertEqual(cc["cycle_len"], len(cc["edges"]))
        # every edge of the cycle is an edge of the chain's graph
        self.assertTrue(set(cc["cycle_speeds"]) <= set(self.v))

    def test_swaps_keep_the_shape(self):
        R = (1.0 / 81) * (1.0 - 1e-9)
        idx = [0, 1, 2]
        st = X.single_swaps(self.v, self.s, idx, R, 200, time.time() + 5)
        if st is not None:
            self.assertEqual(len(st[0]), 80)
            self.assertEqual(len(set(st[0])), 80)
            self.assertEqual(len(st[1]), 80)
        pr, info = X.pair_swaps(self.v, self.s, idx, R, 200, time.time() + 5)
        self.assertIn("pairs", info)
        if pr is not None:
            self.assertEqual(len(pr[0]), 80)
            self.assertEqual(len(set(pr[0])), 80)


class Files(unittest.TestCase):
    def test_wall_file_loads(self):
        p = os.path.join(HERE, "runs", "rules", "wall_n081.json")
        n, v, s, label = X.load_cfg(p)
        self.assertEqual(n, 81)
        self.assertIn(160, v)
        self.assertIn(86, v)

    def test_order(self):
        ps = [os.path.join(HERE, "cover_n080.json"),
              os.path.join(HERE, "runs", "rules", "wall_n081.json")]
        self.assertEqual(os.path.basename(X.order_files(ps)[0]), "wall_n081.json")


if __name__ == "__main__":
    unittest.main()
