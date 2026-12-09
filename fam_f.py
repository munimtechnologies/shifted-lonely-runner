# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""fam_f.py: route 37 of MV2's shifted Lonely Runner search (PREREG_rules_bq.md).

On 9 Dec 2026 Zehao Ma reported counterexamples for the open sizes n = 64 and n = 66
(solved-conjectures issue 110; Zenodo 10.5281/zenodo.25010443, CC BY 4.0), both in the family

    V_n = ({2, 4, ..., 2(n + 1)} without {8, 32, 96}) with {3, 9} added      (n runners),

the truncated Poliakova 9 -> 8 family of the smaller n = 63 cover (cover_n063_simple.json), with
shifts on a grid of 1/10000 found by a C++ large-neighbourhood search and an LP polish.

Part 1, independent check (nothing of theirs is run; their JSON is read as data):
  for each of their two certificates, exact Fractions only, with MV2's own checker verify_cover.py:
  the speeds are n distinct positive integers and are exactly V_n; shift_num / shift_den equals
  shifts_reduced; the open arcs of radius 1/(n + 1) cover the circle (a counterexample); their
  stated exact loneliness L is right (the arcs of radius L do not cover, those of radius
  L + 10^-15 do, and the first uncovered time at radius L is reported); their margin
  1/(n + 1) - L and their E = 1/L - (n + 1) agree with L.
Part 2, the family on every other open size:
  gadget.py (route 24, the search behind n = 82 and 83) with its start configuration replaced by
  V_n: shifts from the nearest of Ma's two certificates (the new top 2(n + 1) takes the template
  top's shift, every even speed not in the template takes 0), then md80's measure descent, chain
  polish and kicks at R = 1/(n + 1 + e); only a configuration that md80.finish certifies exactly
  at 1/(n + 1) is written (found_nNNN_w<i>.json), and every found file is re-checked here by
  verify_cover.check_certificate.
Standard library only. Writes /out/fam_f.json.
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

import chain as C  # noqa: E402  (v1)
import gadget as Gd  # noqa: E402
import md80 as M  # noqa: E402  (v1)
import verify_cover as V  # noqa: E402

VERSION = 1
DF = (8, 32, 96)
AF = (3, 9)
# open as of 8 Dec 2026 (README): 58..62, 64..78, 81, 84..94; Ma's 64 and 66 are checked, not searched
OPEN_BEFORE = [n for n in range(58, 95) if n not in (63, 79, 80, 82, 83)]
GROUP64 = [65, 62, 61, 60, 59, 58]
GROUP66 = list(range(67, 79)) + [81] + list(range(84, 95))


def family_speeds(n):
    """V_n sorted, or None when it does not have n distinct speeds."""
    ev = list(range(2, 2 * n + 3, 2))
    if not set(DF) <= set(ev):
        return None
    v = [w for w in ev if w not in DF] + [w for w in AF if w not in ev]
    if len(v) != n or len(set(v)) != n:
        return None
    return sorted(v)


def start_config_f(n, tmpl, R, D=None, add=None):
    """Replacement for gadget.start_config: V_n with shifts taken from the template."""
    top_n = 2 * (n + 1)
    top_t = max(w for w in tmpl if w % 2 == 0)
    v = family_speeds(n)
    s = []
    for w in v:
        if w == top_n:
            x = tmpl[top_t]
        elif w in tmpl and w != top_t:
            x = tmpl[w]
        else:
            x = 0.0
        s.append(float(x) % 1.0)
    return v, s, []


def family_speeds_any(n, D=None, add=None):
    return family_speeds(n)


def install():
    """gadget looks start_config and gadget_speeds up at call time."""
    Gd.start_config = start_config_f
    Gd.gadget_speeds = family_speeds_any


def ma_certs(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["certificates"]


def to_cert(c):
    """Ma's certificate as MV2's format: {"n", "R", "runners": [[v, "p/q"], ...]}."""
    n = int(c["n"])
    den = int(c["shift_den"])
    runners = [[int(v), str(F(int(k), den))] for v, k in zip(c["speeds"], c["shift_num"])]
    return {"n": n, "R": "1/%d" % (n + 1), "runners": runners}


def check_ma(c):
    """Independent exact check of one of Ma's certificates."""
    rec = {"n": c.get("n")}
    try:
        n = int(c["n"])
        cert = to_cert(c)
        v = [a for a, _ in cert["runners"]]
        sh = [F(b) for _, b in cert["runners"]]
        rec["count_ok"] = len(v) == n
        rec["distinct_ok"] = len(set(v)) == len(v) and min(v) > 0
        rec["family_ok"] = sorted(v) == family_speeds(n)
        rec["reduced_ok"] = [F(x) for x in c["shifts_reduced"]] == sh
        facts = V.check_certificate(cert)
        rec["verify_cover"] = {k: str(x) for k, x in facts.items()}
        rec["counterexample"] = bool(facts["counterexample"])
        L = F(c["exact_loneliness"])
        rec["L"] = str(L)
        rec["covers_at_L"] = bool(V.covers(v, sh, L))
        rec["covers_above_L"] = bool(V.covers(v, sh, L + F(1, 10 ** 15)))
        gap = V.first_gap(v, sh, L)
        rec["first_gap_at_L"] = None if gap is None else str(gap)
        stated = [F(x) for x in c.get("all_loneliest_times", [])]
        rec["gap_is_a_stated_time"] = gap is not None and F(gap) in stated
        rec["L_ok"] = (not rec["covers_at_L"]) and rec["covers_above_L"]
        rec["margin_ok"] = F(1, n + 1) - L == F(c["exact_margin"])
        rec["E_ok"] = 1 / L - (n + 1) == F(c["exact_slack_E"])
        rec["all_ok"] = all(rec[k] for k in ("count_ok", "distinct_ok", "family_ok", "reduced_ok",
                                              "counterexample", "L_ok", "margin_ok", "E_ok"))
        rec["cert"] = cert
    except Exception as ex:  # noqa: BLE001
        rec["error"] = repr(ex)
        rec["trace"] = traceback.format_exc()[-1500:]
    return rec


def write_template(cert, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cert, fh, indent=1)
    return path


def recheck_found(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        cert = d.get("cert", d)
        facts = V.check_certificate(cert)
        v = [int(a) for a, _ in cert["runners"]]
        return {"file": os.path.basename(path), "n": cert.get("n"),
                "counterexample": bool(facts["counterexample"]),
                "in_family": sorted(v) == family_speeds(int(cert["n"])),
                "facts": {k: str(x) for k, x in facts.items()}}
    except Exception as ex:  # noqa: BLE001
        return {"file": os.path.basename(path), "error": repr(ex)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_fam_f")
    ap.add_argument("--ma", default=os.path.join(HERE, "ma_certs.json"))
    ap.add_argument("--minutes", type=float, default=400.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=37)
    ap.add_argument("--e", type=float, default=0.004)
    ap.add_argument("--per-size", type=float, default=20.0)
    ap.add_argument("--polish", type=float, default=60.0)
    a = ap.parse_args(argv)
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "fam_f.json")
    res = {"route": 37, "version": VERSION, "family": {"removed": list(DF), "added": list(AF)},
           "open_before": OPEN_BEFORE, "ma": [], "sanity": {}, "search": None, "found": []}
    fetched = os.path.join(HERE, "fetched.json")
    if os.path.exists(fetched):
        with open(fetched, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)

    def dump():
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)

    # part 1
    tmpl_paths = {}
    try:
        for c in ma_certs(a.ma):
            rec = check_ma(c)
            res["ma"].append({k: x for k, x in rec.items() if k != "cert"})
            if "cert" in rec:
                n = rec["cert"]["n"]
                tmpl_paths[n] = write_template(rec["cert"], os.path.join(a.out, "tmpl_n%03d.json" % n))
            print("FAMF ma n=%s all_ok=%s" % (rec.get("n"), rec.get("all_ok")), flush=True)
    except Exception as ex:  # noqa: BLE001
        res["ma_error"] = repr(ex)
    dump()
    if 64 not in tmpl_paths or 66 not in tmpl_paths:
        res["search"] = "not run: templates missing"
        dump()
        return

    # sanity: V_64 and V_66 started from Ma's own shifts must already cover at 1/(n + 1)
    install()
    for n in (64, 66):
        tm = Gd.template(tmpl_paths[n])
        R = 1.0 / (n + 1)
        v, s, _ = start_config_f(n, tm, R)
        res["sanity"][str(n)] = {"U_at_1/(n+1)": M.measure(v, s, R), "zero": M.ZERO}
    dump()

    # part 2
    end = t0 + 60.0 * a.minutes
    groups = [(GROUP64, tmpl_paths[64])]
    k = max(1, a.workers - 1)
    groups += [(GROUP66[i::k], tmpl_paths[66]) for i in range(k)]
    jobs = [{"wid": i, "sizes": sz, "seed": a.seed * 1000 + i, "deadline": end, "out": a.out,
             "e": a.e, "vmax": Gd.VMAX, "per_size": a.per_size, "polish": a.polish,
             "nice": False, "template": tp} for i, (sz, tp) in enumerate(groups) if sz]
    res["jobs"] = [{"wid": j["wid"], "sizes": j["sizes"], "template": os.path.basename(j["template"])}
                   for j in jobs]
    dump()
    try:
        with mp.get_context("fork").Pool(len(jobs)) as pool:
            out = pool.map(Gd.worker, jobs)
        res["search"] = out
    except Exception as ex:  # noqa: BLE001
        res["search"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:]}
    for name in sorted(os.listdir(a.out)):
        if name.startswith("found_n") and name.endswith(".json"):
            res["found"].append(recheck_found(os.path.join(a.out, name)))
    res["sizes_found"] = sorted({f["n"] for f in res["found"] if f.get("counterexample")})
    res["minutes"] = round((time.time() - t0) / 60.0, 1)
    dump()
    print("STATUS fam_f v%d | ma %s | found %s | %.1f min" % (
        VERSION, [m.get("all_ok") for m in res["ma"]],
        ",".join(str(x) for x in res["sizes_found"]) or "-", res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
