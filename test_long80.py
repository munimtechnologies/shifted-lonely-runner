# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for long80.py (standard library only). Every assertion holds by construction or by
a one-line argument, never a hope about what a search will find."""
import json
import os
import random
import tempfile
import time
import unittest
from fractions import Fraction as F

import anneal58 as A
import grow80 as G
import long80 as L
import verify_cover


class Perturb(unittest.TestCase):
    def test_speeds_stay_distinct_and_in_range(self):
        rng = random.Random(1)
        for _ in range(300):
            n = rng.randint(3, 20)
            v = rng.sample(range(1, 41), n)
            s = [rng.random() for _ in v]
            idx = rng.sample(range(n), rng.randint(1, 3))
            v2, s2 = L.perturb(v, s, idx, rng, 40, p_speed=rng.random())
            self.assertEqual(len(v2), n)
            self.assertEqual(len(set(v2)), n)
            self.assertTrue(all(1 <= w <= 40 for w in v2))
            self.assertTrue(all(0.0 <= x <= 1.0 for i, x in enumerate(s2) if i in idx))
            for i in range(n):  # runners not in idx are untouched
                if i not in idx:
                    self.assertEqual((v2[i], s2[i]), (v[i], s[i]))


class StrongCert(unittest.TestCase):
    def test_refuses_non_cover(self):
        # speeds 1 and 2 never cover at radius 1/3 (see test_grow80.test_exact_cover_refuses...)
        self.assertIsNone(L.strong_cert([1, 2], [0.0, 0.0], 0.1, "t"))
        self.assertIsNone(L.strong_cert([1, 2], [0.0, 0.0], -0.1, "t"))

    def test_published_79_has_an_exact_bound(self):
        # gamma of cover_n079.json is 82/6561, so its margin is 6561/82 - 80 = 0.012195...; at
        # 98% of that (0.011) the radius slack is ~1.9e-7, far above the 5e-9 shift rounding
        v, sf = G.load79()
        s = [float(x) for x in sf]
        m = A.margin_float(v, s)
        self.assertGreater(m, 0.0)
        c = L.strong_cert(v, s, m, "t")
        self.assertIsNotNone(c)
        self.assertTrue(verify_cover.check_certificate(c)["counterexample"])
        self.assertLessEqual(F(c["R"]), F(1, 80))
        self.assertEqual(c["n"], 79)
        self.assertEqual(len(c["pairs_den_1e8"].split(";")), 79)


class Worker(unittest.TestCase):
    def test_worker_smoke(self):
        # a tiny random base: the worker runs G, H and I and reports a best margin that is never
        # below the base margin minus one (adding a runner, polish and ratchet never raise gamma,
        # and the best is only replaced by a better one)
        rng = random.Random(6)  # the same first base as test_grow80.test_grow_one_never_raises_gamma
        v = rng.sample(range(1, 31), 10)
        s = [rng.random() for _ in v]
        g = A.gamma_float(v, s)
        R = g * 0.95
        gaps = A.float_gaps(v, s, R)
        sc = G.add_scores(v, s, R, 40, gaps)
        self.assertTrue(sc)
        with tempfile.TemporaryDirectory(prefix="long80-test-") as d:
            job = {"wid": 0, "v": v, "s": s, "share": [list(z) for z in sc[:2]], "seed": 1,
                   "deadline": time.time() + 15.0, "out": d, "tot": G.gap_measure(gaps),
                   "vmax": 40, "add_seconds": 2.0, "h_count": 1, "h_seconds": 2.0,
                   "ils_seconds": 1.0, "guard": 0.0, "nice": False}
            res = L.worker(job)
            self.assertIsNone(res["error"])
            self.assertIsNotNone(res["best_m"])
            self.assertGreaterEqual(res["best_m"], res["m_base"] - 1.0 - 1e-9)
            self.assertEqual(len(set(res["best_v"])), 11)
            self.assertTrue(max(res["best_v"]) <= 40)
            with open(os.path.join(d, "best11_w0.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["n"], 11)
            self.assertTrue(os.path.isfile(os.path.join(d, "w0.jsonl")))


if __name__ == "__main__":
    unittest.main()
