# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests of verify_v.py (route 19v). No solver needed: CNFs are checked with a small DPLL here.

2026-11-30: test_untouched_own_speed corrected. Its first version expected the window [-rho, rho],
but rho = 128 * 81 / 10241 > 1 at N = 80, so the exact window is clipped to [-1, 1], which is what
verify_v.intervals_v returns (the code was right, the expected value was not)."""
import math
import unittest
from fractions import Fraction as F

import verify_v as vv

RULE_H80 = {"m": 2, "removed": [4, 16, 20, 36, 40, 96, 120],
            "rephased": {"8": ["0", "1"], "12": ["1/2", "-1/2"], "24": ["1/2", "1/2"],
                         "32": ["0", "-1"], "48": ["1/2", "1/2"], "60": ["1/2", "-1/2"],
                         "80": ["0", "1"], "160": ["0", "-1"]},
            "added": {"3": ["3/4", "0"], "5": ["3/4", "-1/2"], "9": ["3/4", "0"],
                      "15": ["3/4", "0"], "27": ["3/4", "0"], "45": ["3/4", "0"]}}
CLASSES_H80 = [(8, 1), (8, 3), (12, 1), (12, 5), (160, 1), (160, 3)]


def dpll(clauses, assign=None):
    """Tiny DPLL: True if the CNF is satisfiable extending `assign` {var: bool}."""
    assign = dict(assign or {})
    while True:
        unit = None
        for c in clauses:
            if any(assign.get(abs(x)) == (x > 0) for x in c):
                continue
            free = [x for x in c if abs(x) not in assign]
            if not free:
                return False
            if len(free) == 1:
                unit = free[0]
                break
        if unit is None:
            break
        assign[abs(unit)] = unit > 0
    for c in clauses:
        if any(assign.get(abs(x)) == (x > 0) for x in c):
            continue
        x = next(x for x in c if abs(x) not in assign)
        for val in (True, False):
            a2 = dict(assign)
            a2[abs(x)] = val
            if dpll(clauses, a2):
                return True
        return False
    return True


class Menus(unittest.TestCase):
    def test_rho(self):
        self.assertEqual(vv.rho_v(80, 1), F(128, 10241) * 81)
        self.assertEqual(vv.rho_v(80, 2), F(128, 128 * 79 + 1) * 81)

    def test_menu_h60(self):
        touch, fixed, added = vv.menu_v("h", 60, 405)
        self.assertEqual(touch, [4, 8, 12, 16, 20, 24, 32, 36, 40, 48, 60, 64, 72, 80, 96, 100,
                                 108, 120])
        self.assertEqual(added, [1, 3, 5, 9, 15, 27, 45, 81])
        self.assertEqual(len(fixed), 42)
        self.assertEqual(sorted(touch + fixed), list(range(2, 121, 2)))

    def test_menu_j75(self):
        touch, fixed, added = vv.menu_v("j", 75, 45)
        self.assertEqual(added, [1, 3, 5, 9, 15, 25, 45, 75, 125])
        self.assertEqual(touch, vv.menu_v("h", 75, 405)[0])
        self.assertEqual(len(touch), 21)
        self.assertIn(150, touch)
        self.assertEqual(vv.menu_v("h", 75, 2025)[2], [1, 3, 5, 9, 15, 25, 27, 45, 75, 81, 135])

    def test_menu_j80_is_g45(self):
        self.assertEqual(vv.menu_v("j", 80, 9), vv.menu_v("h", 80, 45))

    def test_parse_tag(self):
        self.assertEqual(vv.parse_tag("h80g2d225"), ("h", 80, 2, 225))
        self.assertEqual(vv.parse_tag("j75d45"), ("j", 75, 1, 45))
        self.assertEqual(vv.parse_tag("h75d2025"), ("h", 75, 1, 2025))
        with self.assertRaises(ValueError):
            vv.parse_tag("m80")

    def test_valid_class(self):
        touch = vv.menu_v("h", 75, 405)[0]
        self.assertTrue(vv.valid_class(8, 1, touch))
        self.assertFalse(vv.valid_class(8, 2, touch))
        self.assertTrue(vv.valid_class(150, 1, touch))
        self.assertFalse(vv.valid_class(150, 75, touch))
        self.assertFalse(vv.valid_class(28, 1, touch))


class Intervals(unittest.TestCase):
    def test_untouched_own_speed(self):
        # w = q = 8, k = 1: the position is 1 + z/81, within rho/81 of 1 exactly when |z| <= rho.
        # At N = 80, rho = 128 * 81 / 10241 > 1, so the window is all of [-1, 1].
        rho = vv.rho_v(80, 1)
        self.assertGreater(rho, 1)
        self.assertEqual(vv.intervals_v(8, 0, 0, 8, 1, 80, rho), [(F(-1), F(1))])
        self.assertEqual(vv.intervals_v(8, 0, 0, 8, 1, 80, F(1, 2)), [(F(-1, 2), F(1, 2))])

    def test_double_speed(self):
        rho = vv.rho_v(80, 1)
        self.assertEqual(vv.intervals_v(16, 0, 0, 8, 1, 80, rho), [(-rho / 2, rho / 2)])

    def test_half_shift_misses(self):
        rho = vv.rho_v(80, 1)
        self.assertEqual(vv.intervals_v(8, F(1, 2), 0, 8, 1, 80, rho), [])

    def test_matches_top_o(self):
        try:
            import top_o
        except Exception as e:  # pragma: no cover
            self.skipTest("top_o not importable: %r" % (e,))
        rho = vv.rho_v(80, 1)
        n = 0
        for w in (3, 8, 45, 160):
            for s0 in (F(0), F(1, 4), F(1, 2), F(3, 4)):
                for b in (F(-2), F(-1, 2), F(0), F(3, 2)):
                    for q, ks in ((8, (1, 3)), (12, (1, 5)), (160, (1, 79))):
                        for k in ks:
                            theirs = [(lo, hi) for lo, hi in
                                      top_o.z_intervals(w, s0, b, q, k, 80, rho) if lo < hi]
                            self.assertEqual(vv.intervals_v(w, s0, b, q, k, 80, rho), theirs,
                                             (w, s0, b, q, k))
                            n += 1
        self.assertEqual(n, 384)


class Clauses(unittest.TestCase):
    def test_minimal(self):
        got = vv.minimal([{1, 2}, {1}, {2, 3}, {1, 3}, {2, 3, 4}])
        self.assertEqual(got, {frozenset({1}), frozenset({2, 3})})

    def test_rule_h80_satisfies_rebuilt_clauses(self):
        touch, fixed, added = vv.menu_v("h", 80, 405)
        rho = vv.rho_v(80, 1)
        opts = vv.options(touch, added)
        cl = {qk: vv.clauses_v(qk[0], qk[1], 80, rho, touch, fixed, added, opts)
              for qk in CLASSES_H80}
        keys, removed, touched = vv.rule_keys(RULE_H80, touch, added)
        self.assertEqual(len(removed) - len([k for k in keys if k[0] == "o"]), 1)
        self.assertEqual(vv.violations(cl, keys, touched), [])
        # an empty clause (no option covers a segment) fails for every touched q
        self.assertEqual(vv.violations({(8, 1): {frozenset()}}, keys, touched), [(8, 1)])
        self.assertEqual(vv.violations({(8, 1): {frozenset()}}, keys, [12]), [])

    def test_matches_top_g(self):
        try:
            import top_g as tg
            import top_o as to
        except Exception as e:  # pragma: no cover
            self.skipTest("top_g not importable: %r" % (e,))
        touch, fixed, added = tg.menu_g(80, 405, tg.P5)
        self.assertEqual((touch, fixed, added), vv.menu_v("h", 80, 405))
        rho = to.rho_of(80, 1)
        self.assertEqual(rho, vv.rho_v(80, 1))
        for q, k in CLASSES_H80[:4]:
            th = tg.class_clauses_g(q, k, 80, rho, touch, fixed, added, tg.S0_TOUCH,
                                    tg.S0_ADDED, to.betas_of("h"))
            mine = vv.clauses_v(q, k, 80, rho, touch, fixed, added)
            self.assertEqual(vv.minimal(frozenset(c) for c in th), vv.minimal(mine), (q, k))

    def test_rule_outside_menu(self):
        touch, _fixed, added = vv.menu_v("h", 80, 405)
        bad = dict(RULE_H80, removed=[28])
        with self.assertRaises(ValueError):
            vv.rule_keys(bad, touch, added)


class Cnf(unittest.TestCase):
    def test_totalizer(self):
        for n in range(1, 7):
            for K in range(0, n + 1):
                pool = vv.Vars()
                xs = [pool.new() for _ in range(n)]
                cnf = []
                vv.totalizer_at_most(xs, K, pool, cnf)
                for mask in range(1 << n):
                    assign = {xs[i]: bool(mask >> i & 1) for i in range(n)}
                    cnt = bin(mask).count("1")
                    self.assertEqual(dpll(cnf, assign), cnt <= K, (n, K, mask))

    def test_totalizer_negative_literals(self):
        pool = vv.Vars()
        xs = [pool.new() for _ in range(4)]
        cnf = []
        vv.totalizer_at_most([-x for x in xs], 1, pool, cnf)   # at most one of xs false
        for mask in range(16):
            assign = {xs[i]: bool(mask >> i & 1) for i in range(4)}
            falses = 4 - bin(mask).count("1")
            self.assertEqual(dpll(cnf, assign), falses <= 1, mask)

    def _toy(self, cls, g, keys, removed):
        touch, added = [4], [1]
        opts = vv.options(touch, added)
        cnf, nv, var = vv.cnf_v(cls, touch, added, g, opts)
        units = vv.rule_units(var, keys, removed, touch, added, opts)
        return dpll(cnf + units)

    def test_toy_gain(self):
        o = ("o", 1, F(1, 4), F(0))
        self.assertTrue(self._toy({}, 1, set(), [4]))            # remove 4: gain 1
        self.assertFalse(self._toy({}, 1, {("u", 4)}, []))        # untouched: gain 0
        self.assertFalse(self._toy({}, 1, {o}, [4]))              # remove 4, add 1: gain 0
        self.assertTrue(self._toy({}, 0, {o}, [4]))
        self.assertFalse(self._toy({}, 1, {("e", 4, F(1, 2), F(0)), ("u", 4)}, []))  # two choices

    def test_toy_clause(self):
        empty = {(4, 1): {frozenset()}}                      # 4 cannot be touched
        self.assertFalse(self._toy(empty, 1, set(), [4]))
        self.assertTrue(self._toy(empty, 0, {("u", 4)}, []))
        need = {(4, 1): {frozenset({("o", 1, F(3, 4), F(1, 2))})}}
        self.assertTrue(self._toy(need, 0, {("o", 1, F(3, 4), F(1, 2))}, [4]))
        self.assertFalse(self._toy(need, 0, {("o", 1, F(1, 4), F(1, 2))}, [4]))

    def test_decode(self):
        touch, added = [4, 8], [1]
        opts = vv.options(touch, added)
        _cnf, _nv, var = vv.cnf_v({}, touch, added, 1, opts)
        model = [var[("r", 4)], var[("e", 8, F(1, 2), F(-1))], var[("o", 1, F(3, 4), F(0))]]
        rj = vv.decode_v(model, var)
        self.assertEqual(rj["removed"], [4])
        self.assertEqual(rj["rephased"], {"8": ["1/2", "-1"]})
        self.assertEqual(rj["added"], {"1": ["3/4", "0"]})


class Probe(unittest.TestCase):
    def test_order_and_implied(self):
        src = {"h80d405": ([], "FOUND", RULE_H80, None),
               "h75d2025": ([], "INFEASIBLE", None, None),
               "h75d405": ([], "INFEASIBLE", None, None),
               "h75d225": ([], "INFEASIBLE", None, "h75d2025"),
               "h60d405": ([], "INFEASIBLE", None, None),
               "j75d45": ([], "INFEASIBLE", None, None)}
        self.assertEqual(vv.order_of(src), ["h80d405", "j75d45", "h60d405", "h75d2025",
                                            "h75d405"])
        self.assertEqual(vv.implied_notes(src), ["h75d225<=h75d2025:ok"])


if __name__ == "__main__":
    unittest.main()
