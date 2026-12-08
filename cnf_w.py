# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""cnf_w.py: route 34 of MV2's shifted Lonely Runner search (PREREG_rules_bn.md).

A second solver for the LAST open base-4 window, WITHOUT the odd-part layer cuts.

Route 32 (lrule_u.py, PREREG_rules_bl.md) asks CP-SAT whether a 3-smooth Poliakova-type local rule
in base 4 can live on a base 4..W with W <= 380, split by the largest touched speed (216 or less,
256, 288, 324: the only 3-smooth multiples of 4 above 216 and at most 380), and it adds the layer
cuts that rest on the odd-part lemma (LEMMA_odd_part.md) and on route 30's decided cap.

Here the same encoding (lrule.encode as committed in f79a515, with lrule_t's top split, 5a80dfa)
is written as plain CNF by cnf_check.to_cnf (5a80dfa, unchanged) and given to Glucose 4.1 through
PySAT. to_cnf leaves every cut out, so an UNSAT answer here does not depend on the lemma at all.

Checks, in this order (each result goes to /out/cnf_w.json as soon as it is known):
  P4_assumed      W 384, Poliakova's rule doubled assumed literal by literal: must be SAT
                  (the encoding holds the rule the question is about)
  T4w380_t216     W 380, every touched speed <= 216                   expect UNSAT
  T4w380_t256     W 380, top 256 touched, nothing above it touched    expect UNSAT
  T4w380_t288     W 380, top 288 touched                              expect UNSAT
  T4w380_t324     W 380, top 324 touched                              expect UNSAT
  T4w380_all      W 380, no split (the whole question in one call)    expect UNSAT
A SAT answer is decoded and re-checked by lrule.eval_enc and the exact lrule.local_check; a valid
rule would be a 3-smooth base-4 rule below Poliakova's doubled one (and would mean CP-SAT and the
lemma's cuts were wrong). Every error is recorded and the script still exits 0.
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
TOPS_ABOVE_216 = (256, 288, 324)

CHECKS_W = (
    # tag, Lmax, smooth, conflict budget, expect, factor of Poliakova's rule assumed (or None)
    ("P4_assumed", 384, 3, 2000000, "SAT", 2),
    ("T4w380_t216", 380, [3, 216, 4, False], 15000000, "UNSAT", None),
    ("T4w380_t256", 380, [3, 256, 4, True], 15000000, "UNSAT", None),
    ("T4w380_t288", 380, [3, 288, 4, True], 15000000, "UNSAT", None),
    ("T4w380_t324", 380, [3, 324, 4, True], 15000000, "UNSAT", None),
    ("T4w380_all", 380, 3, 15000000, "UNSAT", None),
)


def smooth_multiples(W, base=4, P=3):
    """The base speeds up to W that the 3-smooth menu can touch."""
    return [e for e in range(base, W + 1, base) if lrule_t._ORIG_SMOOTH(e, P)]


def run_check(tag, L, sm, budget, factor):
    enc = lrule.encode(L, 1, D=MENU["D"], beta_den=MENU["beta_den"], beta_max=MENU["beta_max"],
                       ratio=MENU["ratio"], smooth=sm, base=4)
    rec = {"touch": len(enc["touch"]), "odds": len(enc["odds"]), "duty_classes": enc["n_classes"],
           "forced_top": enc.get("forced_top")}
    assume = None
    if factor:
        rule = lrule.scale_rule(lrule.POLIAKOVA, factor)
        ok, why = lrule.eval_enc(enc, lrule.assignment(rule, enc))
        rec["assumed_rule_eval"] = [ok, why]
        _cls, vid, _nv = cnf_check.to_cnf(enc)
        del _cls
        assume = cnf_check.assume_rule(rule, enc, vid)
    rec.update(cnf_check.check(enc, budget, assume))
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_cnf_w")
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--scale", type=float, default=1.0, help="multiplies every conflict budget")
    a = ap.parse_args(argv)
    lrule_t.install()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "cnf_w.json")
    res = {"route": 34, "menu": MENU, "base": 4, "smooth": 3,
           "tops_le_380": smooth_multiples(380), "checks": []}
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
    for tag, L, sm, budget, expect, factor in CHECKS_W:
        if a.only and tag not in a.only:
            continue
        rec = {"tag": tag, "Lmax": L, "smooth": sm, "expect": expect}
        t0 = time.time()
        try:
            rec.update(run_check(tag, L, sm, int(budget * a.scale), factor))
            rec["as_expected"] = rec["status"] == expect
        except Exception as ex:  # noqa: BLE001
            rec["error"] = repr(ex)
            rec["trace"] = traceback.format_exc()[-1500:]
        rec["wall_s"] = round(time.time() - t0, 1)
        res["checks"].append(rec)
        print("CNFW %s %s expect=%s %ss" % (tag, rec.get("status", "ERROR"), expect,
                                            rec.get("seconds")), flush=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, default=str)


if __name__ == "__main__":
    main()
