# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests of long_v.py (no solver)."""
import unittest

import long_v as lv

SRC = {"h80d405": ([], "FOUND", {}, None), "h75d2025": ([], "INFEASIBLE", None, None),
       "h90d405": ([], "INFEASIBLE", None, None)}


class Plan(unittest.TestCase):
    def test_split(self):
        self.assertEqual(lv.split_tags(" h75d2025, ,h90d405 "), ["h75d2025", "h90d405"])
        self.assertEqual(lv.split_tags(None), [])

    def test_plan(self):
        tags = ["h75d2025", "h90d405", "x1"]
        cores = ["h60d405", "h75d2025"]
        vt, ct = lv.plan(tags, cores, SRC, {"v": {}, "w": {}})
        self.assertEqual(vt, ["h80d405", "h75d2025", "h90d405"])
        self.assertEqual(ct, ["h75d2025"])
        st = {"v": {"h80d405": {"status": "SANE"}, "h75d2025": {"status": "UNKNOWN"}},
              "w": {"h75d2025": {"status": "MINIMAL"}}}
        vt, ct = lv.plan(tags, cores, SRC, st)
        self.assertEqual(vt, ["h75d2025", "h90d405"])
        self.assertEqual(ct, [])
        st["w"]["h75d2025"]["status"] = "PARTIAL"
        self.assertEqual(lv.plan(tags, cores, SRC, st)[1], ["h75d2025"])


if __name__ == "__main__":
    unittest.main()
