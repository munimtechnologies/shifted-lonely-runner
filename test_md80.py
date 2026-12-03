# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Unit tests for md80.py (standard library only). Every assertion holds by construction or by a
one-line argument, never a hope about what a search will find."""
import json
import os
import random
import tempfile
import time
import unittest

import anneal58 as A
import grow80 as G
import md80 as M


def random_gaps(rng, k, maxlen):
    """k disjoint closed intervals in [0, 1], each at most maxlen long (as in test_grow80)."""
    pts = sorted(rng.random() for _ in range(k))
    out = []
    for i, p in enumerate(pts):
        nxt = pts[i + 1] if i + 1 < k else 1.0
        length = min(maxlen, (nxt - p) * 0.9) * rng.random()
        out.append((p, p + length))
    return out


class Gaps(unittest.TestCase):
    def test_gaps_match_anneal58(self):
        # the same float operations in the same sorted order give the same gaps
        rng = random.Random(21)
        for _ in range(60):
            n = rng.randint(3, 15)
            v = rng.sample(range(1, 50), n)
            s = [rng.random() for _ in v]
            R = rng.uniform(0.005, 0.2)
            arcs = M.arcs_ids(v, s, R)
            self.assertEqual(M.gaps_from_arcs(arcs), A.float_gaps(v, s, R))
            for k in range(n):
                self.assertEqual(M.gaps_from_arcs(arcs, k),
                                 A.float_gaps(v[:k] + v[k + 1:], s[:k] + s[k + 1:], R))
            gaps, edge = M.gaps_edges(v, s, R)
            self.assertEqual(gaps, A.float_gaps(v, s, R))
            self.assertTrue(all(0 <= i < n for i in edge))
            if gaps:
                self.assertTrue(edge)
            self.assertEqual(M.measure(v, s, R), G.gap_measure(A.float_gaps(v, s, R)))


class Sweep(unittest.TestCase):
    def test_mid_is_as_good_as_best_shift(self):
        # the middle of a run of breakpoints within 1e-13 of the maximum is within that of it
        rng = random.Random(3)
        for _ in range(60):
            gaps = random_gaps(rng, rng.randint(1, 25), 0.004)
            w = rng.randint(1, 60)
            R = rng.uniform(0.002, 0.05)
            r = M.best_shift_mid(w, gaps, R)
            b = G.best_shift(w, gaps, R)
            self.assertIsNotNone(r)
            self.assertIsNotNone(b)
            self.assertGreaterEqual(r[0], b[0] - 1e-10)
            self.assertLessEqual(r[0], G.gap_measure(gaps) + 1e-12)
            self.assertTrue(0.0 <= r[1] < 1.0)
            self.assertEqual(r[0], G.coverage_at(w, r[1], gaps, R))

    def test_removed_runner_put_back_with_slack(self):
        # at R = 1.01 gamma the config covers with slack, so the shifts at which runner k covers
        # all the gaps of the others form a run of positive width, and its middle leaves U = 0
        rng = random.Random(4)
        done = 0
        for _ in range(4):
            v = rng.sample(range(1, 37), 12)
            s = [rng.random() for _ in v]
            R = A.gamma_float(v, s) * 1.01
            if 4.0 * R > 1.0:
                continue
            for k in range(12):
                gaps = A.float_gaps(v[:k] + v[k + 1:], s[:k] + s[k + 1:], R)
                if not gaps:
                    continue
                done += 1
                r = M.best_shift_mid(v[k], gaps, R)
                self.assertIsNotNone(r)
                self.assertAlmostEqual(r[0], G.gap_measure(gaps), delta=1e-9)
                self.assertGreater(r[2], 0.0)
                s2 = list(s)
                s2[k] = r[1]
                self.assertLessEqual(M.measure(v, s2, R), 1e-12)
        self.assertGreater(done, 0)

    def test_none_cases(self):
        self.assertIsNone(M.best_shift_mid(3, [(0.0, 0.5)], 0.1))
        self.assertIsNone(M.best_shift_mid(3, [], 0.1))


class Moves(unittest.TestCase):
    def test_descend_never_worse(self):
        rng = random.Random(6)
        for _ in range(2):
            v = rng.sample(range(1, 31), 10)
            s = [rng.random() for _ in v]
            R = A.gamma_float(v, s) * 0.95
            u0 = M.measure(v, s, R)
            dv, ds, dU, st = M.descend(v, s, R, 40, time.time() + 4.0, random.Random(1),
                                       speed_runners=4)
            self.assertLessEqual(dU, u0 + 1e-15)
            self.assertEqual(dU, M.measure(dv, ds, R))
            self.assertEqual(len(dv), 10)
            self.assertEqual(len(set(dv)), 10)
            self.assertTrue(all(1 <= w <= 40 for w in dv))
            self.assertTrue(all(0.0 <= x < 1.0 for x in ds))

    def test_ruin_recreate_keeps_speeds_distinct(self):
        rng = random.Random(7)
        for _ in range(150):
            n = rng.randint(3, 15)
            v = rng.sample(range(1, 41), n)
            s = [rng.random() for _ in v]
            R = rng.uniform(0.01, 0.08)
            _, edge = M.gaps_edges(v, s, R)
            k = rng.randint(1, 5)
            kv, ks = M.ruin_recreate(v, s, R, 40, rng, k, edge)
            self.assertEqual(len(kv), n)
            self.assertEqual(len(ks), n)
            self.assertEqual(len(set(kv)), n)
            self.assertTrue(all(1 <= w <= 40 for w in kv))
            self.assertTrue(all(0.0 <= x < 1.0 for x in ks))

    def test_search_best_never_worse(self):
        rng = random.Random(6)
        v = rng.sample(range(1, 31), 10)
        s = [rng.random() for _ in v]
        R = A.gamma_float(v, s) * 0.95
        c, w, x = G.add_scores(v, s, R, 40)[0]
        v2, s2 = v + [w], s + [x]
        u0 = M.measure(v2, s2, R)
        bv, bs, bU, info = M.search(v2, s2, R, 40, time.time() + 5.0, random.Random(2),
                                    speed_runners=4)
        self.assertLessEqual(bU, u0 + 1e-15)
        self.assertLessEqual(bU, info["U_desc"])
        self.assertEqual(len(set(bv)), 11)
        self.assertTrue(all(1 <= z <= 40 for z in bv))


class Finish(unittest.TestCase):
    def test_refuses_non_cover(self):
        # speeds 1 and 2 never cover at radius 1/3 (see test_grow80)
        self.assertIsNone(M.finish([1, 2], [0.0, 0.0]))
        self.assertIsNone(M.finish([2, 2], [0.0, 0.5]))

    def test_published_79(self):
        v, sf = G.load79()
        fin = M.finish(v, [float(x) for x in sf], "t")
        self.assertIsNotNone(fin)
        self.assertTrue(fin["facts"]["counterexample"])
        self.assertEqual(fin["n"], 79)
        self.assertGreater(fin["float_margin"], 0.0)


class Worker(unittest.TestCase):
    def test_worker_smoke(self):
        rng = random.Random(6)
        v = rng.sample(range(1, 31), 10)
        s = [rng.random() for _ in v]
        R = A.gamma_float(v, s) * 0.95
        c, w, x = G.add_scores(v, s, R, 40)[0]
        with tempfile.TemporaryDirectory(prefix="md80-test-") as d:
            job = {"wid": 0, "v": v, "s": s, "add": [w, x], "seed": 1, "deadline": time.time() + 6.0,
                   "out": d, "R": R, "vmax": 40, "speed_runners": 4, "nice": False}
            res = M.worker(job)
            self.assertIsNone(res["error"])
            self.assertIsNotNone(res["U_best"])
            self.assertLessEqual(res["U_best"], res["U_add"] + 1e-15)
            self.assertEqual(len(set(res["best_v"])), 11)
            with open(os.path.join(d, "best11_w0.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["n"], 11)
            self.assertTrue(os.path.isfile(os.path.join(d, "w0.jsonl")))


if __name__ == "__main__":
    unittest.main()
