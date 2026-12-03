# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""gadget: route 24 (PREREG_rules_bc.md, gate probe Z15). Transplant the swap behind MV2's 79- and
80-runner shifted Lonely Runner covers to every open size 58..94 and let md80's measure descent
re-time the shifts. Standard library only; builds on md80.py v1, chain.py v1, anneal58.py v3,
grow80.py v1 and verify_cover.py.

Why. Both of MV2's covers have the same shape: the even speeds 2, 4, ..., 2(n + 1) without
D = {4, 16, 20, 40, 96, 120}, plus the odd speeds A = {3, 5, 9, 15, 45} (n = 79: evens up to 160;
n = 80: the same plus 162). That is a swap of six runners for five, the kind of local rule
Poliakova (arXiv 2609.23952) uses for every n >= 95 ({8, 32, 192} out, {3, 9} in). The even
runners alone (speeds 1..n+1 after halving time) are a tight instance at radius 1/(n + 2), so the
swap only has to patch the holes D leaves, and D lies inside the evens for every n >= 59.

The walk of route 23 (chain.py, RESULTS_rules_bb.md) added or removed one runner at a time and got
stuck at 81 and 78; at 81 its uncovered measure fell exactly in proportion to the radius slack, so
that step converged to a configuration tight at 1/82. It never tried the plain transplant: the same
swap on the base 2..2(n + 1), with the 80's shifts as the starting point.

Per size n (R = 1/(n + 1 + e)):
  start    speeds = evens 2..2(n + 1) without D, plus A; shifts from cover_n080.json, and the shift
           of 162 for evens above 162. If D does not lie inside the evens (n = 58: 120 > 118), the
           members of D that are there are removed and then the runner whose removal leaves the
           least uncovered measure, until n runners remain.
  descend  md80.descend (shift moves, then speed moves near the gaps) at R.
  polish   (long run) chain polish of every shift, then descend again.
  kicks    (long run) md80.search: ruin and recreate, iterated local search.
  slack    the probe uses e = 0.002; the long run e = 0.004, then e = 0.001 for sizes left open.
  finish   U = 0 goes to md80.finish: chain polish, shifts rounded to 1/10^8, exact cover at
           1/(n + 1) by verify_cover and an exact margin bound. Only a configuration that passes
           counts and is written (found_nNNN_w<i>.json).
"""
import argparse
import json
import multiprocessing as mp
import os
import random
import sys
import time
import traceback

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import anneal58 as A  # noqa: E402  (v3)
import chain as C  # noqa: E402  (v1)
import md80 as M  # noqa: E402  (v1)
import verify_cover  # noqa: E402

D80 = (4, 16, 20, 40, 96, 120)
A80 = (3, 5, 9, 15, 45)
KNOWN = (63, 79, 80)
OPEN = tuple(n for n in range(58, 95) if n not in KNOWN)
# nearest to the two covers first; at equal distance the larger n first (81 before 78)
ORDER = tuple(sorted(OPEN, key=lambda n: (min(abs(n - 79), abs(n - 80)), -n)))
VMAX = 400
# Small slack on purpose. Any margin e > 0 is a counterexample once verify_cover accepts it, and
# shifts are rounded to 1/10^8, far below the position slack e / (n + 1)^2 (about 3e-7 at e =
# 0.002). Route 23's down step to 78 lost uncovered measure faster than the slack shrank
# (RESULTS_rules_bb.md), so a smaller e may close it; its up step to 81 did not (exactly tight).
PROBE_E = 0.002


def lower_priority():
    """Below-normal CPU priority for this process (children inherit it). md80.lower_priority
    failed silently on 64-bit Windows (the process handle was cut to 32 bits; found by MV2's
    hands on 2026-12-03); here the ctypes types are declared. Returns True if it took effect."""
    try:
        if os.name == "nt":
            import ctypes
            k = ctypes.windll.kernel32
            k.GetCurrentProcess.restype = ctypes.c_void_p
            k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
            k.SetPriorityClass.restype = ctypes.c_int
            return bool(k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000))
        os.nice(19)
        return True
    except Exception:  # priority is a courtesy, never a reason to stop
        return False


# ----------------------------------------------------------------------------- configurations

def gadget_speeds(n, D=D80, add=A80):
    """Evens 2..2(n + 1) without D, plus `add`, sorted: n distinct speeds when D lies inside the
    evens and `add` holds no even speed of the base; otherwise None."""
    ev = list(range(2, 2 * n + 3, 2))
    Ds = set(D)
    if not Ds <= set(ev):
        return None
    v = [w for w in ev if w not in Ds] + list(add)
    if len(v) != n or len(set(v)) != n:
        return None
    return sorted(v)


def template(path=None):
    """speed -> float shift in [0, 1) from a certificate (default cover_n080.json)."""
    _, v, sf = C.load_cert(path or os.path.join(HERE, "cover_n080.json"))
    return {int(w): float(x) % 1.0 for w, x in zip(v, sf)}


def start_config(n, tmpl, R, D=D80, add=A80):
    """(speeds, shifts, extra): the transplanted swap for n runners (see the module text). extra
    lists the speeds removed beyond D (only when D is not inside the evens)."""
    ev = list(range(2, 2 * n + 3, 2))
    Ds = set(D)
    v = [w for w in ev if w not in Ds] + [w for w in add if w not in ev]
    top = tmpl[max(tmpl)]
    s = [tmpl.get(w, top) for w in v]
    extra = []
    while len(v) > n:
        u, w, i = C.remove_scores(v, s, R)[0]
        extra.append(int(w))
        v = v[:i] + v[i + 1:]
        s = s[:i] + s[i + 1:]
    return v, s, extra


# ----------------------------------------------------------------------------- one size

def scan_size(n, tmpl, e, deadline, rng, vmax=VMAX, polish_sec=0.0, kicks=False):
    """Start, descend, (polish and descend), (kicks) at R = 1/(n + 1 + e) until U = 0 or the
    deadline. Returns (speeds, shifts, U, record)."""
    R = 1.0 / (n + 1 + e)
    v, s, extra = start_config(n, tmpl, R)
    rec = {"n": n, "e": e, "extra": extra, "U0": M.measure(v, s, R)}
    v, s, U, st = M.descend(v, s, R, vmax, deadline, rng)
    rec.update({"Ud": U, "rounds": st["rounds"], "shift": st["shift"], "speed": st["speed"]})
    if U > M.ZERO and polish_sec > 0.0 and time.time() < deadline:
        v, s, _ = C.polish(v, s, min(polish_sec, max(1.0, deadline - time.time())))
        rec["Upol"] = M.measure(v, s, R)
        v, s, U, st = M.descend(v, s, R, vmax, deadline, rng)
        rec["Ud2"] = U
    if U > M.ZERO and kicks and time.time() < deadline:
        v, s, U, inf = M.search(v, s, R, vmax, deadline, rng)
        rec.update({"iters": inf["iters"], "news": inf["news"]})
    rec["U"] = U
    rec["changed"] = sorted(set(v) ^ set(gadget_speeds(n) or v))
    return v, s, U, rec


# ----------------------------------------------------------------------------- long run

def worker(job):
    """One worker: its share of the sizes, one pass at e, then a second pass at e / 4 for the
    sizes still open, while time is left. Never raises; errors are returned."""
    res = {"wid": job["wid"], "error": None, "found": [], "best": {}}
    path = os.path.join(job["out"], "w%d.jsonl" % job["wid"])
    try:
        if job.get("nice"):
            res["nice"] = lower_priority()
        rng = random.Random(job["seed"])
        tmpl = template(job.get("template"))
        sizes = list(job["sizes"])
        for e in (job["e"], job["e"] / 4.0):
            left = [n for n in sizes if n not in [f["n"] for f in res["found"]]]
            for k, n in enumerate(left):
                now = time.time()
                if now >= job["deadline"]:
                    break
                share = (job["deadline"] - now) / max(1, len(left) - k)
                dl = min(job["deadline"], now + min(job["per_size"] * 60.0, max(share, 60.0)))
                v, s, U, rec = scan_size(n, tmpl, e, dl, rng, job["vmax"], job["polish"], True)
                fin = M.finish(v, s, "gadget w%d" % job["wid"]) if U <= M.ZERO else None
                rec["exact"] = fin is not None
                b = res["best"].get(str(n))
                if b is None or U < b:
                    res["best"][str(n)] = U
                M.log(path, {"phase": "S", "wid": job["wid"], "rec": rec})
                if fin is None:
                    continue
                fpath = os.path.join(job["out"], "found_n%03d_w%d.json" % (n, job["wid"]))
                M.write_json(fpath, fin)
                res["found"].append({"n": n, "exact_margin_bound": fin["exact_margin_bound"],
                                     "file": os.path.basename(fpath)})
                M.log(path, {"phase": "F", "wid": job["wid"], "n": n,
                             "exact_margin_bound": fin["exact_margin_bound"],
                             "runners": C.fmt_runners(fin["cert"]["runners"])})
    except Exception:
        res["error"] = traceback.format_exc()[-1500:]
        try:
            M.log(path, {"phase": "ERROR", "wid": job["wid"], "error": res["error"]})
        except Exception:
            pass
    return res


def run(a):
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    if a.nice:
        lower_priority()
    path = os.path.join(a.out, "gadget.jsonl")
    sizes = [n for n in ORDER if a.lo <= n <= a.hi]
    M.log(path, {"phase": "start", "version": VERSION, "md80": M.VERSION, "chain": C.VERSION,
                 "anneal58": A.VERSION, "args": vars(a), "sizes": sizes,
                 "python": sys.version.split()[0]})
    end = t0 + a.minutes * 60.0
    W = max(1, a.workers)
    jobs = [{"wid": i, "sizes": sizes[i::W], "seed": a.seed * 1000 + i, "deadline": end,
             "out": a.out, "e": a.e, "vmax": a.vmax, "per_size": a.per_size,
             "polish": a.polish, "nice": a.nice, "template": a.template} for i in range(W)]
    if W == 1:
        res = [worker(jobs[0])]
    else:
        with mp.get_context().Pool(W) as pool:
            res = pool.map(worker, jobs)
    found = sorted({f["n"] for r in res for f in r["found"]})
    best = {}
    for r in res:
        for k, u in r["best"].items():
            if k not in best or u < best[k]:
                best[k] = u
    summary = {"version": VERSION, "minutes": round((time.time() - t0) / 60.0, 1),
               "sizes_found": found, "best_U": best, "workers": res}
    M.write_json(os.path.join(a.out, "summary_gadget.json"), summary)
    print("STATUS gadget v%d | found %s | errors %d | %.1f min" % (
        VERSION, ",".join(str(x) for x in found) or "-",
        sum(1 for r in res if r["error"]), summary["minutes"]), flush=True)
    return summary


# ----------------------------------------------------------------------------- probe Z15

def probe_z15(label="Z15", budget=370, per=5.0):
    """Gate probe Z15 (PREREG_rules_bc.md): checks, then one short descent per open size (nearest
    first), then exact finishes. Short report; certificates and the STATUS line come last."""
    t0 = time.time()
    head = ["REPORT %s gadget v%d (md80 v%d, chain v%d, anneal58 v%d)" % (
        label, VERSION, M.VERSION, C.VERSION, A.VERSION)]
    _, v80, _ = C.load_cert(os.path.join(HERE, "cover_n080.json"))
    _, v79, _ = C.load_cert(os.path.join(HERE, "cover_n079.json"))
    s1 = gadget_speeds(80) == sorted(v80) and gadget_speeds(79) == sorted(v79)
    tmpl = template()
    R80 = 1.0 / 81.02
    v, s, extra = start_config(80, tmpl, R80)
    s2 = extra == [] and sorted(v) == sorted(v80) and M.measure(v, s, R80) <= M.ZERO
    head.append("S1=%s S2=%s" % ("PASS" if s1 else "FAIL", "PASS" if s2 else "FAIL"))
    rng = random.Random(15)
    rows = []
    hits = []
    end1 = t0 + budget * 0.55
    for n in ORDER:
        if time.time() >= end1:
            break
        dl = min(end1, time.time() + per)
        v, s, U, rec = scan_size(n, tmpl, PROBE_E, dl, rng, M.VMAX)
        rows.append(rec)
        if U <= M.ZERO:
            hits.append((n, v, s))
    found = []
    for n, v, s in hits:
        if time.time() > t0 + budget - 25:
            break
        fin = M.finish(v, s, label)
        if fin is not None:
            found.append(fin)
    table = " ".join("%d:%.1e>%.1e%s" % (r["n"], r["U0"], r["U"], "*" if r["changed"] else "")
                     for r in rows)
    fset = [f["n"] for f in found]
    ups = [r for r in rows if r["n"] > 80]
    dns = [r for r in rows if r["n"] < 79]
    bu = min(ups, key=lambda r: r["U"]) if ups else None
    bd = min(dns, key=lambda r: r["U"]) if dns else None
    status = ("STATUS S1=%s S2=%s | scanned=%d/%d zero=%d found=%d | best_up %s | best_dn %s | "
              "FOUND=%s | elapsed=%.0f" % (
                  "PASS" if s1 else "FAIL", "PASS" if s2 else "FAIL", len(rows), len(ORDER),
                  len(hits), len(found),
                  ("n=%d U=%.1e" % (bu["n"], bu["U"])) if bu else "-",
                  ("n=%d U=%.1e" % (bd["n"], bd["U"])) if bd else "-",
                  ",".join(str(x) for x in fset) or "NONE", time.time() - t0))
    certs = []
    used = len(table) + len(status) + 200
    for f in found:
        line = "FOUND%d e>=%s %s" % (f["n"], f["exact_margin_bound"],
                                      C.fmt_runners(f["cert"]["runners"]))
        if used + len(line) > 3600:
            certs.append("FOUND%d e>=%s (certificate not printed: report length)" % (
                f["n"], f["exact_margin_bound"]))
            continue
        used += len(line)
        certs.append(line)
    return "\n".join(head + ["SCAN " + table] + certs + [status])


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out")
    ap.add_argument("--minutes", type=float, default=240.0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=24)
    ap.add_argument("--e", type=float, default=0.004)
    ap.add_argument("--vmax", type=int, default=VMAX)
    ap.add_argument("--per-size", type=float, default=18.0, help="minutes per size and pass")
    ap.add_argument("--polish", type=float, default=60.0, help="seconds of chain polish")
    ap.add_argument("--lo", type=int, default=58)
    ap.add_argument("--hi", type=int, default=94)
    ap.add_argument("--template", default=None)
    ap.add_argument("--nice", action="store_true")
    ap.add_argument("--probe", action="store_true", help="run gate probe Z15 and print its report")
    a = ap.parse_args(argv[1:])
    if a.probe:
        print(probe_z15())
        return 0
    run(a)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
