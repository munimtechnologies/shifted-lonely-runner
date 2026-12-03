# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""md80: measure descent toward an 80-runner shifted Lonely Runner cover (route 22,
PREREG_rules_ba.md, gate probe Z13). Standard library only; builds on anneal58.py v3 (gamma, chain
polish, exact margins), grow80.py v1 (the exact shift sweep) and verify_cover.py (exact checks).

Why. Gate probe Z12 (RESULTS_rules_ay.md) added one runner to MV2's chain-polished 79-runner cover
(margin E = 1/gamma - 80 = 0.469) and found the 80-runner margin E80 = 1/gamma - 81 at exactly
0.469 - 1 = -0.531 for all six added speeds, after chain polish, the single-runner ratchet and
pair moves alike. The reason is structural: gamma is a maximum over times t, the polished 79 has
many times at which that maximum is reached, and one added runner leaves most of them where they
were. So gamma does not move, and every move that is judged by gamma sees a flat landscape.

md80 judges moves by a different objective: the measure U of the times left uncovered by the open
arcs of radius R_t = 1/(81 + e), e > 0 small. U is piecewise linear in each runner's shift, the
best shift of one runner with the others fixed is found exactly by a sweep (as in grow80), and
U = 0 means that the 80 runners cover at R_t, i.e. a counterexample with margin about e.

Moves.
  shift move  runner i: take the gaps G_i of the other runners at R_t and put runner i at the
              middle of the widest plateau of shifts that cover the most of G_i (exact sweep).
              Kept only if the recomputed U strictly drops.
  speed move  the same over every unused speed up to vmax, for a few runners next to a gap.
  descend     shift sweeps until none helps, then a speed sweep, repeated: a local minimum of U.
  kick        ruin and recreate: take k runners out (mostly runners next to a gap), put them back
              one at a time, each at one of the three best (speed, shift) pairs for the gaps of
              the rest, then descend. Kept if U drops, else with probability exp(-dU / (T U));
              back to the best after `restart` tries without a new best.
A configuration with U = 0 is checked by finish(): float gamma, chain polish, then
grow80.exact_cover (verify_cover in exact rationals) and an exact margin bound. Only a
configuration that passes is written as found80_*.json.
"""
import argparse
import json
import math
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
import verify_cover  # noqa: E402

VMAX = 320
ZERO = 1e-13


# ----------------------------------------------------------------------------- small helpers

def lower_priority():
    """Lowest CPU priority for this process (children inherit it)."""
    try:
        if os.name == "nt":
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000)  # BELOW_NORMAL_PRIORITY_CLASS
        else:
            os.nice(19)
    except Exception:  # priority is a courtesy, never a reason to stop
        pass


def log(path, rec):
    rec = dict(rec)
    rec["t"] = round(time.time(), 1)
    line = json.dumps(rec, sort_keys=True)
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    print(line, flush=True)


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


# ----------------------------------------------------------------------------- arcs and gaps

def arcs_ids(v, s, R):
    """The arcs of anneal58.float_intervals with the runner index: (a, b, i), sorted. Same float
    operations as anneal58, so the gaps computed from them are the same."""
    out = []
    for i, (w, x) in enumerate(zip(v, s)):
        h = R / w
        for j in range(w):
            c = ((j - x) / w) % 1.0
            a, b = c - h, c + h
            out.append((a, b, i))
            if a < 0:
                out.append((a + 1.0, b + 1.0, i))
            if b > 1:
                out.append((a - 1.0, b - 1.0, i))
    out.sort()
    return out


def gaps_from_arcs(arcs, skip=-1):
    """anneal58.float_gaps on the arcs of every runner except `skip` (the list is already sorted,
    and a sublist of a sorted list is sorted)."""
    gaps = []
    reach = 0.0
    for a, b, i in arcs:
        if i == skip:
            continue
        if a > 1.0:
            break
        if a >= reach:
            gaps.append((reach, a))
        if b > reach:
            reach = b
            if reach > 1.0:
                break
    if reach <= 1.0:
        gaps.append((reach, 1.0))
    return gaps


def gaps_edges(v, s, R):
    """(gaps, edge): the float gaps at R and the set of runners whose arcs end or start at a gap."""
    gaps = []
    edge = set()
    reach = 0.0
    who = -1
    for a, b, i in arcs_ids(v, s, R):
        if a > 1.0:
            break
        if a >= reach:
            gaps.append((reach, a))
            edge.add(i)
            if who >= 0:
                edge.add(who)
        if b > reach:
            reach = b
            who = i
            if reach > 1.0:
                break
    if reach <= 1.0:
        gaps.append((reach, 1.0))
        if who >= 0:
            edge.add(who)
    return gaps, edge


def measure(v, s, R):
    """U: the measure of the times in [0, 1] that no open arc of radius R covers."""
    return G.gap_measure(gaps_from_arcs(arcs_ids(v, s, R)))


# ----------------------------------------------------------------------------- exact sweep

def best_shift_mid(w, gaps, R, tol=1e-13):
    """Like grow80.best_shift (the same exact sweep over breakpoints), but returns the middle of
    the widest run of breakpoints at which the covered measure is within tol of the maximum, so
    the runner sits with slack. Returns (covered measure, shift, run width) or None when there are
    no gaps or a gap is too long for one period."""
    if not gaps:
        return None
    tr = []
    ev = []
    for g0, g1 in gaps:
        a = w * g0
        L = w * (g1 - g0)
        if L + 2.0 * R > 1.0:
            return None
        tr.append((a, L))
        lo = min(L, 2.0 * R)
        hi = max(L, 2.0 * R)
        base = -R - L - a
        for off, dl in ((0.0, 1), (lo, -1), (hi, -1), (L + 2.0 * R, 1)):
            ev.append(((base + off) % 1.0, dl))
    ev.sort()
    m = len(ev)
    k0 = 0
    width = -1.0
    for k in range(m):
        nxt = ev[k + 1][0] if k + 1 < m else ev[0][0] + 1.0
        if nxt - ev[k][0] > width:
            width = nxt - ev[k][0]
            k0 = k
    x0 = ev[k0][0] + width / 2.0
    val = 0.0
    slope = 0
    for a, L in tr:
        f, sl = G.trap(x0, a, L, R)
        val += f
        slope += sl
    cur = x0
    pts = []
    vals = []
    for step in range(1, m + 1):
        k = k0 + step
        p = ev[k % m][0] + (1.0 if k >= m else 0.0)
        val += slope * (p - cur)
        cur = p
        pts.append(p)
        vals.append(val)
        slope += ev[k % m][1]
    top = max(vals)
    best_len = -1.0
    best_mid = pts[vals.index(top)]
    # the function is periodic and the sweep starts at x0, which may lie inside the best run, so
    # scan the list twice over (second copy shifted by one period) and let a run starting in the
    # first copy continue into the second (at most m points)
    pts2 = pts + [p + 1.0 for p in pts]
    vals2 = vals + vals
    j = 0
    while j < m:
        if vals2[j] >= top - tol:
            e = j
            while e + 1 < j + m and vals2[e + 1] >= top - tol:
                e += 1
            if pts2[e] - pts2[j] > best_len:
                best_len = pts2[e] - pts2[j]
                best_mid = (pts2[j] + pts2[e]) / 2.0
            j = e + 1
        else:
            j += 1
    x = best_mid % 1.0
    return G.coverage_at(w, x, gaps, R), x, best_len


def runner_best(v, s, i, R, speeds, arcs=None, top=1):
    """Runner i moved with the others fixed: the `top` best (U after, speed, shift) over the
    candidate speeds, best first (empty if no speed fits)."""
    if arcs is None:
        arcs = arcs_ids(v, s, R)
    gaps = gaps_from_arcs(arcs, i)
    tot = G.gap_measure(gaps)
    if not gaps or tot <= 0.0:
        return [(0.0, v[i], s[i])]
    out = []
    for w in speeds:
        r = best_shift_mid(w, gaps, R)
        if r is None:
            continue
        out.append((max(0.0, tot - r[0]), w, r[1]))
    out.sort(key=lambda z: (z[0], z[1]))
    return out[:top]


# ----------------------------------------------------------------------------- descent and kicks

def descend(v, s, R, vmax, deadline, rng, speed_moves=True, speed_runners=12, max_rounds=60):
    """Local descent of U by shift moves (every runner) and speed moves (up to speed_runners
    runners next to a gap). U never rises: a move is kept only if the recomputed U strictly drops.
    Returns (speeds, shifts, U, stats)."""
    v = list(v)
    s = [x % 1.0 for x in s]
    arcs = arcs_ids(v, s, R)
    U = G.gap_measure(gaps_from_arcs(arcs))
    st = {"rounds": 0, "shift": 0, "speed": 0}
    while U > 0.0 and st["rounds"] < max_rounds and time.time() < deadline:
        st["rounds"] += 1
        improved = False
        order = list(range(len(v)))
        rng.shuffle(order)
        for i in order:
            if U <= 0.0 or time.time() > deadline:
                break
            res = runner_best(v, s, i, R, [v[i]], arcs)
            if not res:
                continue
            u, w, x = res[0]
            if u >= U * (1.0 - 1e-9):
                continue
            s2 = list(s)
            s2[i] = x
            arcs2 = arcs_ids(v, s2, R)
            U2 = G.gap_measure(gaps_from_arcs(arcs2))
            if U2 < U:
                s, U, arcs = s2, U2, arcs2
                improved = True
                st["shift"] += 1
        if improved:
            continue
        if not speed_moves or U <= 0.0:
            break
        _, edge = gaps_edges(v, s, R)
        cand = sorted(edge)
        rng.shuffle(cand)
        for i in cand[:speed_runners]:
            if U <= 0.0 or time.time() > deadline:
                break
            used = set(v)
            speeds = [w for w in range(1, vmax + 1) if w not in used]
            res = runner_best(v, s, i, R, speeds, arcs)
            if not res:
                continue
            u, w, x = res[0]
            if u >= U * (1.0 - 1e-9):
                continue
            v2 = list(v)
            s2 = list(s)
            v2[i] = w
            s2[i] = x
            arcs2 = arcs_ids(v2, s2, R)
            U2 = G.gap_measure(gaps_from_arcs(arcs2))
            if U2 < U:
                v, s, U, arcs = v2, s2, U2, arcs2
                improved = True
                st["speed"] += 1
        if not improved:
            break
    return v, s, U, st


def ruin_recreate(v, s, R, vmax, rng, k, edge=None, top=3):
    """Take k runners out (70% of the time among the edge runners) and put them back one at a
    time at one of the `top` best (speed, shift) pairs for the gaps of the rest; 30% of the time a
    runner keeps its own speed if it is free. Speeds stay distinct and within 1..vmax (vmax must
    exceed the number of runners). Returns (speeds, shifts)."""
    n = len(v)
    k = max(1, min(k, n))
    if edge and len(edge) >= k and rng.random() < 0.7:
        pool = sorted(edge)
    else:
        pool = list(range(n))
    idx = rng.sample(pool, k)
    out = set(idx)
    kv = [v[i] for i in range(n) if i not in out]
    ks = [s[i] % 1.0 for i in range(n) if i not in out]
    rng.shuffle(idx)
    for i in idx:
        used = set(kv)
        free = [w for w in range(1, vmax + 1) if w not in used]
        gaps = A.float_gaps(kv, ks, R)
        choice = None
        if gaps and G.gap_measure(gaps) > 0.0:
            if v[i] not in used and rng.random() < 0.3:
                speeds = [v[i]]
            else:
                speeds = free
            opts = []
            for w in speeds:
                r = best_shift_mid(w, gaps, R)
                if r is not None:
                    opts.append((-r[0], w, r[1]))
            opts.sort()
            if opts:
                _, w, x = opts[rng.randrange(min(top, len(opts)))]
                choice = (w, x)
        if choice is None:
            w = v[i] if v[i] not in used else rng.choice(free)
            choice = (w, s[i] % 1.0 if w == v[i] else rng.random())
        kv.append(int(choice[0]))
        ks.append(choice[1] % 1.0)
    return kv, ks


def search(v, s, R, vmax, deadline, rng, T=0.03, kmin=2, kmax=6, restart=15, speed_runners=12,
           on_best=None, on_iter=None):
    """Iterated local search on U: descend, then kicks (ruin and recreate + descend) until U = 0
    or the deadline. The best is only replaced by a strictly better one. Returns
    (speeds, shifts, U, info)."""
    s = [x % 1.0 for x in s]
    info = {"U_start": measure(v, s, R), "iters": 0, "accepts": 0, "news": 0}
    cv, cs, cU, st = descend(v, s, R, vmax, deadline, rng, speed_runners=speed_runners)
    info["U_desc"] = cU
    info["first"] = st
    bv, bs, bU = cv, cs, cU
    if bU < info["U_start"] and on_best:
        on_best(bv, bs, bU, info)
    since = 0
    while bU > 0.0 and time.time() < deadline:
        info["iters"] += 1
        _, edge = gaps_edges(cv, cs, R)
        k = rng.randint(kmin, kmax)
        kv, ks = ruin_recreate(cv, cs, R, vmax, rng, k, edge)
        kv, ks, kU, kst = descend(kv, ks, R, vmax, deadline, rng, speed_runners=speed_runners)
        if kU < cU:
            acc = True
        else:
            temp = T * max(cU, 1e-300)
            acc = rng.random() < math.exp(-min(700.0, (kU - cU) / temp))
        if acc:
            cv, cs, cU = kv, ks, kU
            info["accepts"] += 1
        if kU < bU:
            bv, bs, bU = kv, ks, kU
            info["news"] += 1
            since = 0
            if on_best:
                on_best(bv, bs, bU, info)
        else:
            since += 1
            if since >= restart:
                cv, cs, cU = bv, bs, bU
                since = 0
        if on_iter:
            on_iter(info["iters"], k, kU, cU, bU, kst)
    info["U_best"] = bU
    return bv, bs, bU, info


# ----------------------------------------------------------------------------- exact check

def finish(v, s, label=""):
    """Exact check of a configuration of n runners at radius 1/(n + 1): float gamma, chain polish,
    grow80.exact_cover (verify_cover in rationals) and an exact margin bound. Returns a dict with
    the certificate and its exact facts, or None."""
    n = len(v)
    if len(set(v)) != n:
        return None
    s = [x % 1.0 for x in s]
    g = A.gamma_float(v, s)
    m0 = 1.0 / g - (n + 1)
    if m0 <= 0.0:
        return None
    pv, ps, m = list(v), s, m0
    polished = False
    try:
        qv, qs, qg, _ = A.chain_polish(v, s, rounds=20)
        if qg <= g:
            pv, ps, m = list(qv), qs, 1.0 / qg - (n + 1)
            polished = True
    except Exception:  # the polish is only a bonus
        pass
    cert = G.exact_cover(pv, ps, m)
    if cert is None and polished:
        pv, ps, m = list(v), s, m0
        cert = G.exact_cover(pv, ps, m)
    if cert is None:
        return None
    facts = verify_cover.check_certificate(cert)
    if not facts["counterexample"]:
        return None
    e, _ = A.exact_margin(pv, ps, m)
    return {"n": n, "cert": cert, "facts": facts, "float_margin": m, "float_margin_raw": m0,
            "exact_margin_bound": e, "found_by": "md80 v%d %s" % (VERSION, label)}


def polished79(seconds=150.0):
    """MV2's 79-runner certificate, chain-polished with its own speeds (as in Z10 and Z12).
    Returns (speeds, shifts, gamma, exact bound e or None, exact shifts)."""
    v, sf = G.load79()
    s = [float(x) for x in sf]
    pv, ps, pg, _ = A.chain_polish(v, s, rounds=40, deadline=time.time() + seconds)
    e, sfe = A.exact_margin(pv, ps, 1.0 / pg - 80)
    return pv, ps, pg, e, sfe


def base79_cert(v, sfe, e):
    """Certificate that the 79 speeds cover at radius 1/(80 + e) (exact), or None."""
    if e is None or e <= 0:
        return None
    ee = F(int(round(e * 10 ** 6)), 10 ** 6)
    cert = {"n": 79, "R": str(1 / (80 + ee)), "R_plain": "1/80", "exact_margin": "%.3f" % e,
            "runners": [[int(a), str(b)] for a, b in zip(v, sfe)],
            "same_speeds_as": "cover_n079.json", "found_by": "md80 v%d chain polish" % VERSION}
    facts = verify_cover.check_certificate(cert)
    if not facts["counterexample"]:
        return None
    cert["facts"] = facts
    return cert


# ----------------------------------------------------------------------------- workers

def worker(job):
    """One search from base + one added runner. Never raises; errors are returned."""
    res = {"wid": job["wid"], "error": None, "found": False, "U_best": None, "U_add": None}
    path = os.path.join(job["out"], "w%d.jsonl" % job["wid"])
    try:
        if job.get("nice"):
            lower_priority()
        rng = random.Random(job["seed"])
        R = job["R"]
        v = [int(w) for w in job["v"]] + [int(job["add"][0])]
        s = [x % 1.0 for x in job["s"]] + [job["add"][1] % 1.0]
        n = len(v)
        res["U_add"] = measure(v, s, R)
        log(path, {"phase": "A", "wid": job["wid"], "w": int(job["add"][0]), "U": res["U_add"]})
        best_path = os.path.join(job["out"], "best%d_w%d.json" % (n, job["wid"]))
        last = [time.time()]

        def on_best(bv, bs, bU, info):
            write_json(best_path, {"n": n, "R": R, "U": bU, "speeds": list(bv),
                                   "shifts": [x % 1.0 for x in bs]})
            log(path, {"phase": "N", "wid": job["wid"], "it": info["iters"], "U": bU,
                       "ratio": bU / res["U_add"] if res["U_add"] > 0 else 0.0})

        def on_iter(it, k, kU, cU, bU, kst):
            if time.time() - last[0] >= job.get("log_every", 60.0):
                last[0] = time.time()
                log(path, {"phase": "I", "wid": job["wid"], "it": it, "k": k, "kU": kU,
                           "cur": cU, "best": bU, "rounds": kst["rounds"],
                           "shift": kst["shift"], "speed": kst["speed"]})

        bv, bs, bU, info = search(v, s, R, job["vmax"], job["deadline"], rng, T=job.get("T", 0.03),
                                  kmin=job.get("kmin", 2), kmax=job.get("kmax", 6),
                                  speed_runners=job.get("speed_runners", 12), on_best=on_best,
                                  on_iter=on_iter)
        res.update({"U_best": bU, "U_desc": info["U_desc"], "iters": info["iters"],
                    "accepts": info["accepts"], "news": info["news"], "best_v": list(bv),
                    "best_s": [x % 1.0 for x in bs]})
        write_json(best_path, {"n": n, "R": R, "U": bU, "speeds": list(bv),
                               "shifts": [x % 1.0 for x in bs]})
        if bU <= ZERO:
            fin = finish(bv, bs, "w%d" % job["wid"])
            log(path, {"phase": "X", "wid": job["wid"], "exact": fin is not None})
            if fin is not None:
                res["found"] = True
                res["exact_margin_bound"] = fin["exact_margin_bound"]
                write_json(os.path.join(job["out"], "found%d_w%d.json" % (n, job["wid"])), fin)
            else:
                write_json(os.path.join(job["out"], "cand%d_w%d.json" % (n, job["wid"])),
                           {"n": n, "R": R, "U": bU, "speeds": list(bv),
                            "shifts": [x % 1.0 for x in bs]})
    except Exception:
        res["error"] = traceback.format_exc()[-1500:]
        try:
            log(path, {"phase": "ERROR", "wid": job["wid"], "error": res["error"]})
        except Exception:
            pass
    return res


# ----------------------------------------------------------------------------- driver

def run(a):
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    if a.nice:
        lower_priority()
    path = os.path.join(a.out, "md80.jsonl")
    log(path, {"phase": "start", "version": VERSION, "anneal58": A.VERSION, "grow80": G.VERSION,
               "args": vars(a), "python": sys.version.split()[0]})
    end = t0 + a.minutes * 60.0
    pv, ps, pg, e79, sfe = polished79(a.base_seconds)
    m79 = 1.0 / pg - 80
    c79 = base79_cert(pv, sfe, e79)
    if c79 is not None:
        write_json(os.path.join(a.out, "base79_polished.json"), c79)
    log(path, {"phase": "B", "m79": m79, "exact": e79, "cert": c79 is not None})
    R = 1.0 / (81.0 + a.e)
    gaps = A.float_gaps(pv, ps, R)
    U79 = G.gap_measure(gaps)
    scores = G.add_scores(pv, ps, R, a.vmax, gaps)
    W = max(1, a.workers)
    top = scores[:W]
    if not top:
        print("STATUS md80 v%d | no gaps or no speed fits at R=1/%.3f (gaps %d) | FOUND80=NO" % (
            VERSION, 1.0 / R, len(gaps)), flush=True)
        return {"version": VERSION, "gaps": len(gaps), "U79": U79}
    log(path, {"phase": "G", "R": R, "gaps": len(gaps), "U79": U79,
               "top": [[w, (c / U79) if U79 > 0 else 0.0] for c, w, _ in scores[:8]]})
    jobs = [{"wid": i, "v": list(pv), "s": list(ps), "add": [top[i % len(top)][1],
                                                             top[i % len(top)][2]],
             "seed": a.seed * 1000 + i, "deadline": end, "out": a.out, "R": R, "vmax": a.vmax,
             "T": a.T, "kmin": a.kmin, "kmax": a.kmax, "speed_runners": a.speed_runners,
             "nice": a.nice} for i in range(W)]
    if W == 1:
        res = [worker(jobs[0])]
    else:
        with mp.get_context().Pool(W) as pool:
            res = pool.map(worker, jobs)
    okr = [r for r in res if r.get("U_best") is not None]
    best = min(okr, key=lambda r: r["U_best"]) if okr else None
    summary = {"version": VERSION, "m79": m79, "exact79": e79, "R": R, "e": a.e, "gaps": len(gaps),
               "U79": U79,
               "workers": [{k: r.get(k) for k in ("wid", "error", "U_add", "U_desc", "U_best",
                                                  "iters", "accepts", "news", "found",
                                                  "exact_margin_bound")} for r in res],
               "U_best": best["U_best"] if best else None,
               "found80": any(r.get("found") for r in res),
               "minutes": round((time.time() - t0) / 60.0, 1)}
    write_json(os.path.join(a.out, "summary_md80.json"), summary)
    print("STATUS md80 v%d | m79 %.6f exact>=%s | R=1/%.3f gaps %d U79 %.3e | U_add %s | "
          "U_best %s (%s of U79) | FOUND80=%s | errors %d | %.1f min" % (
              VERSION, m79, e79, 1.0 / R, len(gaps), U79,
              ",".join("%.3e" % r["U_add"] for r in res if r.get("U_add") is not None),
              ("%.3e" % best["U_best"]) if best else "-",
              ("%.4f" % (best["U_best"] / U79)) if (best and U79 > 0) else "-",
              "YES" if summary["found80"] else "NO", sum(1 for r in res if r.get("error")),
              summary["minutes"]), flush=True)
    return summary


# ----------------------------------------------------------------------------- probe Z13

def probe_z13(label="Z13", budget=370):
    """Gate probe Z13 (PREREG_rules_ba.md). Short report; the STATUS line comes last and repeats
    every number the predictions use."""
    t0 = time.time()
    out = ["REPORT %s md80 v%d (anneal58 v%d, grow80 v%d), stdlib" % (
        label, VERSION, A.VERSION, G.VERSION)]
    st = dict.fromkeys(("S1", "S2", "P79", "D", "I"), "SKIP")
    key = dict.fromkeys(("m79", "e79", "ng", "U79", "w", "cov", "Ua", "Ud", "dr", "ds", "dp",
                         "Ui", "it", "acc", "new", "f80"), "-")
    # S1: gaps from the indexed arcs equal anneal58.float_gaps, with and without one runner
    rng = random.Random(21)
    bad = 0
    for _ in range(25):
        n = rng.randint(3, 14)
        v = rng.sample(range(1, 50), n)
        s = [rng.random() for _ in v]
        R = rng.uniform(0.005, 0.2)
        arcs = arcs_ids(v, s, R)
        if gaps_from_arcs(arcs) != A.float_gaps(v, s, R):
            bad += 1
        k = rng.randrange(n)
        if gaps_from_arcs(arcs, k) != A.float_gaps(v[:k] + v[k + 1:], s[:k] + s[k + 1:], R):
            bad += 1
    st["S1"] = "PASS" if bad == 0 else "FAIL"
    out.append("S1 gaps match anneal58 bad=%d -> %s" % (bad, st["S1"]))
    # S2: a removed runner is put back with full coverage and slack
    rng = random.Random(4)
    bad = 0
    done = 0
    for _ in range(4):
        v = rng.sample(range(1, 37), 12)
        s = [rng.random() for _ in v]
        R = A.gamma_float(v, s) * 1.01
        if 4.0 * R > 1.0:
            continue
        for k in range(12):
            gaps = A.float_gaps(v[:k] + v[k + 1:], s[:k] + s[k + 1:], R)
            if not gaps:
                continue
            done += 1
            r = best_shift_mid(v[k], gaps, R)
            if r is None or abs(r[0] - G.gap_measure(gaps)) > 1e-9 or not r[2] > 0:
                bad += 1
                continue
            s2 = list(s)
            s2[k] = r[1]
            if measure(v, s2, R) > 1e-12:
                bad += 1
    st["S2"] = "PASS" if (bad == 0 and done > 0) else "FAIL"
    out.append("S2 removed runner put back cases=%d bad=%d -> %s" % (done, bad, st["S2"]))
    # P79: the chain-polished 79 (as in Z10 and Z12)
    ta = time.time()
    pv, ps, pg, e79, _ = polished79(45.0)
    m79 = 1.0 / pg - 80
    st["P79"] = "PASS" if e79 is not None else "FAIL"
    key.update({"m79": "%.6f" % m79, "e79": str(e79)})
    out.append("P79 margin %.6f exact>=%s sec=%.0f -> %s" % (m79, e79, time.time() - ta, st["P79"]))
    # G: the gaps at R_t = 1/81.02 and the best added runner
    R = 1.0 / 81.02
    gaps = A.float_gaps(pv, ps, R)
    U79 = G.gap_measure(gaps)
    sc = G.add_scores(pv, ps, R, VMAX, gaps)
    key.update({"ng": str(len(gaps)), "U79": "%.3e" % U79})
    found = None
    if sc and U79 > 0:
        c, w, x = sc[0]
        v80 = list(pv) + [w]
        s80 = list(ps) + [x]
        Ua = measure(v80, s80, R)
        key.update({"w": str(w), "cov": "%.3f" % (c / U79), "Ua": "%.3e" % Ua})
        out.append("G R=1/81.02 gaps=%d U79=%.3e add w=%d cov=%.3f U_add=%.3e" % (
            len(gaps), U79, w, c / U79, Ua))
        # D: one descent (shift sweeps, then speed moves for up to 12 edge runners)
        ta = time.time()
        drng = random.Random(13)
        dv, ds, dU, dst = descend(v80, s80, R, VMAX, min(t0 + 170, t0 + budget - 60), drng)
        ok = dU <= Ua + 1e-15 and len(set(dv)) == 80 and max(dv) <= VMAX and dU == measure(dv, ds, R)
        st["D"] = "PASS" if ok else "FAIL"
        key.update({"Ud": "%.3e" % dU, "dr": str(dst["rounds"]), "ds": str(dst["shift"]),
                    "dp": str(dst["speed"])})
        out.append("D U %.3e -> %.3e (%.3f of U_add) rounds=%d shift=%d speed=%d sec=%.0f -> %s" % (
            Ua, dU, dU / Ua if Ua > 0 else 0.0, dst["rounds"], dst["shift"], dst["speed"],
            time.time() - ta, st["D"]))
        # I: iterated local search with the time left
        ta = time.time()
        iv, is_, iU, inf = search(dv, ds, R, VMAX, t0 + budget - 35, drng)
        ok = iU <= dU and len(set(iv)) == 80 and max(iv) <= VMAX
        st["I"] = "PASS" if ok else "FAIL"
        key.update({"Ui": "%.3e" % iU, "it": str(inf["iters"]), "acc": str(inf["accepts"]),
                    "new": str(inf["news"])})
        out.append("I U %.3e -> %.3e (%.3f of U_add) iters=%d accepts=%d news=%d sec=%.0f -> %s" % (
            dU, iU, iU / Ua if Ua > 0 else 0.0, inf["iters"], inf["accepts"], inf["news"],
            time.time() - ta, st["I"]))
        if iU <= ZERO:
            found = finish(iv, is_, "Z13")
            if found is None:
                out.append("CAND80 R=1/81.02 U=%.3e %s" % (iU, ";".join(
                    "%d:%.12f" % (a, b % 1.0) for a, b in zip(iv, is_))))
            else:
                out.append("FOUND80 exact_margin>=%s %s" % (found["exact_margin_bound"], ";".join(
                    "%d:%s" % (a, b) for a, b in found["cert"]["runners"])))
    key["f80"] = "YES" if found else "NO"
    out.append("elapsed=%.0f" % (time.time() - t0))
    out.append("STATUS S1=%s S2=%s P79=%s D=%s I=%s | m79 %s exact>=%s | R=1/81.02 gaps=%s "
               "U79=%s | add w=%s cov=%s U_add=%s | desc U=%s rounds=%s shift=%s speed=%s | "
               "ils U=%s iters=%s acc=%s news=%s | FOUND80=%s" % (
                   st["S1"], st["S2"], st["P79"], st["D"], st["I"], key["m79"], key["e79"],
                   key["ng"], key["U79"], key["w"], key["cov"], key["Ua"], key["Ud"], key["dr"],
                   key["ds"], key["dp"], key["Ui"], key["it"], key["acc"], key["new"],
                   key["f80"]))
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out")
    ap.add_argument("--minutes", type=float, default=200.0)
    ap.add_argument("--base-seconds", type=float, default=150.0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=80)
    ap.add_argument("--e", type=float, default=0.02)
    ap.add_argument("--vmax", type=int, default=VMAX)
    ap.add_argument("--T", type=float, default=0.03)
    ap.add_argument("--kmin", type=int, default=2)
    ap.add_argument("--kmax", type=int, default=6)
    ap.add_argument("--speed-runners", type=int, default=12)
    ap.add_argument("--nice", action="store_true")
    ap.add_argument("--probe", action="store_true", help="run gate probe Z13 and print its report")
    a = ap.parse_args(argv[1:])
    if a.probe:
        print(probe_z13())
        return 0
    run(a)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
