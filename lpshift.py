# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lpshift.py: route 38 of MV2's shifted Lonely Runner search (PREREG_rules_br.md).

For fixed speeds v_1..v_n and shifts s_i, runner i is closer than r to an integer exactly for
times t in the intervals ((j - s_i - r)/v_i, (j - s_i + r)/v_i), j an integer. Take a chain of
such arcs a_0, a_1, ..., a_{m-1} with lifted indices j_k, each overlapping the next, and the last
overlapping a_0 moved by one full turn (index j_0 + v). Its union covers a whole period, so the
arcs cover the circle. Writing w_i = s_i / v_i, "a = (i, j) overlaps b = (i', j')" is

    w_i - w_i' <= r (1/v_i + 1/v_i') + (j/v_i - j'/v_i'),

a difference constraint. For a FIXED chain, the smallest r for which some shifts satisfy all of
them is the largest ratio  -sum(gamma) / sum(alpha)  over the cycles of the constraint graph (a
maximum cost-to-time ratio cycle), and the shortest-path potentials at that r give the shifts.
We find it with Bellman-Ford negative-cycle detection and Dinkelbach (Newton) steps.

The search, per speed set: greedy chain at the current radius -> exact-for-the-chain LP optimum
-> new shifts -> new greedy chain ... (the radius never goes up), plus large-neighbourhood kicks
(perturb a few shifts, or pick a randomised chain) with threshold acceptance. It runs on Zehao
Ma's family V_n (evens 2..2(n+1) without 8, 32, 96, with 3 and 9 added), in which Ma found the
open sizes n = 64 and 66 (Zenodo 10.5281/zenodo.25010443, CC BY 4.0), on the other 30 open sizes.

Floats are used only to search. A configuration counts only after MV2's exact checker
verify_cover.py (Fractions) says its open arcs of radius 1/(n + 1) cover the circle.
Standard library only. Writes /out/lpshift.json, progress w<i>.jsonl, best_nNNN.json and
found_nNNN.json.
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

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

VERSION = 1
DF = (8, 32, 96)
AF = (3, 9)
KNOWN = (63, 64, 66, 79, 80, 82, 83)
OPEN_NOW = [n for n in range(58, 95) if n not in KNOWN]   # 30 sizes, 10 Dec 2026
EPS = 1e-13


# ---------------------------------------------------------------- the family
def family_speeds(n):
    """V_n sorted, or None when it does not have n distinct speeds."""
    ev = list(range(2, 2 * n + 3, 2))
    if not set(DF) <= set(ev):
        return None
    v = [w for w in ev if w not in DF] + [w for w in AF if w not in ev]
    if len(v) != n or len(set(v)) != n:
        return None
    return sorted(v)


def template_from_ma(c, sign=1):
    """{speed: shift as float} from one of Ma's certificates (sign -1 if his convention is
    ||v t - s|| rather than ||v t + s||; ma_calibration decides it from his stated L)."""
    den = int(c["shift_den"])
    return {int(v): ((sign * int(k)) % den) / den for v, k in zip(c["speeds"], c["shift_num"])}


def start_shifts(n, tmpl):
    """Shifts for V_n from a template: the new top 2(n + 1) takes the template top's shift,
    every other speed in the template keeps its shift, the rest start at 0."""
    v = family_speeds(n)
    top_n = 2 * (n + 1)
    top_t = max(w for w in tmpl if w % 2 == 0)
    s = []
    for w in v:
        if w == top_n:
            x = tmpl[top_t]
        elif w in tmpl and w != top_t:
            x = tmpl[w]
        else:
            x = 0.0
        s.append(float(x) % 1.0)
    return v, s


# ---------------------------------------------------------------- covering (floats)
def arcs(v, s, r):
    """(left, right, i, j) for every arc of radius r that meets [0, 1], sorted by left."""
    out = []
    for i, (vi, si) in enumerate(zip(v, s)):
        si = si % 1.0
        for j in range(-1, vi + 2):
            out.append(((j - si - r) / vi, (j - si + r) / vi, i, j))
    out.sort()
    return out


def covers_float(v, s, r):
    ivs = arcs(v, s, r)
    c = 0.0
    k = 0
    best = None
    while c <= 1.0:
        while k < len(ivs) and ivs[k][0] < c:
            if best is None or ivs[k][1] > best:
                best = ivs[k][1]
            k += 1
        if best is None or best <= c:
            return False
        c = best
    return True


def lfloat(v, s, iters=60):
    """Smallest covering radius (float bisection): the configuration's loneliness."""
    lo, hi = 0.0, 0.5
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if covers_float(v, s, mid):
            hi = mid
        else:
            lo = mid
    return hi


def chain(v, s, r, rng=None, p_rand=0.0):
    """A cyclic chain of overlapping arcs of radius r covering the circle, as [(i, j), ...]
    with lifted j (the chain closes on its first arc moved by one turn), or None if the arcs
    of radius r leave a gap. Greedy (largest right end) unless rng picks another valid arc."""
    ivs = arcs(v, s, r)
    k = 0
    pool = []
    while k < len(ivs) and ivs[k][0] < 0.0:
        pool.append(ivs[k])
        k += 1
    pool = [a for a in pool if a[1] > 0.0]
    if not pool:
        return None
    a0 = max(pool, key=lambda a: a[1])
    out = [(a0[2], a0[3])]
    c = a0[1]
    target = a0[0] + 1.0
    steps = 0
    while c <= target:
        while k < len(ivs) and ivs[k][0] < c:
            pool.append(ivs[k])
            k += 1
        pool = [a for a in pool if a[1] > c]
        if not pool:
            return None
        if rng is not None and p_rand > 0.0 and rng.random() < p_rand:
            a = pool[rng.randrange(len(pool))]
        else:
            a = max(pool, key=lambda b: b[1])
        out.append((a[2], a[3]))
        c = a[1]
        steps += 1
        if steps > len(ivs) + 5:
            return None
    return out


# ---------------------------------------------------------------- the LP for one chain
def build_edges(v, ch):
    """Constraint edges (u, x, alpha, gamma): d[x] - d[u] <= r * alpha + gamma, d = w = s / v.
    Consecutive arcs a = (ia, ja) -> b = (ib, jb) give the edge ib -> ia; parallel edges keep
    the smallest gamma (alpha depends only on the pair)."""
    best = {}
    m = len(ch)
    for k in range(m):
        ia, ja = ch[k]
        if k + 1 < m:
            ib, jb = ch[k + 1]
        else:
            ib, jb = ch[0][0], ch[0][1] + v[ch[0][0]]
        al = 1.0 / v[ia] + 1.0 / v[ib]
        ga = ja / v[ia] - jb / v[ib]
        key = (ib, ia)
        if key not in best or ga < best[key][1]:
            best[key] = (al, ga)
    return [(u, x, al, ga) for (u, x), (al, ga) in sorted(best.items())]


def parent_cycle(N, p, edges):
    """A cycle in the predecessor graph, as a list of edge indices, or None."""
    state = [0] * N
    for s0 in range(N):
        if state[s0]:
            continue
        path = []
        x = s0
        while x != -1 and state[x] == 0:
            state[x] = 1
            path.append(x)
            e = p[x]
            x = edges[e][0] if e >= 0 else -1
        if x != -1 and state[x] == 1:
            idx = path.index(x)
            return [p[y] for y in path[idx:]]
        for y in path:
            state[y] = 2
    return None


def neg_cycle(N, edges, out, r, eps=EPS):
    """Bellman-Ford (queue of changed nodes, all d = 0 at the start). Returns
    ("cycle", edge list, d), ("none", None, d) with d[x] <= d[u] + w + eps on every edge, or
    ("stuck", None, d)."""
    w = [r * al + ga for (_, _, al, ga) in edges]
    d = [0.0] * N
    p = [-1] * N
    active = list(range(N))
    for _ in range(3 * N + 3):
        changed = []
        mark = [False] * N
        for u in active:
            for e in out[u]:
                x = edges[e][1]
                nd = d[u] + w[e]
                if nd < d[x] - eps:
                    d[x] = nd
                    p[x] = e
                    if not mark[x]:
                        mark[x] = True
                        changed.append(x)
        if not changed:
            return "none", None, d
        cyc = parent_cycle(N, p, edges)
        if cyc is not None and sum(w[e] for e in cyc) < -eps:
            return "cycle", cyc, d
        active = changed
    return "stuck", None, d


def solve(N, edges, r0=0.0, max_iter=400):
    """Smallest r for which the difference constraints are feasible, with potentials d.
    Returns (status, r, d, iterations)."""
    out = [[] for _ in range(N)]
    for e, (u, _, _, _) in enumerate(edges):
        out[u].append(e)
    r = r0
    for it in range(max_iter):
        st, cyc, d = neg_cycle(N, edges, out, r)
        if st == "none":
            return "ok", r, d, it
        if st == "stuck":
            return "stuck", r, d, it
        sa = sum(edges[e][2] for e in cyc)
        sg = sum(edges[e][3] for e in cyc)
        rn = -sg / sa
        if not rn > r:
            return "flat", r, d, it
        r = rn
    return "max_iter", r, None, max_iter


def lp_step(v, s, r, rng=None, p_rand=0.0):
    """One chain + LP. Returns (new shifts, new radius, info) or None."""
    ch = chain(v, s, r * (1.0 + 1e-7) + 1e-15, rng, p_rand)
    if ch is None:
        r = lfloat(v, s)
        ch = chain(v, s, r * (1.0 + 1e-7) + 1e-15, rng, p_rand)
        if ch is None:
            return None
    edges = build_edges(v, ch)
    st, rn, d, it = solve(len(v), edges)
    if st != "ok":
        return None
    m = min(d)
    s2 = [(vi * (di - m)) % 1.0 for vi, di in zip(v, d)]
    return s2, rn, {"chain": len(ch), "edges": len(edges), "dinkelbach": it}


def descend(v, s, r, iters=60):
    """Greedy chain + LP until the radius stops going down. Returns (s, r, lps)."""
    lps = 0
    for _ in range(iters):
        res = lp_step(v, s, r)
        lps += 1
        if res is None:
            break
        s2, r2, _ = res
        if r2 < r * (1.0 - 1e-13):
            s, r = s2, r2
        else:
            if r2 <= r:
                s, r = s2, r2
            break
    return s, r, lps


def e_of(n, r):
    return 1.0 / r - (n + 1)


# ---------------------------------------------------------------- exact certification
def certify(n, v, s):
    """An exact certificate at R = 1/(n + 1) checked by verify_cover, or None."""
    import verify_cover as V
    R = F(1, n + 1)
    for lim in (10 ** 6, 10 ** 9, None):
        sh = [F(x) if lim is None else F(x).limit_denominator(lim) for x in s]
        sh = [x % 1 for x in sh]
        if V.covers(v, sh, R):
            cert = {"n": n, "R": "1/%d" % (n + 1), "runners": [[vi, str(x)] for vi, x in zip(v, sh)]}
            facts = V.check_certificate(cert)
            if facts["counterexample"]:
                return cert, {k: str(x) for k, x in facts.items()}
    return None


# ---------------------------------------------------------------- the search
def kick(v, s, r, rng):
    """A large-neighbourhood move: perturb a few shifts, or take a randomised chain."""
    n = len(v)
    if rng.random() < 0.35:
        res = lp_step(v, s, r * (1.0 + rng.choice((1e-4, 1e-3, 1e-2))), rng, rng.choice((0.03, 0.1, 0.3)))
        if res is not None:
            return res[0], res[1], "chain"
    s2 = list(s)
    k = rng.choice((1, 2, 3, 4, 6, 8, 12))
    mode = rng.random()
    for i in rng.sample(range(n), min(k, n)):
        if mode < 0.15:
            s2[i] = rng.random()
        else:
            s2[i] = (s2[i] + rng.gauss(0.0, rng.choice((0.3, 1.0, 3.0)) * r)) % 1.0
    return s2, lfloat(v, s2), "shift%d" % k


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


def worker(job):
    """job: wid, sizes, tmpls {n: template dict}, deadline, out, seed, slice, calib."""
    rng = random.Random(job["seed"])
    out = job["out"]
    log = os.path.join(out, "w%d.jsonl" % job["wid"])
    rec = {"wid": job["wid"], "sizes": {}, "found": [], "calib": None, "errors": []}

    def note(d):
        d["t"] = round(time.time(), 1)
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(d, sort_keys=True) + "\n")

    def tmpl_for(n):
        return job["tmpls"][64] if n <= 65 else job["tmpls"][66]

    def run(n, st, seconds, calib=False):
        v = st["v"]
        R = 1.0 / (n + 1)
        end = min(time.time() + seconds, job["deadline"])
        tau0 = 1e-4
        t_start = time.time()
        while time.time() < end:
            frac = (time.time() - t_start) / max(1.0, seconds)
            tau = tau0 * max(0.0, 1.0 - frac)
            base_s, base_r = (st["best_s"], st["best_r"]) if rng.random() < 0.2 else (st["s"], st["r"])
            try:
                s2, r2, kind = kick(v, base_s, base_r, rng)
                s2, r2, lps = descend(v, s2, r2)
            except Exception as ex:  # noqa: BLE001
                if len(rec["errors"]) < 50:
                    rec["errors"].append(repr(ex))
                continue
            st["kicks"] += 1
            st["lps"] += lps
            if r2 < st["r"] * (1.0 + tau):
                st["s"], st["r"] = s2, r2
            if r2 < st["best_r"]:
                st["best_s"], st["best_r"] = list(s2), r2
                if r2 < R * (1.0 - 1e-12):
                    got = certify(n, v, s2)
                    if got is None:
                        note({"n": n, "event": "float_below_R_but_exact_check_failed", "rho": r2})
                        save_json(os.path.join(out, "nearcert_n%03d.json" % n),
                                  {"n": n, "speeds": v, "shifts": s2, "rho_float": r2})
                    if got is not None:
                        cert, facts = got
                        name = ("calib_n%03d.json" if calib else "found_n%03d.json") % n
                        save_json(os.path.join(out, name), {"cert": cert, "facts": facts,
                                                            "rho_float": r2, "E_float": e_of(n, r2),
                                                            "route": 38, "family": "V_n (Ma)"})
                        st["found"] = name
                        note({"n": n, "event": "found", "file": name, "E": e_of(n, r2)})
                        return

    try:
        calib = job.get("calib")
        if calib:
            n, secs = calib
            v, s = start_shifts(n, tmpl_for(n))
            r = lfloat(v, s)
            s, r, _ = descend(v, s, r)
            st = {"v": v, "s": s, "r": r, "best_s": list(s), "best_r": r, "kicks": 0, "lps": 0,
                  "found": None}
            t0 = time.time()
            run(n, st, secs, calib=True)
            rec["calib"] = {"n": n, "found": st["found"], "seconds": round(time.time() - t0, 1),
                            "best_E": e_of(n, st["best_r"]), "kicks": st["kicks"]}
            note({"calib": rec["calib"]})
        states = {}
        for n in job["sizes"]:
            v, s = start_shifts(n, tmpl_for(n))
            r0 = lfloat(v, s)
            s, r, lps = descend(v, s, r0)
            states[n] = {"v": v, "s": s, "r": r, "best_s": list(s), "best_r": r, "kicks": 0,
                         "lps": lps, "found": None, "E_start": e_of(n, r0)}
            note({"n": n, "event": "start", "E_start": e_of(n, r0), "E_descent": e_of(n, r)})
        rnd = 0
        while time.time() < job["deadline"]:
            live = [n for n in job["sizes"] if states[n]["found"] is None]
            if not live:
                break
            live.sort(key=lambda m: -e_of(m, states[m]["best_r"]))
            for pos, n in enumerate(live):
                if time.time() >= job["deadline"]:
                    break
                secs = job["slice"] * (2.0 if (rnd > 0 and pos < (len(live) + 1) // 2) else 1.0)
                run(n, states[n], secs)
                st = states[n]
                note({"n": n, "round": rnd, "best_E": e_of(n, st["best_r"]), "kicks": st["kicks"],
                      "lps": st["lps"], "found": st["found"]})
                save_json(os.path.join(out, "best_n%03d.json" % n),
                          {"n": n, "speeds": st["v"], "shifts": st["best_s"], "rho_float": st["best_r"],
                           "E_float": e_of(n, st["best_r"]), "route": 38})
            rnd += 1
        for n, st in states.items():
            rec["sizes"][str(n)] = {"best_E": e_of(n, st["best_r"]), "best_rho": st["best_r"],
                                   "E_start": st["E_start"], "kicks": st["kicks"], "lps": st["lps"],
                                   "found": st["found"]}
            if st["found"]:
                rec["found"].append(st["found"])
    except Exception as ex:  # noqa: BLE001
        rec["errors"].append(repr(ex))
        rec["trace"] = traceback.format_exc()[-1500:]
    return rec


# ---------------------------------------------------------------- Ma's certificates, calibration
def ma_calibration(c):
    """Float loneliness of Ma's own shifts against his stated exact value, one descent from
    them, and an exact check of the descended shifts at 1/(n + 1)."""
    n = int(c["n"])
    v0 = [int(x) for x in c["speeds"]]
    order = sorted(range(n), key=lambda i: v0[i])
    v = [v0[i] for i in order]
    L_ma = float(F(c["exact_loneliness"]))
    t0 = time.time()
    tries = {}
    for sign in (1, -1):
        tm = template_from_ma(c, sign)
        s = [tm[w] for w in v]
        tries[sign] = (lfloat(v, s), s)
    sign = 1 if abs(tries[1][0] - L_ma) <= abs(tries[-1][0] - L_ma) else -1
    L0, s = tries[sign]
    s1, r1, lps = descend(v, s, L0)
    got = certify(n, v, s1)
    return {"n": n, "family_ok": v == family_speeds(n), "L_ma": L_ma, "L0_float": L0,
            "L0_other_sign": tries[-sign][0], "sign": sign,
            "L0_matches": abs(L0 - L_ma) < 1e-9, "rho_after_descent": r1,
            "E_ma": e_of(n, L_ma), "E_after_descent": e_of(n, r1),
            "not_worse": r1 <= L0 + 1e-12, "lower_by_1e-9": r1 < L_ma - 1e-9,
            "descended_certified": got is not None, "lps": lps,
            "seconds": round(time.time() - t0, 1)}, (got[0] if got else None), sign


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_lpshift")
    ap.add_argument("--ma", default=os.path.join(HERE, "ma_certs.json"))
    ap.add_argument("--minutes", type=float, default=400.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=38)
    ap.add_argument("--slice", type=float, default=420.0, help="seconds per size per round")
    ap.add_argument("--calib", type=float, default=900.0, help="seconds on n = 63 (known)")
    ap.add_argument("--sizes", default="")
    a = ap.parse_args(argv)
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "lpshift.json")
    res = {"route": 38, "version": VERSION, "family": {"removed": list(DF), "added": list(AF)},
           "open_now": OPEN_NOW, "ma": [], "workers": [], "found": []}
    fetched = os.path.join(HERE, "fetched.json")
    if os.path.exists(fetched):
        with open(fetched, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)

    def dump():
        save_json(path, res)

    with open(a.ma, encoding="utf-8") as fh:
        certs = json.load(fh)["certificates"]
    tmpls = {}
    for c in certs:
        try:
            cal, cert, sign = ma_calibration(c)
        except Exception as ex:  # noqa: BLE001
            cal, cert, sign = {"n": c.get("n"), "error": repr(ex),
                               "trace": traceback.format_exc()[-1500:]}, None, 1
        res["ma"].append(cal)
        if cert is not None:
            save_json(os.path.join(a.out, "descended_n%03d.json" % int(c["n"])), {"cert": cert})
        tmpls[int(c["n"])] = template_from_ma(c, sign)
        print("LPSHIFT ma %s" % json.dumps(cal, sort_keys=True), flush=True)
        dump()
    if 64 not in tmpls or 66 not in tmpls:
        res["search"] = "not run: templates missing"
        dump()
        return

    sizes = [int(x) for x in a.sizes.split(",") if x] or list(OPEN_NOW)
    sizes.sort(key=lambda m: (abs(m - 65), m))
    k = max(1, a.workers)
    end = t0 + 60.0 * a.minutes
    jobs = []
    for i in range(k):
        jobs.append({"wid": i, "sizes": sizes[i::k], "tmpls": tmpls, "deadline": end, "out": a.out,
                     "seed": a.seed * 1000 + i, "slice": a.slice,
                     "calib": (63, a.calib) if (i == 0 and a.calib > 0) else None})
    res["jobs"] = [{"wid": j["wid"], "sizes": j["sizes"], "calib": j["calib"]} for j in jobs]
    dump()
    try:
        with mp.get_context("fork").Pool(len(jobs)) as pool:
            res["workers"] = pool.map(worker, jobs)
    except Exception as ex:  # noqa: BLE001
        res["workers"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:]}
    import verify_cover as V
    for name in sorted(os.listdir(a.out)):
        if (name.startswith("found_n") or name.startswith("calib_n")) and name.endswith(".json"):
            with open(os.path.join(a.out, name), encoding="utf-8") as fh:
                cert = json.load(fh)["cert"]
            facts = V.check_certificate(cert)
            v = [int(x) for x, _ in cert["runners"]]
            res["found"].append({"file": name, "n": cert["n"], "counterexample": bool(facts["counterexample"]),
                                 "in_family": sorted(v) == family_speeds(int(cert["n"]))})
    res["sizes_found"] = sorted({f["n"] for f in res["found"]
                                 if f["counterexample"] and f["file"].startswith("found_")})
    best = {}
    if isinstance(res["workers"], list):
        for w in res["workers"]:
            for n, d in w.get("sizes", {}).items():
                best[n] = d["best_E"]
    res["best_E"] = dict(sorted(best.items(), key=lambda kv: int(kv[0])))
    res["minutes"] = round((time.time() - t0) / 60.0, 1)
    dump()
    print("STATUS lpshift v%d | ma %s | found %s | %.1f min" % (
        VERSION, [m.get("descended_certified") for m in res["ma"]],
        ",".join(str(x) for x in res["sizes_found"]) or "-", res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
