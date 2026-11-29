# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for focus_j.py (route 19n, PREREG_rules_ad.md). No solver is run.

They check the menu facts the route rests on (j(45) at N = 75 has the touchable and fixed speeds of
routes 19g/19h there, and its added speeds are h(225)'s plus 125), the seed loader, the priming of
the first turn and the N-R4 consistency check."""
import json
import os
import shutil
import tempfile
import unittest

import focus_j
import top_g as tg
import top_h as th
import top_j as tj


class Setup(unittest.TestCase):
    def test_order_and_tier(self):
        order = focus_j.setup()
        self.assertEqual(order, ["j80d9", "j75d45"])
        self.assertIn("j80d9", tj.SANITY_J)
        self.assertEqual(tj.TIERS["j75d45"], (75, 1, tg.P5, 45))
        self.assertNotIn("j75d45", tj.SANITY_J)


class MenuFacts(unittest.TestCase):
    def test_added_hand_values(self):
        self.assertEqual(tj.m_of(75), 25)
        self.assertEqual(tj.added_j(75, 45), [1, 3, 5, 9, 15, 25, 45, 75, 125])
        self.assertEqual(sorted(th.added_set(75, 225)), [1, 3, 5, 9, 15, 25, 45, 75])
        self.assertEqual(sorted(th.added_set(75, 2025)),
                         [1, 3, 5, 9, 15, 25, 27, 45, 75, 81, 135])

    def test_same_touch_and_fixed(self):
        touch_j, fixed_j, _ = tj.menu_j(75, 45)
        touch_g, fixed_g, _ = tg.menu_g(75, 2025, tg.P5)
        self.assertEqual(sorted(touch_j), sorted(touch_g))
        self.assertEqual(sorted(fixed_j), sorted(fixed_g))
        self.assertIn(100, touch_j)
        self.assertIn(150, touch_j)

    def test_only_125_is_new(self):
        added = set(tj.added_j(75, 45))
        self.assertEqual(added - th.added_set(75, 225), {125})
        self.assertNotIn(125, th.added_set(75, 2025))
        self.assertNotIn(125, th.added_set(75, 405))


class Seeds(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_h_seeds(self):
        st = {"h75d2025": {"status": "INFEASIBLE", "classes": [[4, 1], [4, 3], [6, 1], [4, 1]]},
              "h75d225": {"status": "INFEASIBLE", "classes": [[100, 2], [4, 3]]},
              "h60d405": {"status": "INFEASIBLE", "classes": [[8, 5]]}}
        p = os.path.join(self.d, "state.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(st, f)
        self.assertEqual(focus_j.h_seeds(p), [[4, 1], [4, 3], [100, 2]])

    def test_missing_file(self):
        self.assertEqual(focus_j.h_seeds(os.path.join(self.d, "none.json")), [])
        self.assertEqual(focus_j.h_seeds(None), [])

    def test_prime(self):
        state = {}
        focus_j.prime(state, [[4, 1]])
        self.assertEqual(state["j75d45"]["status"], "PENDING")
        self.assertEqual(state["j75d45"]["classes"], [[4, 1]])
        self.assertEqual(state["j75d45"]["turns"], 0)
        self.assertNotIn(state["j75d45"]["status"], tj.DECIDED)
        old = {"status": "UNKNOWN", "classes": [[8, 1]], "turns": 2}
        state = {"j75d45": dict(old)}
        focus_j.prime(state, [[4, 1]])
        self.assertEqual(state["j75d45"], old)

    def test_pick_and_report_with_primed_tier(self):
        order = focus_j.setup()
        state = focus_j.prime({}, [[4, 1]])
        self.assertEqual(tj.pick(state, order), "j80d9")
        state["j80d9"] = {"status": "FOUND", "turns": 1}
        self.assertEqual(tj.pick(state, ["j75d45"]), "j75d45")
        rep = tj.report({"j75d45": state["j75d45"]}, ["j75d45"])
        self.assertIn("j75d45:P0/0", rep)
        self.assertIsNone(tj.implied(state, "j75d45"))


class Check125(unittest.TestCase):
    def _rule(self, added):
        return {"m": 2, "removed": [100],
                "rephased": {},
                "added": {str(a): ["3/4", "0"] for a in added}}

    def test_with_125(self):
        state = {"j75d45": {"status": "FOUND", "rule": self._rule([5, 125])}}
        self.assertTrue(focus_j.check_125(state))
        self.assertNotIn("consistency", state["j75d45"])

    def test_without_125(self):
        state = {"j75d45": {"status": "FOUND", "rule": self._rule([5, 25])}}
        self.assertFalse(focus_j.check_125(state))
        self.assertIn("consistency", state["j75d45"])

    def test_no_rule(self):
        self.assertIsNone(focus_j.check_125({"j75d45": {"status": "UNKNOWN"}}))
        self.assertIsNone(focus_j.check_125({}))


if __name__ == "__main__":
    unittest.main()
