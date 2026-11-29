# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for focus_h.py (route 19h2, PREREG_rules_ac.md). No solver is run.

They check the menu identities the route rests on: at N = 60 and 90 (copy factor m = 5) route
19j's copy menus j(9), j(27), j(45), j(81) have exactly the touchable and added speeds of route
19g's g(45), g(135) and route 19h's h(225), h(405); at N = 75 (m = 25) j(27) and j(81) lie inside
h(2025), j(9) inside h(225), and j(45) holds 125, which no tested menu there has. The copy menu
is rebuilt here from its definition (PREREG_rules_y.md), independently of top_j.py."""
import unittest

import focus_h
import top_g as tg
import top_h as th
import top_o as to


def divisors(D):
    return [a for a in range(1, D + 1) if D % a == 0]


def m_of(N):
    m = N
    for p in (2, 3):
        while m % p == 0:
            m //= p
    return m


def copy_touch(N):
    """m 2^a 3^b <= 2N with a >= 2, plus 2N."""
    m = m_of(N)
    out = {2 * N}
    for a in range(2, 12):
        for b in range(0, 8):
            v = m * 2 ** a * 3 ** b
            if v <= 2 * N:
                out.add(v)
    return out


def copy_added(N, D):
    m = m_of(N)
    return sorted({a for a in divisors(D) + [m * d for d in divisors(D)] if a <= 2 * N + 1})


class FocusOrder(unittest.TestCase):
    def test_focus(self):
        order = focus_h.focus()
        self.assertEqual(order, ["h60d405", "h90d405", "h75d2025"])
        self.assertIs(th.ORDER, order)
        for t in order:
            self.assertIn(t, th.TIERS)
            self.assertNotIn(t, th.SANITY_H)
        self.assertEqual(th.TIERS["h60d405"], (60, 1, tg.P5, 405))
        self.assertEqual(th.TIERS["h90d405"], (90, 1, tg.P5, 405))
        self.assertEqual(th.TIERS["h75d2025"], (75, 1, tg.P5, 2025))


class MenuIdentities(unittest.TestCase):
    def test_factor_five_bases(self):
        for N in (60, 90):
            self.assertEqual(m_of(N), 5)
            touch = set(to.pools_o(N, tg.P5)[0])
            self.assertTrue(copy_touch(N) <= touch, N)
            self.assertEqual(sorted(th.added_set(N, 405)), copy_added(N, 81))
            self.assertEqual(sorted(th.added_set(N, 225)), copy_added(N, 45))
            self.assertEqual(sorted(tg.menu_g(N, 135, tg.P5)[2]), copy_added(N, 27))
            self.assertEqual(sorted(tg.menu_g(N, 45, tg.P5)[2]), copy_added(N, 9))

    def test_hand_values(self):
        self.assertEqual(copy_added(60, 81), [1, 3, 5, 9, 15, 27, 45, 81])
        self.assertEqual(copy_added(90, 81), [1, 3, 5, 9, 15, 27, 45, 81, 135])
        self.assertEqual(sorted(copy_touch(60)), [20, 40, 60, 80, 120])
        self.assertEqual(sorted(copy_touch(90)), [20, 40, 60, 80, 120, 160, 180])
        self.assertEqual(sorted(copy_touch(75)), [100, 150])

    def test_base_75(self):
        self.assertEqual(m_of(75), 25)
        touch = set(to.pools_o(75, tg.P5)[0])
        self.assertTrue(copy_touch(75) <= touch)
        h2025 = th.added_set(75, 2025)
        self.assertTrue(set(copy_added(75, 81)) <= h2025)
        self.assertTrue(set(copy_added(75, 27)) <= h2025)
        self.assertTrue(set(copy_added(75, 9)) <= th.added_set(75, 225))
        self.assertIn(125, copy_added(75, 45))
        self.assertNotIn(125, h2025)

    def test_top_j_agrees(self):
        try:
            import top_j as tj
        except ImportError:
            self.skipTest("top_j.py not present")
        for N in (60, 75, 90):
            for D in (81, 45, 27, 9):
                self.assertEqual(tj.added_j(N, D), copy_added(N, D))
            self.assertEqual(set(tj.copy_touch(N)), copy_touch(N))
            touch_j = tj.menu_j(N, 9)[0]
            self.assertEqual(sorted(touch_j), sorted(to.pools_o(N, tg.P5)[0]))


if __name__ == "__main__":
    unittest.main()
