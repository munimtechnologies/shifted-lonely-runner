# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for route 19g (top_g.py, PREREG_rules_v.md). No solver call is made: the tests check the
tier table, that the n = 79 rule lies in menu g(45) at N = 80, that every clause route 19g builds
for that rule's classes is satisfied by the rule (clause soundness), that the clause builder
equals top_o.class_clauses_o when the two s0 menus coincide, the implication logic, and the
long-run files."""
import json
import os
import shutil
import tempfile
import unittest
from fractions import Fraction as F

import rules_m
import top_g as tg
import top_o as to
import top_q as tq

H = F(1, 2)
Q4 = F(1, 4)

# cover_n079.json's rule (test_cover_n079.py), N = 80, gain 1.
RULE_R80 = {
    "m": 2,
    "removed": [4, 16, 20, 40, 96, 120],
    "rephased": {8: (F(0), F(-1)), 12: (H, H), 24: (H, H), 32: (F(0), F(-3, 2)), 48: (H, H),
                 60: (H, H), 80: (F(0), F(-1)), 160: (F(0), F(1))},
    "added": {3: (Q4, F(0)), 5: (Q4, H), 9: (Q4, F(0)), 15: (Q4, F(0)), 45: (Q4, F(0))},
}


def active(rule, touch):
    """Keys of the rule as the clause builder names them."""
    reph = rule["rephased"]
    keys = set()
    for w in touch:
        if w in rule["removed"]:
            continue
        if w in reph:
            keys.add(("e", w, F(reph[w][0]), F(reph[w][1])))
        else:
            keys.add(("u", w))
    for a, (s0, b) in rule["added"].items():
        keys.add(("o", a, F(s0), F(b)))
    return keys


class TestTable(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(tg.ORDER[0], "g80d45")
        self.assertEqual(len(tg.ORDER), len(set(tg.ORDER)))
        for t in tg.ORDER:
            N, g, P, D = tg.TIERS[t]
            n = N - g
            self.assertEqual(D % 2, 1)
            self.assertIn(2 * N, to.pools_o(N, P)[0], t)  # top trick available
            if t in tg.SANITY:
                self.assertEqual(n, 79)
            else:
                self.assertTrue(58 <= n <= 94 and n not in (63, 79), t)
        self.assertEqual(tg.tag_of(80, 2, 45), "g80g2d45")
        self.assertIn("g96g2d81", tg.TIERS)

    def test_menu(self):
        self.assertEqual(tg.divisors(45), [1, 3, 5, 9, 15, 45])
        touch, fixed, added = tg.menu_g(60, 135, tg.P5)
        self.assertEqual(added, [1, 3, 5, 9, 15, 27, 45])  # 135 > 2N + 1 = 121
        self.assertEqual(sorted(touch + fixed), list(range(2, 121, 2)))
        with self.assertRaises(ValueError):
            tg.menu_g(60, 10, tg.P5)


class TestN79InMenu(unittest.TestCase):
    def test_rule_in_menu_and_exact(self):
        ok, why = tg.in_menu(RULE_R80, 80, 45, tg.P5)
        self.assertTrue(ok, why)
        self.assertFalse(tg.in_menu(RULE_R80, 80, 81, tg.P5)[0])  # 5, 15, 45 do not divide 81
        self.assertTrue(to.fixed_check(RULE_R80, 80)[0])

    def test_clause_soundness(self):
        N, g, D = 80, 1, 45
        rho = to.rho_of(N, g)
        touch, fixed, added = tg.menu_g(N, D, tg.P5)
        keys = active(RULE_R80, touch)
        betas = to.betas_of("h")
        touched = sorted(set(RULE_R80["removed"]) | set(RULE_R80["rephased"]))
        n_cls = 0
        for q in touched:
            for k in to._spread(rules_m.responsible_classes(q, 2), 5):
                cls = tg.class_clauses_g(q, k, N, rho, touch, fixed, added, tg.S0_TOUCH,
                                         tg.S0_ADDED, betas)
                for c in cls:
                    n_cls += 1
                    self.assertTrue(any(tuple(x) in keys for x in c), (q, k, c))
        self.assertGreater(n_cls, 0)

    def test_equals_class_clauses_o(self):
        N, g = 80, 1
        rho = to.rho_of(N, g)
        touch, fixed, added = to.pools_o(N, tg.P5)
        s0s = to.s0_menu(tq.DENS_Q)
        betas = to.betas_of("h")
        for q, k in ((8, 1), (160, 37), (48, 5)):
            a = tg.class_clauses_g(q, k, N, rho, touch, fixed, added, s0s, s0s, betas)
            b = to.class_clauses_o(q, k, N, rho, touch, fixed, added, s0s, betas)
            self.assertEqual(a, b, (q, k))


class TestSimple63(unittest.TestCase):
    def test_simple63_in_menu_9(self):
        # top_q.SIMPLE_63: remove 8, 32, 96; rephase with s0 in {0, 1/2}; add 3, 9 at 3/4.
        ok, why = tg.in_menu(tq.SIMPLE_63, 64, 9, tg.P5)
        self.assertTrue(ok, why)


class TestImplied(unittest.TestCase):
    def test_implied(self):
        st = {"g72d135": {"status": "INFEASIBLE", "turns": 1}}
        self.assertEqual(tg.implied(st, "g72d45"), ("INFEASIBLE", "g72d135"))
        self.assertEqual(tg.implied(st, "g72d27"), ("INFEASIBLE", "g72d135"))
        self.assertIsNone(tg.implied(st, "g72d81"))   # 81 does not divide 135
        self.assertIsNone(tg.implied(st, "g60d45"))   # other N
        st = {"g60d81": {"status": "FOUND", "turns": 1}}
        self.assertEqual(tg.implied(st, "g60d45")[0], "SKIP")
        self.assertIsNone(tg.implied(st, "g80d45"))   # sanity is never skipped
        # at N = 60, 2N + 1 = 121: divisors of 135 up to 121 contain those of 45
        st = {"g60d135": {"status": "INFEASIBLE"}}
        self.assertEqual(tg.implied(st, "g60d45"), ("INFEASIBLE", "g60d135"))
        # an implied INFEASIBLE does not propagate by itself
        st = {"g60d45": {"status": "INFEASIBLE", "implied_by": "g60d135"}}
        self.assertIsNone(tg.implied(st, "g60d15"))

    def test_seeds(self):
        ext = {"r72": {"classes": [[144, 5], [144, 7], [8, 1], [6, 1]]}}
        st = {"g72d81": {"status": "UNKNOWN", "classes": [[48, 5]]}}
        s = tg.seeds_for("g72d45", st, ext)
        self.assertIn([144, 5], s)
        self.assertIn([48, 5], s)
        self.assertNotIn([6, 1], s)  # 6 is not touchable


class TestLongRun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="mv2-topg-test-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_zero_turns(self):
        out = os.path.join(self.d, "out")
        state, why = tg.run_long(out, max_turns=0)
        self.assertEqual(why, "max_turns")
        rep = open(os.path.join(out, "report.txt"), encoding="utf-8").read()
        self.assertIn("GIT g80d45:-", rep)
        self.assertIn("STATUS new_n=-", rep)
        self.assertTrue(os.path.exists(os.path.join(out, "done.txt")))
        self.assertTrue(os.path.exists(os.path.join(out, "progress.log")))

    def test_report_found(self):
        rj = rules_m.rule_to_json(RULE_R80)
        st = {"g80d45": {"status": "FOUND", "rule": rj, "cert": {"ok": True}},
              "g72d45": {"status": "INFEASIBLE", "it_total": 3, "sec_total": 40}}
        rep = tg.report(st, tg.ORDER, "x")
        self.assertIn("SANE g80d45 N=80 n=79", rep)
        self.assertNotIn("RULE ", rep)
        self.assertIn("g72d45:I3/40", rep)
        json.dumps(st)


if __name__ == "__main__":
    unittest.main()
