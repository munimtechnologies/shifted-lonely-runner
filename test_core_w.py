# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests of core_w.py (route 19w). The shrink logic is checked against hand-made oracles, the
selector CNF against a small DPLL, and (when python-sat is available) the real oracle on a toy."""
import unittest
from fractions import Fraction as F

import core_w as cw
import verify_v as vv
from test_verify_v import dpll

TOUCH, ADDED = [4, 8], [1]
E4 = ("e", 4, F(1, 2), F(0))
TOY = {(4, 1): {frozenset()},             # 4 must stay untouched
       (4, 3): {frozenset({E4})},         # 4 untouched or rephased (1/2, 0): harmless
       (8, 1): {frozenset()}}             # 8 must stay untouched


def family_oracle(family, core_mode="all", unknown_at=None, log=None):
    """UNSAT iff the subset contains a member of `family` (sets of ids). core_mode 'all' returns
    the whole subset as the core (worst case), 'first' the first contained member."""
    fam = [set(f) for f in family]

    def oracle(subset, limit):
        if log is not None:
            log.append(list(subset))
        s = set(subset)
        if unknown_at is not None and len(s) == unknown_at:
            return "UNKNOWN", None
        hit = [f for f in fam if f <= s]
        if not hit:
            return "SAT", None
        if core_mode == "first":
            return "UNSAT", [x for x in subset if x in hit[0]]
        return "UNSAT", list(subset)
    return oracle


BIG = 1e18


class Shrink(unittest.TestCase):
    def test_deletion_worst_case(self):
        ids = [(i, 1) for i in range(1, 9)]
        orc = family_oracle([{(2, 1), (5, 1)}, {(3, 1), (4, 1), (7, 1)}])
        r = cw.shrink(ids, orc, BIG, 10, 10)
        self.assertEqual(r["status"], "MINIMAL")
        self.assertEqual(r["core"], [(3, 1), (4, 1), (7, 1)])
        self.assertEqual(r["necessary"], [(3, 1), (4, 1), (7, 1)])

    def test_core_first(self):
        ids = [(i, 1) for i in range(1, 9)]
        orc = family_oracle([{(2, 1), (5, 1)}, {(3, 1), (4, 1), (7, 1)}], core_mode="first")
        r = cw.shrink(ids, orc, BIG, 10, 10)
        self.assertEqual((r["status"], r["core"]), ("MINIMAL", [(2, 1), (5, 1)]))
        # first call + one trim call (no smaller core) + two deletion calls
        self.assertEqual(r["calls"], 4)

    def test_sat_and_unknown(self):
        ids = [(1, 1), (2, 1)]
        self.assertEqual(cw.shrink(ids, family_oracle([{(3, 1)}]), BIG, 10, 10)["status"], "SAT")
        r = cw.shrink(ids, family_oracle([{(1, 1)}], unknown_at=2), BIG, 10, 10)
        self.assertEqual(r["status"], "UNKNOWN")

    def test_partial_when_a_call_times_out(self):
        ids = [(i, 1) for i in range(1, 6)]
        # every 3-element subset is undecided. Deleting 1 or 2 gives SAT (necessary), deleting 3
        # gives UNSAT (core 1, 2, 4, 5), deleting 4 or 5 leaves 3 elements: undecided.
        orc = family_oracle([{(1, 1), (2, 1)}], unknown_at=3)
        r = cw.shrink(ids, orc, BIG, 10, 10)
        self.assertEqual(r["status"], "PARTIAL")
        self.assertEqual(r["core"], [(1, 1), (2, 1), (4, 1), (5, 1)])
        self.assertEqual(r["necessary"], [(1, 1), (2, 1)])

    def test_resume_and_bug(self):
        ids = [(i, 1) for i in range(1, 9)]
        orc = family_oracle([{(3, 1), (4, 1), (7, 1)}])
        r = cw.shrink(ids, orc, BIG, 10, 10, core=[(3, 1), (4, 1), (6, 1), (7, 1), (8, 1)],
                      necessary=[(3, 1)])
        self.assertEqual((r["status"], r["core"]), ("MINIMAL", [(3, 1), (4, 1), (7, 1)]))
        r = cw.shrink(ids, family_oracle([{(9, 1)}]), BIG, 10, 10, core=[(1, 1)])
        self.assertEqual(r["status"], "BUG")

    def test_out_of_time(self):
        ticks = iter(range(1000))
        clock = lambda: next(ticks)            # one second per clock read
        ids = [(i, 1) for i in range(1, 9)]
        orc = family_oracle([{(3, 1), (4, 1), (7, 1)}])
        r = cw.shrink(ids, orc, 6, 10, 10, clock=clock)
        self.assertEqual(r["status"], "PARTIAL")
        self.assertTrue({(3, 1), (4, 1), (7, 1)} <= set(r["core"]))

    def test_q_summary(self):
        self.assertEqual(cw.q_summary([(8, 1), (4, 1), (8, 3)]), "4:1,8:2")


class Guarded(unittest.TestCase):
    def _sat(self, on, g=1):
        cnf, nv, var, sel = cw.guarded_cnf(TOY, TOUCH, ADDED, g)
        units = [[sel[qk]] if qk in on else [-sel[qk]] for qk in sorted(TOY)]
        return dpll(cnf + units), nv, sel

    def test_selectors(self):
        sat, nv, sel = self._sat(set())
        self.assertTrue(sat)
        self.assertEqual(sorted(sel.values()), [nv - 2, nv - 1, nv])
        self.assertTrue(self._sat({(4, 1)})[0])            # remove 8
        self.assertTrue(self._sat({(4, 1), (4, 3)})[0])    # remove 8
        self.assertTrue(self._sat({(8, 1)})[0])            # remove 4
        # any active class of speed q forbids removing q: these leave nothing to remove
        self.assertFalse(self._sat({(8, 1), (4, 3)})[0])
        self.assertFalse(self._sat({(4, 1), (8, 1)})[0])
        self.assertTrue(self._sat({(4, 1), (8, 1)}, g=0)[0])

    def test_matches_unguarded(self):
        for on in ([(4, 1)], [(4, 1), (4, 3)], [(4, 1), (8, 1)], [(4, 3), (8, 1)]):
            sub = {qk: TOY[qk] for qk in on}
            cnf, _nv, _var = vv.cnf_v(sub, TOUCH, ADDED, 1)
            self.assertEqual(dpll(cnf), self._sat(set(on))[0], on)


class RealOracle(unittest.TestCase):
    def test_toy_core(self):
        try:
            import sat_f
            ok, _note, _lib = sat_f.ensure_pysat(timeout=240)
        except Exception:  # pragma: no cover
            ok = False
        if not ok:
            self.skipTest("python-sat not available")
        cnf, _nv, _var, sel = cw.guarded_cnf(TOY, TOUCH, ADDED, 1)
        orc = cw.SelOracle(cnf, sel)
        try:
            self.assertEqual(orc([(4, 1), (4, 3)], 30)[0], "SAT")
            st, core = orc(sorted(TOY), 30)
            self.assertEqual(st, "UNSAT")
            self.assertTrue((8, 1) in set(core) and set(core) <= set(TOY))
            r = cw.shrink(sorted(TOY), orc, BIG, 30, 30)
        finally:
            orc.close()
        # the two minimal cores are {(4, 1), (8, 1)} and {(4, 3), (8, 1)}
        self.assertEqual(r["status"], "MINIMAL")
        self.assertIn(r["core"], ([(4, 1), (8, 1)], [(4, 3), (8, 1)]))


if __name__ == "__main__":
    unittest.main()
