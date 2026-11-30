# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for gen_lean_cover.py version 3 (route 19x, PREREG_rules_ai.md). No solver, no Lean.

Hand-checkable cases:
- speeds 1..4 at shift 0 (the classical tight instance): at t = 1/5 the runners sit at 1/5, 2/5,
  3/5, 4/5, so the loneliest moment is exactly 1/5; a closed cover of radius 1/5 exists, one of
  radius 1/6 does not.
- speeds 1, 2 at shift 0: loneliest moment 1/3 at t = 1/3 (positions 1/3 and 2/3).
- one runner, speed 1, shift 1/4: loneliest moment 1/2 at t = 1/4 (position 1/2).
- the 79-runner certificate: gap 82/6561 at t* = 6479/13122 (found by gate probe X1 and again on
  Inspiron on 2026-11-30). By hand: the speed-2 runner (shift 0) is at 2 t* = 6479/6561, which is
  82/6561 from the integer 1."""
import os
import tempfile
import unittest
from fractions import Fraction as F

import gen_lean_cover as g

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = "E:/MV2-Pursuit/work/20261130T103416Z-open-problems/shifted-lrc"
CERT = [os.path.join(HERE, "lean", "cert_j80d9.json"), os.path.join(HERE, "cert_j80d9.json"),
        "E:/MV2-Pursuit/work/slr-n1/out/cert_j80d9.json"]
CORE = [os.path.join(HERE, "lean", "SLRCover.lean"), os.path.join(HERE, "SLRCover.lean"),
        RUN + "/lean/SLRCover.lean"]
TIGHT4 = [(1, F(0)), (2, F(0)), (3, F(0)), (4, F(0))]
TWO = [(1, F(0)), (2, F(0))]
ONE = [(1, F(1, 4))]


def _first(paths):
    return next((p for p in paths if os.path.exists(p)), None)


class Small(unittest.TestCase):
    def test_tight_covers_at_one_fifth(self):
        chain, hole = g.greedy_chain(TIGHT4, F(1, 5))
        self.assertIsNone(hole)
        self.assertTrue(g.check_chain(TIGHT4, F(1, 5), chain))

    def test_tight_fails_below_one_fifth(self):
        chain, hole = g.greedy_chain(TIGHT4, F(1, 6))
        self.assertIsNone(chain)
        self.assertTrue(F(0) <= hole < 1)

    def test_single_runner_window(self):
        # speed 2, shift 0, delta 1/10: windows [-1/20, 1/20], [9/20, 11/20], [19/20, 21/20]
        w = [(a, b, k) for a, b, _v, _s, k in g.windows([(2, F(0))], F(1, 10))]
        self.assertIn((F(-1, 20), F(1, 20), 0), w)
        self.assertIn((F(9, 20), F(11, 20), 1), w)
        self.assertIn((F(19, 20), F(21, 20), 2), w)
        self.assertEqual(len(w), 3)

    def test_check_rejects_wrong_integer(self):
        chain, _ = g.greedy_chain(TIGHT4, F(1, 5))
        a, b, v, s, k = chain[0]
        bad = [(a, b, v, s, k + 1)] + chain[1:]
        self.assertFalse(g.check_chain(TIGHT4, F(1, 5), bad))

    def test_check_rejects_gap(self):
        chain, _ = g.greedy_chain(TIGHT4, F(1, 5))
        self.assertFalse(g.check_chain(TIGHT4, F(1, 5), chain[:-1]))

    def test_sampled_gap_tight(self):
        self.assertLessEqual(g.sampled_gap(TIGHT4, 500), F(1, 5))

    def test_dist(self):
        self.assertEqual(g.dist(F(7, 4)), F(1, 4))
        self.assertEqual(g.dist(F(-1, 3)), F(1, 3))

    def test_denominator_bound(self):
        self.assertEqual(g.denominator_bound(TIGHT4), 8)            # L = 1, vmax = 4
        self.assertEqual(g.denominator_bound(ONE), 8)               # L = 4, vmax = 1
        self.assertEqual(g.denominator_bound([(3, F(1, 6)), (5, F(1, 4))]), 120)  # L = 12

    def test_exact_gap_tight4(self):
        ex = g.exact_gap(TIGHT4, hi=F(1, 5))
        self.assertTrue(ex["exact"], ex)
        self.assertEqual(ex["gap"], F(1, 5))
        self.assertIn(ex["t_star"], (F(1, 5), F(4, 5)))
        self.assertEqual(g.fvalue(TIGHT4, ex["t_star"]), F(1, 5))

    def test_exact_gap_two(self):
        ex = g.exact_gap(TWO)
        self.assertTrue(ex["exact"], ex)
        self.assertEqual(ex["gap"], F(1, 3))
        self.assertIn(ex["t_star"], (F(1, 3), F(2, 3)))

    def test_exact_gap_one_shifted(self):
        ex = g.exact_gap(ONE)
        self.assertTrue(ex["exact"], ex)
        self.assertEqual(ex["gap"], F(1, 2))
        self.assertEqual(ex["t_star"], F(1, 4))

    def test_lean_text_shape(self):
        chain, _ = g.greedy_chain(TIGHT4, F(1, 5))
        txt = g.lean_text(TIGHT4, F(1, 5), chain, "T4", 4, "import Mathlib\n")
        self.assertTrue(txt.startswith("import Mathlib"))
        self.assertIn("native_decide", txt)
        segs = [ln for ln in txt.split("\n") if ln.startswith("  ⟨")]
        self.assertEqual(len(segs), len(chain))
        self.assertIn("(1/5 : ℚ)", txt)
        self.assertIn("theorem delta_lt", txt)
        self.assertIn("theorem not_shifted_lonely", txt)
        self.assertIn("end T4", txt)
        self.assertIn("#print axioms T4.not_shifted_lonely", txt)
        self.assertLess(txt.index("end T4"), txt.index("#print axioms"))

    def test_build_refuses_delta_not_below_bound(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "c.json")
        with open(p, "w", encoding="utf-8") as f:
            f.write('{"speeds": [1, 2, 3, 4], "shifts": ["0", "0", "0", "0"]}')
        rep = g.build(p, None, "T4", os.path.join(d, "o.lean"), samples=200)
        self.assertTrue(rep["covered"])
        self.assertEqual(rep["gap"], "1/5")
        self.assertFalse(rep["delta_below_bound"])   # 1/5 is not below 1/(4+1)
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["version"], 3)
        self.assertFalse(os.path.exists(os.path.join(d, "o.lean")))

    def test_core_file_shape(self):
        core = _first(CORE)
        if not core:
            self.skipTest("lean/SLRCover.lean not found")
        with open(core, encoding="utf-8") as f:
            txt = f.read()
        self.assertIn("import Mathlib", txt)
        for name in ("def segOk", "def chainOk", "def Covered", "theorem seg_sound",
                     "theorem chain_sound", "theorem covered_shift", "theorem covered_all"):
            self.assertIn(name, txt)
        self.assertEqual(txt.count("namespace SLRCover"), 1)
        self.assertEqual(txt.count("end SLRCover"), 1)
        self.assertNotIn("sorry", txt)
        # version 3: the name Lean rejected in version 2 is gone from the proof (it may appear in
        # the header comment, which explains the fix, but never after the import line)
        body = txt[txt.index("import Mathlib"):]
        self.assertNotIn("le_of_not_lt", body)
        self.assertIn("not_lt.mp htc", body)
        self.assertLess(body.index("set_option linter.unusedTactic false"),
                        body.index("namespace SLRCover"))


class Cert79(unittest.TestCase):
    def test_cert79_exact_gap_and_cover(self):
        p = _first(CERT)
        core = _first(CORE)
        if not p or not core:
            self.skipTest("certificate or lean/SLRCover.lean not found")
        d = tempfile.mkdtemp()
        out = os.path.join(d, "SLR79.lean")
        rep = g.build(p, None, "SLR79", out, core_path=core, samples=3000)
        self.assertEqual(rep["n"], 79)
        self.assertTrue(rep["distinct"])
        self.assertTrue(rep["gap_exact"], rep)
        gap = F(rep["gap"])
        self.assertEqual(gap, F(82, 6561), rep)
        self.assertEqual(F(rep["t_star"]), F(6479, 13122), rep)
        self.assertEqual(F(1, 80) - gap, F(1, 524880))
        self.assertTrue(rep["covered"], rep)
        self.assertTrue(rep["chain_check"], rep)
        self.assertTrue(rep["sampled_ok"], rep)
        self.assertTrue(rep["ok"], rep)
        self.assertTrue(os.path.exists(out))
        with open(out, encoding="utf-8") as f:
            txt = f.read()
        self.assertIn("(82/6561 : ℚ)", txt)
        self.assertIn("#print axioms SLR79.not_shifted_lonely", txt)
        self.assertNotIn("sorry", txt)

    def test_cert79_hand_point(self):
        p = _first(CERT)
        if not p:
            self.skipTest("certificate not found")
        n, rs = g.load_cert(p)
        t = F(6479, 13122)
        self.assertEqual(g.dist(2 * t), F(82, 6561))      # the speed-2 runner, by hand
        self.assertEqual(g.fvalue(rs, t), F(82, 6561))
        # run 81's hand candidate is a local maximum below the true one
        self.assertLess(F(160, 12879), F(82, 6561))


if __name__ == "__main__":
    unittest.main()
