# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for gadget.py v1 (route 24). Standard library only."""
import os
import random
import time
import unittest

import chain as C
import gadget as Gd
import md80 as M
import verify_cover

HERE = os.path.dirname(os.path.abspath(__file__))


class Speeds(unittest.TestCase):
    def test_known_covers_have_the_shape(self):
        _, v80, _ = C.load_cert(os.path.join(HERE, "cover_n080.json"))
        _, v79, _ = C.load_cert(os.path.join(HERE, "cover_n079.json"))
        self.assertEqual(Gd.gadget_speeds(80), sorted(v80))
        self.assertEqual(Gd.gadget_speeds(79), sorted(v79))

    def test_counts(self):
        for n in range(59, 95):
            v = Gd.gadget_speeds(n)
            self.assertIsNotNone(v, n)
            self.assertEqual(len(v), n)
            self.assertEqual(len(set(v)), n)
            self.assertLessEqual(max(v), 2 * n + 2)  # n = 59: 120 = 2n + 2 is in D
            self.assertTrue(set(Gd.A80) <= set(v))
            self.assertFalse(set(Gd.D80) & set(v))
        self.assertIsNone(Gd.gadget_speeds(58))  # 120 is not among the evens up to 118

    def test_order(self):
        self.assertEqual(sorted(Gd.ORDER), sorted(Gd.OPEN))
        self.assertEqual(len(Gd.ORDER), 34)
        self.assertEqual(Gd.ORDER[:2], (81, 78))
        for n in (63, 79, 80):
            self.assertNotIn(n, Gd.ORDER)


class Start(unittest.TestCase):
    def test_start_80_is_the_cover(self):
        tmpl = Gd.template()
        R = 1.0 / 81.02
        v, s, extra = Gd.start_config(80, tmpl, R)
        self.assertEqual(extra, [])
        _, v80, sf = C.load_cert(os.path.join(HERE, "cover_n080.json"))
        self.assertEqual(sorted(v), sorted(v80))
        want = {w: float(x) % 1.0 for w, x in zip(v80, sf)}
        for w, x in zip(v, s):
            self.assertEqual(x, want[w])
        # the 80 covers exactly at 1/81.44 > ... so at the larger radius 1/81.02 nothing is left
        self.assertLessEqual(M.measure(v, s, R), M.ZERO)

    def test_start_58_trims_one(self):
        tmpl = Gd.template()
        v, s, extra = Gd.start_config(58, tmpl, 1.0 / 59.02)
        self.assertEqual(len(v), 58)
        self.assertEqual(len(set(v)), 58)
        self.assertEqual(len(s), 58)
        self.assertEqual(len(extra), 1)
        self.assertNotIn(extra[0], v)

    def test_start_far_sizes(self):
        tmpl = Gd.template()
        for n in (59, 94):
            v, s, extra = Gd.start_config(n, tmpl, 1.0 / (n + 1.02))
            self.assertEqual(extra, [])
            self.assertEqual(sorted(v), Gd.gadget_speeds(n))
            self.assertTrue(all(0.0 <= x < 1.0 for x in s))


class Scan(unittest.TestCase):
    def test_scan_80_finishes_exactly(self):
        tmpl = Gd.template()
        v, s, U, rec = Gd.scan_size(80, tmpl, 0.02, time.time() + 30, random.Random(1))
        self.assertLessEqual(U, M.ZERO)
        self.assertEqual(rec["changed"], [])
        fin = M.finish(v, s, "test")
        self.assertIsNotNone(fin)
        self.assertEqual(fin["n"], 80)
        self.assertTrue(verify_cover.check_certificate(fin["cert"])["counterexample"])

    def test_scan_never_grows_measure(self):
        tmpl = Gd.template()
        n = 81
        v, s, U, rec = Gd.scan_size(n, tmpl, 0.02, time.time() + 4, random.Random(2))
        self.assertLessEqual(rec["Ud"], rec["U0"] + 1e-12)
        self.assertLessEqual(U, rec["Ud"] + 1e-12)
        self.assertEqual(len(v), n)
        self.assertEqual(len(set(v)), n)


if __name__ == "__main__":
    unittest.main()
