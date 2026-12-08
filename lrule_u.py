# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lrule_u.py: route 32 of MV2's shifted Lonely Runner search (PREREG_rules_bl.md).

The odd-part lemma (LEMMA_odd_part.md): let a local rule have base step b and shifts
alpha + beta*delta with every alpha in (1/D)Z. For every d with gcd(d, b*D) = 1, keep only the
rule's speeds that are multiples of d and divide them by d: the result (the d-part) is again a
local rule, on the base b..b*floor(W/(b*d)). Reason: a helper w of a duty (q, k) has
w*k/q + alpha an integer, so q divides D*w*k; when d divides q and k is prime to d this forces
d | w. So a touched speed is only ever helped by speeds whose part prime to b*D is a multiple of
its own.

Consequence used here. Route 30 (RESULTS_rules_bj.md) decided, by CP-SAT, that the 3-smooth
base-4 menu has no rule of gain >= 1 on the base 4..216. The d-part of a menu rule on the base
4..W is a menu rule on a base inside 4..216 whenever W <= 216*d, so its gain is at most 0:

    #(removed speeds divisible by d)  <=  #(added speeds divisible by d)      (d = 3, 9, 27, 81)

These LAYER CUTS are sound extra constraints for every tier with W <= 648; they rest on the
lemma and on route 30's decided cap (one solver so far; route 31 re-checks it with Glucose).
With them the whole gain of a rule has to come from the powers of two.

Tiers (base 4, alphas in quarters, betas in halves within [-2, 2], helpers up to 8q, gain 1,
3-smooth speeds, added speeds at most W), all with layer cuts d = 3, 9, 27, 81 unless noted:
  U4h_W384_t384   sanity: W 384, top forced 384, hinted with Poliakova's rule doubled
  U4w380_t216 / _t256 / _t288 / _t324    W 380 (the last base before the doubled rule's 384),
                                          split exactly by the largest touched speed
  N4w380_t256     the t256 piece without layer cuts (twin, to measure what the cuts do)
The local criterion only gets easier as W grows, so the four U4w380 pieces together decide
every W <= 380: "is Poliakova's rule doubled the smallest 3-smooth local rule in base 4?".

The solver, the encoding, the exact local_check and the direct exact cover checks are lrule.py
v3 exactly as committed in f79a515 (fetched by fetch_u.py); this file only patches
lrule.smooth_ok and lrule.encode, which lrule looks up at call time.
"""
import argparse
import json
import os
import shutil
from math import gcd

import lrule

_ORIG_SMOOTH = getattr(lrule, "_orig_smooth_ok", lrule.smooth_ok)
_ORIG_ENCODE = getattr(lrule, "_orig_encode", lrule.encode)
lrule._orig_smooth_ok = _ORIG_SMOOTH
lrule._orig_encode = _ORIG_ENCODE

# (base, P) -> (cap, where it was decided): no menu rule of gain >= 1 on the base b..cap, menu
# D = 4, betas in halves within [-2, 2], helpers up to 8q, P-smooth speeds.
DECIDED = {(4, 3): (216, "S4_L216, RESULTS_rules_bj.md (CP-SAT INFEASIBLE)")}
LAYERS = [3, 9, 27, 81]


# ----------------------------------------------------------------------------------------------
# the lemma, as code

def d_part(rule, d):
    """The speeds of the rule that are multiples of d, divided by d, with the same shifts."""
    r = lrule.norm_rule(rule)
    return {"removed": [e // d for e in r["removed"] if e % d == 0],
            "rephased": {e // d: ab for e, ab in r["rephased"].items() if e % d == 0},
            "added": {o // d: ab for o, ab in r["added"].items() if o % d == 0}}


def part_base(W, d, base):
    """Top of the base of the d-part: base * floor(W / (base * d))."""
    return base * (W // (base * d))


def alpha_den(rule):
    """Least common denominator of the rule's alphas."""
    r = lrule.norm_rule(rule)
    D = 1
    for a, _b in list(r["rephased"].values()) + list(r["added"].values()):
        D = D * a.denominator // gcd(D, a.denominator)
    return D


def lemma_check(rule, W, base, ds):
    """Exact check of the lemma on one rule: is every d-part a local rule on its base?
    Returns a list of records (d, base top, gain of the part, ok)."""
    out = []
    D = alpha_den(rule)
    for d in ds:
        if gcd(d, base * D) != 1:
            out.append({"d": d, "skipped": "d is not prime to base * D"})
            continue
        part = d_part(rule, d)
        Wd = part_base(W, d, base)
        ok, fail = lrule.local_check(part, Wd, base)
        out.append({"d": d, "W_part": Wd, "gain_part": lrule.gain_of(part), "ok": ok,
                    "fail": fail, "part": lrule.fmt_rule(part)})
    return out


LEMMA_CASES = (
    # name, speed factor applied to Poliakova's rule, base, W, d values
    ("poliakova_base2", 1, 2, 192, (3, 9, 5)),
    ("poliakova_doubled_base4", 2, 4, 384, (3, 9, 27)),
    ("poliakova_x5_base2", 5, 2, 960, (3, 5, 15, 9)),
    ("poliakova_x10_base4", 10, 4, 1920, (3, 5, 15)),
)


def lemma_report():
    rep = []
    for name, factor, base, W, ds in LEMMA_CASES:
        rule = lrule.scale_rule(lrule.POLIAKOVA, factor)
        whole_ok = lrule.local_check(rule, W, base)[0]
        rep.append({"case": name, "base": base, "W": W, "whole_rule_ok": whole_ok,
                    "gain": lrule.gain_of(rule), "parts": lemma_check(rule, W, base, ds)})
    return rep


# ----------------------------------------------------------------------------------------------
# patches

def smooth_u(w, P):
    """lrule.smooth_ok, extended. P may be a dict {"P", "top", "base", "forced", "layers"} or the
    route-31 list [P, top, base, forced]: base speeds above top are then not touchable (they
    stay in the base as untouched helpers)."""
    if isinstance(P, dict):
        if w % P["base"] == 0 and w > P["top"]:
            return False
        return _ORIG_SMOOTH(w, P["P"])
    if isinstance(P, (list, tuple)):
        if w % P[2] == 0 and w > P[1]:
            return False
        return _ORIG_SMOOTH(w, P[0])
    return _ORIG_SMOOTH(w, P)


def check_premise(enc, P, d):
    """Raise ValueError unless the layer cut for d is sound for this encoding: the lemma applies
    (gcd(d, base * D) = 1) and the d-part lands inside a decided cap of the same menu."""
    base, D = enc["base"], enc["D"]
    if d < 2 or gcd(d, base * D) != 1:
        raise ValueError("layer %d: needs d >= 2 prime to base * D = %d" % (d, base * D))
    key = (base, P)
    if key not in DECIDED:
        raise ValueError("layer %d: no decided cap for base %d, %s-smooth" % (d, base, P))
    cap = DECIDED[key][0]
    if (enc["D"], enc["beta_den"], enc["beta_max"], enc["ratio"]) != (4, 2, 2, 8):
        raise ValueError("layer %d: menu differs from the decided one" % d)
    if max(enc["Lmax"], enc["Omax"]) > cap * d:
        raise ValueError("layer %d: W = %d is above %d * %d" % (d, enc["Lmax"], cap, d))
    return cap


def layer_cut(enc, d):
    """(escape name, rhs, {name: coefficient}) for  sum(added, d | speed) - sum(removed, d | speed)
    >= 0, in the form lrule.solve and lrule.eval_enc use for cuts (the escape 'TRUE' times
    rhs 0 adds nothing). None when no touchable speed is a multiple of d."""
    terms = {}
    for e in enc["touch"]:
        if e % d == 0:
            terms["r:%d" % e] = -1
    if not terms:
        return None
    for g in enc["at_most_one"]:
        if int(g[0].split(":")[1]) % d == 0:
            for x in g:
                terms[x] = 1
    return ("TRUE", 0, terms)


def encode_u(*args, **kw):
    """lrule.encode, plus the unit clause 'top is touched' when the tier forces its top and the
    layer cuts the tier asks for."""
    enc = _ORIG_ENCODE(*args, **kw)
    P = kw.get("smooth")
    forced, top, layers, prime = False, None, [], None
    if isinstance(P, dict):
        forced, top, layers, prime = bool(P.get("forced")), P["top"], list(P.get("layers") or []), P["P"]
    elif isinstance(P, (list, tuple)):
        forced, top = bool(len(P) > 3 and P[3]), P[1]
    if forced:
        name = "k:%d" % top
        if name not in enc["names"]:
            raise ValueError("forced top %d is not touchable" % top)
        enc["clauses"].append([(name, False)])
        enc["forced_top"] = top
    used = []
    for d in layers:
        check_premise(enc, prime, d)
        cut = layer_cut(enc, d)
        if cut is not None:
            enc["cuts"].append(cut)
            used.append(d)
    if layers:
        enc["layer_cuts"] = used
    return enc


def _u(family, W, top, forced, minutes, layers=None, hint=None):
    t = {"tag": "%s_t%d" % (family, top), "family": family, "base": 4, "Lmax": W, "gain": 1,
         "D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8,
         "smooth": {"P": 3, "top": top, "base": 4, "forced": forced,
                    "layers": list(LAYERS if layers is None else layers)},
         "minutes": minutes, "minimise": False}
    if hint:
        t["hint"] = hint
    return t


ROUTE32 = [
    _u("U4h_W384", 384, 384, True, 3, hint="P4"),
    _u("U4w380", 380, 256, True, 32),
    _u("N4w380", 380, 256, True, 14, layers=[]),
    _u("U4w380", 380, 216, False, 32),
    _u("U4w380", 380, 288, True, 32),
    _u("U4w380", 380, 324, True, 32),
]


def install():
    """Patch lrule (idempotent) and add the route-32 tiers."""
    lrule.smooth_ok = smooth_u
    lrule.encode = encode_u
    have = {t["tag"] for t in lrule.TIERS}
    lrule.TIERS = list(lrule.TIERS) + [t for t in ROUTE32 if t["tag"] not in have]
    return lrule.TIERS


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_lrule_u")
    ap.add_argument("--minutes", type=float, default=150)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", nargs="*", default=["U4h_W384", "U4w380", "N4w380"])
    ap.add_argument("--max-literals", type=int, default=lrule.MAX_LITERALS)
    a = ap.parse_args(argv)
    install()
    os.makedirs(a.out, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "fetched.json")
    if os.path.exists(src):
        shutil.copy(src, os.path.join(a.out, "fetched.json"))
    with open(os.path.join(a.out, "route32_tiers.json"), "w", encoding="utf-8") as fh:
        json.dump({"lrule_version": lrule.VERSION, "decided": {"%d,%d" % k: v for k, v in DECIDED.items()},
                   "tiers": ROUTE32}, fh, indent=1, sort_keys=True)
    try:
        rep = lemma_report()
    except Exception as ex:  # noqa: BLE001
        rep = {"error": repr(ex)}
    with open(os.path.join(a.out, "lemma_check.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, sort_keys=True, default=str)
    print("LEMMA %s" % json.dumps(rep, sort_keys=True, default=str)[:3000], flush=True)
    lrule.run(a.out, a.minutes, a.workers, a.only, a.max_literals)


if __name__ == "__main__":
    main()
