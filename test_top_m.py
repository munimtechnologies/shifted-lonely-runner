# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for route 19m (top_m.py, PREREG_rules_ab.md). No solver call is made. The tests check
the modulus-6 menu by hand-computed values, that fixed_check_m equals top_o.fixed_check on
modulus-2 rules (the same lists of failing classes), the scaling lemma of rules_m.py in code
(3 x a modulus-2 rule passes at modulus 6 iff the rule passes), that 3 x the n = 79 rule lies in
menu m(45) at N = 80 and passes the four exact global checks, the tier table, the seeds lifted
from earlier routes (v2: fallback to every cached entry at the same base), the report and the
long-run files."""
import json
import os
import shutil
import tempfile
import unittest
from fractions import Fraction as F

import rules_m
import top_i as ti
import top_m as tm
import top_o as to

H = F(1, 2)
Q4 = F(1, 4)

# cover_n079.json's rule (test_cover_n079.py), N = 80, gain 1 (as in test_top_l.py).
RULE_R80 = {
    "m": 2,
    "removed": [4, 16, 20, 40, 96, 120],
    "rephased": {8: (F(0), F(-1)), 12: (H, H), 24: (H, H), 32: (F(0), F(-3, 2)), 48: (H, H),
                 60: (H, H), 80: (F(0), F(-1)), 160: (F(0), F(1))},
    "added": {3: (Q4, F(0)), 5: (Q4, H), 9: (Q4, F(0)), 15: (Q4, F(0)), 45: (Q4, F(0))},
}


def _without_added(rule, a):
    r = {"m": rule["m"], "removed": list(rule["removed"]), "rephased": dict(rule["rephased"]),
         "added": dict(rule["added"])}
    del r["added"][a]
    return r


class TestMenu(unittest.TestCase):
    def test_thirds(self):
        self.assertEqual(tm.thirds_m(80), [2, 4, 8, 10, 16, 20, 32, 40, 64, 80, 128, 160, 256,
                                           320])
        self.assertEqual(tm.thirds_m(63), [2, 4, 8, 14, 16, 28, 32, 56, 64, 112, 128, 224, 256])
        self.assertEqual(tm.thirds_m(64), [2, 4, 8, 16, 32, 64, 128, 256])

    def test_halves(self):
        self.assertEqual(tm.halves_m(80), [3, 9, 15, 27, 45, 75, 135, 225])

    def test_menu_partition(self):
        for N in (80, 63, 79, 95):
            touch, fixed, added = tm.menu_m(N)
            self.assertEqual(sorted(touch + fixed), list(range(6, 6 * N + 1, 6)), N)
            self.assertEqual(len(set(touch) & set(fixed)), 0)
            self.assertIn(6 * N, touch)
            for a in added:
                self.assertNotEqual(a % 6, 0, a)
                self.assertLessEqual(a, 6 * N + 3)
            for w in touch:
                self.assertEqual(w % 12 == 0 or w == 6 * N, True, w)

    def test_s0_menus(self):
        _t, _f, added = tm.menu_m(80)
        self.assertEqual(added[9], tm.S0_HALF)
        self.assertEqual(added[10], tm.S0_THIRD)
        self.assertEqual(len(tm.S0_THIRD), 8)
        self.assertIn(F(1, 3), tm.S0_THIRD)
        self.assertIn(F(3, 4), tm.S0_THIRD)

    def test_clauses_build(self):
        N, g = 80, 1
        rho = to.rho_of(N, g)
        touch, fixed, added = tm.menu_m(N)
        k = rules_m.responsible_classes(480, 6)[0]
        cls = tm.class_clauses_m(480, k, N, rho, touch, fixed, added, tm.S0_TOUCH,
                                 to.betas_of("h"))
        self.assertIsInstance(cls, list)


class TestFixedCheck(unittest.TestCase):
    def test_equals_top_o_at_modulus_2(self):
        for rule in (RULE_R80, _without_added(RULE_R80, 45), _without_added(RULE_R80, 3)):
            self.assertEqual(tm.fixed_check_m(rule, 80), to.fixed_check(rule, 80))
        self.assertEqual(tm.fixed_check_m(rules_m.POLIAKOVA_9_8, 97, g=1),
                         to.fixed_check(rules_m.POLIAKOVA_9_8, 97, g=1))

    def test_scaling_lemma(self):
        self.assertTrue(tm.fixed_check_m(rules_m.scale(RULE_R80, 3), 80)[0])
        for a in (45, 3):
            broken = _without_added(RULE_R80, a)
            self.assertEqual(tm.fixed_check_m(rules_m.scale(broken, 3), 80)[0],
                             to.fixed_check(broken, 80)[0], a)

    def test_runners(self):
        r = tm.runners_of_m(rules_m.scale(RULE_R80, 3), 80)
        self.assertEqual(len(r), 79)
        self.assertEqual(len({w for w, _s, _b in r}), 79)


class TestKnownRules(unittest.TestCase):
    def test_scaled_n79_in_menu(self):
        r3 = rules_m.scale(RULE_R80, 3)
        ok, why = tm.in_menu_m(r3, 80)
        self.assertTrue(ok, why)
        self.assertFalse(tm.in_menu_m(RULE_R80, 80)[0])   # modulus 2
        self.assertEqual(tm.thirds_used(rules_m.rule_to_json(r3)), [])

    def test_scaled_n79_certified(self):
        good, cert, speeds, _shifts = ti.certify(80, 1, rules_m.rule_to_json(
            rules_m.scale(RULE_R80, 3)))
        self.assertTrue(good, cert)
        self.assertEqual(len(speeds), 79)

    def test_thirds_used_synthetic(self):
        rj = {"m": 6, "removed": [12, 24], "rephased": {"48": ["1/2", "1/2"]},
              "added": {"9": ["1/4", "0"], "10": ["1/3", "0"], "4": ["1/6", "1/2"]}}
        self.assertEqual(tm.thirds_used(rj), [4, 10])


class TestTable(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(tm.ORDER[0], "m80")
        self.assertEqual(tm.ORDER[1:4], ["m63", "m79", "m95"])
        self.assertEqual(len(tm.ORDER), 36)
        self.assertEqual(len(set(tm.ORDER)), 36)
        for t in tm.ORDER[1:]:
            N, g = tm.TIERS[t]
            self.assertEqual(g, 1)
            self.assertIn(N - 1, tm.OPEN_N, t)
        self.assertNotIn("m64", tm.ORDER)

    def test_j_seeds(self):
        js = {"j79d45": {"status": "INFEASIBLE", "classes": [[158, 1], [6, 1]]}}
        self.assertEqual(tm.j_seeds(79, js), [[474, 1], [474, 159], [474, 317]])
        self.assertEqual(tm.j_seeds(78, js), [])
        self.assertEqual(tm.j_seeds(79, None), [])

    def test_base_of(self):
        self.assertEqual(tm.base_of("j80d9"), 80)
        self.assertEqual(tm.base_of("g80g2d45"), 80)
        self.assertEqual(tm.base_of("k97g1d9"), 97)
        self.assertEqual(tm.base_of("l84d81"), 84)
        self.assertEqual(tm.base_of("h80d405"), 80)
        self.assertIsNone(tm.base_of("m80"))
        self.assertIsNone(tm.base_of("c2chk"))
        self.assertIsNone(tm.base_of("x"))

    def test_j_seeds_fallback(self):
        # No j80d45 entry: every entry at base 80 (any route, gain or ladder) is used; 6N = 480 is
        # touchable at N = 80, 21 = 3 x 7 is not (not a multiple of 12).
        js = {"j80d9": {"classes": [[160, 1], [7, 1]]},
              "g80g2d45": {"classes": [[160, 3], [160, 1]]},
              "g81d45": {"classes": [[162, 1]]},
              "m80": {"classes": [[480, 7]]},
              "x": 3}
        self.assertEqual(tm.j_seeds(80, js), [[480, 1], [480, 161], [480, 321],
                                              [480, 3], [480, 163], [480, 323]])
        js["j80d45"] = {"classes": [[160, 7]]}
        self.assertEqual(tm.j_seeds(80, js), [[480, 7], [480, 167], [480, 327]])

    def test_merge_seeds(self):
        self.assertEqual(tm.merge_seeds([[1, 2]], [[1, 2], [3, 4], [3, 4]]), [[1, 2], [3, 4]])
        self.assertEqual(tm.merge_seeds(None, None), [])
        self.assertEqual(tm.merge_seeds([(5, 6)], None), [[5, 6]])

    def test_pick(self):
        import top_g as tg
        self.assertEqual(tg.pick({}, tm.ORDER), "m80")
        done = {t: {"status": "INFEASIBLE"} for t in tm.ORDER}
        self.assertIsNone(tg.pick(done, tm.ORDER))


class TestReport(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="mv2-topm-test-")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_load_jstate_merge(self):
        a = os.path.join(self.d, "a.json")
        b = os.path.join(self.d, "b.json")
        with open(a, "w", encoding="utf-8") as f:
            json.dump({"g80d45": {"classes": [[160, 1]]}}, f)
        with open(b, "w", encoding="utf-8") as f:
            json.dump({"j79d45": {"classes": [[158, 1]]}}, f)
        both = tm._load_jstate([a, b, os.path.join(self.d, "missing.json")])
        self.assertEqual(sorted(both), ["g80d45", "j79d45"])
        self.assertEqual(sorted(tm._load_jstate(a)), ["g80d45"])
        self.assertEqual(tm._load_jstate(None), {})

    def test_report_found(self):
        rj = rules_m.rule_to_json(rules_m.scale(RULE_R80, 3))
        st = {"m80": {"status": "FOUND", "rule": rj, "cert": {"ok": True}, "thirds": []},
              "m95": {"status": "INFEASIBLE", "it_total": 3, "sec_total": 40},
              "m63": {"status": "FOUND", "rule": rj, "cert": {"ok": True}, "thirds": [10],
                      "neighbours": {"62": None, "64": True}}}
        rep = tm.report(st, tm.ORDER, "x")
        self.assertIn("SANE m80 N=80 n=79", rep)
        self.assertIn("RULE m63 N=63 n=62", rep)
        self.assertIn("THIRDS m63 [10]", rep)
        self.assertIn("NEIGH m63", rep)
        self.assertIn("m95:I3/40", rep)
        self.assertIn("new_n=[62]", rep)
        json.dumps(st)

    def test_zero_turns(self):
        out = os.path.join(self.d, "out")
        m1 = os.path.join(self.d, "m1")
        os.makedirs(m1)
        with open(os.path.join(m1, "state.json"), "w", encoding="utf-8") as f:
            json.dump({"m95": {"status": "INFEASIBLE", "turns": 1, "it_total": 2,
                               "sec_total": 30}}, f)
        _state, why = tm.run_long(out, m1_dir=m1, max_turns=0)
        self.assertEqual(why, "max_turns")
        with open(os.path.join(out, "report.txt"), encoding="utf-8") as f:
            rep = f.read()
        self.assertIn("IIT m80:-", rep)
        self.assertIn("m95:I2/30", rep)
        self.assertIn("STATUS new_n=-", rep)
        with open(os.path.join(out, "progress.log"), encoding="utf-8") as f:
            log = f.read()
        self.assertIn("from=m1=1", log)
        self.assertTrue(os.path.exists(os.path.join(out, "done.txt")))


if __name__ == "__main__":
    unittest.main()
