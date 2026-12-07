# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for lrule.py v2 (routes 27 and 28). Standard library only; the solver tests are
skipped when OR-Tools is missing."""
import unittest
from fractions import Fraction as F
from math import gcd

import lrule

BROKEN = {  # Poliakova's rule without the added runner 9: duty k = 1 of q = 12 is left open
    "removed": [8, 32, 192],
    "rephased": dict(lrule.POLIAKOVA["rephased"]),
    "added": {3: ("1/4", "0")},
}

P4 = lrule.scale_rule(lrule.POLIAKOVA, 2)  # every speed doubled: a base-4 rule with L = 384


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
        # base 2: duties are the units mod q, plus the k with gcd(k, q) = 2 when q = 2 mod 4
        for q in range(4, 120, 2):
            want = [k for k in range(q) if gcd(k, q) == 1 or (q % 4 == 2 and gcd(k, q) == 2)]
            self.assertEqual(lrule.duties(q), want, q)

    def test_gcd_rule_any_base(self):
        # q = base * j: the duties are the k with gcd(k, j) = 1 (every k when j = 1)
        for base in (2, 3, 4, 6):
            for j in range(1, 40):
                q = base * j
                want = [k for k in range(q) if gcd(k, j) == 1]
                self.assertEqual(lrule.duties(q, base), want, (base, q))

    def test_classes(self):
        self.assertEqual(lrule.duty_classes(12, 4), [1, 7])
        self.assertEqual(lrule.duty_classes(8, 4), [1, 3])
        # every member of a class needs the same alpha from every helper speed
        for base, D in ((2, 4), (2, 12), (3, 6), (3, 9), (4, 4), (4, 8)):
            for j in (1, 2, 3, 4, 5, 6, 9, 10, 12, 15, 18):
                q = base * j
                reps = {lrule.class_key(q, k, D): k for k in lrule.duty_classes(q, D, base)}
                for k in lrule.duties(q, base):
                    r = reps[lrule.class_key(q, k, D)]
                    for w in range(1, 4 * q):
                        a1, a2 = lrule.alpha_req(w, k, q), lrule.alpha_req(w, r, q)
                        if (a1 * D).denominator == 1 or (a2 * D).denominator == 1:
                            self.assertEqual(a1, a2, (base, q, k, r, w, D))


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
        self.assertEqual(lrule.gain_of(lrule.POLIAKOVA), 1)

    def test_broken(self):
        ok, bad = lrule.local_check(BROKEN, 192)
        self.assertFalse(ok)
        self.assertEqual(bad, {"q": 12, "k": 1})

    def test_roundtrip(self):
        j = lrule.rule_json(lrule.POLIAKOVA)
        self.assertEqual(lrule.norm_rule(j), lrule.norm_rule(lrule.POLIAKOVA))

    def test_doubled_rule_is_a_base4_rule(self):
        ok, bad = lrule.local_check(P4, 384, 4)
        self.assertTrue(ok, bad)
        self.assertEqual(lrule.threshold_W(P4, 384, 4), 384)
        self.assertEqual(lrule.gain_of(P4), 1)

    def test_doubled_rule_is_not_a_base2_rule(self):
        # 6 and 18 are even, so they cannot be added in base 2
        with self.assertRaises(ValueError):
            lrule.local_check(P4, 384, 2)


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

    def test_doubled_96(self):
        d = lrule.direct_check(P4, 96, 4)
        self.assertEqual(d["n"], 95)
        self.assertTrue(d["ok"])


class Encoding(unittest.TestCase):
    def test_hint_satisfies(self):
        enc = lrule.encode(192, 1, smooth=3)
        ok, why = lrule.eval_enc(enc, lrule.assignment(lrule.POLIAKOVA, enc))
        self.assertTrue(ok, why)

    def test_hint_satisfies_base4(self):
        enc = lrule.encode(384, 1, smooth=3, base=4)
        ok, why = lrule.eval_enc(enc, lrule.assignment(P4, enc))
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

    def test_too_big(self):
        with self.assertRaises(lrule.TooBig):
            lrule.encode(48, 1, smooth=3, max_literals=5)

    def test_tiers(self):
        tags = [t["tag"] for t in lrule.TIERS]
        self.assertEqual(len(tags), len(set(tags)))
        for t in lrule.TIERS:
            self.assertEqual(t["Lmax"] % t["base"], 0, t["tag"])
            self.assertIn("family", t)
            if t.get("hint"):
                self.assertIn(t["hint"], lrule.HINTS)


class Solver(unittest.TestCase):
    def setUp(self):
        try:
            import ortools  # noqa: F401
        except ImportError:
            self.skipTest("no OR-Tools")

    def check(self, enc, res, base_max, base):
        self.assertIn(res["status"], ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"))
        if res["rule"] is not None:
            self.assertTrue(res["enc_ok"], res["enc_why"])
            self.assertTrue(lrule.local_check(res["rule"], base_max, base)[0])
            self.assertGreaterEqual(lrule.gain_of(res["rule"]), enc["gain"])

    def test_small_solve(self):
        enc = lrule.encode(48, 1, smooth=3)
        self.check(enc, lrule.solve(enc, 30, 2), 48, 2)

    def test_small_feasibility(self):
        enc = lrule.encode(32, 1)
        self.check(enc, lrule.solve(enc, 20, 2, minimise_L=False), 32, 2)

    def test_small_base3(self):
        enc = lrule.encode(30, 1, D=6, base=3)
        self.check(enc, lrule.solve(enc, 20, 2, minimise_L=False), 30, 3)


if __name__ == "__main__":
    unittest.main()
