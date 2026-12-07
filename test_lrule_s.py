# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for lrule_s.py (route 30). Needs lrule.py v3 next to it (fetch_lrule.py). The solver
test is skipped when OR-Tools is missing."""
import unittest

import lrule
import lrule_s

P4 = lrule.scale_rule(lrule.POLIAKOVA, 2)  # base 4, L = 384
P6 = lrule.scale_rule(lrule.POLIAKOVA, 3)  # base 6, L = 576


class Tripled(unittest.TestCase):
    def test_local(self):
        ok, bad = lrule.local_check(P6, 576, 6)
        self.assertTrue(ok, bad)
        self.assertEqual(lrule.threshold_W(P6, 576, 6), 576)
        self.assertEqual(lrule.gain_of(P6), 1)
        self.assertEqual(lrule.touched_max(P6), 576)

    def test_direct_96(self):
        d = lrule.direct_check(P6, 96, 6)
        self.assertEqual(d["n"], 95)
        self.assertTrue(d["ok"])

    def test_hint_in_menu(self):
        enc = lrule.encode(576, 1, D=12, smooth=3, base=6)
        ok, why = lrule.eval_enc(enc, lrule.assignment(P6, enc))
        self.assertTrue(ok, why)

    def test_scaled_rules_off_menu_below_their_L(self):
        # the capped menus cannot contain the scaled rules themselves (their top speed is above)
        enc4 = lrule.encode(324, 1, smooth=3, base=4)
        self.assertFalse(lrule.eval_enc(enc4, lrule.assignment(P4, enc4))[0])
        enc6 = lrule.encode(486, 1, D=12, smooth=3, base=6)
        self.assertFalse(lrule.eval_enc(enc6, lrule.assignment(P6, enc6))[0])


class Tiers(unittest.TestCase):
    def test_install(self):
        tiers = lrule_s.install()
        tiers2 = lrule_s.install()  # idempotent
        self.assertEqual(len(tiers), len(tiers2))
        tags = [t["tag"] for t in tiers]
        self.assertEqual(len(tags), len(set(tags)))
        self.assertIn("P6", lrule.HINTS)
        for t in lrule_s.ROUTE30:
            self.assertIn(t["tag"], tags)
            self.assertEqual(t["Lmax"] % t["base"], 0, t["tag"])
            self.assertTrue(lrule.smooth_ok(t["Lmax"], 3), t["tag"])
            self.assertEqual(t["smooth"], 3)
            if t.get("hint"):
                self.assertIn(t["hint"], lrule.HINTS)
            else:
                # any rule in a capped tier has W <= cap, hence n >= W/b - 1 <= 80: new sizes
                self.assertLess(t["Lmax"] // t["base"] - 1, 95, t["tag"])
                self.assertFalse(t["minimise"])

    def test_caps(self):
        caps = {t["tag"]: t["Lmax"] for t in lrule_s.ROUTE30}
        self.assertEqual(caps["S4_L216"], 216)
        self.assertEqual(caps["S6_L486"], 486)
        # largest 3-smooth multiples of 4 and of 6 below 384 and 576
        self.assertEqual(max(x for x in range(4, 384, 4) if lrule.smooth_ok(x, 3)), 324)
        self.assertEqual(max(x for x in range(6, 576, 6) if lrule.smooth_ok(x, 3)), 486)


class Solver(unittest.TestCase):
    def setUp(self):
        try:
            import ortools  # noqa: F401
        except ImportError:
            self.skipTest("no OR-Tools")

    def test_small_base4(self):
        enc = lrule.encode(48, 1, smooth=3, base=4)
        res = lrule.solve(enc, 20, 2, minimise_L=False)
        self.assertIn(res["status"], ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"))
        if res["rule"] is not None:
            self.assertTrue(res["enc_ok"], res["enc_why"])
            self.assertTrue(lrule.local_check(res["rule"], 48, 4)[0])


if __name__ == "__main__":
    unittest.main()
