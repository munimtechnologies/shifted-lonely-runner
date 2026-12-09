# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for cnf_y.py (route 36). Needs lrule.py, lrule_t.py and cnf_check.py next to it
(fetch_y.py) and PySAT."""
import unittest

import cnf_check
import cnf_y
import lrule
import lrule_t


def toy(added="a:3:1:0"):
    """A hand-made encoding: touched base speeds 6 and 12 (each kept or removed), one added speed
    with a single shift, gain >= 1. cnf_check.to_cnf turns the gain into
    r6 + r12 + (not y) >= 2, with y forced by the added shift. Without cuts 'remove 6 and 12' is a
    model. Both touched speeds are multiples of 3, so the d = 3 layer cut r6 + r12 <= z_added
    (z_added <-> the added shift) leaves at most one of the three gain literals true when the
    added speed is a multiple of 3, and forbids both removals when it is not."""
    return {"names": {"TRUE", "k:6", "r:6", "k:12", "r:12", added},
            "exactly_one": [["k:6", "r:6"], ["k:12", "r:12"]],
            "at_most_one": [[added]], "gain_plus": ["r:6", "r:12"], "gain": 1, "clauses": [],
            "touch": [6, 12], "Lmax": 12, "base": 2, "D": 4}


def solve(cls):
    from pysat.solvers import Solver
    with Solver(name="g4", bootstrap_with=cls) as s:
        return s.solve()


class TestRoute36(unittest.TestCase):
    def setUp(self):
        lrule_t.install()

    def test_initial_shape(self):
        tags = [s["tag"] for s in cnf_y.INITIAL] + [s["tag"] for s in cnf_y.AFTER_CAP64]
        self.assertEqual(len(set(tags)), len(tags))
        self.assertEqual(tags[0], "P4e_assumed")
        for s in list(cnf_y.INITIAL) + list(cnf_y.AFTER_CAP64):
            self.assertIn(s["expect"], ("SAT", "UNSAT"))
            self.assertIn(s["solver"], ("g4", "m22", "cd19"))
            self.assertEqual(s["Lmax"] % s["base"], 0, s["tag"])
            self.assertGreater(s["seconds"], 0)
            if s["factor"]:
                self.assertEqual(s["expect"], "SAT", s["tag"])
            if isinstance(s["cuts"], int):
                # every odd d >= 3 needs max(W, Omax) <= cap * d; d = 3 is the binding one
                self.assertLessEqual(s["Lmax"], 3 * s["cuts"], s["tag"])
                self.assertEqual(s["base"], 2, s["tag"])
                self.assertEqual(s["menu"], cnf_y.MENU4, s["tag"])
        for s in cnf_y.AFTER_CAP64:
            if isinstance(s["cuts"], int):
                self.assertEqual(s["cuts"], cnf_y.CAP1)
        for s in cnf_y.INITIAL:
            if isinstance(s["cuts"], int):
                self.assertEqual(s["cuts"], cnf_y.CAP0)

    def test_pieces64_cover_every_top(self):
        ps = cnf_y.pieces64()
        unforced = [p["smooth"][1] for p in ps if not p["smooth"][3]]
        forced = sorted(p["smooth"][1] for p in ps if p["smooth"][3])
        self.assertEqual(unforced, [56])
        self.assertEqual(forced, [58, 60, 62, 64])
        for p in ps:
            self.assertEqual(p["Lmax"], 64)
            self.assertIsNone(p["smooth"][0])

    def test_odd_layers(self):
        enc = {"Lmax": 20, "touch": list(range(2, 21, 2))}
        self.assertEqual(cnf_y.odd_layers(enc), [3, 5, 7, 9])

    def test_premise(self):
        enc = {"base": 2, "D": 4, "Lmax": 168, "Omax": 168}
        self.assertTrue(cnf_y.premise_ok(enc, 56, 3))
        self.assertTrue(cnf_y.premise_ok(enc, 56, 5))
        enc["Lmax"], enc["Omax"] = 170, 170
        self.assertFalse(cnf_y.premise_ok(enc, 56, 3))
        self.assertTrue(cnf_y.premise_ok(enc, 64, 3))
        self.assertFalse(cnf_y.premise_ok({"base": 6, "D": 4, "Lmax": 60, "Omax": 60}, 56, 3))

    def test_toy_cut_free_is_sat(self):
        cls, vid, nv = cnf_check.to_cnf(toy())
        self.assertTrue(solve(cls))

    def test_toy_layer_cut_d3_is_unsat(self):
        # removing 6 must be paid by adding a multiple of 3, but adding 3 costs the gain
        enc = toy()
        cls, vid, nv = cnf_check.to_cnf(enc)
        top, used = cnf_y.add_layer_cuts(enc, cls, vid, nv, [3])
        self.assertEqual(used, [3])
        self.assertGreater(top, nv)
        self.assertFalse(solve(cls))

    def test_toy_layer_cut_d5_does_nothing(self):
        enc = toy()
        cls, vid, nv = cnf_check.to_cnf(enc)
        top, used = cnf_y.add_layer_cuts(enc, cls, vid, nv, [5])
        self.assertEqual(used, [])
        self.assertTrue(solve(cls))

    def test_toy_no_added_multiple_forbids_removal(self):
        enc = toy(added="a:5:1:0")
        cls, vid, nv = cnf_check.to_cnf(enc)
        self.assertTrue(solve([list(c) for c in cls]))
        top, used = cnf_y.add_layer_cuts(enc, cls, vid, nv, [3])
        self.assertEqual(used, [3])
        self.assertFalse(solve(cls))

    def test_real_encoding_takes_every_layer(self):
        enc = lrule.encode(24, 1, D=4, beta_den=2, beta_max=2, ratio=8, smooth=None, base=2)
        cls, vid, nv = cnf_check.to_cnf(enc)
        n0 = len(cls)
        ds = cnf_y.odd_layers(enc)
        self.assertTrue(set(ds) <= {3, 5, 7, 9, 11})   # odd d with an even multiple <= 24
        top, used = cnf_y.add_layer_cuts(enc, cls, vid, nv, ds)
        self.assertEqual(used, ds)
        self.assertGreater(len(cls), n0)
        self.assertGreaterEqual(top, nv)

    def test_cap64_rule(self):
        self.assertFalse(cnf_y.cap64_decided([]))
        self.assertTrue(cnf_y.cap64_decided([{"tag": "C2_L64_all", "status": "UNSAT"}]))
        recs = [{"tag": p["tag"], "status": "UNSAT"} for p in cnf_y.pieces64()]
        self.assertTrue(cnf_y.cap64_decided(recs))
        recs[-1]["status"] = "TIME"
        self.assertFalse(cnf_y.cap64_decided(recs))


if __name__ == "__main__":
    unittest.main()
