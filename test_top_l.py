# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for route 19l (top_l.py, PREREG_rules_aa.md). No solver call is made: the tests check the
7-copy menu by hand-computed values, that menu l(9) at N = 63 equals route 19g's menu g(63) with
7-smooth touchables, that the n = 79 rule lies in menu l(45) at N = 80 and Poliakova's 9 -> 8 rule
in menu l(9) at N = 97 (both pass the exact fixed-N test), the implication logic, the tier table,
the report and the long-run files."""
import json
import os
import shutil
import tempfile
import unittest
from fractions import Fraction as F

import rules_m
import top_g as tg
import top_l as tl
import top_o as to

H = F(1, 2)
Q4 = F(1, 4)
OPEN = [n for n in range(58, 95) if n not in (63, 79)]

# cover_n079.json's rule (test_cover_n079.py), N = 80, gain 1 (as in test_top_j.py).
RULE_R80 = {
    "m": 2,
    "removed": [4, 16, 20, 40, 96, 120],
    "rephased": {8: (F(0), F(-1)), 12: (H, H), 24: (H, H), 32: (F(0), F(-3, 2)), 48: (H, H),
                 60: (H, H), 80: (F(0), F(-1)), 160: (F(0), F(1))},
    "added": {3: (Q4, F(0)), 5: (Q4, H), 9: (Q4, F(0)), 15: (Q4, F(0)), 45: (Q4, F(0))},
}


class TestMenu(unittest.TestCase):
    def test_added(self):
        self.assertEqual(tl.added_l(84, 81), [1, 3, 7, 9, 21, 27, 63, 81])
        self.assertEqual(tl.added_l(63, 45), [1, 3, 5, 7, 9, 15, 21, 35, 45, 63, 105])
        self.assertEqual(tl.added_l(80, 45), [1, 3, 5, 7, 9, 15, 21, 35, 45, 63, 105])
        self.assertEqual(tl.added_l(91, 9), [1, 3, 7, 9, 21, 63])
        self.assertEqual(tl.added_l(91, 81), [1, 3, 7, 9, 21, 27, 63, 81])   # 189 > 183
        self.assertEqual(tl.added_l(63, 81), [1, 3, 7, 9, 21, 27, 63, 81])
        self.assertEqual(tl.added_l(97, 9), [1, 3, 7, 9, 21, 63])
        with self.assertRaises(ValueError):
            tl.added_l(80, 10)

    def test_partition_77(self):
        touch, fixed, _added = tl.menu_l(77, 9)
        self.assertEqual(sorted(touch + fixed), list(range(2, 155, 2)))
        self.assertEqual(len(set(touch) & set(fixed)), 0)
        for w in (28, 56, 84, 112, 140, 154, 4, 8, 12, 96, 120, 144):
            self.assertIn(w, touch, w)
        for w in (44, 88, 132, 2, 6, 14, 42, 70):
            self.assertIn(w, fixed, w)
        self.assertEqual(set(touch) - set(to.pools_o(77, tl.P7)[0]), {154})

    def test_top_already_smooth(self):
        touch, _fixed, _added = tl.menu_l(84, 9)
        self.assertEqual(touch, to.pools_o(84, tl.P7)[0])
        self.assertIn(168, touch)

    def test_menu_63_equals_g63(self):
        self.assertEqual(tuple(tl.menu_l(63, 9)), tuple(tg.menu_g(63, 63, tg.P7)))

    def test_clauses_build(self):
        N, g = 77, 1
        rho = to.rho_of(N, g)
        touch, fixed, added = tl.menu_l(N, 9)
        k = rules_m.responsible_classes(154, 2)[0]
        cls = tg.class_clauses_g(154, k, N, rho, touch, fixed, added, tg.S0_TOUCH, tg.S0_ADDED,
                                 to.betas_of("h"))
        self.assertIsInstance(cls, list)
        N, g = 70, 2
        rho = to.rho_of(N, g)
        touch, fixed, added = tl.menu_l(N, 9)
        k = rules_m.responsible_classes(28, 2)[0]
        cls = tg.class_clauses_g(28, k, N, rho, touch, fixed, added, tg.S0_TOUCH, tg.S0_ADDED,
                                 to.betas_of("h"))
        self.assertIsInstance(cls, list)


class TestTable(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(tl.ORDER[:2], ["l80d45", "l97d9"])
        self.assertEqual(len(tl.ORDER), 2 + 4 * 8)
        self.assertEqual(len(tl.ORDER), len(set(tl.ORDER)))
        self.assertEqual(tl.ORDER[2], "l91d81")
        self.assertEqual(tl.tag_l(77, 2, 45), "l77g2d45")
        self.assertIn("l70g2d81", tl.ORDER)
        self.assertNotIn("l63g2d81", tl.ORDER)
        self.assertNotIn("l84g2d81", tl.ORDER)
        for t in tl.ORDER:
            N, g, P, D = tl.TIERS[t]
            self.assertEqual(P, tl.P7)
            self.assertEqual(D % 2, 1)
            if t in tl.SANITY_L:
                self.assertEqual(g, 1)
                self.assertIn(N - g, (96, 79))
                continue
            self.assertEqual(N % 7, 0, t)
            self.assertIn(g, (1, 2))
            self.assertIn(N - g, OPEN, t)


class TestKnownRules(unittest.TestCase):
    def test_n79_rule(self):
        ok, why = tl.in_menu_l(RULE_R80, 80, 45)
        self.assertTrue(ok, why)
        self.assertFalse(tl.in_menu_l(RULE_R80, 80, 9)[0])   # 5, 15, 45 are not offered
        self.assertTrue(to.fixed_check(RULE_R80, 80)[0])
        self.assertEqual(tl.seven_used(rules_m.rule_to_json(RULE_R80)), ([], []))

    def test_poliakova(self):
        rule = rules_m.POLIAKOVA_9_8
        ok, why = tl.in_menu_l(rule, 97, 9)
        self.assertTrue(ok, why)
        self.assertTrue(to.fixed_check(rule, 97, g=1)[0])

    def test_seven_used_synthetic(self):
        rj = {"m": 2, "removed": [8, 28], "rephased": {"56": ["0", "1"]},
              "added": {"3": ["1/4", "0"], "21": ["1/4", "0"]}}
        self.assertEqual(tl.seven_used(rj), ([28, 56], [21]))


class TestImplied(unittest.TestCase):
    def test_implied(self):
        st = {"l84d81": {"status": "INFEASIBLE", "turns": 1}}
        self.assertEqual(tl.implied(st, "l84d27"), ("INFEASIBLE", "l84d81"))
        self.assertEqual(tl.implied(st, "l84d9"), ("INFEASIBLE", "l84d81"))
        self.assertIsNone(tl.implied(st, "l84d45"))   # 5 is not in the d81 menu
        self.assertIsNone(tl.implied(st, "l77d9"))    # other base
        st = {"l77d81": {"status": "INFEASIBLE"}}
        self.assertIsNone(tl.implied(st, "l77g2d9"))  # other gain
        st = {"l77g2d81": {"status": "INFEASIBLE"}}
        self.assertEqual(tl.implied(st, "l77g2d9"), ("INFEASIBLE", "l77g2d81"))
        st = {"l84d45": {"status": "INFEASIBLE"}}
        self.assertEqual(tl.implied(st, "l84d9"), ("INFEASIBLE", "l84d45"))
        st = {"l84d81": {"status": "FOUND"}}
        self.assertEqual(tl.implied(st, "l84d9")[0], "SKIP")
        st = {"l84d81": {"status": "INFEASIBLE", "implied_by": "x"}}
        self.assertIsNone(tl.implied(st, "l84d9"))
        st = {"l97d9": {"status": "INFEASIBLE"}}
        self.assertIsNone(tl.implied(st, "l97d9"))

    def test_seeds_and_pick(self):
        st = {"l77d81": {"status": "UNKNOWN", "classes": [[154, 3], [6, 1]], "turns": 1},
              "l77g2d81": {"status": "UNKNOWN", "classes": [[28, 1]], "turns": 1}}
        s = tl.seeds_for("l77d45", st)
        self.assertIn([154, 3], s)
        self.assertNotIn([6, 1], s)    # 6 is not touchable
        self.assertNotIn([28, 1], s)   # other gain
        self.assertEqual(tl.pick({}, tl.ORDER), "l80d45")
        done = {t: {"status": "INFEASIBLE"} for t in tl.ORDER}
        self.assertIsNone(tl.pick(done, tl.ORDER))


class TestLongRun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="mv2-topl-test-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_zero_turns(self):
        out = os.path.join(self.d, "out")
        l1 = os.path.join(self.d, "l1")
        os.makedirs(l1)
        with open(os.path.join(l1, "state.json"), "w", encoding="utf-8") as f:
            json.dump({"l91d81": {"status": "INFEASIBLE", "turns": 1, "it_total": 2,
                                  "sec_total": 30}}, f)
        _state, why = tl.run_long(out, l1_dir=l1, max_turns=0)
        self.assertEqual(why, "max_turns")
        with open(os.path.join(out, "report.txt"), encoding="utf-8") as f:
            rep = f.read()
        self.assertIn("IIT l80d45:-", rep)
        self.assertIn("l91d81:I2/30", rep)
        self.assertIn("STATUS new_n=-", rep)
        with open(os.path.join(out, "progress.log"), encoding="utf-8") as f:
            log = f.read()
        self.assertIn("from=l1=1", log)
        self.assertTrue(os.path.exists(os.path.join(out, "done.txt")))

    def test_report_found(self):
        rj = rules_m.rule_to_json(rules_m.POLIAKOVA_9_8)
        st = {"l97d9": {"status": "FOUND", "rule": rj, "cert": {"ok": True}},
              "l84d9": {"status": "INFEASIBLE", "it_total": 3, "sec_total": 40},
              "l91d81": {"status": "FOUND", "rule": rj, "cert": {"ok": True},
                         "seven": {"touched": [], "added": []},
                         "neighbours": {"90": None, "92": True}}}
        rep = tl.report(st, tl.ORDER, "x")
        self.assertIn("SANE l97d9 N=97 n=96", rep)
        self.assertIn("RULE l91d81 N=91 n=90", rep)
        self.assertIn("SEVEN l91d81", rep)
        self.assertIn("NEIGH l91d81", rep)
        self.assertIn("l84d9:I3/40", rep)
        self.assertIn("new_n=[90]", rep)
        json.dumps(st)


if __name__ == "__main__":
    unittest.main()
