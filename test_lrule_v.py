# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for lrule_v.py (route 33: the all-speed base-2 staircase with layer cuts). Needs
lrule.py v3 and lrule_u.py next to it (fetch_v.py). The solver test is skipped without OR-Tools."""
import unittest

import lrule
import lrule_u
import lrule_v

lrule_v.install()
P2 = lrule.POLIAKOVA
ODD_TO_23 = list(range(3, 24, 2))


def menu(W, cuts=False, layers="auto", top=None, forced=False):
    return lrule.encode(W, 1, D=4, beta_den=2, beta_max=2, ratio=8,
                        smooth={"P": None, "top": W if top is None else top, "base": 2,
                                "forced": forced, "layers": layers},
                        base=2, cuts=cuts)


class Layers(unittest.TestCase):
    def setUp(self):
        lrule_v.reset_cap()
        self.addCleanup(lrule_v.reset_cap)

    def test_cap_from_route29(self):
        self.assertEqual(lrule_u.DECIDED[(2, None)][0], 40)
        self.assertEqual(lrule_u.DECIDED[(4, 3)][0], 216)  # route 32's entry is untouched

    def test_auto_layers(self):
        self.assertEqual(lrule_v.auto_layers(48, 2, None), ODD_TO_23)
        self.assertEqual(lrule_v.auto_layers(118, 2, None), list(range(3, 60, 2)))
        # above 3 * 40 = 120 the cut for d = 3 is not yet justified
        self.assertEqual(lrule_v.auto_layers(150, 2, None)[:2], [5, 7])
        self.assertEqual(lrule_v.auto_layers(48, 2, 3), [])  # no decided cap for 3-smooth base 2

    def test_encoding_gets_every_layer(self):
        enc = menu(48)
        self.assertEqual(enc["layer_cuts"], ODD_TO_23)
        self.assertEqual(len(enc["cuts"]), len(ODD_TO_23))
        self.assertEqual(enc["smooth"]["cap"], 40)
        self.assertEqual(max(enc["touch"]), 48)
        self.assertEqual(len(enc["touch"]), 24)  # every even speed is touchable
        esc, rhs, terms = enc["cuts"][0]
        self.assertEqual((esc, rhs), ("TRUE", 0))
        neg = sorted((n for n, c in terms.items() if c == -1), key=lambda n: int(n.split(":")[1]))
        self.assertEqual(neg, ["r:%d" % e for e in range(6, 49, 6)])
        pos = [n for n, c in terms.items() if c == 1]
        self.assertEqual(sorted(set(int(n.split(":")[1]) for n in pos)), list(range(3, 48, 6)))
        self.assertEqual(len(pos), 8 * 4 * 9)
        self.assertTrue(all(n in enc["names"] for n in terms))

    def test_cut_value(self):
        enc = menu(48)
        terms = enc["cuts"][0][2]  # d = 3

        def value(rule):
            true = lrule.assignment(rule, enc)
            return sum(c for n, c in terms.items() if n in true)

        self.assertEqual(value({"removed": [6]}), -1)
        self.assertEqual(value({"removed": [8, 16]}), 0)
        self.assertEqual(value({"removed": [6], "added": {3: ("1/4", "0")}}), 0)
        self.assertEqual(value({"added": {9: ("1/4", "0"), 5: ("0", "0")}}), 1)

    def test_explicit_layers_still_checked(self):
        with self.assertRaises(ValueError):
            menu(48, layers=[2])  # 2 is not prime to base * D
        with self.assertRaises(ValueError):
            menu(124, layers=[3])  # 124 > 3 * 40

    def test_poliakova_satisfies_the_cuts(self):
        # at cap 40, W = 192: d = 5, 7, ..., 95 (not 3); every cut must hold for her rule
        enc = menu(192)
        self.assertNotIn(3, enc["layer_cuts"])
        self.assertIn(5, enc["layer_cuts"])
        ok, why = lrule.eval_enc(enc, lrule.assignment(P2, enc))
        self.assertTrue(ok, why)
        # with a cap of 64 the d = 3 cut applies too; her 3-part has gain -1, so it still holds
        lrule_u.DECIDED[(2, None)] = (64, "test only")
        enc = menu(192)
        self.assertIn(3, enc["layer_cuts"])
        ok, why = lrule.eval_enc(enc, lrule.assignment(P2, enc))
        self.assertTrue(ok, why)


class Bootstrap(unittest.TestCase):
    def setUp(self):
        lrule_v.reset_cap()
        self.addCleanup(lrule_v.reset_cap)
        orig = lrule_v._ORIG_SOLVE

        def restore():
            lrule_v._ORIG_SOLVE = orig
        self.addCleanup(restore)
        self.status = "INFEASIBLE"
        lrule_v._ORIG_SOLVE = lambda enc, tl, w, hint=None, minimise_L=True, lin=None: {
            "status": self.status, "rule": None, "seconds": 0.0}

    def test_raise_on_infeasible(self):
        lrule_v.solve_v(menu(24), 1, 1)
        self.assertEqual(lrule_v.cap_for(2, None), 40)  # 24 < 40: nothing new
        lrule_v.solve_v(menu(48), 1, 1)
        self.assertEqual(lrule_v.cap_for(2, None), 48)
        self.assertEqual(lrule_v.BOOT[-1]["cap_raised"], [40, 48])
        self.assertEqual(lrule_v.BOOT[-1]["cap_used"], 40)
        # the next tier now uses cap 48: d = 3 reaches W = 144
        self.assertEqual(lrule_v.auto_layers(144, 2, None)[0], 3)

    def test_no_raise_when_not_decided(self):
        self.status = "UNKNOWN"
        lrule_v.solve_v(menu(48), 1, 1)
        self.assertEqual(lrule_v.cap_for(2, None), 40)

    def test_no_raise_for_restricted_pieces(self):
        lrule_v.solve_v(menu(48, top=32), 1, 1)  # a top-limited piece is not a whole cap
        self.assertEqual(lrule_v.cap_for(2, None), 40)
        lrule_v.solve_v(menu(48, top=48, forced=True), 1, 1)
        self.assertEqual(lrule_v.cap_for(2, None), 40)


class Tiers(unittest.TestCase):
    def test_route33(self):
        tags = [t["tag"] for t in lrule_v.ROUTE33]
        self.assertEqual(tags, ["V2_L48", "V2_L56", "V2_L64", "V2_L80", "V2_L96", "V2_L118"])
        for t in lrule_v.ROUTE33:
            self.assertEqual((t["D"], t["beta_den"], t["beta_max"], t["ratio"], t["gain"]),
                             (4, 2, 2, 8, 1))
            self.assertEqual(t["smooth"]["layers"], "auto")
            self.assertIsNone(t["smooth"]["P"])
            self.assertEqual(t["smooth"]["top"], t["Lmax"])
            self.assertTrue(t["cuts"])
            self.assertLessEqual(t["Lmax"], 3 * 40)  # every odd d >= 3 is justified from the start
        self.assertIn("V2_L48", [t["tag"] for t in lrule.TIERS])

    def test_patched(self):
        self.assertIs(lrule.encode, lrule_v.encode_v)
        self.assertIs(lrule.solve, lrule_v.solve_v)


class Solver(unittest.TestCase):
    def setUp(self):
        try:
            import ortools  # noqa: F401
        except ImportError:
            self.skipTest("no OR-Tools")
        lrule_v.reset_cap()
        self.addCleanup(lrule_v.reset_cap)

    def test_small_cap_with_cuts_finds_nothing(self):
        # route 29 decided W = 40 (no rule). With layer cuts resting on W = 16 the answer must not
        # be a rule; INFEASIBLE or UNKNOWN are both acceptable here.
        lrule_u.DECIDED[(2, None)] = (16, "C2_L16, test only")
        enc = menu(40, cuts=True)
        self.assertEqual(enc["layer_cuts"], list(range(3, 20, 2)))
        res = lrule_v._ORIG_SOLVE(enc, 30, 2, minimise_L=False, lin=2)
        self.assertIn(res["status"], ("INFEASIBLE", "UNKNOWN"))


if __name__ == "__main__":
    unittest.main()
