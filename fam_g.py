# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""fam_g.py: route 39b of MV2's shifted Lonely Runner search (PREREG_rules_bs.md).

Route 37 (fam_f.py) found a cover for n = 65 in Zehao Ma's family V_n = ({2, 4, ..., 2(n + 1)}
without {8, 32, 96}) with {3, 9} added, except that its speed move had swapped the top speed
2(n + 1) = 132 for 396 = 3 x 132. A runner of speed 3w with shift 3x is close to the origin
whenever the runner (w, x) is within a third of the radius (||3y|| <= 3||y||), and also at the two
times in between, so the swap trades the top runner's arcs for three times as many arcs a third
as wide.

Route 39b starts every other open size from that shape: the family

    G_n = V_n with its top speed 2(n + 1) replaced by 6(n + 1),

with the shifts of the n = 65 cover (cover_n065.json): a speed of G_n that the cover has keeps the
cover's shift, the new top 6(n + 1) takes the shift of 396, and every other speed starts at 0.
Then the unchanged route-24/37 search (gadget.worker: md80 measure descent with shift and speed
moves, chain polish and kicks at R = 1/(n + 1 + e), e = 0.004 then 0.001), with vmax 600 so the
speed moves can reach the tripled tops. Only a configuration that md80.finish certifies exactly at
1/(n + 1) is written (found_nNNN_w<i>.json); each is re-checked by verify_cover.check_certificate
here and again by check65.first_uncovered (a separate exact checker).
Sanity: G_65 started from the cover must have uncovered measure 0 at 1/66.
Standard library only. Writes /out/fam_g.json.
"""
import argparse
import json
import multiprocessing as mp
import os
import sys
import time
import traceback
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import check65 as K  # noqa: E402  (route 39a, independent checker)
import fam_f as FF  # noqa: E402  (route 37, as committed in 0874085)
import gadget as Gd  # noqa: E402
import md80 as M  # noqa: E402  (v1)
import verify_cover as V  # noqa: E402

VERSION = 1
VMAX_G = 600
# open sizes after route 37: 58..62, 67..78, 81, 84..94 (63, 79, 80, 82, 83 MV2/Callens; 64, 66 Ma;
# 65 route 37, still being checked). Closest first, by route 37's best uncovered measure.
W0 = [61, 59, 60, 62, 58]
W1 = [67, 69, 68, 70, 72]
W2 = [74, 77, 71, 73, 78]
W3 = [75, 76, 81, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94]
GROUPS = [W0, W1, W2, W3]


def family_g(n):
    """G_n sorted: V_n with its top 2(n + 1) replaced by 6(n + 1); None if V_n is not defined."""
    v = FF.family_speeds(n)
    if v is None:
        return None
    top = 2 * (n + 1)
    g = sorted([w for w in v if w != top] + [3 * top])
    if len(g) != n or len(set(g)) != n:
        return None
    return g


def start_config_g(n, tmpl, R, D=None, add=None):
    """Replacement for gadget.start_config: G_n with shifts from the template (see module text)."""
    v = family_g(n)
    t_top = max(tmpl)
    s = []
    for w in v:
        if w == 6 * (n + 1):
            x = tmpl[t_top]
        elif w in tmpl and w != t_top:
            x = tmpl[w]
        else:
            x = 0.0
        s.append(float(x) % 1.0)
    return v, s, []


def family_g_any(n, D=None, add=None):
    return family_g(n)


def install():
    """gadget looks start_config and gadget_speeds up at call time (as in fam_f.install)."""
    Gd.start_config = start_config_g
    Gd.gadget_speeds = family_g_any


def recheck(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        cert = d.get("cert", d)
        facts = V.check_certificate(cert)
        n, R, v, s = K.load_runners(cert)
        k = K.check(os.path.basename(path), n, R, v, s, with_margin=False)
        return {"file": os.path.basename(path), "n": n,
                "counterexample": bool(facts["counterexample"]) and bool(k["counterexample"]),
                "verify_cover": {a: str(b) for a, b in facts.items()},
                "check65": k, "in_G": sorted(v) == family_g(n), "in_V": sorted(v) == FF.family_speeds(n)}
    except Exception as ex:  # noqa: BLE001
        return {"file": os.path.basename(path), "error": repr(ex)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_fam_g")
    ap.add_argument("--template", default=os.path.join(HERE, "cover_n065.json"))
    ap.add_argument("--minutes", type=float, default=400.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=39)
    ap.add_argument("--e", type=float, default=0.004)
    ap.add_argument("--per-size", type=float, default=40.0)
    ap.add_argument("--polish", type=float, default=60.0)
    a = ap.parse_args(argv)
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "fam_g.json")
    res = {"route": "39b", "version": VERSION, "vmax": VMAX_G, "groups": GROUPS, "sanity": None,
           "search": None, "found": []}
    fetched = os.path.join(HERE, "fetched.json")
    if os.path.exists(fetched):
        with open(fetched, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)

    def dump():
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)

    install()
    tm = Gd.template(a.template)
    v, s, _ = start_config_g(65, tm, 1.0 / 66)
    res["sanity"] = {"G65_equals_cover_speeds": sorted(v) == sorted(tm),
                     "U_at_1/66": M.measure(v, s, 1.0 / 66), "zero": M.ZERO}
    dump()
    print("FAMG sanity %s" % res["sanity"], flush=True)

    end = t0 + 60.0 * a.minutes
    groups = GROUPS[:max(1, a.workers)]
    if a.workers < len(GROUPS):   # fold the rest into the last worker
        groups[-1] = sum(GROUPS[len(groups) - 1:], [])
    jobs = [{"wid": i, "sizes": sz, "seed": a.seed * 1000 + i, "deadline": end, "out": a.out,
             "e": a.e, "vmax": VMAX_G, "per_size": a.per_size, "polish": a.polish,
             "nice": False, "template": a.template} for i, sz in enumerate(groups) if sz]
    res["jobs"] = [{"wid": j["wid"], "sizes": j["sizes"]} for j in jobs]
    dump()
    try:
        with mp.get_context("fork").Pool(len(jobs)) as pool:
            res["search"] = pool.map(Gd.worker, jobs)
    except Exception as ex:  # noqa: BLE001
        res["search"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:]}
    for name in sorted(os.listdir(a.out)):
        if name.startswith("found_n") and name.endswith(".json"):
            res["found"].append(recheck(os.path.join(a.out, name)))
    res["sizes_found"] = sorted({f["n"] for f in res["found"] if f.get("counterexample")})
    res["minutes"] = round((time.time() - t0) / 60.0, 1)
    dump()
    print("STATUS fam_g v%d | sanity U=%s | found %s | %.1f min" % (
        VERSION, res["sanity"]["U_at_1/66"], ",".join(str(x) for x in res["sizes_found"]) or "-",
        res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
