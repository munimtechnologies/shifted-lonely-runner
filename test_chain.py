# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for chain.py v1 (route 23). Standard library only. Every assertion holds by
construction (round trips, monotonicity of the uncovered measure, and: anything returned as found
has passed verify_cover), so a failure means a bug, not bad luck."""
import json
import os
import random
import shutil
import tempfile
import time
import unittest
from fractions import Fraction as F

import chain as C
import grow80 as G
import md80 as M
import verify_cover

HERE = os.path.dirname(os.path.abspath(__file__))
P79 = os.path.join(HERE, "cover_n079.json")
P80 = os.path.join(HERE, "cover_n080.json")


class Formats(unittest.TestCase):
    def test_roundtrip_80(self):
        with open(P80, encoding="utf-8") as f:
            c = json.load(f)
        back = C.parse_runners(C.fmt_runners(c["runners"]))
        self.assertEqual([[int(a), F(b)] for a, b in back],
                         [[int(a), F(str(b))] for a, b in c["runners"]])

    def test_roundtrip_other_denominators(self):
        rs = [[3, "1/3"], [5, "0"], [7, "41/81"], [9, "1/4"], [11, "99999999/100000000"]]
        back = C.parse_runners(C.fmt_runners(rs))
        self.assertEqual([[a, F(b)] for a, b in back], [[a, F(b)] for a, b in rs])
        self.assertIn("3:1/3", C.fmt_runners(rs))
        self.assertIn("9:25000000", C.fmt_runners(rs))

    def test_load_cert_both_forms(self):
        n, v, sf = C.load_cert(P80)
        self.assertEqual((n, len(v), len(sf)), (80, 80, 80))
        with open(P80, encoding="utf-8") as f:
            c = json.load(f)
        with tempfile.TemporaryDirectory(prefix="mv2-chain-test-") as d:
            p = os.path.join(d, "found.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump({"n": 80, "cert": {"n": 80, "R": "1/81", "runners": c["runners"]}}, f)
            n2, v2, sf2 = C.load_cert(p)
        self.assertEqual((n2, v2, sf2), (n, v, sf))


class Monotone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, v, sf = C.load_cert(P79)
        cls.v = v
        cls.s = [float(x) for x in sf]

    def test_remove_never_shrinks_uncovered(self):
        R = 1.0 / 79.02
        U = M.measure(self.v, self.s, R)
        sc = C.remove_scores(self.v, self.s, R)
        self.assertEqual(len(sc), 79)
        self.assertEqual(sorted(sc), sc)
        for u, w, i in sc:
            self.assertEqual(self.v[i], w)
            self.assertGreaterEqual(u, U - 1e-12)  # float sums of ~130 gap lengths

    def test_add_never_grows_uncovered(self):
        R = 1.0 / 81.02
        U = M.measure(self.v, self.s, R)
        sc = G.add_scores(self.v, self.s, R, 200)
        self.assertTrue(sc)
        c, w, x = sc[0]
        self.assertNotIn(w, self.v)
        self.assertLessEqual(M.measure(self.v + [w], self.s + [x], R), U + 1e-12)


class Steps(unittest.TestCase):
    def _check(self, fin, n):
        if fin is None:
            return
        self.assertEqual(fin["n"], n)
        self.assertEqual(len(fin["cert"]["runners"]), n)
        self.assertTrue(verify_cover.check_certificate(fin["cert"])["counterexample"])

    def test_small_steps_return_only_checked_covers(self):
        rng = random.Random(6)
        for _ in range(3):
            v = rng.sample(range(1, 25), 9)
            s = [rng.random() for _ in v]
            fin, info = C.grow_step(v, s, 0.02, 40, time.time() + 2.0, rng, tops=2)
            self.assertEqual(info["n"], 10)
            self._check(fin, 10)
            fin, info = C.shrink_step(v, s, 0.02, 40, time.time() + 2.0, rng, tops=2)
            self.assertEqual(info["n"], 8)
            self._check(fin, 8)

    def test_walk_smoke(self):
        d = tempfile.mkdtemp(prefix="mv2-chain-test-")
        self.addCleanup(shutil.rmtree, d, True)
        job = {"wid": 0, "dir": -1, "cert": P79, "seed": 3, "deadline": time.time() + 20.0,
               "out": d, "e": 0.02, "vmax": 320, "tops": 1, "per_size": 0.15, "max_fails": 1,
               "stop_up": 94, "stop_down": 58, "nice": False}
        res = C.walk(job)
        self.assertIsNone(res["error"], res["error"])
        self.assertTrue(os.path.exists(os.path.join(d, "w0.jsonl")))
        for f in res["found"]:
            n, v, sf = C.load_cert(os.path.join(d, f["file"]))
            self.assertEqual(n, f["n"])
            cert = {"n": n, "R": "1/%d" % (n + 1), "runners": [[a, str(b)] for a, b in zip(v, sf)]}
            self.assertTrue(verify_cover.check_certificate(cert)["counterexample"])


if __name__ == "__main__":
    unittest.main()
