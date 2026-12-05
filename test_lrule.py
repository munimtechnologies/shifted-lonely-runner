# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for lrule.py v1 (route 27). Standard library only; the solver test is skipped when
OR-Tools is missing."""
import unittest
from fractions import Fraction as F

import lrule

BROKEN = {  # Poliakova's rule without the added runner 9: duty k = 1 of q = 12 is left open
    "removed": [8, 32, 192],
    "rephased": dict(lrule.POLIAKOVA["rephased"]),
    "added": {3: ("1/4", "0")},
}


class Duties(unittest.TestCase):
    def test_small(self):
        self.assertTrue(lrule.is_duty(8, 1))
        self.assertTrue(lrule.is_duty(8, 3))
        self.assertFalse(lrule.is_duty(8, 2))   # 4 * 2 = 8
        self.assertFalse(lrule.is_duty(8, 4))   # 2 * 4 = 8
        self.assertTrue(lrule.is_duty(6, 2))    # q = 2 mod 4, gcd(k, q) = 2
        self.assertFalse(lrule.is_duty(6, 3))   # 2 * 3 = 6
        self.assertTrue(lrule.is_duty(2, 0))
        self.assertTrue(lrule.is_duty(2, 1))
        self.assertFalse(lrule.is_duty(4, 0))
        self.assertEqual(lrule.duties(12), [1, 5, 7, 11])

    def test_gcd_rule(self):
        # duties are the units mod q, plus the k with gcd(k, q) = 2 when q = 2 mod 4
        from math import gcd
        for q in range(4, 120, 2):
            want = [k for k in range(q) if gcd(k, q) == 1 or (q % 4 == 2 and gcd(k, q) == 2)]
            self.assertEqual(lrule.duties(q), want, q)

    def test_classes(self):
        self.assertEqual(lrule.duty_classes(12, 4), [1, 7])
        self.assertEqual(lrule.duty_classes(8, 4), [1, 3])
        # every member of a class needs the same alpha from every helper speed
        for D in (4, 12):
            for q in (6, 10, 12, 18, 20, 24, 30, 36, 60):
                reps = {lrule.class_key(q, k, D): k for k in lrule.duty_classes(q, D)}
                for k in lrule.duties(q):
                    r = reps[lrule.class_key(q, k, D)]
                    for w in range(1, 4 * q):
                        a1, a2 = lrule.alpha_req(w, k, q), lrule.alpha_req(w, r, q)
                        if (a1 * D).denominator == 1 or (a2 * D).denominator == 1:
                            self.assertEqual(a1, a2, (q, k, r, w, D))


class Intervals(unittest.TestCase):
    def test_interval(self):
        self.assertEqual(lrule.interval(12, 8, F(1, 2)), (F(-1), F(1, 3)))
        self.assertEqual(lrule.interval(16, 8, F(-1)), (F(0), F(1)))
        self.assertEqual(lrule.interval(3, 12, F(0)), (F(-1), F(1)))
        self.assertIsNone(lrule.interval(16, 8, F(-4)))

    def test_covers(self):
        self.assertTrue(lrule.covers([(F(-1), F(0)), (F(0), F(1))]))
        self.assertFalse(lrule.covers([(F(-1), F(0)), (F(1, 10), F(1))]))
        self.assertFalse(lrule.covers([(F(-1, 2), F(1))]))
        self.assertTrue(lrule.covers([(F(0), F(1)), (F(-1), F(1, 3))]))
        self.assertFalse(lrule.covers([]))


class LocalCheck(unittest.TestCase):
    def test_poliakova(self):
        ok, bad = lrule.local_check(lrule.POLIAKOVA, 192)
        self.assertTrue(ok, bad)
        self.assertEqual(lrule.threshold_W(lrule.POLIAKOVA, 192), 192)

    def test_broken(self):
        ok, bad = lrule.local_check(BROKEN, 192)
        self.assertFalse(ok)
        self.assertEqual(bad, {"q": 12, "k": 1})

    def test_roundtrip(self):
        j = lrule.rule_json(lrule.POLIAKOVA)
        self.assertEqual(lrule.norm_rule(j), lrule.norm_rule(lrule.POLIAKOVA))


class Direct(unittest.TestCase):
    def test_dirichlet(self):
        sp = list(range(1, 11))
        sh = [F(0)] * 10
        self.assertTrue(lrule.closed_cover(sp, sh, F(1, 11)))
        self.assertFalse(lrule.closed_cover(sp, sh, F(1, 12)))

    def test_poliakova_96(self):
        d = lrule.direct_check(lrule.POLIAKOVA, 96)
        self.assertEqual(d["n"], 95)
        self.assertTrue(d["ok"])


class Encoding(unittest.TestCase):
    def test_hint_satisfies(self):
        enc = lrule.encode(192, 1, smooth=3)
        ok, why = lrule.eval_enc(enc, lrule.assignment(lrule.POLIAKOVA, enc))
        self.assertTrue(ok, why)

    def test_broken_fails(self):
        enc = lrule.encode(192, 1, smooth=3)
        ok, why = lrule.eval_enc(enc, lrule.assignment(BROKEN, enc))
        self.assertFalse(ok)

    def test_off_menu(self):
        enc = lrule.encode(190, 1, smooth=3)  # 192 is not touchable at Lmax 190
        ok, why = lrule.eval_enc(enc, lrule.assignment(lrule.POLIAKOVA, enc))
        self.assertFalse(ok)

    def test_roundtrip_names(self):
        enc = lrule.encode(192, 1, smooth=3)
        rule = lrule.rule_from_true(lrule.assignment(lrule.POLIAKOVA, enc), enc)
        self.assertEqual(rule, lrule.norm_rule(lrule.POLIAKOVA))


class Solver(unittest.TestCase):
    def test_small_solve(self):
        try:
            import ortools  # noqa: F401
        except ImportError:
            self.skipTest("no OR-Tools")
        enc = lrule.encode(48, 1, smooth=3)
        res = lrule.solve(enc, 30, 2)
        self.assertIn(res["status"], ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"))
        if res["rule"] is not None:
            self.assertTrue(res["enc_ok"], res["enc_why"])
            self.assertTrue(lrule.local_check(res["rule"], 48)[0])


if __name__ == "__main__":
    unittest.main()
