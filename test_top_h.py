# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for route 19h (top_h.py, PREREG_rules_w.md). No solver call is made: the tests check the
tier table, that both known ladders and the n = 79 and small n = 63 rules lie in the two-ladder
menu g(405), the implication logic, the seeding from route 19g's cache, and the long-run files."""
import json
import os
import shutil
import tempfile
import unittest
from fractions import Fraction as F

import rules_m
import top_g as tg
import top_h as th
import top_o as to
import top_q as tq

H = F(1, 2)
Q4 = F(1, 4)

# cover_n079.json's rule (as in test_cover_n079.py and test_top_g.py), N = 80, gain 1.
RULE_R80 = {
    "m": 2,
    "removed": [4, 16, 20, 40, 96, 120],
    "rephased": {8: (F(0), F(-1)), 12: (H, H), 24: (H, H), 32: (F(0), F(-3, 2)), 48: (H, H),
                 60: (H, H), 80: (F(0), F(-1)), 160: (F(0), F(1))},
    "added": {3: (Q4, F(0)), 5: (Q4, H), 9: (Q4, F(0)), 15: (Q4, F(0)), 45: (Q4, F(0))},
}


class TestTable(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(th.ORDER[0], "h80d405")
        self.assertEqual(len(th.ORDER), 1 + 3 * 8)
        self.assertEqual(len(th.ORDER), len(set(th.ORDER)))
        for t in th.ORDER:
            N, g, P, D = th.TIERS[t]
            n = N - g
            self.assertEqual(D % 2, 1)
            self.assertIn(2 * N, to.pools_o(N, P)[0], t)  # top trick available
            if t in th.SANITY_H:
                self.assertEqual(n, 79)
            else:
                self.assertTrue(58 <= n <= 94 and n not in (63, 79), t)
        self.assertEqual(th.tag_h(80, 2, 405), "h80g2d405")
        self.assertIn("h96g2d2025", th.TIERS)
        self.assertNotIn("h80g2d405", tg.TIERS)  # no overlap with route 19g's tags

    def test_two_ladders(self):
        for N in (64, 80, 96):
            a = th.added_set(N, 405)
            self.assertTrue({3, 5, 9, 15, 45} <= a, N)    # the n = 79 ladder
            self.assertTrue({1, 3, 9, 27, 81} <= a, N)    # Callens's n = 63 ladder
        self.assertEqual(sorted(th.added_set(64, 405)), [1, 3, 5, 9, 15, 27, 45, 81])
        self.assertEqual(sorted(th.added_set(96, 405)), [1, 3, 5, 9, 15, 27, 45, 81, 135])
        self.assertEqual(sorted(th.added_set(80, 2025)),
                         [1, 3, 5, 9, 15, 25, 27, 45, 75, 81, 135])

    def test_known_rules_in_menu(self):
        ok, why = tg.in_menu(RULE_R80, 80, 405, th.P5)
        self.assertTrue(ok, why)
        ok, why = tg.in_menu(tq.SIMPLE_63, 64, 405, th.P5)
        self.assertTrue(ok, why)
        self.assertTrue(to.fixed_check(RULE_R80, 80)[0])


class TestImplied(unittest.TestCase):
    def test_implied(self):
        st = {"h80g2d2025": {"status": "INFEASIBLE", "turns": 1}}
        self.assertEqual(th.implied(st, "h80g2d405"), ("INFEASIBLE", "h80g2d2025"))
        self.assertEqual(th.implied(st, "h80g2d225"), ("INFEASIBLE", "h80g2d2025"))
        self.assertIsNone(th.implied(st, "h64g2d405"))  # other N
        self.assertIsNone(th.implied(st, "h80d405"))    # sanity is never implied
        st = {"h80g2d405": {"status": "INFEASIBLE"}}
        self.assertIsNone(th.implied(st, "h80g2d225"))  # 25 does not divide 405
        st = {"h72d225": {"status": "FOUND"}}
        self.assertEqual(th.implied(st, "h72d405")[0], "SKIP")
        st = {"h72d2025": {"status": "INFEASIBLE", "implied_by": "x"}}
        self.assertIsNone(th.implied(st, "h72d405"))    # implied results do not propagate

    def test_seeds(self):
        ext = {"r80g2": {"classes": [[160, 3], [6, 1]]}}
        g1 = {"g80g2d45": {"status": "INFEASIBLE", "classes": [[48, 5]]},
              "g80d45": {"status": "FOUND", "classes": [[8, 1]]}}
        s = th.seeds_for("h80g2d405", {}, ext, g1)
        self.assertIn([160, 3], s)
        self.assertIn([48, 5], s)
        self.assertNotIn([6, 1], s)   # 6 is not touchable
        self.assertNotIn([8, 1], s)   # other gain
        s1 = th.seeds_for("h80d405", {}, ext, g1)
        self.assertIn([8, 1], s1)


class TestLongRun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="mv2-toph-test-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_zero_turns(self):
        out = os.path.join(self.d, "out")
        _state, why = th.run_long(out, max_turns=0)
        self.assertEqual(why, "max_turns")
        with open(os.path.join(out, "report.txt"), encoding="utf-8") as f:
            rep = f.read()
        self.assertIn("HIT h80d405:-", rep)
        self.assertIn("STATUS new_n=-", rep)
        self.assertTrue(os.path.exists(os.path.join(out, "done.txt")))
        self.assertTrue(os.path.exists(os.path.join(out, "progress.log")))

    def test_report_found(self):
        rj = rules_m.rule_to_json(RULE_R80)
        st = {"h80d405": {"status": "FOUND", "rule": rj, "cert": {"ok": True}},
              "h72d405": {"status": "INFEASIBLE", "it_total": 3, "sec_total": 40}}
        rep = th.report(st, th.ORDER, "x")
        self.assertIn("SANE h80d405 N=80 n=79", rep)
        self.assertNotIn("RULE ", rep)
        self.assertIn("h72d405:I3/40", rep)
        json.dumps(st)


if __name__ == "__main__":
    unittest.main()
