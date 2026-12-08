# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for lrule_u.py (route 32, the odd-part lemma and its layer cuts). Needs lrule.py v3
next to it (fetch_u.py). The solver test is skipped when OR-Tools is missing."""
import unittest
from fractions import Fraction as F

import lrule
import lrule_u

lrule_u.install()
P2 = lrule.POLIAKOVA
P4 = lrule.scale_rule(lrule.POLIAKOVA, 2)  # base 4, L = 384
ORIG = lrule_u._ORIG_SMOOTH


def menu(top, forced, layers, W, base=4):
    return lrule.encode(W, 1, D=4, beta_den=2, beta_max=2, ratio=8,
                        smooth={"P": 3, "top": top, "base": base, "forced": forced,
                                "layers": layers}, base=base)


class Lemma(unittest.TestCase):
    def test_three_part_of_poliakova(self):
        part = lrule.norm_rule(lrule_u.d_part(P2, 3))
        self.assertEqual(part["removed"], [64])
        self.assertEqual(sorted(part["rephased"]), [4, 8, 16, 32])
        self.assertEqual(sorted(part["added"]), [1, 3])
        self.assertEqual(part["rephased"][4], (F(1, 2), F(1, 2)))
        self.assertEqual(part["added"][3], (F(1, 4), F(0)))
        self.assertEqual(lrule_u.part_base(192, 3, 2), 64)
        self.assertEqual(lrule.local_check(part, 64, 2), (True, None))
        self.assertEqual(lrule.gain_of(part), -1)

    def test_three_part_of_doubled_rule(self):
        part = lrule_u.d_part(P4, 3)
        self.assertEqual(lrule_u.part_base(384, 3, 4), 128)
        self.assertEqual(lrule.local_check(part, 128, 4), (True, None))
        self.assertEqual(lrule.gain_of(part), -1)

    def test_part_base(self):
        self.assertEqual(lrule_u.part_base(380, 3, 4), 124)
        self.assertEqual(lrule_u.part_base(380, 81, 4), 4)
        self.assertEqual(lrule_u.part_base(380, 243, 4), 0)
        self.assertEqual(lrule_u.alpha_den(P2), 4)

    def test_report_all_parts_local(self):
        rep = lrule_u.lemma_report()
        self.assertEqual(len(rep), len(lrule_u.LEMMA_CASES))
        for case in rep:
            self.assertTrue(case["whole_rule_ok"], case["case"])
            self.assertEqual(case["gain"], 1)
            for p in case["parts"]:
                self.assertNotIn("skipped", p)
                self.assertTrue(p["ok"], (case["case"], p))
                self.assertLessEqual(p["gain_part"], 1)

    def test_a_part_can_be_the_whole_rule(self):
        # the 5-part of the rule at scale 5 is the rule itself (gain 1): the cut needs its premise
        part = lrule_u.d_part(lrule.scale_rule(P2, 5), 5)
        self.assertEqual(lrule.rule_json(part), lrule.rule_json(P2))


class Patch(unittest.TestCase):
    def test_smooth(self):
        P = {"P": 3, "top": 216, "base": 4, "forced": False, "layers": []}
        self.assertFalse(lrule.smooth_ok(256, P))  # base speed above the top
        self.assertTrue(lrule.smooth_ok(216, P))
        self.assertTrue(lrule.smooth_ok(243, P))  # not a base speed: still addable
        self.assertFalse(lrule.smooth_ok(20, P))
        self.assertFalse(lrule.smooth_ok(256, [3, 216, 4, False]))  # route-31 form still works
        self.assertTrue(lrule.smooth_ok(12, 3))
        self.assertTrue(lrule.smooth_ok(20, None))

    def test_install_idempotent(self):
        a = lrule_u.install()
        b = lrule_u.install()
        self.assertEqual(len(a), len(b))
        tags = [t["tag"] for t in b]
        self.assertEqual(len(tags), len(set(tags)))
        self.assertIs(lrule.smooth_ok, lrule_u.smooth_u)
        self.assertIs(lrule.encode, lrule_u.encode_u)

    def test_forced_top_and_no_layers(self):
        enc = menu(256, True, [], 288)
        self.assertEqual(max(enc["touch"]), 256)
        self.assertIn([("k:256", False)], enc["clauses"])
        self.assertEqual(enc["forced_top"], 256)
        self.assertEqual(enc["cuts"], [])
        self.assertNotIn("layer_cuts", enc)

    def test_layer_cut_terms(self):
        enc = menu(48, False, [3], 48)
        self.assertEqual(enc["layer_cuts"], [3])
        self.assertEqual(len(enc["cuts"]), 1)
        esc, rhs, terms = enc["cuts"][0]
        self.assertEqual((esc, rhs), ("TRUE", 0))
        neg = sorted(n for n, c in terms.items() if c == -1)
        pos = [n for n, c in terms.items() if c == 1]
        self.assertEqual(neg, ["r:12", "r:24", "r:36", "r:48"])
        self.assertEqual(sorted(set(int(n.split(":")[1]) for n in pos)), [3, 6, 9, 18, 27])
        self.assertEqual(len(pos), 5 * 4 * 9)
        self.assertEqual(len(pos) + len(neg), len(terms))
        self.assertTrue(all(n in enc["names"] for n in terms))

    def test_cut_value(self):
        enc = menu(48, False, [3], 48)
        terms = enc["cuts"][0][2]

        def value(rule):
            true = lrule.assignment(rule, enc)
            return sum(c for n, c in terms.items() if n in true)

        self.assertEqual(value({"removed": [12]}), -1)
        self.assertEqual(value({"removed": [8, 16]}), 0)
        self.assertEqual(value({"removed": [12], "added": {3: ("1/4", "0")}}), 0)
        self.assertEqual(value({"added": {9: ("1/4", "0"), 2: ("0", "0")}}), 1)

    def test_trivial_layer_skipped(self):
        enc = menu(48, False, [3, 81], 48)  # no touchable multiple of 81 below 48
        self.assertEqual(enc["layer_cuts"], [3])

    def test_premise(self):
        with self.assertRaises(ValueError):
            menu(48, False, [2], 48)  # 2 is not prime to base * D
        with self.assertRaises(ValueError):
            menu(48, False, [3], 48, base=2)  # no decided cap recorded for base 2
        stub = {"base": 4, "D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8, "Lmax": 652,
                "Omax": 652}
        with self.assertRaises(ValueError):
            lrule_u.check_premise(stub, 3, 3)  # 652 > 3 * 216
        stub["Lmax"] = stub["Omax"] = 648
        self.assertEqual(lrule_u.check_premise(stub, 3, 3), 216)
        stub["ratio"] = 16
        with self.assertRaises(ValueError):
            lrule_u.check_premise(stub, 3, 3)

    def test_doubled_rule_satisfies_layer_cuts(self):
        enc = menu(384, True, [3, 9, 27, 81], 384)
        self.assertEqual(enc["layer_cuts"], [3, 9, 27, 81])
        ok, why = lrule.eval_enc(enc, lrule.assignment(P4, enc))
        self.assertTrue(ok, why)


class Tiers(unittest.TestCase):
    def test_split_is_exact(self):
        ts = [t for t in lrule_u.ROUTE32 if t["family"] == "U4w380"]
        self.assertTrue(all(t["Lmax"] == 380 and t["base"] == 4 for t in ts))
        caps = [t["smooth"]["top"] for t in ts if not t["smooth"]["forced"]]
        self.assertEqual(caps, [216])
        forced = sorted(t["smooth"]["top"] for t in ts if t["smooth"]["forced"])
        tops = sorted(x for x in range(4, 381, 4) if ORIG(x, 3) and x > 216)
        self.assertEqual(forced, tops)
        self.assertEqual(tops, [256, 288, 324])
        for t in ts:
            self.assertEqual(t["smooth"]["layers"], [3, 9, 27, 81])
            self.assertFalse(t["minimise"])
        self.assertLess(380 // 4 - 1, 95)  # a rule at W = 380 gives n >= 94

    def test_menu_matches_route30(self):
        for t in lrule_u.ROUTE32:
            self.assertEqual((t["D"], t["beta_den"], t["beta_max"], t["ratio"], t["gain"]),
                             (4, 2, 2, 8, 1))
            self.assertEqual(t["smooth"]["P"], 3)
            self.assertEqual(t["smooth"]["base"], 4)
            self.assertLessEqual(t["Lmax"], 3 * lrule_u.DECIDED[(4, 3)][0])

    def test_twin_has_no_cuts(self):
        twin = [t for t in lrule_u.ROUTE32 if t["family"] == "N4w380"]
        self.assertEqual(len(twin), 1)
        self.assertEqual(twin[0]["smooth"]["layers"], [])
        self.assertEqual(twin[0]["smooth"]["top"], 256)


class Solver(unittest.TestCase):
    def setUp(self):
        try:
            import ortools  # noqa: F401
        except ImportError:
            self.skipTest("no OR-Tools")

    def test_small_with_cuts(self):
        enc = menu(64, True, [3, 9], 64)
        res = lrule.solve(enc, 20, 2, minimise_L=False)
        self.assertIn(res["status"], ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"))
        if res["rule"] is not None:
            self.assertTrue(res["enc_ok"], res["enc_why"])
            self.assertEqual(lrule.touched_max(res["rule"]), 64)


if __name__ == "__main__":
    unittest.main()
