# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lrule_v.py: route 33 of MV2's shifted Lonely Runner search (PREREG_rules_bm.md).

The all-speed base-2 staircase of local rules, with layer cuts from the odd-part lemma
(LEMMA_odd_part.md) resting on route 29's decided caps.

Route 29 (RESULTS_rules_bi.md) decided, by CP-SAT, that the all-speed base-2 menu (alphas in
quarters, betas in halves within [-2, 2], helpers up to 8q, every speed at most the cap W) has no
local rule of gain >= 1 for W = 16, 24, 32 and 40, and left W = 48, 64, 96, 118 UNKNOWN.

Corollary 1 of the lemma: if the menu has no rule of gain >= 1 on the base 2..W0, then in every
menu rule on a base 2..W and for every odd d >= 3 with W <= d * W0,

    #(removed speeds divisible by d)  <=  #(added speeds divisible by d).

With W0 = 40 this holds for EVERY odd d >= 3 as long as W <= 120, so each tier below gets one cut
per odd d with a touchable multiple (d <= W/2), on top of route 29's covering-length cuts.

Bootstrap: every tier that comes back INFEASIBLE raises the decided cap (it is a decided negative
of the same menu, so the corollary applies to it as it did to route 29's). The caps used and every
change are written to bootstrap.json. For the tiers of this route (W <= 118) the cuts do not
depend on the cap beyond 40; the bootstrap matters from W > 120 on (d = 3 needs W <= 3 * cap).

Everything else (encoding, CP-SAT call, exact local_check of every duty, direct exact cover checks)
is lrule.py v3 exactly as committed in f79a515, and the layer-cut code is lrule_u.py exactly as
committed in 8b2aaae (both fetched by fetch_v.py with sha256 recorded). This file patches
lrule.encode and lrule.solve, which lrule.run looks up at call time.
"""
import argparse
import json
import os
import shutil
from math import gcd

import lrule
import lrule_u

_ORIG_SOLVE = getattr(lrule, "_orig_solve", lrule.solve)
lrule._orig_solve = _ORIG_SOLVE

KEY = (2, None)  # base 2, every speed allowed
ROUTE29 = (40, "C2_L40, RESULTS_rules_bi.md (CP-SAT INFEASIBLE, route 29)")
MENU = (4, 2, 2, 8)  # D, beta_den, beta_max, ratio
OUT = {"dir": None}
BOOT = []


def reset_cap():
    """Put the decided all-speed base-2 cap back to route 29's value (used at start and in tests)."""
    lrule_u.DECIDED[KEY] = ROUTE29
    del BOOT[:]


def cap_for(base, P):
    return lrule_u.DECIDED.get((base, P), (0, ""))[0]


def auto_layers(W, base, P, D=4):
    """Every d >= 3 prime to base * D with a possible multiple among the touchable speeds and
    W <= d * cap, where cap is the decided cap of the menu (base, P). Empty without a cap."""
    cap = cap_for(base, P)
    if cap <= 0:
        return []
    return [d for d in range(3, W // base + 1) if gcd(d, base * D) == 1 and W <= cap * d]


def encode_v(*args, **kw):
    """lrule_u.encode_u, after replacing layers "auto" by auto_layers(...) for the current cap."""
    sm = kw.get("smooth")
    if isinstance(sm, dict) and sm.get("layers") == "auto":
        Lmax = args[0] if args else kw["Lmax"]
        Omax = kw.get("Omax")
        W = max(Lmax, Lmax if Omax is None else Omax)
        base = kw.get("base", 2)
        D = kw.get("D", 4)
        sm2 = dict(sm)
        sm2["layers"] = auto_layers(W, base, sm.get("P"), D)
        sm2["cap"] = cap_for(base, sm.get("P"))
        kw = dict(kw)
        kw["smooth"] = sm2
    return lrule_u.encode_u(*args, **kw)


def bootstrappable(enc):
    """True when an INFEASIBLE answer for this encoding is a decided cap of the KEY menu:
    gain 1, the same menu, no forced top, every base speed up to Lmax touchable, Omax = Lmax."""
    sm = enc.get("smooth")
    if not isinstance(sm, dict):
        return False
    return ((enc["base"], sm.get("P")) == KEY and enc["gain"] == 1
            and (enc["D"], enc["beta_den"], enc["beta_max"], enc["ratio"]) == MENU
            and not sm.get("forced") and sm.get("top", 0) >= enc["Lmax"]
            and enc["Omax"] == enc["Lmax"])


def write_boot():
    if OUT["dir"]:
        with open(os.path.join(OUT["dir"], "bootstrap.json"), "w", encoding="utf-8") as fh:
            json.dump({"key": "base 2, all speeds", "route29": ROUTE29, "log": BOOT,
                       "cap_now": cap_for(*KEY)}, fh, indent=1, sort_keys=True, default=str)


def solve_v(enc, time_limit, workers, hint=None, minimise_L=True, lin=None):
    """lrule.solve, then: record the cap and layer cuts used, and raise the cap on INFEASIBLE."""
    res = _ORIG_SOLVE(enc, time_limit, workers, hint=hint, minimise_L=minimise_L, lin=lin)
    sm = enc.get("smooth")
    rec = {"Lmax": enc["Lmax"], "base": enc["base"], "status": res.get("status"),
           "seconds": res.get("seconds"), "layer_cuts": enc.get("layer_cuts"),
           "cap_used": sm.get("cap") if isinstance(sm, dict) else None,
           "n_cuts": len(enc.get("cuts", []))}
    if res.get("status") == "INFEASIBLE" and bootstrappable(enc):
        old = cap_for(*KEY)
        if enc["Lmax"] > old:
            lrule_u.DECIDED[KEY] = (enc["Lmax"], "W %d INFEASIBLE in route 33 with layer cuts resting "
                                                 "on cap %d" % (enc["Lmax"], old))
            rec["cap_raised"] = [old, enc["Lmax"]]
    BOOT.append(rec)
    write_boot()
    return res


def _v(W, minutes):
    return {"tag": "V2_L%d" % W, "family": "V2", "base": 2, "Lmax": W, "gain": 1, "D": 4,
            "beta_den": 2, "beta_max": 2, "ratio": 8,
            "smooth": {"P": None, "top": W, "base": 2, "forced": False, "layers": "auto"},
            "minutes": minutes, "minimise": False, "cuts": True, "lin": 2}


ROUTE33 = [_v(48, 40), _v(56, 30), _v(64, 40), _v(80, 35), _v(96, 40), _v(118, 45)]


def install():
    """Patch lrule (idempotent), reset the cap to route 29's, add the route-33 tiers."""
    lrule_u.install()
    lrule.encode = encode_v
    lrule.solve = solve_v
    reset_cap()
    have = {t["tag"] for t in lrule.TIERS}
    lrule.TIERS = list(lrule.TIERS) + [t for t in ROUTE33 if t["tag"] not in have]
    return lrule.TIERS


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_lrule_v")
    ap.add_argument("--minutes", type=float, default=230)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", nargs="*", default=["V2"])
    ap.add_argument("--max-literals", type=int, default=lrule.MAX_LITERALS)
    a = ap.parse_args(argv)
    install()
    os.makedirs(a.out, exist_ok=True)
    OUT["dir"] = a.out
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "fetched.json")
    if os.path.exists(src):
        shutil.copy(src, os.path.join(a.out, "fetched.json"))
    with open(os.path.join(a.out, "route33_tiers.json"), "w", encoding="utf-8") as fh:
        json.dump({"lrule_version": lrule.VERSION, "route29": ROUTE29,
                   "layers_at_start": {t["tag"]: auto_layers(t["Lmax"], 2, None) for t in ROUTE33},
                   "tiers": ROUTE33}, fh, indent=1, sort_keys=True)
    write_boot()
    lrule.run(a.out, a.minutes, a.workers, a.only, a.max_literals)
    write_boot()


if __name__ == "__main__":
    main()
