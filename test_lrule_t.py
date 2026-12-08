# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for lrule_t.py and cnf_check.py (route 31). Needs lrule.py v3 next to it
(fetch_lrule.py). Solver tests are skipped when OR-Tools or PySAT is missing."""
import unittest

import lrule
import lrule_t
import cnf_check

lrule_t.install()
P4 = lrule.scale_rule(lrule.POLIAKOVA, 2)  # base 4, L = 384
ORIG = lrule_t._ORIG_SMOOTH


class Patch(unittest.TestCase):
    def test_smooth_top(self):
        P = [3, 216, 4, False]
        self.assertFalse(lrule.smooth_ok(256, P))  # base speed above the top
        self.assertTrue(lrule.smooth_ok(216, P))
        self.assertTrue(lrule.smooth_ok(243, P))  # not a base speed: still addable
        self.assertFalse(lrule.smooth_ok(7, P))
        self.assertFalse(lrule.smooth_ok(20, P))
        self.assertTrue(lrule.smooth_ok(12, 3))  # plain ints unchanged
        self.assertFalse(lrule.smooth_ok(20, 3))
        self.assertTrue(lrule.smooth_ok(20, None))

    def test_install_idempotent(self):
        a = lrule_t.install()
        b = lrule_t.install()
        self.assertEqual(len(a), len(b))
        tags = [t["tag"] for t in b]
        self.assertEqual(len(tags), len(set(tags)))
        self.assertIs(lrule.smooth_ok, lrule_t.smooth_top)
        self.assertIs(lrule.encode, lrule_t.encode_top)

    def test_forced_top(self):
        enc = lrule.encode(288, 1, smooth=[3, 256, 4, True], base=4)
        self.assertEqual(max(enc["touch"]), 256)
        self.assertIn([("k:256", False)], enc["clauses"])
        self.assertEqual(enc["forced_top"], 256)
        self.assertNotIn("k:288", enc["names"])

    def test_cap_not_forced(self):
        enc = lrule.encode(288, 1, smooth=[3, 216, 4, False], base=4)
        self.assertEqual(max(enc["touch"]), 216)
        self.assertNotIn("forced_top", enc)

    def test_doubled_rule_in_sanity_menu(self):
        enc = lrule.encode(384, 1, smooth=[3, 384, 4, True], base=4)
        ok, why = lrule.eval_enc(enc, lrule.assignment(P4, enc))
        self.assertTrue(ok, why)

    def test_doubled_rule_not_in_lower_top(self):
        enc = lrule.encode(384, 1, smooth=[3, 256, 4, True], base=4)
        self.assertFalse(lrule.eval_enc(enc, lrule.assignment(P4, enc))[0])


class Tiers(unittest.TestCase):
    def test_split_is_exact(self):
        # the forced tops plus the <= 216 cap cover every possible top of a capped tier
        for fam, W in (("T4w288", 288), ("T4w324", 324)):
            ts = [t for t in lrule_t.ROUTE31 if t["family"] == fam]
            self.assertTrue(all(t["Lmax"] == W and t["base"] == 4 for t in ts))
            caps = [t for t in ts if not t["smooth"][3]]
            self.assertEqual([t["smooth"][1] for t in caps], [216])
            forced = sorted(t["smooth"][1] for t in ts if t["smooth"][3])
            tops = sorted(x for x in range(4, W + 1, 4) if ORIG(x, 3) and x > 216)
            self.assertEqual(forced, tops)
            for t in ts:
                self.assertLess(W // 4 - 1, 95)  # any rule gives new sizes
                self.assertFalse(t["minimise"])
        self.assertEqual(sorted(x for x in range(220, 384, 4) if ORIG(x, 3)), [256, 288, 324])

    def test_menu_matches_route30(self):
        for t in lrule_t.ROUTE31:
            self.assertEqual((t["D"], t["beta_den"], t["beta_max"], t["ratio"], t["gain"]),
                             (4, 2, 2, 8, 1))
            self.assertEqual(t["smooth"][0], 3)
            self.assertEqual(t["smooth"][2], 4)


class Cnf(unittest.TestCase):
    def setUp(self):
        try:
            import pysat  # noqa: F401
            from pysat.solvers import Solver  # noqa: F401
        except ImportError:
            self.skipTest("no PySAT")

    def test_poliakova_satisfies_cnf(self):
        enc = lrule.encode(192, 1, smooth=3, base=2)
        _cls, vid, _nv = cnf_check.to_cnf(enc)
        rec = cnf_check.check(enc, 100000, cnf_check.assume_rule(lrule.POLIAKOVA, enc, vid))
        self.assertEqual(rec["status"], "SAT")
        self.assertTrue(rec["local_ok"])

    def test_no_gain_is_unsat(self):
        # every touchable speed kept and nothing added: gain 0 < 1
        enc = lrule.encode(48, 1, smooth=3, base=4)
        _cls, vid, _nv = cnf_check.to_cnf(enc)
        assume = [vid["k:%d" % e] for e in enc["touch"]] + [-vid[x] for x in enc["gain_minus"]]
        rec = cnf_check.check(enc, 100000, assume)
        self.assertEqual(rec["status"], "UNSAT")


class Solver(unittest.TestCase):
    def setUp(self):
        try:
            import ortools  # noqa: F401
        except ImportError:
            self.skipTest("no OR-Tools")

    def test_small_forced(self):
        enc = lrule.encode(64, 1, smooth=[3, 64, 4, True], base=4)
        res = lrule.solve(enc, 20, 2, minimise_L=False)
        self.assertIn(res["status"], ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"))
        if res["rule"] is not None:
            self.assertTrue(res["enc_ok"], res["enc_why"])
            self.assertEqual(lrule.touched_max(res["rule"]), 64)


if __name__ == "__main__":
    unittest.main()
