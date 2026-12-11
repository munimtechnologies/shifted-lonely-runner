# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for check65.py, each on a fact worked out by hand.

- Two runners of speed 1 with shifts 0 and 1/2 at radius 1/3: runner 1 is close on (-1/3, 1/3)
  and (2/3, 4/3), runner 2 on (1/6, 5/6); together they cover [0, 1].
- The same at radius 1/4: (-1/4, 1/4), (1/4, 3/4), (3/4, 5/4); t = 1/4 is in none (open ends).
- Speeds 1..m with zero shifts at radius 1/(m + 1): ||v/(m + 1)|| >= 1/(m + 1) for every v in
  1..m, so t = 1/(m + 1) is uncovered, and every t in [0, 1/(m + 1)) is covered by speed 1.
- One runner can never cover the circle with radius < 1/2 (its arcs have total length 2r < 1).
- Margin bisection on the two-runner cover: it covers exactly when r > 1/4, i.e. for
  1/(n + 1 + e) > 1/4 with n = 2, i.e. e < 1, so e_lo approaches 1 from below and e_hi = 1 is
  the first failing value (at e = 1 the radius is exactly 1/4).
"""
import json
import os
import tempfile
import unittest
from fractions import Fraction as F

import check65 as K

HERE = os.path.dirname(os.path.abspath(__file__))


class TestCheck65(unittest.TestCase):
    def test_two_runner_cover(self):
        self.assertIsNone(K.first_uncovered([1, 1], [F(0), F(1, 2)], F(1, 3)))

    def test_two_runner_gap(self):
        self.assertEqual(K.first_uncovered([1, 1], [F(0), F(1, 2)], F(1, 4)), F(1, 4))

    def test_one_runner_never_covers(self):
        self.assertIsNotNone(K.first_uncovered([1], [F(0)], F(49, 100)))

    def test_speeds_one_to_m(self):
        for m in (3, 10, 65):
            self.assertEqual(K.first_uncovered(list(range(1, m + 1)), [F(0)] * m, F(1, m + 1)),
                             F(1, m + 1))

    def test_margin_bisection(self):
        g = K.margin([1, 1], [F(0), F(1, 2)], 2, steps=10)
        self.assertEqual(F(g["e_hi"]), 1)
        self.assertEqual(F(g["e_lo"]), 1 - F(1, 2 ** 10))
        self.assertEqual(F(g["gap_at_e_hi"]), F(1, 4))

    def test_check_flags(self):
        rec = K.check("t", 2, F(1, 3), [1, 1], [F(0), F(1, 2)], with_margin=False)
        self.assertTrue(rec["covers"])
        self.assertFalse(rec["distinct_ok"])
        self.assertFalse(rec["counterexample"])

    def test_load_both_formats(self):
        n, R, v, s = K.load_runners({"cert": {"n": 2, "R": "1/3", "runners": [[1, "0"], [2, "3/8"]]}})
        self.assertEqual((n, R, v, s), (2, F(1, 3), [1, 2], [F(0), F(3, 8)]))
        n, R, v, s = K.load_runners({"n": 2, "speeds": [1, 2], "shift_num": [0, 3], "shift_den": 8})
        self.assertEqual((n, R, v, s), (2, None, [1, 2], [F(0), F(3, 8)]))

    def test_compare(self):
        a = {"n": 2, "R": "1/3", "runners": [[1, "0"], [2, "3/8"]]}
        b = {"cert": {"n": 2, "R": "1/3", "runners": [[1, "0/5"], [2, "6/16"]]}}
        self.assertTrue(K.compare(a, b)["same"])
        c = {"n": 2, "R": "1/3", "runners": [[2, "3/8"], [1, "0"]]}
        self.assertFalse(K.compare(a, c)["same"])

    def test_cover_file_shape(self):
        n, R, v, s = K.load_runners(json.load(open(os.path.join(HERE, "cover_n065.json"), encoding="utf-8")))
        self.assertEqual(n, 65)
        self.assertEqual(R, F(1, 66))
        self.assertEqual(len(v), 65)
        self.assertEqual(len(set(v)), 65)
        # Ma's family V_65 with its top speed 132 replaced by 396
        fam = sorted([w for w in range(2, 133, 2) if w not in (8, 32, 96, 132)] + [3, 9, 396])
        self.assertEqual(sorted(v), fam)
        self.assertTrue(all(0 <= x < 1 for x in s))

    def test_main_writes_json(self):
        with tempfile.TemporaryDirectory(prefix="mv2-check65-test-") as d:
            cert = os.path.join(d, "c.json")
            with open(cert, "w", encoding="utf-8") as fh:
                json.dump({"n": 2, "R": "1/3", "runners": [[1, "0"], [2, "1/2"]]}, fh)
            K.main([cert, "--ctl", os.path.join(d, "none"), "--out", d])
            with open(os.path.join(d, "check65.json"), encoding="utf-8") as fh:
                res = json.load(fh)
            self.assertEqual(res["main"]["n"], 2)
            self.assertTrue(res["negative_control"]["ok"])


if __name__ == "__main__":
    unittest.main()
