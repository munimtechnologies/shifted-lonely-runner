# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for cnf_x.py (route 35). Needs lrule.py, lrule_t.py and cnf_check.py next to it
(fetch_x.py) and PySAT for the CNF test."""
import unittest

import cnf_check
import cnf_x
import lrule
import lrule_t


class TestRoute35(unittest.TestCase):
    def setUp(self):
        lrule_t.install()

    def test_base6_tops_cover_everything_below_576(self):
        # the 3-smooth multiples of 6 above 324 and at most 570 are exactly 384, 432, 486,
        # and none lies in 487..575: W = 570 with these tops is the whole question below 576
        tops = cnf_x.smooth_multiples(570, base=6)
        self.assertIn(324, tops)
        self.assertEqual([e for e in tops if e > 324], list(cnf_x.TOPS6_ABOVE_324))
        self.assertEqual([e for e in range(487, 576) if e % 6 == 0 and lrule_t._ORIG_SMOOTH(e, 3)],
                         [])
        self.assertTrue(lrule_t._ORIG_SMOOTH(576, 3))

    def test_base2_tops_cover_every_even_speed_up_to_56(self):
        tops = cnf_x.smooth_multiples(56, base=2, P=None)
        self.assertEqual(tops, list(range(2, 57, 2)))
        self.assertEqual([e for e in tops if e > 48], list(cnf_x.TOPS2_ABOVE_48))

    def test_checks_shape(self):
        tags = [c[0] for c in cnf_x.CHECKS_X]
        self.assertEqual(tags[0], "P2all_assumed")
        self.assertEqual(len(set(tags)), len(tags))
        forced6 = sorted(c[3][1] for c in cnf_x.CHECKS_X
                         if isinstance(c[3], list) and c[3][2] == 6 and c[3][3])
        forced2 = sorted(c[3][1] for c in cnf_x.CHECKS_X
                         if isinstance(c[3], list) and c[3][2] == 2 and c[3][3])
        self.assertEqual(forced6, list(cnf_x.TOPS6_ABOVE_324))
        self.assertEqual(forced2, list(cnf_x.TOPS2_ABOVE_48))
        for tag, L, base, sm, budget, expect, factor in cnf_x.CHECKS_X:
            self.assertIn(expect, ("SAT", "UNSAT"))
            self.assertGreater(budget, 0)
            self.assertEqual(L % base, 0, tag)
            if isinstance(sm, list):
                self.assertEqual(sm[2], base, tag)
                self.assertIn(L, (570, 56), tag)
                self.assertTrue(lrule.smooth_ok(sm[1], sm), tag)
            if factor:
                self.assertEqual(expect, "SAT", tag)

    def test_scaled_rule_keeps_gain_one(self):
        self.assertEqual(lrule.gain_of(lrule.POLIAKOVA), 1)
        self.assertEqual(lrule.gain_of(lrule.scale_rule(lrule.POLIAKOVA, 3)), 1)

    def test_forced_top_is_a_unit_clause_in_base_2_with_every_speed(self):
        enc = lrule.encode(24, 1, D=4, beta_den=2, beta_max=2, ratio=8, smooth=[None, 20, 2, True],
                           base=2)
        self.assertEqual(enc["forced_top"], 20)
        self.assertIn([("k:20", False)], enc["clauses"])
        self.assertNotIn(22, enc["touch"])
        self.assertNotIn(24, enc["touch"])

    def test_cnf_starts_with_true_in_base_6(self):
        enc = lrule.encode(36, 1, D=4, beta_den=2, beta_max=2, ratio=8, smooth=3, base=6)
        cls, vid, nv = cnf_check.to_cnf(enc)
        self.assertEqual(cls[0], [vid["TRUE"]])
        self.assertGreaterEqual(nv, len(vid))


if __name__ == "__main__":
    unittest.main()
