# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""cnf_x.py: route 35 of MV2's shifted Lonely Runner search (PREREG_rules_bo.md).

Glucose 4.1 with NO cuts, on the two staircases that are still open after routes 32-34 decided
base 4 (RESULTS_rules_bn.md):

  every speed, base 2   route 33 decided W <= 48 by CP-SAT with layer cuts (RESULTS_rules_bm.md),
                        which rest on the odd-part lemma; W = 56 and above stayed UNKNOWN.
  3-smooth, base 6      route 30 left W = 324, 432, 486 UNKNOWN by CP-SAT (RESULTS_rules_bj.md).
                        Poliakova's rule tripled has W = 576; no 3-smooth multiple of 6 lies in
                        487..575, so W = 570 split by the top (<= 324, 384, 432, 486) is the whole
                        question below the tripled rule. The lemma gives no cut here (3 divides
                        the base), so a cut-free solver is the natural one.

Same encoding as every lrule route (lrule.encode as committed in f79a515, with lrule_t's top
split, 5a80dfa), written as plain CNF by cnf_check.to_cnf (5a80dfa, unchanged; it leaves every
cut out). Checks, in this order (each result goes to /out/cnf_x.json as soon as it is known):

  P2all_assumed   base 2, every speed, W 192, Poliakova's rule assumed       must be SAT
  C2_L48          base 2, every speed, W 48                                 expect UNSAT (cut-free
                  second solver for route 33's cap)
  C2_L56_all      base 2, every speed, W 56, no split                        expect UNSAT
  P6_assumed      base 6, 3-smooth, W 576, Poliakova's rule tripled assumed  must be SAT
  S6_L324         base 6, 3-smooth, W 324                                    expect UNSAT
  S6w570_t324 / _t384 / _t432 / _t486   base 6, W 570, split by the top      expect UNSAT
  S6w570_all      base 6, W 570, no split                                    expect UNSAT
  C2_L56_t48 / _t50 / _t52 / _t54 / _t56   base 2, W 56, split by the top    expect UNSAT
A SAT answer is decoded and re-checked by lrule.eval_enc and the exact lrule.local_check; a valid
rule would be a new local rule below Poliakova's (and, in base 2 with every speed, the first of
its kind). Every error is recorded and the script still exits 0.
"""
import argparse
import json
import os
import time
import traceback

import cnf_check
import lrule
import lrule_t

MENU = {"D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8}
TOPS6_ABOVE_324 = (384, 432, 486)
TOPS2_ABOVE_48 = (50, 52, 54, 56)

CHECKS_X = (
    # tag, Lmax, base, smooth, conflict budget, expect, factor of Poliakova's rule assumed (or None)
    ("P2all_assumed", 192, 2, None, 2000000, "SAT", 1),
    ("C2_L48", 48, 2, None, 30000000, "UNSAT", None),
    ("C2_L56_all", 56, 2, None, 40000000, "UNSAT", None),
    ("P6_assumed", 576, 6, 3, 2000000, "SAT", 3),
    ("S6_L324", 324, 6, 3, 30000000, "UNSAT", None),
    ("S6w570_t324", 570, 6, [3, 324, 6, False], 20000000, "UNSAT", None),
    ("S6w570_t384", 570, 6, [3, 384, 6, True], 20000000, "UNSAT", None),
    ("S6w570_t432", 570, 6, [3, 432, 6, True], 20000000, "UNSAT", None),
    ("S6w570_t486", 570, 6, [3, 486, 6, True], 20000000, "UNSAT", None),
    ("S6w570_all", 570, 6, 3, 30000000, "UNSAT", None),
    ("C2_L56_t48", 56, 2, [None, 48, 2, False], 15000000, "UNSAT", None),
    ("C2_L56_t50", 56, 2, [None, 50, 2, True], 15000000, "UNSAT", None),
    ("C2_L56_t52", 56, 2, [None, 52, 2, True], 15000000, "UNSAT", None),
    ("C2_L56_t54", 56, 2, [None, 54, 2, True], 15000000, "UNSAT", None),
    ("C2_L56_t56", 56, 2, [None, 56, 2, True], 15000000, "UNSAT", None),
)


def smooth_multiples(W, base=4, P=3):
    """The base speeds up to W that the P-smooth menu can touch (every one if P is None)."""
    return [e for e in range(base, W + 1, base) if lrule_t._ORIG_SMOOTH(e, P)]


def run_check(tag, L, base, sm, budget, factor):
    enc = lrule.encode(L, 1, D=MENU["D"], beta_den=MENU["beta_den"], beta_max=MENU["beta_max"],
                       ratio=MENU["ratio"], smooth=sm, base=base)
    rec = {"touch": len(enc["touch"]), "odds": len(enc["odds"]), "duty_classes": enc["n_classes"],
           "forced_top": enc.get("forced_top")}
    assume = None
    if factor:
        rule = lrule.POLIAKOVA if factor == 1 else lrule.scale_rule(lrule.POLIAKOVA, factor)
        ok, why = lrule.eval_enc(enc, lrule.assignment(rule, enc))
        rec["assumed_rule_eval"] = [ok, why]
        _cls, vid, _nv = cnf_check.to_cnf(enc)
        del _cls
        assume = cnf_check.assume_rule(rule, enc, vid)
    rec.update(cnf_check.check(enc, budget, assume))
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_cnf_x")
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--scale", type=float, default=1.0, help="multiplies every conflict budget")
    a = ap.parse_args(argv)
    lrule_t.install()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "cnf_x.json")
    res = {"route": 35, "menu": MENU,
           "tops6_le_570": smooth_multiples(570, base=6),
           "tops2_le_56": smooth_multiples(56, base=2, P=None), "checks": []}
    try:
        import pysat
        res["pysat"] = getattr(pysat, "__version__", "?")
    except Exception as ex:  # noqa: BLE001
        res["pysat_error"] = repr(ex)
    here = os.path.dirname(os.path.abspath(__file__))
    fetched = os.path.join(here, "fetched.json")
    if os.path.exists(fetched):
        with open(fetched, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)
    for tag, L, base, sm, budget, expect, factor in CHECKS_X:
        if a.only and tag not in a.only:
            continue
        rec = {"tag": tag, "Lmax": L, "base": base, "smooth": sm, "expect": expect}
        t0 = time.time()
        try:
            rec.update(run_check(tag, L, base, sm, int(budget * a.scale), factor))
            rec["as_expected"] = rec["status"] == expect
        except Exception as ex:  # noqa: BLE001
            rec["error"] = repr(ex)
            rec["trace"] = traceback.format_exc()[-1500:]
        rec["wall_s"] = round(time.time() - t0, 1)
        res["checks"].append(rec)
        print("CNFX %s %s expect=%s %ss" % (tag, rec.get("status", "ERROR"), expect,
                                            rec.get("seconds")), flush=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, default=str)


if __name__ == "__main__":
    main()
