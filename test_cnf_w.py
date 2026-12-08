# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for cnf_w.py (route 34). Needs lrule.py, lrule_t.py and cnf_check.py next to it
(fetch_w.py) and PySAT for the CNF test."""
import unittest

import cnf_check
import cnf_w
import lrule
import lrule_t


class TestSplit(unittest.TestCase):
    def setUp(self):
        lrule_t.install()

    def test_tops_cover_every_touchable_speed(self):
        # every 3-smooth multiple of 4 up to 380 is <= 216 or one of the forced tops
        tops = cnf_w.smooth_multiples(380)
        self.assertIn(324, tops)
        for e in tops:
            self.assertTrue(e <= 216 or e in cnf_w.TOPS_ABOVE_216, e)
        self.assertEqual([e for e in tops if e > 216], list(cnf_w.TOPS_ABOVE_216))

    def test_no_new_added_speed_between_324_and_380(self):
        # W 380 adds untouched base helpers only: no 3-smooth number lies in 325..380
        self.assertEqual([o for o in range(325, 381) if lrule_t._ORIG_SMOOTH(o, 3)], [])

    def test_checks_shape(self):
        tags = [c[0] for c in cnf_w.CHECKS_W]
        self.assertEqual(tags[0], "P4_assumed")
        self.assertEqual(len(set(tags)), len(tags))
        forced = sorted(c[2][1] for c in cnf_w.CHECKS_W if isinstance(c[2], list) and c[2][3])
        self.assertEqual(forced, list(cnf_w.TOPS_ABOVE_216))
        for tag, L, sm, budget, expect, factor in cnf_w.CHECKS_W:
            self.assertIn(expect, ("SAT", "UNSAT"))
            self.assertGreater(budget, 0)
            if isinstance(sm, list):
                self.assertEqual(L, 380)
                self.assertTrue(lrule.smooth_ok(sm[1], sm), tag)

    def test_forced_top_is_a_unit_clause(self):
        enc = lrule.encode(40, 1, D=4, beta_den=2, beta_max=2, ratio=8, smooth=[3, 36, 4, True],
                           base=4)
        self.assertEqual(enc["forced_top"], 36)
        self.assertIn([("k:36", False)], enc["clauses"])
        self.assertNotIn(40, enc["touch"])

    def test_cnf_starts_with_true(self):
        enc = lrule.encode(16, 1, D=4, beta_den=2, beta_max=2, ratio=8, smooth=3, base=4)
        cls, vid, nv = cnf_check.to_cnf(enc)
        self.assertEqual(cls[0], [vid["TRUE"]])
        self.assertGreaterEqual(nv, len(vid))


if __name__ == "__main__":
    unittest.main()
