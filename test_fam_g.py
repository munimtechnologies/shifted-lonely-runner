# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for fam_g.py (run after fetch_h.py has fetched the route-24/37 code). Hand facts:
- G_65 = evens 2..132 without {8, 32, 96, 132}, plus {3, 9, 396}: the speeds of cover_n065.json.
- The open sizes after route 37 are 58..62, 67..78, 81, 84..94: 5 + 12 + 1 + 11 = 29 sizes, and
  the four worker groups split them with no size twice.
- For every open size, G_n has n distinct speeds (V_n has n, and 6(n + 1) is above 2(n + 1)).
- G_65 started from the cover's own shifts is the cover itself (its exact margin is 0.321 > 0),
  so its float uncovered measure at 1/66 is 0.
"""
import os
import unittest

import fam_g as FG

HERE = os.path.dirname(os.path.abspath(__file__))
OPEN = list(range(58, 63)) + list(range(67, 79)) + [81] + list(range(84, 95))


class TestRoute39b(unittest.TestCase):
    def test_g65_is_the_cover(self):
        tm = FG.Gd.template(os.path.join(HERE, "cover_n065.json"))
        self.assertEqual(FG.family_g(65), sorted(tm))
        fam = sorted([w for w in range(2, 133, 2) if w not in (8, 32, 96, 132)] + [3, 9, 396])
        self.assertEqual(FG.family_g(65), fam)

    def test_groups_split_the_open_sizes(self):
        flat = [n for g in FG.GROUPS for n in g]
        self.assertEqual(len(OPEN), 29)
        self.assertEqual(sorted(flat), OPEN)

    def test_family_sizes(self):
        for n in OPEN:
            g = FG.family_g(n)
            self.assertIsNotNone(g, n)
            self.assertEqual(len(g), n)
            self.assertEqual(max(g), 6 * (n + 1))

    def test_sanity_measure(self):
        tm = FG.Gd.template(os.path.join(HERE, "cover_n065.json"))
        v, s, extra = FG.start_config_g(65, tm, 1.0 / 66)
        self.assertEqual(extra, [])
        self.assertLessEqual(FG.M.measure(v, s, 1.0 / 66), FG.M.ZERO)

    def test_start_shifts(self):
        tm = FG.Gd.template(os.path.join(HERE, "cover_n065.json"))
        v, s, _ = FG.start_config_g(70, tm, 1.0 / 71)
        sh = dict(zip(v, s))
        self.assertEqual(sh[6 * 71], tm[396])
        self.assertEqual(sh[132], 0.0)
        self.assertEqual(sh[130], tm[130])


if __name__ == "__main__":
    unittest.main()
