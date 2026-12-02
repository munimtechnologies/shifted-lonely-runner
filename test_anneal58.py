# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for anneal58.py v3 (standard library only, about two minutes).

v2: the v1 tests asked for a cover of speeds 1..5 at radius 1/6, which the gate showed does not
come out of the search; that premise came from a misread table (RESULTS_rules_au.md). The small
covers now come from a 7-runner search with free speeds up to 21, which the gate solved in under a
second (probe Z7, S3). New tests cover the chain LP.
v3: tests for the ratchet and the exact margin check (PREREG_rules_aw.md)."""
import json
import os
import random
import time
import unittest
from fractions import Fraction as F

import anneal58 as A
import verify_cover

HERE = os.path.dirname(os.path.abspath(__file__))
_CACHE = {}


def brute_gamma(v, s, steps=200000):
    return max(min(A.dist(vi * k / steps + si) for vi, si in zip(v, s)) for k in range(steps))


def seven_cover():
    if "c7" not in _CACHE:
        _CACHE["c7"] = A.small_cover(None, 7, 21, 60, 7)[0]
    return _CACHE["c7"]


def lists(cert):
    return [int(a) for a, _ in cert["runners"]], [float(F(b)) for _, b in cert["runners"]]


def cert79_exact():
    p = os.path.join(HERE, "cover_n079.json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        c = json.load(f)
    return [int(a) for a, _ in c["runners"]], [F(b) for _, b in c["runners"]]


class Basics(unittest.TestCase):
    def test_arc_ranges_match_definition(self):
        rng = random.Random(1)
        M = 997
        for _ in range(20):
            v = rng.randint(1, 30)
            s = rng.random()
            r = rng.uniform(0.01, 0.2)
            got = set()
            for lo, hi in A.arc_ranges(v, s, r, M):
                got.update(range(lo, hi))
            want = {k for k in range(M) if A.dist(v * k / M + s) < r}
            diff = got ^ want
            for k in diff:
                self.assertAlmostEqual(A.dist(v * k / M + s), r, delta=1e-9)

    def test_shift_profile_counts(self):
        rng = random.Random(2)
        M = 1024
        r = 0.05
        for _ in range(10):
            w = rng.randint(1, 40)
            pts = rng.sample(range(M), 60)
            for x0, x1, c in A.shift_profile(w, pts, r, M):
                if x1 - x0 < 1e-9:
                    continue
                s = (x0 + x1) / 2
                real = sum(1 for k in pts if A.dist(w * k / M + s) < r)
                self.assertEqual(real, c)

    def test_grid_bookkeeping(self):
        rng = random.Random(3)
        v = rng.sample(range(1, 40), 10)
        s = [rng.random() for _ in v]
        g = A.Grid(4096, 1 / 11.3, v, s)
        A.anneal(g, 5, 4.0, 1.0, rng, 40, 0.3, 8, stop_at_zero=False)
        fresh = A.Grid(4096, 1 / 11.3, g.v, g.s)
        self.assertEqual(bytes(g.cnt), bytes(fresh.cnt))
        self.assertEqual(len(set(g.v)), 10)

    def test_gamma_float_brute(self):
        rng = random.Random(4)
        for _ in range(3):
            v = [1, 2, 3, 5]
            s = [rng.random() for _ in v]
            self.assertAlmostEqual(A.gamma_float(v, s), brute_gamma(v, s), delta=1e-4)

    def test_cert79_gamma(self):
        p = os.path.join(HERE, "cover_n079.json")
        if not os.path.isfile(p):
            self.skipTest("cover_n079.json not present")
        with open(p, encoding="utf-8") as f:
            v, s = lists(json.load(f))
        self.assertAlmostEqual(A.gamma_float(v, s), 82 / 6561, delta=1e-9)
        self.assertTrue(A.covers_float(v, s, 1 / 80))
        self.assertFalse(A.covers_float(v, s, 82 / 6561 - 1e-7))

    def test_unshifted_five_not_covered(self):
        self.assertIsNotNone(verify_cover.first_gap([1, 2, 3, 4, 5], [0] * 5, F(1, 6)))
        self.assertFalse(A.covers_float([1, 2, 3, 4, 5], [0.0] * 5, 1 / 6 * (1 - 1e-9)))
        self.assertIsNone(A.exact_cert([1, 2, 3, 4, 5], [0.0] * 5))


class Search(unittest.TestCase):
    def test_seven_runners_and_repair(self):
        cert = seven_cover()
        self.assertIsNotNone(cert, "no n=7 cover")
        self.assertTrue(verify_cover.check_certificate(cert)["counterexample"])
        self.assertLess(cert["gamma_float"], 1 / 8)
        v, s = lists(cert)
        s[2] = (s[2] + 0.37) % 1.0
        if not A.covers_float(v, s, 1 / 8):
            rep = A.try_repair(v, s, 1 / 8 * (1 - 1e-9), 0)
            self.assertIsNotNone(rep)
            i, w, sh, slack = rep
            v[i], s[i] = w, sh
            self.assertTrue(A.covers_float(v, s, 1 / 8))
        self.assertIsNotNone(A.check_and_repair(v, s, 0, "test"))

    def test_feasible_shifts_single_gap(self):
        pieces = A.feasible_shifts(3, [(0.1, 0.12)], 0.05)
        self.assertEqual(len(pieces), 1)
        self.assertAlmostEqual(pieces[0][0], 0.65, delta=1e-12)
        self.assertAlmostEqual(pieces[0][1], 0.69, delta=1e-12)
        self.assertEqual(A.feasible_shifts(3, [(0.1, 0.2)], 0.05), [])

    def test_add_runner_and_centre(self):
        rng = random.Random(9)
        cert = seven_cover()
        self.assertIsNotNone(cert)
        v, s = lists(cert)
        g0 = A.gamma_float(v, s)
        v2, s2, g2 = A.center_polish(v, s, rounds=3)
        self.assertLessEqual(g2, g0 * (1 + 1e-8))
        self.assertAlmostEqual(g2, A.gamma_float(v2, s2), delta=1e-12)
        v3, s3, npts, cov = A.add_runner(v2, s2, 1 / 9.15, 4096, 32, rng)
        self.assertEqual(len(v3), 8)
        self.assertEqual(len(set(v3)), 8)
        self.assertLessEqual(cov, npts)


class Chain(unittest.TestCase):
    def test_chain_constraints_hold_at_current_shifts(self):
        # the chain is read off the current arcs, so the current y = s/v must satisfy every
        # constraint at the chain radius; this checks the K, Q bookkeeping
        rng = random.Random(11)
        for _ in range(8):
            v = rng.sample(range(1, 30), 9)
            s = [rng.random() for _ in v]
            g = A.gamma_float(v, s)
            R0 = g * (1 + 1e-9)
            chain = A.greedy_chain(v, s, R0)
            self.assertIsNotNone(chain)
            for X, Y in zip(chain, chain[1:]):
                self.assertLess(Y[0], X[1])
            self.assertGreater(chain[-1][1], chain[0][0] + 1.0)
            for X in chain:
                i, j, q = X[2], X[3], X[4]
                c = (j - s[i]) / v[i] + q
                self.assertAlmostEqual(c, (X[0] + X[1]) / 2, delta=1e-12)
            y = [si / vi for si, vi in zip(s, v)]
            for (u, t), (C, H) in A.chain_edges(v, chain).items():
                self.assertLessEqual(y[t] - y[u], float(C) + R0 * float(H) + 1e-12)
            self.assertIsNone(A.greedy_chain(v, s, g * (1 - 1e-6)))

    def test_chain_polish_never_raises_and_covers(self):
        rng = random.Random(12)
        for _ in range(5):
            v = rng.sample(range(1, 40), 10)
            s = [rng.random() for _ in v]
            g0 = A.gamma_float(v, s)
            v2, s2, g2, info = A.chain_polish(v, s, rounds=6)
            self.assertLessEqual(g2, g0 * (1 + 1e-12))
            self.assertTrue(A.covers_float(v2, s2, g2 * (1 + 1e-9)))
            self.assertAlmostEqual(g2, A.gamma_float(v2, s2), delta=1e-13)

    def test_chain_exact_cert_small(self):
        cert = seven_cover()
        self.assertIsNotNone(cert)
        v, s = lists(cert)
        v2, s2, g2, info = A.chain_polish(v, s, rounds=8)
        self.assertLessEqual(g2, cert["gamma_float"] * (1 + 1e-12))
        c2 = A.chain_exact_cert(v2, s2, "test")
        self.assertIsNotNone(c2)
        self.assertTrue(verify_cover.check_certificate(c2)["counterexample"])

    def test_chain_cert79(self):
        p = os.path.join(HERE, "cover_n079.json")
        if not os.path.isfile(p):
            self.skipTest("cover_n079.json not present")
        with open(p, encoding="utf-8") as f:
            v, s = lists(json.load(f))
        R0 = 82 / 6561 * (1 + 1e-9)
        chain = A.greedy_chain(v, s, R0)
        self.assertIsNotNone(chain)
        res = A.chain_min_radius(v, chain, R0)
        self.assertIsNotNone(res)
        self.assertLessEqual(res[0], R0)


class Ratchet(unittest.TestCase):
    def test_ratchet_never_raises_and_stays_legal(self):
        rng = random.Random(21)
        for _ in range(3):
            v = rng.sample(range(1, 31), 10)
            s = [rng.random() for _ in v]
            g0 = A.gamma_float(v, s)
            v2, s2, g2, info = A.ratchet(v, s, 30, time.time() + 3.0)
            self.assertLessEqual(g2, g0 * (1 + 1e-12))
            self.assertEqual(len(v2), 10)
            self.assertEqual(len(set(v2)), 10)
            self.assertTrue(all(1 <= w <= 30 for w in v2))
            self.assertTrue(A.covers_float(v2, s2, g2 * (1 + 1e-9)))
            self.assertAlmostEqual(g2, A.gamma_float(v2, s2), delta=1e-12)
            self.assertEqual(info["steps"] == 0, g2 == g0)

    def test_ratchet_on_seven_cover_keeps_cover(self):
        cert = seven_cover()
        self.assertIsNotNone(cert)
        v, s = lists(cert)
        v2, s2, g2, info = A.ratchet(v, s, 21, time.time() + 3.0)
        self.assertLess(g2, 1 / 8)
        self.assertIsNotNone(A.exact_cert(v2, s2))

    def test_margin_ok_cert79(self):
        c = cert79_exact()
        if c is None:
            self.skipTest("cover_n079.json not present")
        v, sf = c
        # gamma = 82/6561 = 1/80.0121951..., so radius 1/80.012 covers and 1/80.0123 does not
        self.assertTrue(A.margin_ok(v, sf, 0.012))
        self.assertFalse(A.margin_ok(v, sf, 0.0123))
        self.assertTrue(A.margin_ok(v, sf, 0.0))

    def test_exact_margin_cert79(self):
        c = cert79_exact()
        if c is None:
            self.skipTest("cover_n079.json not present")
        v, sf = c
        m, sx = A.exact_margin(v, [float(x) for x in sf], 6561 / 82 - 80)
        self.assertEqual(m, 0.011)
        self.assertEqual(len(sx), 79)
        self.assertTrue(all(isinstance(x, F) and 10 ** 8 % x.denominator == 0 for x in sx))

    def test_round_shifts(self):
        sx = A.round_shifts([0.25, 1.5, -0.125, 0.123456789])
        self.assertEqual(sx[:3], [F(1, 4), F(1, 2), F(7, 8)])
        self.assertEqual(sx[3], F(12345679, 10 ** 8))


if __name__ == "__main__":
    unittest.main()
