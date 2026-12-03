# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""chain: route 23 (PREREG_rules_bb.md, gate probe Z14). Walk the shifted Lonely Runner covers
one size at a time, up from MV2's 80-runner cover (cover_n080.json) and down from his 79-runner
cover (cover_n079.json), with the measure descent of md80.py v1. Standard library only.

Why. Gate probe Z13 (RESULTS_rules_ba.md) added one runner to the chain-polished 79 and one
measure descent (43 shift moves) closed every gap at radius 1/81.02: an exactly checked 80-runner
cover with margin 0.444, about the 79's own margin. If that keeps happening, the same step walks
up through 81..94 and, run backwards (take a runner out, descend at the larger radius), down
through 78..58.

Steps (n runners -> n + 1 or n - 1).
  polish   chain-polish the shifts (anneal58 v3) to get the largest margin m = 1/gamma - (n + 1).
  up       target radius R = 1/(n + 2 + e): the unused speed (and shift) that covers the most of
           the gaps (grow80.add_scores), then md80.descend and, if U > 0, md80.search.
  down     target radius R = 1/(n + e) for the n - 1 runners left: the runner whose removal leaves
           the smallest uncovered measure at R is taken out (then the next best), then the same
           descent.
  finish   U = 0 goes to md80.finish: chain polish, shifts rounded to 1/10^8, exact cover at
           1/(n' + 1) by verify_cover, exact margin bound. Only a configuration that passes is
           written (found_nNNN_w<i>.json) and used as the next base.
"""
import argparse
import json
import multiprocessing as mp
import os
import random
import sys
import time
import traceback
from fractions import Fraction as F

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import anneal58 as A  # noqa: E402  (v3)
import grow80 as G  # noqa: E402  (v1)
import md80 as M  # noqa: E402  (v1)
import verify_cover  # noqa: E402

VMAX = 400
DEN = 10 ** 8


# ----------------------------------------------------------------------------- certificates

def load_cert(path):
    """(n, speeds, exact shifts) from a certificate file with "runners": [[v, "p/q"], ...], or a
    found_* file of this program (the certificate is under "cert")."""
    with open(path, encoding="utf-8") as f:
        c = json.load(f)
    if "runners" not in c and "cert" in c:
        c = c["cert"]
    v = [int(a) for a, _ in c["runners"]]
    sf = [F(str(b)) for _, b in c["runners"]]
    return len(v), v, sf


def fmt_runners(runners):
    """Short text of [[v, shift], ...]: "v:k" when the shift is k/10^8, else "v:p/q"."""
    out = []
    for w, x in runners:
        q = F(str(x))
        if DEN % q.denominator == 0:
            out.append("%d:%d" % (int(w), q.numerator * (DEN // q.denominator)))
        else:
            out.append("%d:%d/%d" % (int(w), q.numerator, q.denominator))
    return ";".join(out)


def parse_runners(text):
    """Inverse of fmt_runners: [[v, "p/q"], ...] with exact shifts as strings."""
    out = []
    for item in text.strip().split(";"):
        w, x = item.split(":")
        q = F(x) if "/" in x else F(int(x), DEN)
        out.append([int(w), str(q)])
    return out


# ----------------------------------------------------------------------------- steps

def polish(v, s, seconds):
    """Chain polish (never raises gamma). Returns (speeds, shifts, gamma)."""
    s = [x % 1.0 for x in s]
    try:
        pv, ps, pg, _ = A.chain_polish(v, s, rounds=40, deadline=time.time() + max(1.0, seconds))
        return list(pv), [x % 1.0 for x in ps], pg
    except Exception:  # the polish is only a bonus
        return list(v), s, A.gamma_float(v, s)


def settle(v, s, R, vmax, deadline, rng, label=""):
    """Measure descent at R, then iterated local search while U > 0 and time is left; any U = 0
    goes to md80.finish. Returns (finish dict or None, record)."""
    rec = {"Ua": M.measure(v, s, R)}
    dv, ds, dU, st = M.descend(v, s, R, vmax, deadline, rng)
    rec.update({"Ud": dU, "rounds": st["rounds"], "shift": st["shift"], "speed": st["speed"]})
    bv, bs, bU = dv, ds, dU
    if bU > M.ZERO and time.time() < deadline:
        bv, bs, bU, inf = M.search(dv, ds, R, vmax, deadline, rng)
        rec.update({"iters": inf["iters"], "news": inf["news"]})
    rec["U"] = bU
    fin = None
    if bU <= M.ZERO:
        fin = M.finish(bv, bs, label)
        rec["exact"] = fin is not None
    return fin, rec


def _split(deadline, left_tries):
    """Deadline for the next of left_tries tries (the rest of the time shared equally)."""
    now = time.time()
    return now + max(0.0, deadline - now) / max(1, left_tries)


def grow_step(v, s, e, vmax, deadline, rng, tops=2, label=""):
    """n -> n + 1 at R = 1/(n + 2 + e). Returns (finish dict or None, info)."""
    n = len(v)
    R = 1.0 / (n + 2 + e)
    s = [x % 1.0 for x in s]
    gaps = A.float_gaps(v, s, R)
    U0 = G.gap_measure(gaps)
    info = {"dir": "up", "n": n + 1, "e": e, "gaps": len(gaps), "U0": U0, "tries": []}
    if not gaps or U0 <= 0.0:
        used = set(v)
        w = min(x for x in range(1, vmax + 2) if x not in used)
        cands = [(0.0, w, 0.0)]
    else:
        cands = G.add_scores(v, s, R, vmax, gaps)[:max(1, tops)]
    for k, (c, w, x) in enumerate(cands):
        if time.time() >= deadline:
            break
        v1 = list(v) + [int(w)]
        s1 = list(s) + [x % 1.0]
        fin, rec = settle(v1, s1, R, vmax, _split(deadline, len(cands) - k), rng, label)
        rec["w"] = int(w)
        info["tries"].append(rec)
        if fin is not None:
            return fin, info
    return None, info


def remove_scores(v, s, R):
    """For every runner i: (uncovered measure at R without it, speed, i), smallest first."""
    arcs = M.arcs_ids(v, s, R)
    out = [(G.gap_measure(M.gaps_from_arcs(arcs, i)), v[i], i) for i in range(len(v))]
    out.sort()
    return out


def shrink_step(v, s, e, vmax, deadline, rng, tops=2, label=""):
    """n -> n - 1 at R = 1/(n + e). Returns (finish dict or None, info)."""
    n = len(v)
    R = 1.0 / (n + e)
    s = [x % 1.0 for x in s]
    sc = remove_scores(v, s, R)
    U_all = M.measure(v, s, R)
    info = {"dir": "down", "n": n - 1, "e": e, "U_all": U_all, "tries": []}
    cands = sc[:max(1, tops)]
    for k, (u, w, i) in enumerate(cands):
        if time.time() >= deadline:
            break
        v1 = v[:i] + v[i + 1:]
        s1 = s[:i] + s[i + 1:]
        fin, rec = settle(v1, s1, R, vmax, _split(deadline, len(cands) - k), rng, label)
        rec["rm"] = int(w)
        info["tries"].append(rec)
        if fin is not None:
            return fin, info
    return None, info


# ----------------------------------------------------------------------------- long run

def walk(job):
    """One walk (up or down) from a certificate file. Never raises; errors are returned."""
    res = {"wid": job["wid"], "dir": job["dir"], "error": None, "found": [], "last_n": None,
           "stop": None}
    path = os.path.join(job["out"], "w%d.jsonl" % job["wid"])
    try:
        if job.get("nice"):
            M.lower_priority()
        rng = random.Random(job["seed"])
        n, v, sf = load_cert(job["cert"])
        s = [float(x) % 1.0 for x in sf]
        res["last_n"] = n
        e0 = job["e"]
        e = e0
        fails = 0
        while True:
            if time.time() >= job["deadline"]:
                res["stop"] = "time"
                break
            if job["dir"] > 0 and n >= job["stop_up"]:
                res["stop"] = "reached %d" % n
                break
            if job["dir"] < 0 and n <= job["stop_down"]:
                res["stop"] = "reached %d" % n
                break
            left = job["deadline"] - time.time()
            pv, ps, pg = polish(v, s, min(60.0, left / 4.0))
            m = 1.0 / pg - (n + 1)
            M.log(path, {"phase": "P", "wid": job["wid"], "n": n, "m": m})
            dl = min(job["deadline"], time.time() + job["per_size"] * 60.0)
            step = grow_step if job["dir"] > 0 else shrink_step
            fin, info = step(pv, ps, e, job["vmax"], dl, rng, tops=job["tops"],
                             label="chain w%d" % job["wid"])
            M.log(path, {"phase": "S", "wid": job["wid"], "info": info, "found": fin is not None})
            if fin is None:
                fails += 1
                if fails >= job["max_fails"]:
                    res["stop"] = "stuck at %d" % info["n"]
                    break
                e = max(0.002, e / 2.0)
                v, s = pv, ps
                continue
            fails = 0
            e = e0
            n2 = fin["n"]
            fpath = os.path.join(job["out"], "found_n%03d_w%d.json" % (n2, job["wid"]))
            M.write_json(fpath, fin)
            res["found"].append({"n": n2, "exact_margin_bound": fin["exact_margin_bound"],
                                 "file": os.path.basename(fpath)})
            M.log(path, {"phase": "F", "wid": job["wid"], "n": n2,
                         "exact_margin_bound": fin["exact_margin_bound"],
                         "runners": fmt_runners(fin["cert"]["runners"])})
            v = [int(a) for a, _ in fin["cert"]["runners"]]
            s = [float(F(str(b))) % 1.0 for _, b in fin["cert"]["runners"]]
            n = n2
            res["last_n"] = n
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
        M.lower_priority()
    path = os.path.join(a.out, "chain.jsonl")
    M.log(path, {"phase": "start", "version": VERSION, "md80": M.VERSION, "anneal58": A.VERSION,
                 "args": vars(a), "python": sys.version.split()[0]})
    end = t0 + a.minutes * 60.0
    jobs = []
    for i in range(max(1, a.workers)):
        d = 1 if (i % 2 == 0 or a.only == "up") else -1
        if a.only == "down":
            d = -1
        jobs.append({"wid": i, "dir": d, "cert": a.up_cert if d > 0 else a.down_cert,
                     "seed": a.seed * 1000 + i, "deadline": end, "out": a.out, "e": a.e,
                     "vmax": a.vmax, "tops": a.tops, "per_size": a.per_size,
                     "max_fails": a.max_fails, "stop_up": a.stop_up, "stop_down": a.stop_down,
                     "nice": a.nice})
    if len(jobs) == 1:
        res = [walk(jobs[0])]
    else:
        with mp.get_context().Pool(len(jobs)) as pool:
            res = pool.map(walk, jobs)
    ups = [f["n"] for r in res if r["dir"] > 0 for f in r["found"]]
    downs = [f["n"] for r in res if r["dir"] < 0 for f in r["found"]]
    summary = {"version": VERSION, "minutes": round((time.time() - t0) / 60.0, 1),
               "workers": res, "max_up": max(ups) if ups else None,
               "min_down": min(downs) if downs else None,
               "sizes_found": sorted(set(ups + downs))}
    M.write_json(os.path.join(a.out, "summary_chain.json"), summary)
    print("STATUS chain v%d | up to %s | down to %s | sizes %s | errors %d | %.1f min" % (
        VERSION, summary["max_up"], summary["min_down"],
        ",".join(str(x) for x in summary["sizes_found"]) or "-",
        sum(1 for r in res if r["error"]), summary["minutes"]), flush=True)
    return summary


# ----------------------------------------------------------------------------- probe Z14

def _tries_text(info):
    parts = []
    for r in info["tries"]:
        who = ("w=%d" % r["w"]) if "w" in r else ("rm=%d" % r.get("rm", -1))
        parts.append("%s Ua=%.2e Ud=%.2e sh=%d sp=%d it=%s U=%.2e ex=%s" % (
            who, r["Ua"], r["Ud"], r["shift"], r["speed"], r.get("iters", 0), r["U"],
            "Y" if r.get("exact") else "N"))
    return " / ".join(parts) or "none"


def probe_z14(label="Z14", budget=370):
    """Gate probe Z14 (PREREG_rules_bb.md). Short report; the certificates and the STATUS line come
    last, and STATUS repeats every number the predictions use."""
    t0 = time.time()
    out = ["REPORT %s chain v%d (md80 v%d, anneal58 v%d)" % (label, VERSION, M.VERSION,
                                                              A.VERSION)]
    st = dict.fromkeys(("S1", "C80", "P80", "UP", "DN"), "SKIP")
    key = dict.fromkeys(("m80", "e80", "ug", "uw", "uU", "ue", "m79", "da", "dw", "dU", "de"),
                        "-")
    certs = []
    p80 = os.path.join(HERE, "cover_n080.json")
    with open(p80, encoding="utf-8") as f:
        c80 = json.load(f)
    rt = parse_runners(fmt_runners(c80["runners"]))
    same = [[int(a), F(str(b))] for a, b in rt] == [[int(a), F(str(b))] for a, b in c80["runners"]]
    st["S1"] = "PASS" if same else "FAIL"
    facts = verify_cover.check_certificate(c80)
    st["C80"] = "PASS" if (facts["counterexample"] and int(c80["n"]) == 80) else "FAIL"
    n, v, sf = load_cert(p80)
    ta = time.time()
    pv, ps, pg = polish(v, [float(x) for x in sf], 45.0)
    m80 = 1.0 / pg - 81
    e80, _ = A.exact_margin(pv, ps, m80)
    st["P80"] = "PASS" if e80 is not None else "FAIL"
    key.update({"m80": "%.6f" % m80, "e80": str(e80)})
    out.append("P80 m=%.6f exact>=%s sec=%.0f" % (m80, e80, time.time() - ta))
    # UP: 80 -> 81
    fin, info = grow_step(pv, ps, 0.02, M.VMAX, t0 + 175, random.Random(14), tops=2, label=label)
    st["UP"] = "FOUND" if fin else "NO"
    key.update({"ug": str(info["gaps"]), "uU": "%.2e" % (min(
        [r["U"] for r in info["tries"]]) if info["tries"] else -1.0)})
    if info["tries"]:
        key["uw"] = str(info["tries"][-1]["w"])
    out.append("UP n=81 R=1/82.02 gaps=%d U0=%.2e %s" % (info["gaps"], info["U0"],
                                                          _tries_text(info)))
    if fin:
        key["ue"] = str(fin["exact_margin_bound"])
        certs.append("FOUND%d e>=%s %s" % (fin["n"], fin["exact_margin_bound"],
                                           fmt_runners(fin["cert"]["runners"])))
    # DOWN: 79 -> 78
    ta = time.time()
    qv, qs, qg, e79, _ = M.polished79(45.0)
    key["m79"] = "%.6f" % (1.0 / qg - 80)
    fin2, info2 = shrink_step(qv, qs, 0.02, M.VMAX, t0 + budget - 30, random.Random(15), tops=2,
                              label=label)
    st["DN"] = "FOUND" if fin2 else "NO"
    key.update({"da": "%.2e" % info2["U_all"], "dU": "%.2e" % (min(
        [r["U"] for r in info2["tries"]]) if info2["tries"] else -1.0)})
    if info2["tries"]:
        key["dw"] = str(info2["tries"][-1]["rm"])
    out.append("DN n=78 R=1/79.02 Uall=%.2e %s sec=%.0f" % (info2["U_all"], _tries_text(info2),
                                                            time.time() - ta))
    if fin2:
        key["de"] = str(fin2["exact_margin_bound"])
        certs.append("FOUND%d e>=%s %s" % (fin2["n"], fin2["exact_margin_bound"],
                                           fmt_runners(fin2["cert"]["runners"])))
    out += certs
    out.append("elapsed=%.0f" % (time.time() - t0))
    out.append("STATUS S1=%s C80=%s P80=%s UP=%s DN=%s | m80 %s exact>=%s | up gaps=%s w=%s "
               "U=%s e>=%s | m79 %s | down Uall=%s rm=%s U=%s e>=%s | FOUND81=%s FOUND78=%s" % (
                   st["S1"], st["C80"], st["P80"], st["UP"], st["DN"], key["m80"], key["e80"],
                   key["ug"], key["uw"], key["uU"], key["ue"], key["m79"], key["da"], key["dw"],
                   key["dU"], key["de"], "YES" if fin else "NO", "YES" if fin2 else "NO"))
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out")
    ap.add_argument("--minutes", type=float, default=240.0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", choices=("both", "up", "down"), default="both")
    ap.add_argument("--up-cert", default=os.path.join(HERE, "cover_n080.json"))
    ap.add_argument("--down-cert", default=os.path.join(HERE, "cover_n079.json"))
    ap.add_argument("--seed", type=int, default=23)
    ap.add_argument("--e", type=float, default=0.02)
    ap.add_argument("--vmax", type=int, default=VMAX)
    ap.add_argument("--tops", type=int, default=3)
    ap.add_argument("--per-size", type=float, default=25.0, help="minutes per size before a retry")
    ap.add_argument("--max-fails", type=int, default=3)
    ap.add_argument("--stop-up", type=int, default=94)
    ap.add_argument("--stop-down", type=int, default=58)
    ap.add_argument("--nice", action="store_true")
    ap.add_argument("--probe", action="store_true", help="run gate probe Z14 and print its report")
    a = ap.parse_args(argv[1:])
    if a.probe:
        print(probe_z14())
        return 0
    run(a)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
