# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for route 19i (top_i.py, PREREG_rules_x.md). No solver call is made: the tests check the
tier table (every target base leaves its top speed untouched and every open n without a smooth
top base is a target), that Poliakova's 9 -> 8 rule lies in the sanity menu and passes the exact
fixed-N test at N = 97 (and at 96 and 98, via neighbours), the implication logic and the long-run
files."""
import json
import os
import shutil
import tempfile
import unittest

import rules_m
import top_g as tg
import top_i as ti
import top_o as to

OPEN = [n for n in range(58, 95) if n not in (63, 79)]


def smooth7(x):
    for p in (2, 3, 5, 7):
        while x % p == 0:
            x //= p
    return x == 1


class TestTable(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(ti.ORDER[0], "i97d45")
        self.assertEqual(len(ti.ORDER), 1 + 3 * 27)
        self.assertEqual(len(ti.ORDER), len(set(ti.ORDER)))
        for t in ti.ORDER:
            N, g, P, D = ti.TIERS[t]
            self.assertEqual(g, 1)
            self.assertEqual(D % 2, 1)
            self.assertNotIn(2 * N, to.pools_o(N, P)[0], t)  # top speed never touchable
            if t in ti.SANITY_I:
                self.assertEqual(N - g, 96)
            else:
                self.assertIn(N - g, OPEN, t)
        self.assertNotIn("i97d45", tg.TIERS)

    def test_targets_are_the_non_smooth_open_cases(self):
        want = sorted(n for n in OPEN if not smooth7(2 * (n + 1)))
        got = sorted(N - 1 for N in ti.BASES_I)
        self.assertEqual(got, want)
        self.assertEqual(len(got), 27)
        for N in (60, 63, 70, 72, 75, 81, 84, 90):  # route 19g's gain-1 bases are excluded
            self.assertNotIn(N, ti.BASES_I)

    def test_menus(self):
        self.assertEqual(sorted(ti.added_set(95, 45)), [1, 3, 5, 9, 15, 45])
        self.assertEqual(sorted(ti.added_set(59, 135)), [1, 3, 5, 9, 15, 27, 45])
        self.assertEqual(sorted(ti.added_set(95, 135)), [1, 3, 5, 9, 15, 27, 45, 135])
        self.assertEqual(sorted(ti.added_set(66, 81)), [1, 3, 9, 27, 81])
        touch = to.pools_o(95, ti.P5)[0]
        self.assertEqual(max(touch), 180)


class TestSanityRule(unittest.TestCase):
    def test_poliakova_in_menu_and_covers(self):
        rule = rules_m.POLIAKOVA_9_8
        ok, why = tg.in_menu(rule, 97, 45, ti.P5)
        self.assertTrue(ok, why)
        ok, fails = to.fixed_check(rule, 97, g=1)
        self.assertTrue(ok, str(fails[:3]))
        nb = ti.neighbours(rules_m.rule_to_json(rule), 97)
        self.assertEqual(nb, {96: True, 98: True})


class TestImplied(unittest.TestCase):
    def test_implied(self):
        st = {"i88d135": {"status": "INFEASIBLE", "turns": 1}}
        self.assertEqual(ti.implied(st, "i88d45"), ("INFEASIBLE", "i88d135"))
        self.assertIsNone(ti.implied(st, "i88d81"))   # 81 does not divide 135
        self.assertIsNone(ti.implied(st, "i89d45"))   # other N
        st = {"i88d45": {"status": "INFEASIBLE"}}
        self.assertIsNone(ti.implied(st, "i88d135"))
        st = {"i88d81": {"status": "FOUND"}}
        self.assertEqual(ti.implied(st, "i88d45")[0], "SKIP")
        st = {"i88d135": {"status": "INFEASIBLE", "implied_by": "x"}}
        self.assertIsNone(ti.implied(st, "i88d45"))   # implied results do not propagate
        st = {"i97d45": {"status": "INFEASIBLE"}}
        self.assertIsNone(ti.implied(st, "i97d45"))

    def test_seeds_and_pick(self):
        st = {"i88d45": {"status": "INFEASIBLE", "classes": [[48, 5], [6, 1]], "turns": 1},
              "i89d45": {"status": "UNKNOWN", "classes": [[8, 1]], "turns": 1}}
        s = ti.seeds_for("i88d81", st)
        self.assertIn([48, 5], s)
        self.assertNotIn([6, 1], s)   # 6 is not touchable
        self.assertNotIn([8, 1], s)   # other base
        self.assertEqual(ti.pick({}, ti.ORDER), "i97d45")
        done = {t: {"status": "INFEASIBLE"} for t in ti.ORDER}
        self.assertIsNone(ti.pick(done, ti.ORDER))


class TestLongRun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="mv2-topi-test-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_zero_turns(self):
        out = os.path.join(self.d, "out")
        i1 = os.path.join(self.d, "i1")
        os.makedirs(i1)
        with open(os.path.join(i1, "state.json"), "w", encoding="utf-8") as f:
            json.dump({"i95d45": {"status": "INFEASIBLE", "turns": 1, "it_total": 2,
                                  "sec_total": 30}}, f)
        _state, why = ti.run_long(out, i1_dir=i1, max_turns=0)
        self.assertEqual(why, "max_turns")
        with open(os.path.join(out, "report.txt"), encoding="utf-8") as f:
            rep = f.read()
        self.assertIn("IIT i97d45:-", rep)
        self.assertIn("i95d45:I2/30", rep)
        self.assertIn("STATUS new_n=-", rep)
        with open(os.path.join(out, "progress.log"), encoding="utf-8") as f:
            self.assertIn("from=i1=1", f.read())
        self.assertTrue(os.path.exists(os.path.join(out, "done.txt")))

    def test_report_found(self):
        rj = rules_m.rule_to_json(rules_m.POLIAKOVA_9_8)
        st = {"i97d45": {"status": "FOUND", "rule": rj, "cert": {"ok": True}},
              "i88d45": {"status": "INFEASIBLE", "it_total": 3, "sec_total": 40},
              "i89d45": {"status": "FOUND", "rule": rj, "cert": {"ok": True},
                         "neighbours": {"88": None, "90": True}}}
        rep = ti.report(st, ti.ORDER, "x")
        self.assertIn("SANE i97d45 N=97 n=96", rep)
        self.assertIn("RULE i89d45 N=89 n=88", rep)
        self.assertIn("NEIGH i89d45", rep)
        self.assertIn("i88d45:I3/40", rep)
        self.assertIn("new_n=[88]", rep)
        json.dumps(st)


if __name__ == "__main__":
    unittest.main()
