# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Checks of lns19z.py (PREREG_rules_ao.md). The CP-SAT tests compare the model's optimum with a
brute force over every shift (and every wildcard speed) on a small grid K = 60."""
import random
import unittest
from fractions import Fraction as F

import lns19z as z
import probe_y4_lib as y

try:
    import ortools  # noqa: F401
    HAVE_ORTOOLS = True
except Exception:
    HAVE_ORTOOLS = False


class TestHelpers(unittest.TestCase):
    def setUp(self):
        y.set_K(25920)

    def test_verify_exact(self):
        c = y.cert79()
        self.assertTrue(z.verify_exact(c, F(1, 80)))
        self.assertFalse(z.verify_exact(c, F(1, 81)))
        dup = list(c)
        dup[1] = (c[0][0], c[1][1])  # two runners with speed 2
        self.assertFalse(z.verify_exact(dup, F(1, 80)))

    def test_candidates(self):
        c = y.cert79()
        q = [i for i, (v, _) in enumerate(c) if v == 9][0]
        cands = z.candidates(c, q, 170, random.Random(3), 25)
        self.assertEqual(cands[0], 9)
        self.assertEqual(len(cands), 25)
        self.assertEqual(len(set(cands)), 25)
        used = set(v for i, (v, _) in enumerate(c) if i != q)
        self.assertTrue(all(s not in used for s in cands))
        self.assertTrue(all(1 <= s <= 170 for s in cands))

    def test_perturbed_wild(self):
        p, q0 = z.perturbed_wild()
        self.assertEqual(len(p), 79)
        self.assertEqual(p[q0][0], 7)
        self.assertNotIn(9, [v for v, _ in p])
        self.assertEqual(len(set(v for v, _ in p)), 79)

    def test_cover_json(self):
        d = z.cover_json(y.cert79(), F(1, 80), "test")
        self.assertEqual(d["n"], 79)
        self.assertEqual(d["R"], "1/80")
        self.assertEqual(d["runners"][0], [2, "0"])
        self.assertEqual(d["runners"][1], [3, "1/4"])


def brute(rs, free, wild, cands, pts, R):
    """Minimum number of sample points covered by no free runner, over every grid shift of the free
    runners (two of them) and every wildcard speed."""
    K = y.K
    opts = []
    for q in free:
        speeds = cands if q == wild else [rs[q][0]]
        o = []
        for v in speeds:
            for j in range(K):
                mask = 0
                for p, (t, tf) in enumerate(pts):
                    if y.covers_exact(v, j, tf, R):
                        mask |= 1 << p
                o.append(mask)
        opts.append(o)
    full = (1 << len(pts)) - 1
    best = len(pts)
    for m1 in opts[0]:
        for m2 in opts[1]:
            u = bin(full & ~(m1 | m2)).count("1")
            if u < best:
                best = u
    return best


def uncovered(new, free, pts, R):
    c = 0
    for t, tf in pts:
        if not any(y.covers_exact(new[q][0], new[q][1], tf, R) for q in free):
            c += 1
    return c


@unittest.skipUnless(HAVE_ORTOOLS and y.np is not None, "ortools/numpy missing")
class TestSolveBrute(unittest.TestCase):
    def setUp(self):
        y.set_K(60)

    def tearDown(self):
        y.set_K(25920)

    def _pts(self, seed, n):
        rng = random.Random(seed)
        out = []
        for _ in range(n):
            t = rng.random()
            out.append((t, F(t)))
        return out

    def test_fixed_speeds(self):
        R = F(1, 9)
        rs = [(1, 0), (2, 11), (3, 40), (5, 7)]
        free = [1, 2]
        for seed in (1, 2):
            pts = self._pts(seed, 14)
            name, new, obj, nl = z.solve_wild(rs, free, None, None, pts, float(R), R, 20.0, 1, 7)
            self.assertEqual(name, "OPTIMAL")
            self.assertEqual(obj, brute(rs, free, None, None, pts, R))
            self.assertEqual(uncovered(new, free, pts, R), obj)
            self.assertEqual([v for v, _ in new], [1, 2, 3, 5])

    def test_wildcard(self):
        R = F(1, 11)
        rs = [(1, 0), (2, 11), (3, 40), (5, 7)]
        free = [1, 2]
        cands = [3, 4, 7]
        for seed in (3, 4):
            pts = self._pts(seed, 16)
            name, new, obj, nl = z.solve_wild(rs, free, 2, cands, pts, float(R), R, 20.0, 1, 7)
            self.assertEqual(name, "OPTIMAL")
            self.assertEqual(obj, brute(rs, free, 2, cands, pts, R))
            self.assertEqual(uncovered(new, free, pts, R), obj)
            self.assertIn(new[2][0], cands)
            self.assertEqual(new[1][0], 2)


if __name__ == "__main__":
    unittest.main()
