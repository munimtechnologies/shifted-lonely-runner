# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for lpshift.py (route 38). Standard library only; the exact-check and Ma-file tests skip
when fetch_g.py has not fetched verify_cover.py / ma_certs.json.

Hand facts used: one runner of speed 1 covers the circle with arcs of radius r iff r >= 1/2.
Speeds {1, 2}: the complement of runner 2's two arcs (radius r, centres 1/2 apart) is two gaps
of length 1/2 - r on opposite sides; runner 1's single arc (length 2r) must contain both, so
2r >= (1/2 - r) + r + (1/2 - r), i.e. r >= 1/3, and shifts 0, 0 reach 1/3 (closed arcs)."""
import os
import random
import unittest

import lpshift as L


class TestRoute38(unittest.TestCase):
    def test_family(self):
        for n in range(58, 95):
            v = L.family_speeds(n)
            self.assertEqual(len(v), n)
            self.assertEqual(max(v), 2 * (n + 1))
            for w in (8, 32, 96):
                self.assertNotIn(w, v)
            self.assertIn(3, v)
            self.assertIn(9, v)
        self.assertEqual(len(L.OPEN_NOW), 30)
        for n in L.KNOWN:
            self.assertNotIn(n, L.OPEN_NOW)

    def test_start_shifts(self):
        tmpl = {2: 0.1, 4: 0.2, 130: 0.9, 3: 0.75, 9: 0.75}
        v, s = L.start_shifts(65, tmpl)
        sh = dict(zip(v, s))
        self.assertEqual(sh[132], 0.9)
        self.assertEqual(sh[130], 0.0)
        self.assertEqual(sh[2], 0.1)
        self.assertEqual(sh[6], 0.0)
        self.assertEqual(sh[3], 0.75)

    def test_template_sign(self):
        c = {"shift_den": 10, "speeds": [2, 3], "shift_num": [1, 3]}
        self.assertEqual(L.template_from_ma(c, 1), {2: 0.1, 3: 0.3})
        self.assertEqual(L.template_from_ma(c, -1), {2: 0.9, 3: 0.7})

    def test_one_runner(self):
        ch = L.chain([1], [0.0], 0.6)
        self.assertEqual(ch, [(0, 0)])
        edges = L.build_edges([1], ch)
        self.assertEqual(edges, [(0, 0, 2.0, -1.0)])
        st, r, d, _ = L.solve(1, edges)
        self.assertEqual(st, "ok")
        self.assertAlmostEqual(r, 0.5, places=12)
        self.assertIsNone(L.chain([1], [0.0], 0.4))

    def test_two_runners_loneliness(self):
        self.assertAlmostEqual(L.lfloat([1, 2], [0.0, 0.0]), 1.0 / 3.0, places=9)

    def test_two_runners_chain_and_lp(self):
        r = (1.0 / 3.0) * (1.0 + 1e-7)
        ch = L.chain([1, 2], [0.0, 0.0], r)
        self.assertEqual(ch, [(0, 0), (1, 1)])
        edges = L.build_edges([1, 2], ch)
        self.assertEqual(len(edges), 2)
        st, rs, d, _ = L.solve(2, edges)
        self.assertEqual(st, "ok")
        self.assertAlmostEqual(rs, 1.0 / 3.0, places=12)
        for u, x, al, ga in edges:
            self.assertLessEqual(d[x], d[u] + rs * al + ga + 1e-12)

    def test_two_runners_descent_respects_the_bound(self):
        v, s = [1, 2], [0.1, 0.3]
        r0 = L.lfloat(v, s)
        self.assertGreaterEqual(r0, 1.0 / 3.0 - 1e-9)
        s1, r1, _ = L.descend(v, s, r0)
        self.assertGreaterEqual(r1, 1.0 / 3.0 - 1e-9)
        self.assertLessEqual(r1, r0 + 1e-12)
        self.assertTrue(L.covers_float(v, s1, r1 * (1.0 + 1e-6)))

    def test_lp_step_on_the_family(self):
        rng = random.Random(5)
        v = L.family_speeds(58)
        s = [rng.random() for _ in v]
        r0 = L.lfloat(v, s)
        res = L.lp_step(v, s, r0)
        self.assertIsNotNone(res)
        s2, r2, info = res
        self.assertLessEqual(r2, r0 * (1.0 + 2e-7))
        self.assertTrue(L.covers_float(v, s2, r2 * (1.0 + 1e-6)))
        self.assertGreater(info["chain"], 1)

    def test_kick_returns_a_covering_radius(self):
        rng = random.Random(7)
        v = L.family_speeds(58)
        s = [rng.random() for _ in v]
        r0 = L.lfloat(v, s)
        for _ in range(4):
            s2, r2, kind = L.kick(v, s, r0, rng)
            self.assertTrue(L.covers_float(v, s2, r2 * (1.0 + 1e-6)), kind)

    def test_certify_refuses_two_runners(self):
        if not os.path.exists(os.path.join(L.HERE, "verify_cover.py")):
            self.skipTest("verify_cover.py not fetched")
        self.assertIsNone(L.certify(2, [1, 2], [0.0, 0.0]))

    def test_ma_file_is_the_family(self):
        path = os.path.join(L.HERE, "ma_certs.json")
        if not os.path.exists(path):
            self.skipTest("ma_certs.json not fetched")
        import json
        with open(path, encoding="utf-8") as fh:
            cs = json.load(fh)["certificates"]
        self.assertEqual(sorted(int(c["n"]) for c in cs), [64, 66])
        for c in cs:
            self.assertEqual(sorted(c["speeds"]), L.family_speeds(int(c["n"])))


if __name__ == "__main__":
    unittest.main()
