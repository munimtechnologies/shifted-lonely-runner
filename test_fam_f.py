# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for fam_f.py (route 37). Needs the files fetch_f.py fetches (gadget.py and the modules it
imports, and Ma's ma_certs.json). Standard library only."""
import os
import unittest
from fractions import Fraction as F

import fam_f


class TestRoute37(unittest.TestCase):
    def test_family_has_n_distinct_speeds_on_every_open_size(self):
        for n in range(58, 95):
            v = fam_f.family_speeds(n)
            self.assertIsNotNone(v, n)
            self.assertEqual(len(v), n)
            self.assertEqual(max(v), 2 * (n + 1))
            for w in (8, 32, 96):
                self.assertNotIn(w, v)
            self.assertIn(3, v)
            self.assertIn(9, v)

    def test_groups_split_the_open_sizes(self):
        g = fam_f.GROUP64 + fam_f.GROUP66
        self.assertEqual(len(g), len(set(g)))
        self.assertEqual(sorted(g + [64, 66]), fam_f.OPEN_BEFORE)
        self.assertEqual(len(fam_f.OPEN_BEFORE), 32)

    def test_start_config_shifts(self):
        tmpl = {2: 0.1, 4: 0.2, 130: 0.9, 3: 0.75, 9: 0.75}
        v, s, extra = fam_f.start_config_f(65, tmpl, 1.0 / 66)
        self.assertEqual(extra, [])
        sh = dict(zip(v, s))
        self.assertEqual(sh[132], 0.9)     # the new top takes the template top's shift
        self.assertEqual(sh[130], 0.0)     # the old top is an ordinary even speed now
        self.assertEqual(sh[2], 0.1)
        self.assertEqual(sh[6], 0.0)       # not in the template
        self.assertEqual(sh[3], 0.75)

    def test_to_cert(self):
        c = {"n": 2, "shift_den": 10000, "speeds": [2, 3], "shift_num": [0, 2500]}
        cert = fam_f.to_cert(c)
        self.assertEqual(cert["R"], "1/3")
        self.assertEqual(cert["runners"], [[2, "0"], [3, "1/4"]])
        self.assertEqual(F(cert["runners"][1][1]), F(1, 4))

    def test_ma_file_is_the_family(self):
        path = os.path.join(fam_f.HERE, "ma_certs.json")
        if not os.path.exists(path):
            self.skipTest("ma_certs.json not fetched")
        cs = fam_f.ma_certs(path)
        self.assertEqual(sorted(int(c["n"]) for c in cs), [64, 66])
        for c in cs:
            self.assertEqual(sorted(c["speeds"]), fam_f.family_speeds(int(c["n"])))


if __name__ == "__main__":
    unittest.main()
