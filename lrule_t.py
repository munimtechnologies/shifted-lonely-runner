# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lrule_t.py: route 31 of MV2's shifted Lonely Runner search (PREREG_rules_bk.md).

Route 30 (RESULTS_rules_bj.md) found, by CP-SAT, that no 3-smooth Poliakova-type local rule in
base 4 with W <= 216 exists in its menu, but left W <= 288 and W <= 324 undecided. In base 4 the
3-smooth multiples of 4 above 216 and below the doubled Poliakova rule's 384 are only 256, 288 and
324. So "is there a rule with W <= 324?" splits exactly by the largest touched speed (the TOP):
top <= 216, top = 256, top = 288, top = 324, each with the full base 4, 8, ..., W present (every
untouched base runner, 3-smooth or not, still helps at shift 0). Forcing the top makes each piece
smaller than the capped problem; together the pieces are equivalent to it.

How (no change to the published solver): lrule.encode() takes the tier's "smooth" value and only
passes it to smooth_ok(). This file lets "smooth" also be a list [P, top, base, forced]: a speed
is touchable/addable iff it is P-smooth and, if it is a base speed, at most top. With forced true,
one unit clause "the top speed is touched" (not kept) is added to the encoding. Everything else
(the encoding, CP-SAT call, exact local_check of every duty k, direct exact cover checks for every
N from W/4 to 96 + gain) is lrule.py v3 exactly as committed in f79a515.

Tiers (base 4, alphas in quarters, betas in halves within [-2, 2], helpers up to 8q, gain 1,
added speeds 3-smooth and at most W):
  T4h_W384_t384  sanity: W 384, top forced 384, hinted with Poliakova's rule doubled
  T4w288_t216 / _t256 / _t288           W 288
  T4w324_t216 / _t256 / _t288 / _t324   W 324
Any rule with W <= 324 gives counterexamples for every n >= W/4 - 1, i.e. n >= 80 or lower: new
sizes 81, 84..94 at least.
"""
import argparse
import json
import os
import shutil

import lrule

_ORIG_SMOOTH = getattr(lrule, "_orig_smooth_ok", lrule.smooth_ok)
_ORIG_ENCODE = getattr(lrule, "_orig_encode", lrule.encode)
lrule._orig_smooth_ok = _ORIG_SMOOTH
lrule._orig_encode = _ORIG_ENCODE


def smooth_top(w, P):
    """lrule.smooth_ok, extended: P may be [P, top, base, forced]; base speeds above top are then
    not touchable (they stay as untouched helpers)."""
    if isinstance(P, (list, tuple)):
        if w % P[2] == 0 and w > P[1]:
            return False
        return _ORIG_SMOOTH(w, P[0])
    return _ORIG_SMOOTH(w, P)


def encode_top(*args, **kw):
    """lrule.encode, plus the unit clause 'top is touched' when the tier forces its top."""
    enc = _ORIG_ENCODE(*args, **kw)
    P = kw.get("smooth")
    if isinstance(P, (list, tuple)) and len(P) > 3 and P[3]:
        name = "k:%d" % P[1]
        if name not in enc["names"]:
            raise ValueError("forced top %d is not touchable" % P[1])
        enc["clauses"].append([(name, False)])
        enc["forced_top"] = P[1]
    return enc


def _t(family, W, top, forced, minutes, hint=None):
    t = {"tag": "%s_t%d" % (family, top), "family": family, "base": 4, "Lmax": W, "gain": 1,
         "D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8, "smooth": [3, top, 4, forced],
         "minutes": minutes, "minimise": False}
    if hint:
        t["hint"] = hint
    return t


ROUTE31 = (
    [_t("T4h_W384", 384, 384, True, 4, hint="P4")]
    + [_t("T4w288", 288, 216, False, 12), _t("T4w288", 288, 256, True, 12),
       _t("T4w288", 288, 288, True, 12)]
    + [_t("T4w324", 324, 216, False, 30), _t("T4w324", 324, 256, True, 30),
       _t("T4w324", 324, 288, True, 30), _t("T4w324", 324, 324, True, 30)]
)


def install():
    """Patch lrule (idempotent) and add the route-31 tiers."""
    lrule.smooth_ok = smooth_top
    lrule.encode = encode_top
    have = {t["tag"] for t in lrule.TIERS}
    lrule.TIERS = list(lrule.TIERS) + [t for t in ROUTE31 if t["tag"] not in have]
    return lrule.TIERS


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_lrule_t")
    ap.add_argument("--minutes", type=float, default=170)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", nargs="*", default=["T4h_W384", "T4w288", "T4w324"])
    ap.add_argument("--max-literals", type=int, default=lrule.MAX_LITERALS)
    a = ap.parse_args(argv)
    install()
    os.makedirs(a.out, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "fetched.json")
    if os.path.exists(src):
        shutil.copy(src, os.path.join(a.out, "fetched.json"))
    with open(os.path.join(a.out, "route31_tiers.json"), "w", encoding="utf-8") as fh:
        json.dump({"lrule_version": lrule.VERSION, "tiers": ROUTE31}, fh, indent=1, sort_keys=True)
    lrule.run(a.out, a.minutes, a.workers, a.only, a.max_literals)


if __name__ == "__main__":
    main()
