# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lrule_s.py: route 30 of MV2's shifted Lonely Runner search (PREREG_rules_bj.md).

Is there a 3-smooth Poliakova-type local rule in base 4 or base 6 that beats her rule scaled up?

Poliakova's 9 -> 8 rule (arXiv:2609.23952) needs the base 2..192, so it gives counterexamples
for n >= 95. Multiplying every speed by m gives a local rule on the base 2m, 4m, ..., 192m that
again gives n >= 95. In base 2 the 3-smooth menu is decided in seconds: L = 192 is optimal
(RESULTS_rules_bh.md). In base 4 the solver could not prove that 384 is optimal (best bound 12
after 367 s, RESULTS_rules_bh_m.md). A base-b local rule with largest touched speed L <= W gives
counterexamples for every n >= W/b - 1, so a 3-smooth base-4 rule with L <= 324 or a base-6 rule
with L <= 486 would give new sizes in 58..94 (n >= 80), and one with L <= 216 (base 4) or 324
(base 6) would settle the whole range.

This file adds only tiers and one hint to lrule.py v3, which is used unchanged as committed in
f79a515 (fetch_lrule.py downloads it and records its sha256). The exact criterion, the encoding,
the solver call and the verification (local_check over every duty k in exact arithmetic, then a
direct exact cover check for every N from W/b to 96 + gain) are lrule.py's.

Tiers (feasibility unless marked; every removed, rephased, added or helping speed is 3-smooth and
at most the cap; alphas in 1/D, betas in halves within [-2, 2], helpers up to 8q):
  A576s3b6  base 6, D 12, cap 576, hinted with Poliakova's rule tripled, minimise L (sanity)
  S4        base 4, D 4,  caps 216, 288, 324
  S4e       base 4, D 8,  cap 324
  S4c       base 4, D 4,  cap 324, covering-length cuts and linearization level 2
  S6        base 6, D 12, caps 324, 432, 486
"""
import argparse
import json
import os
import shutil

import lrule

HINT_P6 = ("P6", (lrule.POLIAKOVA, 3))  # every speed tripled: a base-6 rule with L = 576


def _s(family, base, steps, D, cuts=False, lin=None):
    out = []
    for L, m in steps:
        t = {"tag": "%s_L%d" % (family, L), "family": family, "base": base, "Lmax": L, "gain": 1,
             "D": D, "beta_den": 2, "beta_max": 2, "ratio": 8, "smooth": 3, "minutes": m,
             "minimise": False}
        if cuts:
            t["cuts"] = True
            t["lin"] = lin
        out.append(t)
    return out


ROUTE30 = (
    [{"tag": "A576s3b6", "family": "A576s3b6", "base": 6, "Lmax": 576, "gain": 1, "D": 12,
      "beta_den": 2, "beta_max": 2, "ratio": 8, "smooth": 3, "minutes": 6, "minimise": True,
      "hint": "P6"}]
    + _s("S4", 4, [(216, 10), (288, 20), (324, 35)], D=4)
    + _s("S4e", 4, [(324, 25)], D=8)
    + _s("S4c", 4, [(324, 25)], D=4, cuts=True, lin=2)
    + _s("S6", 6, [(324, 10), (432, 20), (486, 35)], D=12)
)


def install():
    """Add the route-30 hint and tiers to lrule (idempotent)."""
    lrule.HINTS[HINT_P6[0]] = HINT_P6[1]
    have = {t["tag"] for t in lrule.TIERS}
    lrule.TIERS = list(lrule.TIERS) + [t for t in ROUTE30 if t["tag"] not in have]
    return lrule.TIERS


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_lrule_s")
    ap.add_argument("--minutes", type=float, default=200)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", nargs="*", default=["A576s3b6", "S4", "S4e", "S4c", "S6"])
    ap.add_argument("--max-literals", type=int, default=lrule.MAX_LITERALS)
    a = ap.parse_args(argv)
    install()
    os.makedirs(a.out, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "fetched.json")
    if os.path.exists(src):
        shutil.copy(src, os.path.join(a.out, "fetched.json"))
    with open(os.path.join(a.out, "route30_tiers.json"), "w", encoding="utf-8") as fh:
        json.dump({"lrule_version": lrule.VERSION, "tiers": ROUTE30}, fh, indent=1, sort_keys=True)
    lrule.run(a.out, a.minutes, a.workers, a.only, a.max_literals)


if __name__ == "__main__":
    main()
