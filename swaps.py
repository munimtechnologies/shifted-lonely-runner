# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""rules: route 25 (PREREG_rules_be.md, gate probe Z17). New swap rules on the even base for the
open sizes next to MV2's covers, and a diagnosis of the 'walls' at 81 and 69. Standard library
only; builds on gadget.py v1, md80.py v1, chain.py v1, anneal58.py v3 and verify_cover.py.

Why. MV2's covers for n = 79, 80, 82 and 83 all use one rule R5: the even speeds 2, 4, ..., 2(n + 1)
without D = {4, 16, 20, 40, 96, 120}, plus A = {3, 5, 9, 15, 45}. Read as parts it is
  {4, 16, 96} out, {3, 9} in        (Poliakova's {8, 32, 192} / {3, 9}, arXiv 2609.23952, halved)
  5 * {4, 8, 24} out, 5 * {1, 3, 9} in   (a count-neutral 'patch')
In the 4 Dec long run (gadget.py v1, 240 min) the descent's own speed moves kept adding 27 and
removing 36 (at 84, 85, 89, 64, 69), and at 88 also adding 81 and removing 108: the next steps
of the 3-chain (3, 9, 27, 81 in; 4 * 9, 4 * 27 out). And a 7-patch 7 * {4, 8, 24} = {28, 56, 168}
out, 7 * {1, 3, 9} = {7, 21, 63} in fits from n = 83 on. Single speed moves cannot reach a
three-runner patch, so the rules are tried as starting shapes:
  R5c   R5 plus 36 out, 27 in
  R5cc  R5 plus 36, 108 out, 27, 81 in
  R7    the 7-patch instead of the 5-patch: {4, 16, 96, 28, 56, 168} out, {3, 9, 7, 21, 63} in
  R57   both patches: D + {28, 56, 168} out, A + {7, 21, 63} in (nine out, eight in)
Shifts start from the nearest known cover; an even speed it lacks takes the shift of the nearest
even speed it has, a new odd speed starts at 1/4 (the five odd runners of the 83 sit near 1/4).

Walls. At 81 and at 69 the long run's best uncovered measure U was exactly proportional to the
slack e (81: 2.127e-08 at e = 0.004 and 5.318e-09 at 0.001; 69: 2.743e-06 and 6.858e-07; ratio 4.000
for both). That is the signature of a configuration whose loneliest moment is exactly 1/(n + 1):
E = 0, tight, not a counterexample. The wall job re-runs the gadget search there and records U at
five slacks on the final configuration, its float E and where its last gaps sit (time as a
fraction, the speeds at both ends of each gap), so the tight points can be studied.

Every U = 0 goes to md80.finish (exact cover at 1/(n + 1) by verify_cover). Only a configuration
that passes counts. Near misses are written too (best_nNNN_<rule>.json), so later runs can restart
from them.
"""
import argparse
import json
import multiprocessing as mp
import os
import random
import sys
import time
import traceback
from fractions import Fraction

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import anneal58 as A  # noqa: E402  (v3)
import chain as C  # noqa: E402  (v1)
import gadget as Gd  # noqa: E402  (v1)
import md80 as M  # noqa: E402  (v1)

D80 = Gd.D80
A80 = Gd.A80
RULES = {
    "R5": (D80, A80),
    "R5c": (D80 + (36,), A80 + (27,)),
    "R5cc": (D80 + (36, 108), A80 + (27, 81)),
    "R7": ((4, 16, 96, 28, 56, 168), (3, 9, 7, 21, 63)),
    "R57": (D80 + (28, 56, 168), A80 + (7, 21, 63)),
}
NEW_RULES = ("R5c", "R5cc", "R7", "R57")
TEMPLATES = {79: "cover_n079.json", 80: "cover_n080.json", 82: "cover_n082.json",
             83: "cover_n083.json"}
LONG_ORDER = (84, 85, 81, 86, 87, 88, 69, 62, 89, 90, 61, 59, 91, 92, 93, 94)
WALL_SIZES = (81, 69)
WALL_E = (0.004, 0.002, 0.001, 0.0005, 0.00025)
PROBE_SIZES = (84, 85, 86, 88)
PROBE_E = 0.002
# gate probe Z16 (nearest template 83, md80.descend for 16 s at e = 0.002, rule R5): final U
Z16_U = {84: 3.1e-06, 85: 1.4e-05, 86: 1.2e-05, 88: 1.6e-05}


# ----------------------------------------------------------------------------- shapes

def rule_speeds(n, D, add):
    """Evens 2..2(n + 1) without D, plus the odd speeds `add`, sorted; None unless D lies inside
    the evens, every added speed is odd and there are exactly n distinct speeds."""
    ev = list(range(2, 2 * n + 3, 2))
    Ds = set(D)
    if not Ds <= set(ev):
        return None
    if any(w % 2 == 0 for w in add):
        return None
    v = [w for w in ev if w not in Ds] + list(add)
    if len(v) != n or len(set(v)) != n:
        return None
    return sorted(v)


def rules_for(n, names=NEW_RULES):
    return [r for r in names if rule_speeds(n, *RULES[r]) is not None]


def nearest(n, avail=None):
    """The known cover nearest to n (ties: the larger)."""
    avail = sorted(avail or TEMPLATES)
    return min(avail, key=lambda m: (abs(n - m), -m))


def load_templates():
    return {m: Gd.template(os.path.join(HERE, f)) for m, f in TEMPLATES.items()}


def start_shifts(v, tmpl):
    """Float shifts for speeds v: the template's own shift where it has the speed; else 1/4 for an
    odd speed and, for an even speed, the shift of the nearest even speed of the template (ties:
    the smaller)."""
    evens = sorted(w for w in tmpl if w % 2 == 0)
    s = []
    for w in v:
        if w in tmpl:
            s.append(tmpl[w] % 1.0)
        elif w % 2:
            s.append(0.25)
        else:
            near = min(evens, key=lambda u: (abs(u - w), u))
            s.append(tmpl[near] % 1.0)
    return s


def rule_start(n, tmpl, rule):
    """(speeds, shifts) for rule `rule` at n runners, or None if the rule does not fit."""
    v = rule_speeds(n, *RULES[rule])
    if v is None:
        return None
    return v, start_shifts(v, tmpl)


# ----------------------------------------------------------------------------- diagnosis

def gap_detail(v, s, R):
    """The gaps left by the open arcs of radius R, as (length, midpoint, speed whose arc ends at
    the gap's left end, speed whose arc starts at its right end); 0 = none. Same sweep as
    md80.gaps_from_arcs, so the lengths add up to md80.measure."""
    out = []
    reach = 0.0
    who = -1
    for a, b, i in M.arcs_ids(v, s, R):
        if a > 1.0:
            break
        if a > reach:
            out.append((a - reach, (reach + a) / 2.0, v[who] if who >= 0 else 0, v[i]))
        if b > reach:
            reach = b
            who = i
            if reach > 1.0:
                break
    if reach < 1.0:
        out.append((1.0 - reach, (reach + 1.0) / 2.0, v[who] if who >= 0 else 0, 0))
    return out


def fmt_gaps(gaps, top=6, den=2000):
    """Short text of the widest gaps: t~p/q:w1|w2:length."""
    parts = []
    for ln, mid, w1, w2 in sorted(gaps, reverse=True)[:top]:
        q = Fraction(mid).limit_denominator(den)
        parts.append("%s:%d|%d:%.1e" % (q, w1, w2, ln))
    return " ".join(parts)


def wall_profile(v, s, n, es=WALL_E):
    """[(e, U at radius 1/(n + 1 + e))] on one fixed configuration."""
    return [(e, M.measure(v, s, 1.0 / (n + 1 + e))) for e in es]


def float_E(v, s):
    """1/gamma - (n + 1) in floats (gamma = the loneliest moment); > 0 means a counterexample."""
    g = A.gamma_float(v, s)
    return 1.0 / g - (len(v) + 1)


# ----------------------------------------------------------------------------- long run

def _write_cfg(path, n, rule, e, v, s, U, extra=None):
    obj = {"n": n, "rule": rule, "e": e, "U": U, "speeds": list(v),
           "shifts": [float(x) % 1.0 for x in s], "version": VERSION,
           "by": "MV2, Munim, Inc. (rules.py; made with AI agents working in MV2's name)"}
    if extra:
        obj.update(extra)
    M.write_json(path, obj)


def wall_job(job, res, path):
    tmpl = Gd.template()  # the 80, as in the long run that hit the walls
    rng = random.Random(job["seed"])
    sizes = list(job["sizes"])
    for k, n in enumerate(sizes):
        now = time.time()
        if now >= job["deadline"]:
            break
        dl = now + (job["deadline"] - now) / max(1, len(sizes) - k)
        v, s, U, rec = Gd.scan_size(n, tmpl, 0.004, dl, rng, job["vmax"], 60.0, True)
        fin = M.finish(v, s, "rules wall w%d" % job["wid"]) if U <= M.ZERO else None
        prof = wall_profile(v, s, n)
        gaps = gap_detail(v, s, 1.0 / (n + 1 + 0.0005))
        rec.update({"profile": prof, "E_float": float_E(v, s), "gaps0005": fmt_gaps(gaps, 10),
                    "ngaps0005": len(gaps), "exact": fin is not None})
        M.log(path, {"phase": "W", "wid": job["wid"], "rec": rec})
        _write_cfg(os.path.join(job["out"], "wall_n%03d.json" % n), n, "R5", 0.004, v, s, U,
                   {"profile": prof, "E_float": rec["E_float"], "gaps0005": rec["gaps0005"]})
        res["best"]["%d:R5" % n] = U
        if fin is not None:
            _found(job, res, path, n, "R5", fin)


def _found(job, res, path, n, rule, fin):
    fpath = os.path.join(job["out"], "found_n%03d_%s_w%d.json" % (n, rule, job["wid"]))
    M.write_json(fpath, fin)
    res["found"].append({"n": n, "rule": rule, "exact_margin_bound": fin["exact_margin_bound"],
                         "file": os.path.basename(fpath)})
    M.log(path, {"phase": "F", "wid": job["wid"], "n": n, "rule": rule,
                 "exact_margin_bound": fin["exact_margin_bound"],
                 "runners": C.fmt_runners(fin["cert"]["runners"])})


def rules_job(job, res, path):
    tms = load_templates()
    rng = random.Random(job["seed"])
    pairs = [tuple(p) for p in job["pairs"]]
    for k, (n, rule) in enumerate(pairs):
        if n in [f["n"] for f in res["found"]]:
            continue
        now = time.time()
        if now >= job["deadline"]:
            break
        dl = min(job["deadline"], now + min(job["per_pair"] * 60.0,
                                            max(60.0, (job["deadline"] - now) / (len(pairs) - k))))
        m = nearest(n)
        st = rule_start(n, tms[m], rule)
        if st is None:
            continue
        v, s = st
        R = 1.0 / (n + 1 + job["e"])
        rec = {"n": n, "rule": rule, "tmpl": m, "e": job["e"], "U0": M.measure(v, s, R)}
        v, s, U, info = M.search(v, s, R, job["vmax"], dl, rng)
        rec.update({"U": U, "iters": info["iters"], "news": info["news"],
                    "changed": sorted(set(v) ^ set(rule_speeds(n, *RULES[rule])))})
        fin = M.finish(v, s, "rules %s w%d" % (rule, job["wid"])) if U <= M.ZERO else None
        rec["exact"] = fin is not None
        M.log(path, {"phase": "S", "wid": job["wid"], "rec": rec})
        _write_cfg(os.path.join(job["out"], "best_n%03d_%s.json" % (n, rule)), n, rule,
                   job["e"], v, s, U)
        res["best"]["%d:%s" % (n, rule)] = U
        if fin is not None:
            _found(job, res, path, n, rule, fin)


def worker(job):
    """One worker (a wall job or a share of the rule pairs). Never raises; errors are returned."""
    res = {"wid": job["wid"], "kind": job["kind"], "error": None, "found": [], "best": {}}
    path = os.path.join(job["out"], "w%d.jsonl" % job["wid"])
    try:
        if job.get("nice"):
            res["nice"] = Gd.lower_priority()
        if job["kind"] == "wall":
            wall_job(job, res, path)
        else:
            rules_job(job, res, path)
    except Exception:
        res["error"] = traceback.format_exc()[-1500:]
        try:
            M.log(path, {"phase": "ERROR", "wid": job["wid"], "error": res["error"]})
        except Exception:
            pass
    return res


def plan(workers, wall=True, sizes=LONG_ORDER):
    """The pairs (n, rule) in order, and the jobs' kinds: worker 0 takes the walls when asked and
    there are at least two workers; the rest share the pairs round robin."""
    pairs = [(n, r) for n in sizes for r in rules_for(n)]
    W = max(1, workers)
    kinds = ["rules"] * W
    if wall and W >= 2:
        kinds[0] = "wall"
    rw = [i for i in range(W) if kinds[i] == "rules"]
    share = {i: pairs[j::len(rw)] for j, i in enumerate(rw)}
    return pairs, kinds, share


def run(a):
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    if a.nice:
        Gd.lower_priority()
    path = os.path.join(a.out, "rules.jsonl")
    pairs, kinds, share = plan(a.workers, not a.no_wall)
    M.log(path, {"phase": "start", "version": VERSION, "gadget": Gd.VERSION, "md80": M.VERSION,
                 "chain": C.VERSION, "anneal58": A.VERSION, "args": vars(a),
                 "pairs": len(pairs), "kinds": kinds, "python": sys.version.split()[0]})
    end = t0 + a.minutes * 60.0
    jobs = []
    for i, kind in enumerate(kinds):
        jobs.append({"wid": i, "kind": kind, "sizes": list(WALL_SIZES),
                     "pairs": [list(p) for p in share.get(i, [])], "seed": a.seed * 1000 + i,
                     "deadline": end, "out": a.out, "e": a.e, "vmax": a.vmax,
                     "per_pair": a.per_pair, "nice": a.nice})
    if len(jobs) == 1:
        res = [worker(jobs[0])]
    else:
        with mp.get_context().Pool(len(jobs)) as pool:
            res = pool.map(worker, jobs)
    found = sorted({f["n"] for r in res for f in r["found"]})
    best = {}
    for r in res:
        best.update(r["best"])
    summary = {"version": VERSION, "minutes": round((time.time() - t0) / 60.0, 1),
               "sizes_found": found, "best_U": best, "workers": res}
    M.write_json(os.path.join(a.out, "summary_rules.json"), summary)
    print("STATUS rules v%d | found %s | errors %d | %.1f min" % (
        VERSION, ",".join(str(x) for x in found) or "-",
        sum(1 for r in res if r["error"]), summary["minutes"]), flush=True)
    return summary


# ----------------------------------------------------------------------------- probe Z17

def probe_z17(label="Z17", budget=370, per=14.0):
    """Gate probe Z17 (PREREG_rules_be.md): checks, then md80.descend for `per` seconds from each
    new rule at 84, 85, 86 and 88 (template: the 83), then exact finishes. Short report; the
    certificates and the STATUS line come last."""
    t0 = time.time()
    head = ["REPORT %s rules v%d (gadget v%d, md80 v%d, chain v%d)" % (
        label, VERSION, Gd.VERSION, M.VERSION, C.VERSION)]
    s1 = all(rule_speeds(n, *RULES["R5"]) == Gd.gadget_speeds(n) for n in range(59, 95))
    s1 = s1 and all(rules_for(n) == list(NEW_RULES) for n in PROBE_SIZES)
    tms = load_templates()
    v, s = rule_start(83, tms[83], "R5")
    s2 = M.measure(v, s, 1.0 / (84 + PROBE_E)) <= M.ZERO
    head.append("S1=%s S2=%s" % ("PASS" if s1 else "FAIL", "PASS" if s2 else "FAIL"))
    rng = random.Random(17)
    rows = []
    hits = []
    end1 = t0 + budget * 0.75
    for n in PROBE_SIZES:
        for rule in NEW_RULES:
            if time.time() >= end1:
                break
            st = rule_start(n, tms[nearest(n)], rule)
            if st is None:
                continue
            v, s = st
            R = 1.0 / (n + 1 + PROBE_E)
            U0 = M.measure(v, s, R)
            dl = min(end1, time.time() + per)
            v, s, U, stt = M.descend(v, s, R, Gd.VMAX, dl, rng)
            ch = sorted(set(v) ^ set(rule_speeds(n, *RULES[rule])))
            rows.append({"n": n, "rule": rule, "U0": U0, "U": U, "changed": ch})
            if U <= M.ZERO:
                hits.append((n, rule, v, s))
    found = []
    for n, rule, v, s in hits:
        if time.time() > t0 + budget - 25:
            break
        fin = M.finish(v, s, "%s %s" % (label, rule))
        if fin is not None:
            fin["rule"] = rule
            found.append(fin)
    table = " ".join("%d%s:%.1e>%.1e%s" % (r["n"], r["rule"], r["U0"], r["U"],
                                           "*" if r["changed"] else "") for r in rows)
    best = {}
    for r in rows:
        if r["n"] not in best or r["U"] < best[r["n"]]["U"]:
            best[r["n"]] = r
    beat = sum(1 for n, r in best.items() if r["U"] < Z16_U.get(n, 0.0))
    r57 = sum(1 for n, r in best.items() if r["rule"] == "R57")
    u0 = {(r["n"], r["rule"]): r["U0"] for r in rows}
    r7hi = sum(1 for n in PROBE_SIZES
               if (n, "R7") in u0 and (n, "R5c") in u0 and u0[(n, "R7")] > u0[(n, "R5c")])
    fset = sorted({f["n"] for f in found})
    status = ("STATUS S1=%s S2=%s | scanned=%d/%d zero=%d found=%d | best %s | beatZ16=%d/%d | "
              "R57best=%d/%d | R7U0>R5cU0=%d/%d | FOUND=%s | elapsed=%.0f" % (
                  "PASS" if s1 else "FAIL", "PASS" if s2 else "FAIL", len(rows),
                  len(PROBE_SIZES) * len(NEW_RULES), len(hits), len(found),
                  " ".join("%d:%s:%.1e" % (n, best[n]["rule"], best[n]["U"])
                           for n in sorted(best)) or "-",
                  beat, len(best), r57, len(best), r7hi, len(PROBE_SIZES),
                  ",".join(str(x) for x in fset) or "NONE", time.time() - t0))
    certs = []
    used = len(table) + len(status) + 200
    for f in found:
        line = "FOUND%d %s e>=%s %s" % (f["n"], f["rule"], f["exact_margin_bound"],
                                         C.fmt_runners(f["cert"]["runners"]))
        if used + len(line) > 3600:
            certs.append("FOUND%d %s e>=%s (certificate not printed: report length)" % (
                f["n"], f["rule"], f["exact_margin_bound"]))
            continue
        used += len(line)
        certs.append(line)
    return "\n".join(head + ["SCAN " + table] + certs + [status])


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out")
    ap.add_argument("--minutes", type=float, default=240.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=25)
    ap.add_argument("--e", type=float, default=0.002)
    ap.add_argument("--vmax", type=int, default=Gd.VMAX)
    ap.add_argument("--per-pair", type=float, default=20.0, help="minutes at most per (n, rule)")
    ap.add_argument("--no-wall", action="store_true", help="no wall job on worker 0")
    ap.add_argument("--nice", action="store_true")
    ap.add_argument("--probe", action="store_true", help="run gate probe Z17 and print its report")
    a = ap.parse_args(argv[1:])
    if a.probe:
        print(probe_z17())
        return 0
    run(a)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
