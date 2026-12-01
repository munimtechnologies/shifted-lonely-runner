# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Checks of the route-19y helpers on the published 79-runner certificate."""
import unittest
from fractions import Fraction as F

import probe_y_lib as y


class TestGrid(unittest.TestCase):
    def test_cert_on_grid(self):
        rs = y.cert79()
        self.assertEqual(len(rs), 79)
        self.assertEqual(len(set(v for v, _ in rs)), 79)
        self.assertEqual(dict(rs)[5], 83 * y.K // 324)
        self.assertEqual(dict(rs)[160], y.K // 81)

    def test_exact_cover(self):
        rs = y.cert79()
        self.assertIsNone(y.exact_first_gap(rs, F(1, 80)))
        self.assertIsNotNone(y.exact_first_gap(rs, F(1, 81)))

    def test_pool(self):
        p = y.speed_pool(78)
        self.assertIn(315, p)       # 3^2 * 5 * 7 <= 4 * 79
        self.assertNotIn(316, p)    # 4 * 79 is neither <= 160 nor 7-smooth
        self.assertIn(160, p)
        self.assertNotIn(0, p)


@unittest.skipIf(y.np is None, "numpy missing")
class TestFloat(unittest.TestCase):
    def test_float_gaps(self):
        rs = y.cert79()
        self.assertEqual(y.float_gaps(rs, 1.0 / 80)[0], 0)
        self.assertGreater(y.float_gaps(rs, 1.0 / 81)[0], 0)


if __name__ == "__main__":
    unittest.main()
