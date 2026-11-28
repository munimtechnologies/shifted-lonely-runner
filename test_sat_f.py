# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Brute-force checks of route 19f's CNF encodings (sat_f.py). Standard library only, no solver:
every claim is checked by enumerating all assignments of small instances."""
import itertools
import os
import random
import tempfile
import unittest
from fractions import Fraction as F

import sat_f
import sat_worker


def sat_projections(cnf, n_vars, primary):
    """Set of tuples (values of the primary variables) that extend to a full model."""
    out = set()
    for bits in itertools.product((False, True), repeat=n_vars):
        val = lambda x: bits[abs(x) - 1] if x > 0 else not bits[abs(x) - 1]
        if all(any(val(x) for x in c) for c in cnf):
            out.add(tuple(bits[v - 1] for v in primary))
    return out


class AtMostK(unittest.TestCase):
    def test_brute_force(self):
        rng = random.Random(7)
        for n in range(1, 6):
            for K in range(-1, n + 2):
                if K < n and n + (n - 1) * max(K, 0) > 14:
                    continue  # keep the enumeration small
                for _trial in range(3):
                    signs = [rng.choice((1, -1)) for _ in range(n)]
                    xs = [signs[i] * (i + 1) for i in range(n)]
                    pool = sat_f.Pool(n)
                    cnf = []
                    sat_f.at_most_k(xs, K, pool, cnf)
                    self.assertLessEqual(pool.n, 16)
                    got = sat_projections(cnf, pool.n, list(range(1, n + 1)))
                    want = set()
                    for bits in itertools.product((False, True), repeat=n):
                        lits_true = sum(1 for i in range(n) if bits[i] == (signs[i] > 0))
                        if lits_true <= K:
                            want.add(bits)
                    self.assertEqual(got, want, (n, K, signs))


class BuildCnf(unittest.TestCase):
    """A toy model with two touchable speeds and one added speed: the CNF's primary models must
    be exactly the rules that satisfy the clauses and the gain bound."""

    def setUp(self):
        z, one, h = F(0), F(1), F(1, 2)
        self.e8 = ("e", 8, z, one)
        self.e4 = ("e", 4, h, z)
        self.o3 = ("o", 3, h, z)
        self.o3b = ("o", 3, z, h)
        self.touch = [4, 8]
        self.clauses = {(4, 1): [[self.e8], [self.o3, ("u", 8)]],
                        (8, 1): [[self.e4, self.o3b]]}

    def semantic(self, g):
        """Rules as primary assignments, by direct enumeration of the model's meaning."""
        cnf, nv, vm = sat_f.build_cnf(self.clauses, self.touch, g)
        rem, unt, opt = vm["rem"], vm["unt"], vm["opt"]
        prim = [rem[4], unt[4], rem[8], unt[8]] + sorted(opt.values())
        want = set()
        choices4 = ["rem", "unt"] + [k for k in opt if k[0] == "e" and k[1] == 4]
        choices8 = ["rem", "unt"] + [k for k in opt if k[0] == "e" and k[1] == 8]
        choices3 = [None] + [k for k in opt if k[0] == "o"]
        for c4, c8, c3 in itertools.product(choices4, choices8, choices3):
            true = set()
            state = {4: c4, 8: c8}
            for w, c in state.items():
                if c == "rem":
                    true.add(rem[w])
                elif c == "unt":
                    true.add(unt[w])
                else:
                    true.add(opt[c])
            if c3 is not None:
                true.add(opt[c3])
            gain = sum(1 for c in state.values() if c == "rem") - (c3 is not None)
            if gain < g:
                continue
            ok = True
            for (q, _k), cls in self.clauses.items():
                if state[q] == "unt":
                    continue
                for keys in cls:
                    lits = [unt[k[1]] if k[0] == "u" else opt[tuple(k)] for k in keys]
                    if not any(x in true for x in lits):
                        ok = False
            if ok:
                want.add(tuple(v in true for v in prim))
        return cnf, nv, prim, want

    def test_models_match_meaning(self):
        for g in (0, 1, 2, 3):
            cnf, nv, prim, want = self.semantic(g)
            self.assertLessEqual(nv, 20)
            got = sat_projections(cnf, nv, prim)
            self.assertEqual(got, want, g)
        # Sanity of the toy itself (corrected 2026-11-28; the CNF-versus-meaning equality above
        # passed for every g in the first gate run, only this expectation was wrong): gain 0 is
        # feasible (touch nothing), gain 1 is not: removing 4 forces 8 to be rephased (clause
        # [e8]), and then 3 must be added; removing 8 alone needs e4 or o3b, and e4 rephases 4,
        # which again forces e8 (impossible once 8 is removed), so 3 is added; removing both
        # fails clause [e8]. Every removal is paid for by one added speed.
        self.assertTrue(self.semantic(0)[3])
        self.assertFalse(self.semantic(1)[3])
        self.assertFalse(self.semantic(3)[3])

    def test_decode(self):
        cnf, nv, vm = sat_f.build_cnf(self.clauses, self.touch, 1)
        model = [vm["rem"][4], vm["opt"][self.e8], vm["opt"][self.o3]]
        rule = sat_f.decode(model, vm, self.touch)
        self.assertEqual(rule["removed"], [4])
        self.assertEqual(rule["rephased"], {8: (F(0), F(1))})
        self.assertEqual(rule["added"], {3: (F(1, 2), F(0))})


class Dimacs(unittest.TestCase):
    def test_round_trip(self):
        cnf = [[1, -2], [3], [-1, 2, -3], []]
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.cnf")
            sat_f.write_dimacs(p, cnf, 3)
            self.assertEqual(sat_worker.read_dimacs(p), cnf)


if __name__ == "__main__":
    unittest.main()
