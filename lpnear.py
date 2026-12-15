# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lpnear.py: route 44 of MV2's shifted Lonely Runner search (PREREG_rules_by.md).

An exact finisher started from route 43's saved near misses.

Route 43 (fam_m.py) saved, for every open size n, the best configuration its measure descent
reached (speeds and float shifts, runs/fam-m{6,5,4}-v1/near_nNNN.json); the best uncovered
measure at R = 1/(n + 1.001) was 6e-8 to 1e-3. Measure descent moves shifts a little at a time.
For a FIXED cyclic chain of overlapping arcs, the shifts that let the chain close at the smallest
radius are the solution of a difference-constraint LP (a maximum ratio cycle), which lpshift.py
(route 38, committed) solves exactly up to floating point: greedy chain -> LP optimum -> new
shifts -> new chain, plus large-neighbourhood kicks. Route 38 ran it only on Zehao Ma's family
with shift moves, where two-runner obstructions held every size far away (E <= -6). Route 44 runs
it from route 43's near misses, whose speed sets already avoid those obstructions, and adds SPEED
moves: a runner on the binding cycle of the chain LP (or a random runner) gets a new speed (a
nearby speed, a multiple of n + 1, or a small odd/even speed), with its shift chosen so that one
of its arcs keeps its centre; then chain + LP again, accepted if the radius does not get worse
by more than a shrinking threshold.

E = 1/r - (n + 1), r the float covering radius; E > 0 means the arcs of radius 1/(n + 1)
cover the circle. Floats only search. A configuration counts only when (1) verify_cover.py
(Fractions, committed at 633f7f5) and (2) own_check below (a coverage-count method, written
fresh for this route) both say its open arcs of radius exactly 1/(n + 1) cover the circle, with
n distinct positive integer speeds.

Controls: C1 the exact checkers accept cover_n083.json and reject speeds 1..n with zero shifts;
C2 (job b) cover_n083.json with every shift perturbed by N(0, 1e-3) must be finished back to a
certified cover; n = 81 (known since 12 Dec 2026) is searched first in job a from route 43's
near misses (U = 5.3e-9 at c = 5 and c = 4).

Usage:
  python lpnear.py --fetch --wait 90             (setup step: downloads the inputs)
  python lpnear.py --out /out --groups 81,61/62,74 --minutes 420 --seed 44
Standard library only. Linux (fork) for the worker pool.
"""
import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
import random
import sys
import time
import traceback
import urllib.request
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

VERSION = 1
RAW = "https://raw.githubusercontent.com/munimtechnologies/shifted-lonely-runner/"
CODE = {"verify_cover.py": "633f7f5db4bca44d3a9b5466815bdde2c41d755a", "lpshift.py": "main",
        "cover_n083.json": "main"}
ROUTES = ("fam-m6-v1", "fam-m5-v1", "fam-m4-v1")
SIZES_ALL = [59, 60, 61, 62] + list(range(68, 79)) + [81] + list(range(85, 95))
OPEN = [n for n in SIZES_ALL if n != 81]          # 25 open sizes as of 15 Dec 2026
VMAX = 600
NEAR_DIR = os.path.join(HERE, "near")


# ---------------------------------------------------------------- fetching (setup step)
def _get1(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "mv2-slr-route44"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _get(url, tries=3):
    for k in range(tries):
        try:
            return _get1(url)
        except Exception:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(10)


def fetch(wait_minutes):
    """Download the code (pinned) and route 43's near files; retry missing near files for up to
    wait_minutes (they are committed right after the run that wrote this file)."""
    os.makedirs(NEAR_DIR, exist_ok=True)
    info = {"code": {}, "near": {}, "missing": [], "rounds": 0}
    for name, ref in CODE.items():
        data = _get(RAW + ref + "/" + name)
        with open(os.path.join(HERE, name), "wb") as fh:
            fh.write(data)
        info["code"][name] = {"ref": ref, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        print("fetched %s %d" % (name, len(data)), flush=True)
    want = []
    for rt in ROUTES:
        for n in SIZES_ALL:
            want.append("runs/%s/near_n%03d.json" % (rt, n))
    end = time.time() + 60.0 * wait_minutes
    while True:
        info["rounds"] += 1
        left = []
        for path in want:
            local = os.path.join(NEAR_DIR, path.split("/")[1] + "__" + path.split("/")[2])
            if os.path.exists(local):
                continue
            try:
                data = _get1(RAW + "main/" + path, timeout=30)
                json.loads(data.decode("utf-8"))
                with open(local, "wb") as fh:
                    fh.write(data)
                info["near"][path] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            except Exception:  # noqa: BLE001  (404 until the commit lands)
                left.append(path)
        print("near round %d: %d of %d present" % (info["rounds"], len(want) - len(left), len(want)), flush=True)
        if not left or time.time() > end:
            info["missing"] = left
            break
        time.sleep(120)
    with open(os.path.join(HERE, "fetched44.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=1, sort_keys=True)
    print("FETCH44 code=%d near=%d missing=%d" % (len(info["code"]), len(info["near"]), len(info["missing"])),
          flush=True)
    return info


# ---------------------------------------------------------------- second exact checker
def own_check(speeds, shifts, R):
    """None if the open arcs {t : ||v t + s|| < R} cover the circle, else an uncovered time.

    Coverage counting (not the sweep of verify_cover.py): list every endpoint of every arc that
    meets [0, 1], plus 0 and 1. The coverage at a point x is #(left < x) - #(right <= x); on the
    open segment just right of x (up to the next endpoint) it is #(left <= x) - #(right <= x).
    The circle is covered iff the count is positive at every point x in [0, 1] and on every
    segment starting at x in [0, 1). Exact (Fractions)."""
    R = F(R)
    starts, ends = {}, {}
    for v, s in zip(speeds, shifts):
        s = F(s) % 1
        for j in range(-1, v + 2):
            a = (j - s - R) / v
            b = (j - s + R) / v
            if b > 0 and a < 1:
                starts[a] = starts.get(a, 0) + 1
                ends[b] = ends.get(b, 0) + 1
    pts = sorted(set(starts) | set(ends) | {F(0), F(1)})
    left = 0                       # coverage on the segment just left of x
    for x in pts:
        at = left - ends.get(x, 0)
        if 0 <= x <= 1 and at <= 0:
            return x
        left = at + starts.get(x, 0)
        if 0 <= x < 1 and left <= 0:
            return x
    return None


def parse_frac(x):
    return F(str(x))


def exact_facts(n, speeds, shifts):
    """Both exact checks at R = 1/(n + 1). shifts are Fractions."""
    import verify_cover as V
    cert = {"n": n, "R": "1/%d" % (n + 1), "runners": [[int(v), str(s)] for v, s in zip(speeds, shifts)]}
    vf = V.check_certificate(cert)
    gap = own_check(speeds, shifts, F(1, n + 1))
    ok = (bool(vf["counterexample"]) and gap is None and len(set(speeds)) == n == len(speeds)
          and all(int(v) >= 1 for v in speeds))
    return ok, cert, {"verify_cover": {k: str(x) for k, x in vf.items()},
                      "own_check_gap": None if gap is None else str(gap)}


def certify(n, v, s):
    """Rational shifts near the float ones that pass both exact checks, or None."""
    for lim in (10 ** 6, 10 ** 8, 10 ** 10, None):
        sh = [(F(x) if lim is None else F(x).limit_denominator(lim)) % 1 for x in s]
        import verify_cover as V
        if not V.covers(v, sh, F(1, n + 1)):
            continue
        ok, cert, facts = exact_facts(n, v, sh)
        if ok:
            return cert, facts
    return None


# ---------------------------------------------------------------- search moves
def E_of(n, r):
    return 1.0 / r - (n + 1)


def critical(LP, v, s, r):
    """(runners on a binding cycle of the chain LP at r, chain) or ([], chain)."""
    try:
        ch = LP.chain(v, s, r * (1.0 + 1e-7) + 1e-15)
        if ch is None:
            return [], None
        edges = LP.build_edges(v, ch)
        N = len(v)
        out = [[] for _ in range(N)]
        for e, (u, _, _, _) in enumerate(edges):
            out[u].append(e)
        st, cyc, _ = LP.neg_cycle(N, edges, out, r * (1.0 - 1e-6))
        if st == "cycle" and cyc:
            return sorted({edges[e][0] for e in cyc} | {edges[e][1] for e in cyc}), ch
        return [], ch
    except Exception:  # noqa: BLE001
        return [], None


def speed_move(LP, n, v, s, r, rng):
    """New (v, s, info) with one runner's speed changed, or None."""
    crit, ch = critical(LP, v, s, r)
    if crit and rng.random() < 0.8:
        i = rng.choice(crit)
    else:
        i = rng.randrange(len(v))
    used = set(v)
    w = None
    for _ in range(60):
        m = rng.random()
        if m < 0.4:
            x = v[i] + rng.choice((-8, -6, -4, -2, -1, 1, 2, 4, 6, 8))
        elif m < 0.65:
            x = (n + 1) * rng.randint(1, VMAX // (n + 1))
        elif m < 0.85:
            x = 2 * rng.randint(1, n + 1)
        else:
            x = rng.choice((1, 3, 5, 7, 9, 11, 13, 15, 21, 25, 27, 33, 35, 45, 63, 75, 81, 99, 105, 135))
        if 1 <= x <= VMAX and x not in used:
            w = x
            break
    if w is None:
        return None
    js = [j for (k, j) in (ch or []) if k == i]
    j = rng.choice(js) if js else rng.randrange(v[i])
    tc = (j - s[i]) / v[i]
    v2, s2 = list(v), list(s)
    v2[i] = w
    s2[i] = (-tc * w) % 1.0
    return v2, s2, {"i": i, "old": v[i], "new": w, "crit": bool(crit)}


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


def load_near(n):
    """Route 43's near files for n, best U first: [(route, U, speeds, shifts)]."""
    out = []
    for rt in ROUTES:
        if n == 81 and rt == "fam-m6-v1":
            continue   # control: that file is route 43a's n = 81 cover itself; start only from the stalled ones
        p = os.path.join(NEAR_DIR, "%s__near_n%03d.json" % (rt, n))
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        v = [int(x) for x in d["speeds"]]
        s = [float(x) % 1.0 for x in d["shifts"]]
        if len(v) != n or len(set(v)) != n:
            continue
        out.append((rt, float(d["U"]), v, s))
    out.sort(key=lambda t: t[1])
    return out


# ---------------------------------------------------------------- one size
def run_size(LP, n, st, seconds, rng, deadline, note, out, p_speed=0.3):
    """Search n for `seconds`. st holds a population of states and the best. Returns found name."""
    R = 1.0 / (n + 1)
    end = min(time.time() + seconds, deadline)
    t_start = time.time()
    while time.time() < end:
        frac = (time.time() - t_start) / max(1.0, seconds)
        tau = 3e-4 * max(0.0, 1.0 - frac)
        pop = st["pop"]
        k = 0 if rng.random() < 0.5 else rng.randrange(len(pop))
        cur = pop[k]
        base_v, base_s, base_r = cur["v"], cur["s"], cur["r"]
        if rng.random() < 0.2:
            base_v, base_s, base_r = st["best_v"], st["best_s"], st["best_r"]
        try:
            kind = "kick"
            v2 = base_v
            if rng.random() < p_speed:
                mv = speed_move(LP, n, base_v, base_s, base_r, rng)
                if mv is None:
                    continue
                v2, s2, info = mv
                kind = "speed"
                st["speed_moves"] += 1
                r2 = LP.lfloat(v2, s2)
            else:
                s2, r2, _ = LP.kick(base_v, base_s, base_r, rng)
            s2, r2, lps = LP.descend(v2, s2, r2)
        except Exception as ex:  # noqa: BLE001
            if len(st["errors"]) < 30:
                st["errors"].append(repr(ex))
            continue
        st["moves"] += 1
        st["lps"] += lps
        if r2 < cur["r"] * (1.0 + tau):
            pop[k] = {"v": list(v2), "s": list(s2), "r": r2}
            if kind == "speed":
                st["speed_accepted"] += 1
        if r2 < st["best_r"]:
            st["best_v"], st["best_s"], st["best_r"] = list(v2), list(s2), r2
            if kind == "speed":
                st["speed_improved"] += 1
            if r2 < R * (1.0 - 1e-12):     # a rigid floor sits at exactly R; skip float noise there
                got = certify(n, v2, s2)
                if got is None:
                    note({"n": n, "event": "float_below_R_exact_failed", "E": E_of(n, r2)})
                else:
                    cert, facts = got
                    name = "found_n%03d.json" % n
                    save_json(os.path.join(out, name), {
                        "cert": cert, "facts": facts, "E_float": E_of(n, r2), "route": 44,
                        "start": st["start"], "speeds_changed_from_start":
                            sorted(set(v2) ^ set(st["start_v"]))})
                    note({"n": n, "event": "found", "file": name, "E": E_of(n, r2)})
                    return name
    return None


def init_state(LP, n, starts):
    pop = []
    info = []
    for rt, U, v, s in starts:
        r0 = LP.lfloat(v, s)
        s1, r1, _ = LP.descend(v, s, r0)
        pop.append({"v": v, "s": s1, "r": r1})
        info.append({"route": rt, "U": U, "E_start": E_of(n, r0), "E_descent": E_of(n, r1)})
    b = min(range(len(pop)), key=lambda i: pop[i]["r"])
    return {"pop": pop, "best_v": list(pop[b]["v"]), "best_s": list(pop[b]["s"]),
            "best_r": pop[b]["r"], "start": info, "start_v": list(pop[b]["v"]), "moves": 0,
            "lps": 0, "speed_moves": 0, "speed_accepted": 0, "speed_improved": 0,
            "errors": [], "found": None}


def worker(job):
    import lpshift as LP
    rng = random.Random(job["seed"])
    out = job["out"]
    log = os.path.join(out, "w%d.jsonl" % job["wid"])
    rec = {"wid": job["wid"], "sizes": {}, "found": [], "errors": []}

    def note(d):
        d["t"] = round(time.time(), 1)
        d["wid"] = job["wid"]
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(d, sort_keys=True) + "\n")

    try:
        states = {}
        for n in job["sizes"]:
            starts = load_near(n)
            if not starts:
                rec["sizes"][str(n)] = {"skipped": "no near file"}
                continue
            states[n] = init_state(LP, n, starts)
            note({"n": n, "event": "start", "start": states[n]["start"],
                  "E_best_start": E_of(n, states[n]["best_r"])})
            st0 = states[n]
            if st0["best_r"] < (1.0 - 1e-12) / (n + 1):
                got = certify(n, st0["best_v"], st0["best_s"])
                if got is not None:
                    cert, facts = got
                    name = "found_n%03d.json" % n
                    save_json(os.path.join(out, name), {
                        "cert": cert, "facts": facts, "E_float": E_of(n, st0["best_r"]), "route": 44,
                        "start": st0["start"], "speeds_changed_from_start": [],
                        "note": "certified right after the first descent of the starts"})
                    st0["found"] = name
                    note({"n": n, "event": "found", "file": name, "E": E_of(n, st0["best_r"])})
        rnd = 0
        while time.time() < job["deadline"]:
            live = [n for n in job["sizes"] if n in states and states[n]["found"] is None]
            if not live:
                break
            for n in live:
                if time.time() >= job["deadline"]:
                    break
                st = states[n]
                secs = job["slice"] * (2.0 if (n == 81 and rnd == 0) else 1.0)
                st["found"] = run_size(LP, n, st, secs, rng, job["deadline"], note, out)
                note({"n": n, "round": rnd, "best_E": E_of(n, st["best_r"]), "moves": st["moves"],
                      "speed_moves": st["speed_moves"], "speed_improved": st["speed_improved"],
                      "found": st["found"]})
                save_json(os.path.join(out, "best_n%03d.json" % n), {
                    "n": n, "speeds": st["best_v"], "shifts": [repr(x) for x in st["best_s"]],
                    "E_float": E_of(n, st["best_r"]), "rho_float": st["best_r"], "route": 44,
                    "note": "best float configuration (not a certificate)"})
            rnd += 1
        for n, st in states.items():
            rec["sizes"][str(n)] = {
                "start": st["start"], "best_E": E_of(n, st["best_r"]), "moves": st["moves"],
                "lps": st["lps"], "speed_moves": st["speed_moves"],
                "speed_accepted": st["speed_accepted"], "speed_improved": st["speed_improved"],
                "speeds_changed": sorted(set(st["best_v"]) ^ set(st["start_v"])),
                "found": st["found"], "errors": st["errors"][:5]}
            if st["found"]:
                rec["found"].append(st["found"])
    except Exception as ex:  # noqa: BLE001
        rec["errors"].append(repr(ex))
        rec["trace"] = traceback.format_exc()[-2000:]
    return rec


# ---------------------------------------------------------------- controls
def load_cover(path):
    with open(path, encoding="utf-8") as fh:
        c = json.load(fh)
    v = [int(x) for x, _ in c["runners"]]
    s = [parse_frac(y) for _, y in c["runners"]]
    return int(c["n"]), v, s


def control_c1():
    n, v, s = load_cover(os.path.join(HERE, "cover_n083.json"))
    ok, _, facts = exact_facts(n, v, s)
    neg_v = list(range(1, n + 1))
    neg_ok, _, neg_facts = exact_facts(n, neg_v, [F(0)] * n)
    return {"cover_n083_accepted": ok, "facts": facts, "speeds_1_to_n_rejected": not neg_ok,
            "negative_gap": neg_facts["own_check_gap"], "pass": bool(ok and not neg_ok)}


def control_c2(seconds, seed):
    """Perturb cover_n083's shifts by N(0, 1e-3) and finish them back."""
    import lpshift as LP
    rng = random.Random(seed)
    n, v, s = load_cover(os.path.join(HERE, "cover_n083.json"))
    sp = [(float(x) + rng.gauss(0.0, 1e-3)) % 1.0 for x in s]
    r0 = LP.lfloat(v, sp)
    st = {"pop": [], "best_v": v, "best_s": sp, "best_r": r0, "start": [{"route": "cover_n083 perturbed",
          "E_start": E_of(n, r0)}], "start_v": list(v), "moves": 0, "lps": 0, "speed_moves": 0,
          "speed_accepted": 0, "speed_improved": 0, "errors": [], "found": None}
    s1, r1, _ = LP.descend(v, sp, r0)
    st["pop"] = [{"v": v, "s": s1, "r": r1}]
    if r1 < st["best_r"]:
        st["best_s"], st["best_r"] = s1, r1
    tmpdir = os.path.join(HERE, "c2tmp")
    os.makedirs(tmpdir, exist_ok=True)
    got = None
    if r1 < 1.0 / (n + 1):
        got = certify(n, v, s1)
    name = None
    if got is None:
        name = run_size(LP, n, st, seconds, rng, time.time() + seconds, lambda d: None, tmpdir, p_speed=0.0)
    return {"E_perturbed": E_of(n, r0), "E_after_descent": E_of(n, r1), "best_E": E_of(n, st["best_r"]),
            "certified": bool(got is not None or name is not None), "moves": st["moves"],
            "pass": bool(got is not None or name is not None)}


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--wait", type=float, default=90.0)
    ap.add_argument("--out", default="out_lpnear")
    ap.add_argument("--groups", default="81,61/62,74")
    ap.add_argument("--minutes", type=float, default=420.0)
    ap.add_argument("--seed", type=int, default=44)
    ap.add_argument("--slice", type=float, default=900.0)
    ap.add_argument("--c2", type=float, default=0.0, help="seconds for control C2 (0 = skip)")
    a = ap.parse_args(argv)
    if a.fetch:
        fetch(a.wait)
        return
    t0 = time.time()
    deadline = t0 + 60.0 * a.minutes
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "lpnear.json")
    res = {"route": 44, "version": VERSION, "open": OPEN, "groups": None, "controls": {},
           "workers": [], "found": []}
    fp = os.path.join(HERE, "fetched44.json")
    if os.path.exists(fp):
        with open(fp, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)
    groups = [[int(x) for x in g.split(",") if x.strip()] for g in a.groups.split("/")]
    groups = [g for g in groups if g]
    res["groups"] = groups
    try:
        res["controls"]["C1"] = control_c1()
    except Exception as ex:  # noqa: BLE001
        res["controls"]["C1"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:], "pass": False}
    print("LPNEAR C1 %s" % json.dumps(res["controls"]["C1"], sort_keys=True), flush=True)
    save_json(path, res)
    if not res["controls"]["C1"].get("pass"):
        res["search"] = "not run: control C1 failed"
        save_json(path, res)
        print("STATUS lpnear v%d | C1 FAILED" % VERSION, flush=True)
        return
    if a.c2 > 0:
        try:
            res["controls"]["C2"] = control_c2(a.c2, a.seed)
        except Exception as ex:  # noqa: BLE001
            res["controls"]["C2"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:], "pass": False}
        print("LPNEAR C2 %s" % json.dumps(res["controls"]["C2"], sort_keys=True), flush=True)
        save_json(path, res)
    jobs = [{"wid": i, "sizes": g, "deadline": deadline, "out": a.out, "seed": a.seed * 1000 + i,
             "slice": a.slice} for i, g in enumerate(groups)]
    print("LPNEAR v%d groups=%s minutes=%s slice=%s" % (VERSION, groups, a.minutes, a.slice), flush=True)
    try:
        with mp.get_context("fork").Pool(len(jobs)) as pool:
            res["workers"] = pool.map(worker, jobs)
    except Exception as ex:  # noqa: BLE001
        res["workers"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:]}
    # re-check every found file from disk with both exact checkers
    for name in sorted(os.listdir(a.out)):
        if name.startswith("found_n") and name.endswith(".json"):
            with open(os.path.join(a.out, name), encoding="utf-8") as fh:
                cert = json.load(fh)["cert"]
            n = int(cert["n"])
            v = [int(x) for x, _ in cert["runners"]]
            s = [parse_frac(y) for _, y in cert["runners"]]
            ok, _, facts = exact_facts(n, v, s)
            res["found"].append({"file": name, "n": n, "both_exact_checks": ok, "facts": facts,
                                 "open_size": n in OPEN})
    res["sizes_found"] = sorted({f["n"] for f in res["found"] if f["both_exact_checks"]})
    best = {}
    if isinstance(res["workers"], list):
        for w in res["workers"]:
            for n, d in w.get("sizes", {}).items():
                if "best_E" in d:
                    best[n] = d["best_E"]
    res["best_E"] = dict(sorted(best.items(), key=lambda kv: int(kv[0])))
    res["minutes"] = round((time.time() - t0) / 60.0, 1)
    save_json(path, res)
    print("STATUS lpnear v%d | C1 %s | C2 %s | found %s | %.1f min" % (
        VERSION, res["controls"]["C1"].get("pass"), res["controls"].get("C2", {}).get("pass"),
        ",".join(str(x) for x in res["sizes_found"]) or "-", res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
