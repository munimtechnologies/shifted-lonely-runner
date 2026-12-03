# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for grow80.py (standard library only). Every assertion is a fact that holds by
construction or by a one-line argument, never a hope about what a search will find."""
import random
import unittest
from fractions import Fraction as F

import anneal58 as A
import grow80 as G
import verify_cover


def random_gaps(rng, k, maxlen):
    """k disjoint closed intervals in [0, 1], each at most maxlen long."""
    pts = sorted(rng.random() for _ in range(k))
    out = []
    for i, p in enumerate(pts):
        nxt = pts[i + 1] if i + 1 < k else 1.0
        length = min(maxlen, (nxt - p) * 0.9) * rng.random()
        out.append((p, p + length))
    return out


class Trap(unittest.TestCase):
    def test_trap_matches_direct_overlap(self):
        rng = random.Random(1)
        for _ in range(3000):
            R = rng.uniform(0.001, 0.2)
            L = rng.uniform(0.0, 1.0 - 2.0 * R)
            a = rng.uniform(-3.0, 3.0)
            x = rng.uniform(-2.0, 2.0)
            got = G.trap(x, a, L, R)[0]
            want = G.overlap_direct(x + a, L, R)
            self.assertAlmostEqual(got, want, delta=1e-12)

    def test_trap_slope_is_the_right_derivative(self):
        rng = random.Random(2)
        h = 1e-9
        for _ in range(500):
            R = rng.uniform(0.01, 0.2)
            L = rng.uniform(0.0, 1.0 - 2.0 * R)
            a = rng.uniform(-1.0, 1.0)
            x = rng.uniform(0.0, 1.0)
            # stay away from breakpoints so that the one-sided difference is exact up to rounding
            d = (x + a + R + L) % 1.0
            brk = [0.0, min(L, 2 * R), max(L, 2 * R), L + 2 * R, 1.0]
            if min(abs(d - b) for b in brk) < 1e-6:
                continue
            v0, sl = G.trap(x, a, L, R)
            v1, _ = G.trap(x + h, a, L, R)
            self.assertAlmostEqual((v1 - v0) / h, sl, delta=1e-3)


class Sweep(unittest.TestCase):
    def test_sweep_equals_max_over_breakpoints(self):
        # the coverage is piecewise linear in the shift, so its maximum is at a breakpoint
        rng = random.Random(3)
        for _ in range(60):
            gaps = random_gaps(rng, rng.randint(1, 25), 0.004)
            w = rng.randint(1, 60)
            R = rng.uniform(0.002, 0.05)
            r = G.best_shift(w, gaps, R)
            self.assertIsNotNone(r)
            want = max(G.coverage_at(w, x, gaps, R) for x in G.breakpoints(w, gaps, R))
            self.assertAlmostEqual(r[0], want, delta=1e-12)
            self.assertAlmostEqual(r[0], G.coverage_at(w, r[1], gaps, R), delta=1e-15)
            for _ in range(100):
                self.assertLessEqual(G.coverage_at(w, rng.random(), gaps, R), r[0] + 1e-12)
            self.assertLessEqual(r[0], G.gap_measure(gaps) + 1e-12)

    def test_removed_runner_is_recovered(self):
        # the gaps left by removing runner k from a cover are covered by runner k itself
        rng = random.Random(4)
        done = 0
        for _ in range(4):
            v = rng.sample(range(1, 37), 12)
            s = [rng.random() for _ in v]
            R = A.gamma_float(v, s) * (1.0 + 1e-6)
            if 4.0 * R > 1.0:
                continue
            for k in range(12):
                gaps = A.float_gaps(v[:k] + v[k + 1:], s[:k] + s[k + 1:], R)
                if not gaps:
                    continue
                done += 1
                r = G.best_shift(v[k], gaps, R)
                self.assertIsNotNone(r)
                self.assertAlmostEqual(r[0], G.gap_measure(gaps), delta=1e-10)
        self.assertGreater(done, 0)

    def test_too_long_gap_and_no_gaps(self):
        self.assertIsNone(G.best_shift(3, [(0.0, 0.5)], 0.1))
        self.assertIsNone(G.best_shift(3, [], 0.1))

    def test_add_scores_sorted_and_unused(self):
        rng = random.Random(5)
        v = rng.sample(range(1, 31), 10)
        s = [rng.random() for _ in v]
        R = A.gamma_float(v, s) * 0.9
        sc = G.add_scores(v, s, R, 40)
        self.assertTrue(sc)
        for c, w, x in sc:
            self.assertNotIn(w, v)
            self.assertTrue(1 <= w <= 40)
            self.assertTrue(0.0 <= x < 1.0)
        vals = [c for c, _, _ in sc]
        self.assertEqual(vals, sorted(vals, reverse=True))


class Grow(unittest.TestCase):
    def test_grow_one_never_raises_gamma(self):
        # adding a runner cannot raise gamma, and polish and ratchet never raise it either
        rng = random.Random(6)
        import time
        for _ in range(2):
            v = rng.sample(range(1, 31), 10)
            s = [rng.random() for _ in v]
            g = A.gamma_float(v, s)
            m_base = 1.0 / g - 11
            sc = G.add_scores(v, s, g * 0.95, 40)
            c, w, x = sc[0]
            info, (v4, s4, g4) = G.grow_one(v, s, w, x, 40, time.time() + 20, polish_rounds=3,
                                            ratchet_seconds=3.0)
            self.assertLessEqual(g4, g * (1 + 1e-12))
            self.assertGreaterEqual(info["m_rat"], m_base - 1.0 - 1e-9)
            self.assertGreaterEqual(info["m_rat"], info["m_pol"] - 1e-9)
            self.assertEqual(len(set(v4)), 11)
            self.assertTrue(max(v4) <= 40 and min(v4) >= 1)

    def test_exact_cover_refuses_a_non_cover(self):
        # speeds 1 and 2 never cover at radius 1/3: runner 1 leaves a closed piece of length 1/3,
        # and runner 2's two open arcs of length 1/3 are 1/6 apart, so neither one arc nor both
        # can contain it
        self.assertIsNone(G.exact_cover([1, 2], [0.0, 0.0], 0.1))
        self.assertIsNone(G.exact_cover([2, 2], [0.0, 0.5], 0.1))

    def test_load79_is_the_certificate(self):
        v, sf = G.load79()
        self.assertEqual(len(v), 79)
        self.assertEqual(len(set(v)), 79)
        self.assertIsNone(verify_cover.first_gap(v, sf, F(1, 80)))

    def test_pairs_line(self):
        line = G.pairs_line([2, 3], [F(0), F(1, 4)])
        self.assertEqual(line, "2:0;3:25000000")


if __name__ == "__main__":
    unittest.main()
