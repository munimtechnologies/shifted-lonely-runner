# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for gen_lean_cover.py version 5 (route 19x, PREREG_rules_ak.md). No solver, no Lean.

Hand-checkable cases:
- speeds 1..4 at shift 0 (the classical tight instance): at t = 1/5 the runners sit at 1/5, 2/5,
  3/5, 4/5, so the loneliest moment is exactly 1/5; a closed cover of radius 1/5 exists, one of
  radius 1/6 does not.
- speeds 1, 2 at shift 0: loneliest moment 1/3 at t = 1/3 (positions 1/3 and 2/3).
- one runner, speed 1, shift 1/4: loneliest moment 1/2 at t = 1/4 (position 1/2).
- the 79-runner certificate: gap 82/6561 at t* = 6479/13122 (found by gate probe X1 and again on
  Inspiron on 2026-11-30). By hand: the speed-2 runner (shift 0) is at 2 t* = 6479/6561, which is
  82/6561 from the integer 1.
- cover_n079.json (the first, published 79-runner certificate): shifting time by 1/2 maps it onto
  cert_j80d9.json except the speed-32 runner (odd speeds gain 1/2, even speeds nothing). So at
  t = 6479/13122 + 1/2 = 6520/6561 its runners match cert_j80d9's at t* except speed 32, which
  sits at 32 t + 53/54 = 10255/13122 (mod 1), distance 2867/13122 > 82/6561. Hence its value
  there is exactly 82/6561 and its loneliest moment is at least 82/6561.

Version 5 (--kernel): the kernel text must be the version-4 text with exactly these changes:
each finite-check theorem (chain_ok, runners_nodup, runners_pos, sharp_ok) gets the two
set_option lines in front and `by decide +kernel` instead of `by native_decide`; runners_length
loses its native_decide fallback; the trust-base comment says the kernel alone. test_kernel_*
undo these edits and compare with the version-4 text byte for byte."""
import os
import tempfile
import unittest
from fractions import Fraction as F

import gen_lean_cover as g

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = "E:/MV2-Pursuit/work/20261130T184818Z-open-problems/shifted-lrc"
OLD = "E:/MV2-Pursuit/work/20261130T103416Z-open-problems/shifted-lrc"
CERT = [os.path.join(HERE, "lean", "cert_j80d9.json"), os.path.join(HERE, "cert_j80d9.json"),
        "E:/MV2-Pursuit/work/slr-n1/out/cert_j80d9.json"]
N079 = [os.path.join(HERE, "cover_n079.json"),
        "E:/MV2-Pursuit/work/20261128T063945Z-open-problems/shifted-lrc/cover_n079.json"]
CORE = [os.path.join(HERE, "lean", "SLRCover.lean"), os.path.join(HERE, "SLRCover.lean"),
        OLD + "/lean/SLRCover.lean"]
SHARP = [os.path.join(HERE, "lean", "SLRSharp.lean"), os.path.join(HERE, "SLRSharp.lean"),
         RUN + "/lean/SLRSharp.lean"]
TIGHT4 = [(1, F(0)), (2, F(0)), (3, F(0)), (4, F(0))]
TWO = [(1, F(0)), (2, F(0))]
ONE = [(1, F(1, 4))]
PREFIX = "set_option maxHeartbeats 0 in\nset_option maxRecDepth 1000000 in\n"


def _first(paths):
    return next((p for p in paths if os.path.exists(p)), None)


def undo_kernel(txt):
    """The version-4 text that a version-5 kernel text was made from (see the module doc)."""
    txt = txt.replace(PREFIX, "")
    txt = txt.replace(":= by decide +kernel", ":= by native_decide")
    txt = txt.replace("  first | rfl | decide\n", "  first | rfl | decide | native_decide\n")
    txt = txt.replace("(finite checks by the kernel alone).", "(native_decide adds the compiler).")
    return txt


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

    def test_sharp_check_by_hand(self):
        # t = 1/5: positions 1/5, 2/5, 3/5, 4/5, all at least 1/5 from an integer, not 1/4
        self.assertTrue(g.sharp_check(TIGHT4, F(1, 5), F(1, 5)))
        self.assertFalse(g.sharp_check(TIGHT4, F(1, 5), F(1, 4)))
        # one runner at shift 1/4, time 1/4: position 1/2
        self.assertTrue(g.sharp_check(ONE, F(1, 4), F(1, 2)))
        # time 0: position 1/4, only 1/4 from 0
        self.assertFalse(g.sharp_check(ONE, F(0), F(1, 3)))

    def test_load_cert_runners_form(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "r.json")
        with open(p, "w", encoding="utf-8") as f:
            f.write('{"runners": [[2, "0"], [3, "1/4"], [5, "83/324"]]}')
        n, rs = g.load_cert(p)
        self.assertEqual(n, 3)
        self.assertEqual(rs, [(2, F(0)), (3, F(1, 4)), (5, F(83, 324))])

    def test_lean_text_shape(self):
        chain, _ = g.greedy_chain(TIGHT4, F(1, 5))
        txt = g.lean_text(TIGHT4, F(1, 5), chain, "T4", 4, "import Mathlib\n")
        self.assertTrue(txt.startswith("import Mathlib"))
        self.assertEqual(txt.count("by native_decide"), 3)
        self.assertNotIn("decide +kernel", txt)
        self.assertNotIn("set_option maxHeartbeats", txt)
        segs = [ln for ln in txt.split("\n") if ln.startswith("  ⟨")]
        self.assertEqual(len(segs), len(chain))
        self.assertIn("(1/5 : ℚ)", txt)
        self.assertIn("theorem delta_lt", txt)
        self.assertIn("theorem not_shifted_lonely", txt)
        self.assertIn("end T4", txt)
        self.assertIn("#print axioms T4.not_shifted_lonely", txt)
        self.assertLess(txt.index("end T4"), txt.index("#print axioms"))

    def test_sharp_text_shape(self):
        txt = g.sharp_text("T4", F(1, 5), F(1, 5), "namespace SLRSharp\nend SLRSharp\n")
        self.assertIn("namespace SLRSharp", txt)
        self.assertIn("open SLRSharp", txt)
        self.assertIn("theorem sharp_ok : sharpOk runners (1/5 : ℚ) (1/5 : ℚ) = true := by "
                      "native_decide", txt)
        self.assertIn("theorem attained", txt)
        self.assertIn("theorem exact_gap", txt)
        self.assertIn("⟨cover, ⟨(((1/5 : ℚ) : ℚ) : ℝ), attained⟩⟩", txt)
        self.assertIn("#print axioms T4.exact_gap", txt)
        self.assertLess(txt.index("namespace SLRSharp"), txt.index("namespace T4"))
        self.assertLess(txt.index("end T4"), txt.index("#print axioms T4.exact_gap"))
        self.assertNotIn("sorry", txt)

    def test_kernel_lean_text(self):
        chain, _ = g.greedy_chain(TIGHT4, F(1, 5))
        v4 = g.lean_text(TIGHT4, F(1, 5), chain, "T4", 4, "import Mathlib\n")
        k = g.lean_text(TIGHT4, F(1, 5), chain, "T4", 4, "import Mathlib\n", kernel=True)
        self.assertNotIn("native_decide", k)
        self.assertEqual(k.count("by decide +kernel"), 3)
        self.assertEqual(k.count(PREFIX), 3)
        for thm in ("theorem chain_ok", "theorem runners_nodup", "theorem runners_pos"):
            i = k.index(thm)
            self.assertTrue(k[:i].endswith(PREFIX), thm)
            line = k[i:k.index("\n", i)]
            self.assertTrue(line.endswith(":= by decide +kernel"), line)
        self.assertIn("theorem runners_length : runners.length = 4 := by\n  first | rfl | decide\n",
                      k)
        self.assertIn("#print axioms T4.not_shifted_lonely", k)
        self.assertEqual(undo_kernel(k), v4)

    def test_kernel_sharp_text(self):
        core = "namespace SLRSharp\nend SLRSharp\n"
        v4 = g.sharp_text("T4", F(1, 5), F(1, 5), core)
        k = g.sharp_text("T4", F(1, 5), F(1, 5), core, kernel=True)
        self.assertIn(PREFIX + "theorem sharp_ok : sharpOk runners (1/5 : ℚ) (1/5 : ℚ) = true "
                      ":= by decide +kernel", k)
        self.assertNotIn("native_decide", k)
        self.assertEqual(undo_kernel(k), v4)

    def test_build_refuses_delta_not_below_bound(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "c.json")
        with open(p, "w", encoding="utf-8") as f:
            f.write('{"speeds": [1, 2, 3, 4], "shifts": ["0", "0", "0", "0"]}')
        rep = g.build(p, None, "T4", os.path.join(d, "o.lean"), samples=200, kernel=True)
        self.assertTrue(rep["covered"])
        self.assertEqual(rep["gap"], "1/5")
        self.assertFalse(rep["delta_below_bound"])   # 1/5 is not below 1/(4+1)
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["version"], 5)
        self.assertTrue(rep["kernel"])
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
        self.assertNotIn("native_decide", txt)
        self.assertNotIn(PREFIX, txt)
        body = txt[txt.index("import Mathlib"):]
        self.assertNotIn("le_of_not_lt", body)
        self.assertIn("not_lt.mp htc", body)

    def test_sharp_core_file_shape(self):
        sc = _first(SHARP)
        if not sc:
            self.skipTest("lean/SLRSharp.lean not found")
        with open(sc, encoding="utf-8") as f:
            txt = f.read()
        self.assertNotIn("import", txt)       # appended after a file that imports Mathlib
        for name in ("def sharpOk", "theorem far_of_floor", "theorem sharp_sound"):
            self.assertEqual(txt.count(name), 1, name)
        self.assertEqual(txt.count("namespace SLRSharp"), 1)
        self.assertEqual(txt.count("end SLRSharp"), 1)
        self.assertNotIn("sorry", txt)
        self.assertNotIn("by native_decide", txt)
        self.assertNotIn(":= by decide +kernel", txt)
        body = txt[txt.index("namespace SLRSharp"):]
        self.assertNotIn("le_or_lt", body)    # the name Lean rejected in tail version 1
        self.assertIn("by_cases hk : k ≤ ⌊x⌋", body)


class Cert79(unittest.TestCase):
    def test_cert79_exact_gap_cover_and_sharp_part(self):
        p = _first(CERT)
        core = _first(CORE)
        sc = _first(SHARP)
        if not p or not core or not sc:
            self.skipTest("certificate, lean/SLRCover.lean or lean/SLRSharp.lean not found")
        d = tempfile.mkdtemp()
        out = os.path.join(d, "SLR79.lean")
        rep = g.build(p, None, "SLR79", out, core_path=core, samples=1000, sharp_core=sc)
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
        self.assertTrue(rep["sharp"], rep)
        self.assertFalse(rep["kernel"])
        self.assertEqual(rep["native_decide_uses"], 4)
        self.assertEqual(rep["kernel_decide_uses"], 0)
        with open(out, encoding="utf-8") as f:
            txt = f.read()
        # part 1 is the version-3 text, unchanged, at the start of the file
        n, rs = g.load_cert(p)
        chain, _ = g.greedy_chain(rs, gap)
        with open(core, encoding="utf-8") as f:
            part1 = g.lean_text(rs, gap, chain, "SLR79", n, f.read())
        self.assertTrue(txt.startswith(part1))
        self.assertEqual(rep["part1_chars"], len(part1))
        self.assertIn("(82/6561 : ℚ)", txt)
        self.assertIn("#print axioms SLR79.not_shifted_lonely", txt)
        self.assertIn("theorem sharp_ok : sharpOk runners (6479/13122 : ℚ) (82/6561 : ℚ) = true",
                      txt)
        self.assertIn("#print axioms SLR79.exact_gap", txt)
        self.assertNotIn("sorry", txt)

    def test_cert79_hand_point(self):
        p = _first(CERT)
        if not p:
            self.skipTest("certificate not found")
        n, rs = g.load_cert(p)
        t = F(6479, 13122)
        self.assertEqual(g.dist(2 * t), F(82, 6561))      # the speed-2 runner, by hand
        self.assertEqual(g.fvalue(rs, t), F(82, 6561))
        self.assertTrue(g.sharp_check(rs, t, F(82, 6561)))
        self.assertFalse(g.sharp_check(rs, t, F(83, 6561)))


class CoverN079(unittest.TestCase):
    def test_n079_hand_point(self):
        p = _first(N079)
        if not p:
            self.skipTest("cover_n079.json not found")
        n, rs = g.load_cert(p)
        self.assertEqual(n, 79)
        self.assertEqual(len(set(v for v, _ in rs)), 79)
        t = F(6520, 6561)
        self.assertEqual(t, F(6479, 13122) + F(1, 2))
        self.assertEqual(dict(rs)[32], F(53, 54))
        self.assertEqual(g.dist(32 * t + F(53, 54)), F(2867, 13122))
        self.assertEqual(g.fvalue(rs, t), F(82, 6561))

    def test_n079_kernel_file(self):
        """The file the kernel-only Lean run checks (PREREG_rules_ak.md, K-G1): cover_n079.json,
        exact gap, sharpness part, every finite check by decide +kernel, and otherwise the
        version-4 text byte for byte."""
        p = _first(N079)
        core = _first(CORE)
        sc = _first(SHARP)
        if not p or not core or not sc:
            self.skipTest("cover_n079.json, lean/SLRCover.lean or lean/SLRSharp.lean not found")
        d = tempfile.mkdtemp()
        out = os.path.join(d, "SLR79K.lean")
        rep = g.build(p, None, "SLR79K", out, core_path=core, samples=1000, sharp_core=sc,
                      kernel=True)
        self.assertEqual(rep["n"], 79)
        self.assertTrue(rep["gap_exact"], rep)
        gap = F(rep["gap"])
        self.assertGreaterEqual(gap, F(82, 6561), rep)
        self.assertLess(gap, F(1, 80), rep)
        self.assertTrue(rep["ok"], rep)
        self.assertTrue(rep["sharp"], rep)
        self.assertTrue(rep["kernel"])
        self.assertEqual(rep["native_decide_uses"], 0, rep)
        self.assertEqual(rep["kernel_decide_uses"], 4, rep)
        with open(out, encoding="utf-8") as f:
            k = f.read()
        n, rs = g.load_cert(p)
        chain, _ = g.greedy_chain(rs, gap)
        with open(core, encoding="utf-8") as f:
            v4 = g.lean_text(rs, gap, chain, "SLR79K", n, f.read())
        with open(sc, encoding="utf-8") as f:
            v4 += g.sharp_text("SLR79K", F(rep["t_star"]), gap, f.read())
        self.assertEqual(undo_kernel(k), v4)
        self.assertIn("#print axioms SLR79K.not_shifted_lonely", k)
        self.assertIn("#print axioms SLR79K.exact_gap", k)
        self.assertNotIn("sorry", k)


if __name__ == "__main__":
    unittest.main()
