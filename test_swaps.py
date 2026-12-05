# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for swaps.py v1 (route 25; the file MV2's Dell ran as rules.py on 5 Dec 2026, renamed
because rules.py in this repository is the older local-rules checker). Standard library only.
These are the tests that passed on the Dell before the 240-minute run (runs/rules/TESTS.txt)."""
import os
import random
import time
import unittest

import gadget as Gd
import md80 as M
import swaps as Ru

HERE = os.path.dirname(os.path.abspath(__file__))


class Shapes(unittest.TestCase):
    def test_r5_is_the_gadget_shape(self):
        for n in range(59, 95):
            self.assertEqual(Ru.rule_speeds(n, *Ru.RULES["R5"]), Gd.gadget_speeds(n), n)

    def test_counts_and_ranges(self):
        for name, (D, add) in Ru.RULES.items():
            for n in range(55, 95):
                v = Ru.rule_speeds(n, D, add)
                if v is None:
                    continue
                self.assertEqual(len(v), n, (name, n))
                self.assertEqual(len(set(v)), n, (name, n))
                self.assertFalse(set(D) & set(v), (name, n))
                self.assertTrue(set(add) <= set(v), (name, n))
                self.assertLessEqual(max(v), 2 * n + 2)
        for n in range(59, 95):
            self.assertIn("R5c", Ru.rules_for(n))
            self.assertIn("R5cc", Ru.rules_for(n))
            self.assertEqual("R7" in Ru.rules_for(n), n >= 83, n)
            self.assertEqual("R57" in Ru.rules_for(n), n >= 83, n)

    def test_plan(self):
        pairs, kinds, share = Ru.plan(4)
        self.assertEqual(kinds, ["wall", "rules", "rules", "rules"])
        got = sorted(p for i in share for p in share[i])
        self.assertEqual(got, sorted(pairs))
        self.assertEqual(len(pairs), len(set(pairs)))
        # 84..94: four rules each; 81, 69, 62, 61, 59: R5c and R5cc
        self.assertEqual(len(pairs), 11 * 4 + 5 * 2)
        pairs1, kinds1, share1 = Ru.plan(1)
        self.assertEqual(kinds1, ["rules"])
        self.assertEqual(share1[0], pairs1)

    def test_nearest(self):
        self.assertEqual(Ru.nearest(84), 83)
        self.assertEqual(Ru.nearest(81), 82)
        self.assertEqual(Ru.nearest(69), 79)
        self.assertEqual(Ru.nearest(94), 83)


class Starts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tms = Ru.load_templates()

    def test_start_83_is_the_cover(self):
        v, s = Ru.rule_start(83, self.tms[83], "R5")
        self.assertLessEqual(M.measure(v, s, 1.0 / (84 + Ru.PROBE_E)), M.ZERO)

    def test_new_speeds_get_their_start(self):
        t = self.tms[83]
        v, s = Ru.rule_start(84, t, "R7")
        sh = dict(zip(v, s))
        for w in (7, 21, 63):
            self.assertEqual(sh[w], 0.25)
        self.assertEqual(sh[20], t[18] % 1.0)    # 18 and 22 are equally near: the smaller
        self.assertEqual(sh[170], t[168] % 1.0)  # above the template's largest speed
        for w in (3, 9):
            self.assertEqual(sh[w], t[w] % 1.0)
        self.assertTrue(all(0.0 <= x < 1.0 for x in s))

    def test_every_pair_starts(self):
        pairs, _, _ = Ru.plan(4)
        for n, rule in pairs:
            st = Ru.rule_start(n, self.tms[Ru.nearest(n)], rule)
            self.assertIsNotNone(st, (n, rule))
            self.assertEqual(len(st[0]), n)
            self.assertEqual(len(st[1]), n)


class Diagnosis(unittest.TestCase):
    def test_gap_detail_adds_up(self):
        tms = Ru.load_templates()
        for n, rule in ((81, "R5c"), (84, "R57"), (88, "R7")):
            v, s = Ru.rule_start(n, tms[Ru.nearest(n)], rule)
            R = 1.0 / (n + 1.002)
            g = Ru.gap_detail(v, s, R)
            self.assertAlmostEqual(sum(x[0] for x in g), M.measure(v, s, R), places=12)
            for ln, mid, w1, w2 in g:
                self.assertGreater(ln, 0.0)
                self.assertTrue(0.0 <= mid <= 1.0)
            self.assertIsInstance(Ru.fmt_gaps(g), str)

    def test_wall_profile_is_monotone(self):
        tms = Ru.load_templates()
        v, s = Ru.rule_start(81, tms[82], "R5c")
        prof = Ru.wall_profile(v, s, 81)
        self.assertEqual([e for e, _ in prof], list(Ru.WALL_E))
        for (e1, u1), (e2, u2) in zip(prof, prof[1:]):
            self.assertLessEqual(u2, u1 + 1e-15)  # smaller slack, larger radius, less uncovered

    def test_float_E_of_the_83(self):
        tms = Ru.load_templates()
        v, s = Ru.rule_start(83, tms[83], "R5")
        E = Ru.float_E(v, s)
        self.assertGreater(E, 0.38)   # Lean: exactly 9923764/25179479 = 0.39412
        self.assertLess(E, 0.40)

    def test_descent_from_a_rule_never_grows(self):
        tms = Ru.load_templates()
        v, s = Ru.rule_start(85, tms[83], "R57")
        R = 1.0 / (86 + Ru.PROBE_E)
        U0 = M.measure(v, s, R)
        v2, s2, U, st = M.descend(v, s, R, Gd.VMAX, time.time() + 3, random.Random(5))
        self.assertLessEqual(U, U0 + 1e-12)
        self.assertEqual(len(v2), 85)
        self.assertEqual(len(set(v2)), 85)


if __name__ == "__main__":
    unittest.main()
