# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for route 19j (top_j.py, PREREG_rules_y.md). No solver call is made: the tests check the
odd-scaled copy menu by hand-computed values, that menu j(9) at N = 80 equals route 19g's menu
g(45) and holds the n = 79 rule, that Poliakova's 9 -> 8 rule lies in menu j(9) at N = 97 and
passes the exact fixed-N test there, the copy-item detector, the implication logic, seeding from
route 19i and the long-run files."""
import json
import os
import shutil
import tempfile
import unittest
from fractions import Fraction as F

import rules_m
import top_g as tg
import top_j as tj
import top_o as to

H = F(1, 2)
Q4 = F(1, 4)
OPEN = [n for n in range(58, 95) if n not in (63, 79)]

# cover_n079.json's rule (test_cover_n079.py), N = 80, gain 1 (as in test_top_g.py).
RULE_R80 = {
    "m": 2,
    "removed": [4, 16, 20, 40, 96, 120],
    "rephased": {8: (F(0), F(-1)), 12: (H, H), 24: (H, H), 32: (F(0), F(-3, 2)), 48: (H, H),
                 60: (H, H), 80: (F(0), F(-1)), 160: (F(0), F(1))},
    "added": {3: (Q4, F(0)), 5: (Q4, H), 9: (Q4, F(0)), 15: (Q4, F(0)), 45: (Q4, F(0))},
}


class TestCopy(unittest.TestCase):
    def test_m(self):
        for N, m in ((88, 11), (80, 5), (95, 95), (78, 13), (64, 1), (97, 97), (93, 31)):
            self.assertEqual(tj.m_of(N), m, N)

    def test_copy_touch(self):
        self.assertEqual(tj.copy_touch(88), [44, 88, 132, 176])
        self.assertEqual(tj.copy_touch(95), [190])
        self.assertEqual(tj.copy_touch(78), [52, 104, 156])
        self.assertEqual(tj.copy_touch(92), [92, 184])
        self.assertEqual(tj.copy_touch(80), [20, 40, 60, 80, 120, 160])

    def test_added(self):
        self.assertEqual(tj.added_j(88, 9), [1, 3, 9, 11, 33, 99])
        self.assertEqual(tj.added_j(92, 9), [1, 3, 9, 23, 69])
        self.assertEqual(tj.added_j(95, 81), [1, 3, 9, 27, 81, 95])
        self.assertEqual(tj.added_j(80, 9), [1, 3, 5, 9, 15, 45])
        self.assertEqual(tj.added_j(80, 81), [1, 3, 5, 9, 15, 27, 45, 81, 135])
        self.assertEqual(tj.added_j(59, 45), [1, 3, 5, 9, 15, 45, 59])
        with self.assertRaises(ValueError):
            tj.added_j(80, 10)

    def test_menu_partition(self):
        touch, fixed, _added = tj.menu_j(88, 9)
        self.assertEqual(sorted(touch + fixed), list(range(2, 177, 2)))
        self.assertEqual(len(touch) - len(to.pools_o(88, tj.P5)[0]), 4)
        for w in (44, 88, 132, 176):
            self.assertIn(w, touch)
            self.assertNotIn(w, fixed)

    def test_menu_80_equals_g45(self):
        self.assertEqual(tuple(tj.menu_j(80, 9)), tuple(tg.menu_g(80, 45, tj.P5)))

    def test_clauses_at_copy_speed(self):
        N, g = 88, 1
        rho = to.rho_of(N, g)
        touch, fixed, added = tj.menu_j(N, 9)
        k = rules_m.responsible_classes(176, 2)[0]
        cls = tg.class_clauses_g(176, k, N, rho, touch, fixed, added, tg.S0_TOUCH, tg.S0_ADDED,
                                 to.betas_of("h"))
        self.assertIsInstance(cls, list)


class TestTable(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(tj.ORDER[:2], ["j97d9", "j80d9"])
        self.assertEqual(len(tj.ORDER), 2 + 4 * 27)
        self.assertEqual(len(tj.ORDER), len(set(tj.ORDER)))
        for t in tj.ORDER:
            N, g, P, D = tj.TIERS[t]
            self.assertEqual(g, 1)
            self.assertEqual(D % 2, 1)
            if t in tj.SANITY_J:
                self.assertIn(N - g, (96, 79))
                continue
            self.assertIn(N - g, OPEN, t)
            self.assertIn(2 * N, tj.copy_touch(N), t)
            self.assertNotIn(2 * N, to.pools_o(N, P)[0], t)


class TestKnownRules(unittest.TestCase):
    def test_n79_rule(self):
        ok, why = tj.in_menu_j(RULE_R80, 80, 9)
        self.assertTrue(ok, why)
        self.assertTrue(to.fixed_check(RULE_R80, 80)[0])
        used, adds = tj.copy_used(rules_m.rule_to_json(RULE_R80), 80)
        self.assertEqual(used, [])
        self.assertEqual(adds, [5, 15, 45])

    def test_poliakova(self):
        rule = rules_m.POLIAKOVA_9_8
        ok, why = tj.in_menu_j(rule, 97, 9)
        self.assertTrue(ok, why)
        self.assertTrue(to.fixed_check(rule, 97, g=1)[0])

    def test_copy_used_synthetic(self):
        rj = {"m": 2, "removed": [8, 176], "rephased": {"44": ["0", "1"]},
              "added": {"3": ["1/4", "0"], "33": ["1/4", "0"]}}
        self.assertEqual(tj.copy_used(rj, 88), ([44, 176], [33]))


class TestImplied(unittest.TestCase):
    def test_implied(self):
        st = {"j88d81": {"status": "INFEASIBLE", "turns": 1}}
        self.assertEqual(tj.implied(st, "j88d27"), ("INFEASIBLE", "j88d81"))
        self.assertEqual(tj.implied(st, "j88d9"), ("INFEASIBLE", "j88d81"))
        self.assertIsNone(tj.implied(st, "j88d45"))   # 5 is not in the d81 menu
        self.assertIsNone(tj.implied(st, "j89d9"))    # other base
        st = {"j88d45": {"status": "INFEASIBLE"}}
        self.assertEqual(tj.implied(st, "j88d9"), ("INFEASIBLE", "j88d45"))
        st = {"j88d81": {"status": "FOUND"}}
        self.assertEqual(tj.implied(st, "j88d9")[0], "SKIP")
        st = {"j88d81": {"status": "INFEASIBLE", "implied_by": "x"}}
        self.assertIsNone(tj.implied(st, "j88d9"))
        st = {"j97d9": {"status": "INFEASIBLE"}}
        self.assertIsNone(tj.implied(st, "j97d9"))

    def test_seeds_and_pick(self):
        st = {"j88d81": {"status": "UNKNOWN", "classes": [[176, 3], [6, 1]], "turns": 1}}
        ist = {"i88d45": {"status": "INFEASIBLE", "classes": [[48, 5]]},
               "i89d45": {"status": "INFEASIBLE", "classes": [[8, 1]]}}
        s = tj.seeds_for("j88d9", st, ist)
        self.assertIn([176, 3], s)
        self.assertIn([48, 5], s)
        self.assertNotIn([6, 1], s)   # 6 is not touchable
        self.assertNotIn([8, 1], s)   # other base
        self.assertEqual(tj.pick({}, tj.ORDER), "j97d9")
        done = {t: {"status": "INFEASIBLE"} for t in tj.ORDER}
        self.assertIsNone(tj.pick(done, tj.ORDER))


class TestLongRun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="mv2-topj-test-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_zero_turns(self):
        out = os.path.join(self.d, "out")
        j1 = os.path.join(self.d, "j1")
        os.makedirs(j1)
        with open(os.path.join(j1, "state.json"), "w", encoding="utf-8") as f:
            json.dump({"j95d81": {"status": "INFEASIBLE", "turns": 1, "it_total": 2,
                                  "sec_total": 30}}, f)
        ipath = os.path.join(self.d, "istate.json")
        with open(ipath, "w", encoding="utf-8") as f:
            json.dump({"i95d45": {"status": "INFEASIBLE", "classes": [[48, 5]]}}, f)
        _state, why = tj.run_long(out, j1_dir=j1, istate_path=ipath, max_turns=0)
        self.assertEqual(why, "max_turns")
        with open(os.path.join(out, "report.txt"), encoding="utf-8") as f:
            rep = f.read()
        self.assertIn("IIT j97d9:-", rep)
        self.assertIn("j95d81:I2/30", rep)
        self.assertIn("STATUS new_n=-", rep)
        with open(os.path.join(out, "progress.log"), encoding="utf-8") as f:
            log = f.read()
        self.assertIn("from=j1=1", log)
        self.assertIn("istate=1", log)
        self.assertTrue(os.path.exists(os.path.join(out, "done.txt")))

    def test_report_found(self):
        rj = rules_m.rule_to_json(rules_m.POLIAKOVA_9_8)
        st = {"j97d9": {"status": "FOUND", "rule": rj, "cert": {"ok": True}},
              "j88d9": {"status": "INFEASIBLE", "it_total": 3, "sec_total": 40},
              "j89d81": {"status": "FOUND", "rule": rj, "cert": {"ok": True},
                         "copy": {"touched": [], "added": []},
                         "consistency": "uses no copy item: contradicts route 19i",
                         "neighbours": {"88": None, "90": True}}}
        rep = tj.report(st, tj.ORDER, "x")
        self.assertIn("SANE j97d9 N=97 n=96", rep)
        self.assertIn("RULE j89d81 N=89 n=88", rep)
        self.assertIn("COPY j89d81", rep)
        self.assertIn("BUG j89d81 uses no copy item", rep)
        self.assertIn("NEIGH j89d81", rep)
        self.assertIn("j88d9:I3/40", rep)
        self.assertIn("new_n=[88]", rep)
        json.dumps(st)


if __name__ == "__main__":
    unittest.main()
