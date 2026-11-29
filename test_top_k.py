# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for route 19k (top_k.py, PREREG_rules_z.md). No solver call is made: the tests check the
tier table by hand-counted values, the implication logic at gain 2, seeding from route 19j, that
exact class clauses build at gain 2, the report and the long-run files."""
import json
import os
import shutil
import tempfile
import unittest

import rules_m
import top_g as tg
import top_j as tj
import top_k as tk
import top_o as to

OPEN = [n for n in range(58, 95) if n not in (63, 79)]


class TestTable(unittest.TestCase):
    def test_bases(self):
        self.assertEqual(len(OPEN), 35)
        self.assertEqual(len(tk.BASES_K), 32)
        self.assertEqual(tk.BASES_K[0], 95)
        self.assertEqual(tk.BASES_K[-1], 60)
        for N in (64, 80, 96, 81, 65):
            self.assertNotIn(N, tk.BASES_K)
        for N in (88, 72, 66, 63, 82, 79):
            self.assertIn(N, tk.BASES_K)

    def test_tiers(self):
        self.assertEqual(tk.ORDER[:2], ["k97g1d9", "k80g1d9"])
        self.assertEqual(len(tk.ORDER), 2 + 4 * 32)
        self.assertEqual(len(tk.ORDER), len(set(tk.ORDER)))
        self.assertEqual(tk.tag_k(88, 81), "k88g2d81")
        self.assertEqual(tk.ORDER[2], "k95g2d81")
        for t in tk.ORDER:
            N, g, P, D = tk.TIERS[t]
            self.assertEqual(P, tj.P5)
            self.assertEqual(D % 2, 1)
            if t in tk.SANITY_K:
                self.assertEqual(g, 1)
                self.assertIn(N - g, (96, 79))
                continue
            self.assertEqual(g, 2)
            self.assertIn(N - g, OPEN, t)
            self.assertIn(2 * N, tj.copy_touch(N), t)

    def test_added_examples(self):
        self.assertEqual(tj.added_j(88, 81), [1, 3, 9, 11, 27, 33, 81, 99])
        self.assertEqual(tj.added_j(72, 9), [1, 3, 9])
        self.assertEqual(tj.m_of(72), 1)
        self.assertEqual(tj.m_of(78), 13)

    def test_clauses_gain2(self):
        N, g = 88, 2
        rho = to.rho_of(N, g)
        touch, fixed, added = tj.menu_j(N, 9)
        k = rules_m.responsible_classes(176, 2)[0]
        cls = tg.class_clauses_g(176, k, N, rho, touch, fixed, added, tg.S0_TOUCH, tg.S0_ADDED,
                                 to.betas_of("h"))
        self.assertIsInstance(cls, list)


class TestImplied(unittest.TestCase):
    def test_implied(self):
        st = {"k88g2d81": {"status": "INFEASIBLE", "turns": 1}}
        self.assertEqual(tk.implied(st, "k88g2d27"), ("INFEASIBLE", "k88g2d81"))
        self.assertEqual(tk.implied(st, "k88g2d9"), ("INFEASIBLE", "k88g2d81"))
        self.assertIsNone(tk.implied(st, "k88g2d45"))   # 5 is not in the d81 menu
        self.assertIsNone(tk.implied(st, "k89g2d9"))    # other base
        st = {"k88g2d45": {"status": "INFEASIBLE"}}
        self.assertEqual(tk.implied(st, "k88g2d9"), ("INFEASIBLE", "k88g2d45"))
        st = {"k88g2d81": {"status": "FOUND"}}
        self.assertEqual(tk.implied(st, "k88g2d9")[0], "SKIP")
        st = {"k88g2d81": {"status": "INFEASIBLE", "implied_by": "x"}}
        self.assertIsNone(tk.implied(st, "k88g2d9"))
        st = {"k97g1d9": {"status": "INFEASIBLE"}}
        self.assertIsNone(tk.implied(st, "k97g1d9"))

    def test_seeds_and_pick(self):
        st = {"k88g2d81": {"status": "UNKNOWN", "classes": [[176, 3], [6, 1]], "turns": 1},
              "k89g2d9": {"status": "UNKNOWN", "classes": [[8, 2]], "turns": 1}}
        jst = {"j88d81": {"status": "INFEASIBLE", "classes": [[48, 5]]},
               "j89d81": {"status": "INFEASIBLE", "classes": [[8, 1]]}}
        s = tk.seeds_for("k88g2d9", st, jst)
        self.assertIn([176, 3], s)
        self.assertIn([48, 5], s)
        self.assertNotIn([6, 1], s)   # 6 is not touchable
        self.assertNotIn([8, 1], s)   # other base
        self.assertNotIn([8, 2], s)   # other base
        self.assertEqual(tk.pick({}, tk.ORDER), "k97g1d9")
        done = {t: {"status": "INFEASIBLE"} for t in tk.ORDER}
        self.assertIsNone(tk.pick(done, tk.ORDER))


class TestLongRun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="mv2-topk-test-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_zero_turns(self):
        out = os.path.join(self.d, "out")
        k1 = os.path.join(self.d, "k1")
        os.makedirs(k1)
        with open(os.path.join(k1, "state.json"), "w", encoding="utf-8") as f:
            json.dump({"k95g2d81": {"status": "INFEASIBLE", "turns": 1, "it_total": 2,
                                    "sec_total": 30}}, f)
        jpath = os.path.join(self.d, "jstate.json")
        with open(jpath, "w", encoding="utf-8") as f:
            json.dump({"j95d81": {"status": "INFEASIBLE", "classes": [[48, 5]]}}, f)
        _state, why = tk.run_long(out, k1_dir=k1, jstate_path=jpath, max_turns=0)
        self.assertEqual(why, "max_turns")
        with open(os.path.join(out, "report.txt"), encoding="utf-8") as f:
            rep = f.read()
        self.assertIn("IIT k97g1d9:-", rep)
        self.assertIn("k95g2d81:I2/30", rep)
        self.assertIn("STATUS new_n=-", rep)
        with open(os.path.join(out, "progress.log"), encoding="utf-8") as f:
            log = f.read()
        self.assertIn("from=k1=1", log)
        self.assertIn("jstate=1", log)
        self.assertTrue(os.path.exists(os.path.join(out, "done.txt")))

    def test_report_found(self):
        rj = rules_m.rule_to_json(rules_m.POLIAKOVA_9_8)
        st = {"k97g1d9": {"status": "FOUND", "rule": rj, "cert": {"ok": True}},
              "k88g2d9": {"status": "FOUND", "rule": rj, "cert": {"ok": True},
                          "copy": {"touched": [176], "added": []},
                          "neighbours": {"87": None, "89": False}},
              "k87g2d9": {"status": "INFEASIBLE", "it_total": 3, "sec_total": 40},
              "k80g1d9": {"status": "INFEASIBLE"}}
        rep = tk.report(st, tk.ORDER, "x")
        self.assertIn("SANE k97g1d9 N=97 n=96", rep)
        self.assertIn("RULE k88g2d9 N=88 n=86", rep)
        self.assertIn("COPY k88g2d9", rep)
        self.assertIn("NEIGH k88g2d9", rep)
        self.assertIn("k87g2d9:I3/40", rep)
        self.assertIn("BUG k80g1d9 sanity tier INFEASIBLE", rep)
        self.assertIn("new_n=[86]", rep)
        json.dumps(st)


if __name__ == "__main__":
    unittest.main()
