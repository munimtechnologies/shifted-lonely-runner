# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""crossing: route 26 (PREREG_rules_bf.md). Exact critical cycles of near-miss configurations of
the shifted Lonely Runner problem, and swaps aimed at them. Standard library only; builds on
anneal58.py v3 (chain LP, ratchet), md80.py v1 (gaps, exact finish) and verify_cover.py.

The chain LP (anneal58 notes). Runner i (speed v_i, shift s_i) is within R of an integer on arcs
of half-width R/v_i centred at (j - s_i)/v_i + Q = K - y_i, with K = j/v_i + Q fixed and
y_i = s_i/v_i. A cyclic chain of arcs that covers the circle stays a cover for any shifts that
keep each consecutive pair overlapping: |c_Y - c_X| < R (1/v_X + 1/v_Y), i.e. difference
constraints y_t - y_u <= C + R H. The smallest radius this chain allows over all shifts is
    R* = max over cycles Z of the constraint graph of  (-sum_Z C) / (sum_Z H),
an exact rational. A cycle reaching the max is a CRITICAL CYCLE: no change of shifts alone can
take this chain below R*.

Two-runner crossings. The simplest cycle has two edges between runners a and b: an a-arc
followed by a b-arc at one place, and a b-arc followed by an a-arc at another, the a-arcs p laps
apart and the b-arcs q laps apart. Its ratio is |p b - q a| / (2 (a + b)). With g = gcd(a, b),
|p b - q a| = k g for an integer k >= 1, so the crossing costs radius k g / (2 (a + b)).

Why this route. The walls at 81 and 69 (RESULTS_rules_be.md) are such crossings at EXACTLY
1/(n + 1): 81 with a, b = 160, 86 (41/160 - 22/86 = (2/82)(1/160 + 1/86), k = 3, 160 + 86 = 3 * 82)
and 69 with 114, 26 (44/114 - 10/26 = (2/70)(1/114 + 1/26), k = 2, 114 + 26 = 2 * 70). Searches
that minimise uncovered time at radius R_e = 1/(n + 1 + e) put the whole deficit of such a cycle
into one gap, which then closes at 2/(n + 1) - R_e; that is why the walls showed E = -e exactly.

What this program does, per configuration (near misses best_*.json and wall_*.json of rules.py,
or certificates):
  1. chain polish (anneal58.chain_polish): the LP optimum of its chain; exact finish if E > 0;
  2. the critical cycle, exactly (Bellman-Ford in Fractions, then Dinkelbach steps until no
     cycle beats the ratio): its runners, edges, ratio R*, R* - 1/(n + 1), and for a 2-cycle
     (a, b) the numbers k and 2 (a + b) / (g (n + 1));
  3. swaps aimed at the cycle at radius 1/(n + 1) (1 - 1e-9): every cycle runner alone replaced
     by any free speed (feasible_shifts), then every pair of cycle runners replaced by two free
     speeds (best shift for the first, feasible_shifts for the second); a cover goes to the exact
     finish;
  4. the anneal58 ratchet from the polished configuration for the time left; exact finish if E > 0;
     the critical cycle again if the ratchet moved.
Only md80.finish (verify_cover in rationals) makes a counterexample. Floats are never quoted as
exact; only the cycle ratios (Fractions) are.
"""
import argparse
import glob
import json
import math
import multiprocessing as mp
import os
import sys
import time
import traceback
from fractions import Fraction as F

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import anneal58 as A  # noqa: E402  (v3)
import gadget as Gd  # noqa: E402  (v1; its lower_priority works on 64-bit Windows)
import md80 as M  # noqa: E402  (v1)

VMAX = 400
TINY = 1e-9


# ----------------------------------------------------------------------------- input

def load_cfg(path):
    """(n, speeds, float shifts in [0, 1), label) from a rules.py / gadget.py configuration file
    ("speeds", "shifts") or a certificate ("runners": [[v, "p/q"], ...], or under "cert")."""
    with open(path, encoding="utf-8") as f:
        obj = json.load(f)
    if "speeds" in obj and "shifts" in obj:
        v = [int(w) for w in obj["speeds"]]
        s = [float(x) % 1.0 for x in obj["shifts"]]
        label = "%s:%s" % (obj.get("rule", "?"), os.path.basename(path))
    else:
        c = obj["cert"] if ("runners" not in obj and "cert" in obj) else obj
        v = [int(a) for a, _ in c["runners"]]
        s = [float(F(str(b))) % 1.0 for _, b in c["runners"]]
        label = "cert:%s" % os.path.basename(path)
    if len(set(v)) != len(v):
        raise ValueError("speeds are not distinct in %s" % path)
    if "n" in obj and int(obj["n"]) != len(v):
        raise ValueError("n does not match the speeds in %s" % path)
    return len(v), v, s, label


# ----------------------------------------------------------------------------- exact cycles

def edges_with_arcs(speeds, chain):
    """The difference constraints of anneal58.chain_edges, same rule (smallest C per ordered pair),
    each with the arcs it came from: {(u, t): (C, H, (vX, jX, QX, vY, jY, QY))}, C and H Fractions.
    The edge u -> t stands for y_t - y_u <= C + R H."""
    pairs = [(X, Y, 0) for X, Y in zip(chain, chain[1:])]
    pairs.append((chain[-1], chain[0], 1))
    best = {}
    for X, Y, ey in pairs:
        x, y = X[2], Y[2]
        H = F(1, speeds[x]) + F(1, speeds[y])
        KX = F(X[3], speeds[x]) + X[4]
        KY = F(Y[3], speeds[y]) + Y[4] + ey
        info = (speeds[x], X[3], X[4], speeds[y], Y[3], Y[4] + ey)
        for u, t, C in ((y, x, KX - KY), (x, y, KY - KX)):
            old = best.get((u, t))
            if old is None or C < old[0]:
                best[(u, t)] = (C, H, info)
    return best


def neg_cycle(nn, cons, r):
    """A cycle of negative weight C + r H (exact) as a list of edges [(u, t), ...] in order, or
    None. Bellman-Ford from a virtual source (all distances 0), predecessor walk."""
    edges = [(u, t, val[0] + r * val[1]) for (u, t), val in cons.items()]
    d = [F(0)] * nn
    pred = [None] * nn
    x = None
    for _ in range(nn + 1):
        x = None
        for u, t, w in edges:
            nd = d[u] + w
            if nd < d[t]:
                d[t] = nd
                pred[t] = u
                x = t
        if x is None:
            return None
    for _ in range(nn):
        if pred[x] is None:
            return None
        x = pred[x]
    cyc = []
    y = x
    for _ in range(nn + 1):
        u = pred[y]
        if u is None:
            return None
        cyc.append((u, y))
        y = u
        if y == x:
            break
    else:
        return None
    cyc.reverse()
    return cyc


def cycle_sums(cons, cyc):
    sc = sum((cons[e][0] for e in cyc), F(0))
    sh = sum((cons[e][1] for e in cyc), F(0))
    return sc, sh


def cycle_ratio(cons, cyc):
    """(-sum C) / (sum H) of a cycle: the smallest radius at which it has weight >= 0."""
    sc, sh = cycle_sums(cons, cyc)
    return -sc / sh


def max_ratio_cycle(nn, cons, r_start, steps=40):
    """Dinkelbach from below: starting at r_start, find a cycle beating r, move r to its ratio,
    repeat until none beats r. Returns (cycle, ratio, exact) or (None, None, False) when no cycle
    beats r_start."""
    cyc = neg_cycle(nn, cons, r_start)
    if cyc is None:
        return None, None, False
    r = cycle_ratio(cons, cyc)
    for _ in range(steps):
        nxt = neg_cycle(nn, cons, r)
        if nxt is None:
            return cyc, r, True
        r2 = cycle_ratio(cons, nxt)
        if not r2 > r:  # cannot happen for a true negative cycle; stop rather than loop
            return cyc, r, False
        cyc, r = nxt, r2
    return cyc, r, False


def critical_cycle(speeds, shifts):
    """The critical cycle of the greedy chain at radius gamma (1 + 1e-9). Returns a dict (see
    describe) or None if no chain could be built."""
    v = list(speeds)
    s = [x % 1.0 for x in shifts]
    n = len(v)
    g = A.gamma_float(v, s)
    R0 = g * (1.0 + TINY)
    chain = A.greedy_chain(v, s, R0)
    if chain is None:
        return None
    res = A.chain_min_radius(v, chain, R0)
    if res is None:
        return None
    hi = res[0]
    cons = edges_with_arcs(v, chain)
    out = None
    for f in (1e-7, 1e-5, 1e-3, 1e-1):
        cyc, r, exact = max_ratio_cycle(n, cons, F(hi * (1.0 - f)))
        if cyc is not None:
            out = (cyc, r, exact)
            break
    if out is None:
        return {"gamma": g, "r_lp": hi, "chain_len": len(chain), "cycle": None}
    cyc, r, exact = out
    return describe(v, s, cons, cyc, r, exact, g, hi, len(chain))


def describe(v, s, cons, cyc, r, exact, g, hi, chain_len):
    n = len(v)
    Rn = F(1, n + 1)
    nodes = []
    for u, _ in cyc:
        if u not in nodes:
            nodes.append(u)
    edges = []
    for u, t in cyc:
        C, H, info = cons[(u, t)]
        vX, jX, QX, vY, jY, QY = info
        tX = (jX / vX + QX - s[[k for k in range(n) if v[k] == vX][0]] / vX) % 1.0
        edges.append({"from": v[u], "to": v[t], "C": str(C), "H": str(H),
                      "arcs": [vX, jX, QX, vY, jY, QY], "t": round(tX, 7)})
    d = {"gamma": g, "E_float": 1.0 / g - (n + 1), "r_lp": hi, "chain_len": chain_len,
         "cycle_len": len(cyc), "cycle_speeds": [v[u] for u in nodes], "cycle_idx": nodes,
         "ratio": str(r), "ratio_float": float(r), "inv_ratio": float(1 / r),
         "ratio_minus_1_over_n1": str(r - Rn), "at_wall": r == Rn, "below": r < Rn,
         "exact": exact, "edges": edges}
    if len(nodes) == 2:
        a, b = v[nodes[0]], v[nodes[1]]
        gg = math.gcd(a, b)
        k = r * 2 * (a + b) / gg
        d["pair"] = {"a": a, "b": b, "gcd": gg, "k": str(k), "k_integer": k.denominator == 1,
                     "two_sum_over_g_n1": str(F(2 * (a + b), gg * (n + 1)))}
    return d


def crossing_ratio(a, b, p, q):
    """The radius a two-runner crossing needs: |p b - q a| / (2 (a + b)) (a-arcs p laps apart,
    b-arcs q laps apart)."""
    return F(abs(p * b - q * a), 2 * (a + b))


# ----------------------------------------------------------------------------- swaps

def free_speeds(used, vmax):
    return [w for w in range(1, vmax + 1) if w not in used]


def single_swaps(v, s, idx, R, vmax, deadline):
    """For each runner index in idx: remove it, and look for any free speed (or its own) with a
    shift that covers every gap at R. Returns (speeds, shifts) of the first cover, or None."""
    for i in idx:
        vk = v[:i] + v[i + 1:]
        sk = s[:i] + s[i + 1:]
        gaps = M.gaps_from_arcs(M.arcs_ids(vk, sk, R))
        if not gaps:
            return v, s
        for w in free_speeds(set(vk), vmax):
            if time.time() > deadline:
                return None
            pieces = A.feasible_shifts(w, gaps, R)
            if pieces:
                p0, p1 = max(pieces, key=lambda p: p[1] - p[0])
                return vk + [w], sk + [((p0 + p1) / 2.0) % 1.0]
    return None


def pair_swaps(v, s, idx, R, vmax, deadline):
    """For each pair of runner indices in idx: remove both; for each free speed w1 put it at its
    best shift (md80.best_shift_mid, most covered measure), then look for a free speed w2 whose
    feasible shifts cover every gap left. Returns ((speeds, shifts) or None, info)."""
    info = {"pairs": 0, "w1_tried": 0, "best_left": None}
    pairs = [(idx[x], idx[y]) for x in range(len(idx)) for y in range(x + 1, len(idx))]
    for i1, i2 in pairs[:6]:
        info["pairs"] += 1
        keep = [k for k in range(len(v)) if k not in (i1, i2)]
        vk = [v[k] for k in keep]
        sk = [s[k] for k in keep]
        gaps = M.gaps_from_arcs(M.arcs_ids(vk, sk, R))
        free = free_speeds(set(vk), vmax)
        for w1 in free:
            if time.time() > deadline:
                return None, info
            b = M.best_shift_mid(w1, gaps, R)
            if b is None:
                continue
            info["w1_tried"] += 1
            sh1 = b[1] % 1.0
            v1 = vk + [w1]
            s1 = sk + [sh1]
            gaps2 = M.gaps_from_arcs(M.arcs_ids(v1, s1, R))
            left = sum(g1 - g0 for g0, g1 in gaps2)
            if info["best_left"] is None or left < info["best_left"]:
                info["best_left"] = left
            for w2 in free:
                if w2 == w1:
                    continue
                if not gaps2:
                    return (v1 + [w2], s1 + [0.0]), info
                pieces = A.feasible_shifts(w2, gaps2, R)
                if pieces:
                    p0, p1 = max(pieces, key=lambda p: p[1] - p[0])
                    return (v1 + [w2], s1 + [((p0 + p1) / 2.0) % 1.0]), info
    return None, info


# ----------------------------------------------------------------------------- one configuration

def try_finish(v, s, label, found):
    fin = M.finish(v, s, label)
    if fin is not None:
        found.append(fin)
    return fin is not None


def work_one(path, budget, vmax, label_extra=""):
    """Steps 1-4 of the module notes on one file. Returns (record, list of finish dicts, final
    (speeds, shifts))."""
    t0 = time.time()
    n, v, s, label = load_cfg(path)
    rec = {"file": os.path.basename(path), "n": n, "label": label}
    found = []
    g0 = A.gamma_float(v, s)
    rec["E0"] = 1.0 / g0 - (n + 1)
    v1, s1, g1, pinf = A.chain_polish(v, s, rounds=30, deadline=t0 + 0.3 * budget)
    rec["E1"] = 1.0 / g1 - (n + 1)
    rec["polish_rounds"] = pinf.get("rounds")
    if rec["E1"] > 0.0:
        try_finish(v1, s1, "crossing polish " + label_extra, found)
    cc = critical_cycle(v1, s1)
    rec["cycle"] = cc
    R = (1.0 / (n + 1)) * (1.0 - TINY)
    if not found and cc and cc.get("cycle_idx"):
        idx = list(cc["cycle_idx"])[:4]
        st = single_swaps(v1, s1, idx, R, vmax, t0 + 0.45 * budget)
        rec["single"] = st is not None
        if st is not None:
            try_finish(st[0], st[1], "crossing single " + label_extra, found)
        if not found:
            pr, pinfo = pair_swaps(v1, s1, idx, R, vmax, t0 + 0.7 * budget)
            rec["pair"] = pinfo
            rec["pair_cover"] = pr is not None
            if pr is not None:
                try_finish(pr[0], pr[1], "crossing pair " + label_extra, found)
    vf, sf = v1, s1
    if not found and time.time() < t0 + budget:
        v3, s3, g3, rinf = A.ratchet(v1, s1, vmax, t0 + budget)
        rec["E3"] = 1.0 / g3 - (n + 1)
        rec["ratchet"] = rinf
        vf, sf = v3, s3
        if rec["E3"] > 0.0:
            try_finish(v3, s3, "crossing ratchet " + label_extra, found)
        if rinf.get("steps"):
            cc2 = critical_cycle(v3, s3)
            rec["cycle2"] = cc2
    rec["found"] = len(found)
    rec["sec"] = round(time.time() - t0, 1)
    return rec, found, (vf, sf)


# ----------------------------------------------------------------------------- long run

def short(cc):
    if not cc or not cc.get("cycle_speeds"):
        return "-"
    tag = "WALL" if cc["at_wall"] else ("BELOW" if cc["below"] else "above")
    p = cc.get("pair")
    ps = (" k=%s 2(a+b)/(g(n+1))=%s" % (p["k"], p["two_sum_over_g_n1"])) if p else ""
    return "%s len=%d %s 1/R*=%.6f%s" % (tag, cc["cycle_len"], cc["cycle_speeds"][:8],
                                         cc["inv_ratio"], ps)


def worker(job):
    res = {"wid": job["wid"], "error": None, "found": [], "done": 0}
    path = os.path.join(job["out"], "c%d.jsonl" % job["wid"])
    try:
        if job.get("nice"):
            Gd.lower_priority()
        for fp in job["files"]:
            if time.time() > job["deadline"]:
                break
            budget = min(job["budget"], max(30.0, job["deadline"] - time.time()))
            try:
                rec, found, (vf, sf) = work_one(fp, budget, job["vmax"], "w%d" % job["wid"])
            except Exception:
                M.log(path, {"phase": "ERROR", "file": os.path.basename(fp),
                             "error": traceback.format_exc()[-1200:]})
                continue
            res["done"] += 1
            M.log(path, {"phase": "C", "wid": job["wid"], "rec": rec})
            base = os.path.splitext(os.path.basename(fp))[0]
            M.write_json(os.path.join(job["out"], "pol_%s.json" % base),
                         {"n": rec["n"], "speeds": list(vf), "shifts": [float(x) % 1.0 for x in sf],
                          "E1": rec["E1"], "E3": rec.get("E3"), "version": VERSION,
                          "by": "MV2, Munim, Inc. (crossing.py; made with AI agents working in "
                                "MV2's name)"})
            for k, fin in enumerate(found):
                fpath = os.path.join(job["out"], "found_n%03d_%s_%d.json" % (rec["n"], base, k))
                M.write_json(fpath, fin)
                res["found"].append({"n": rec["n"], "file": os.path.basename(fpath),
                                     "exact_margin_bound": fin["exact_margin_bound"]})
    except Exception:
        res["error"] = traceback.format_exc()[-1500:]
    return res


def order_files(paths):
    """Walls first, then near misses by their recorded U (smallest first), certificates last."""
    def key(p):
        try:
            with open(p, encoding="utf-8") as f:
                obj = json.load(f)
        except Exception:
            return (3, 0.0, p)
        b = os.path.basename(p)
        if b.startswith("wall_"):
            return (0, 0.0, p)
        if "U" in obj:
            return (1, float(obj["U"]), p)
        return (2, 0.0, p)
    return sorted(paths, key=key)


def run(a):
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    if a.nice:
        Gd.lower_priority()
    files = []
    for pat in a.inputs:
        files.extend(sorted(glob.glob(pat)))
    files = order_files(list(dict.fromkeys(files)))
    W = max(1, a.workers)
    end = t0 + a.minutes * 60.0
    jobs = [{"wid": i, "files": files[i::W], "deadline": end, "out": a.out, "budget": a.budget,
             "vmax": a.vmax, "nice": a.nice} for i in range(W)]
    M.log(os.path.join(a.out, "crossing.jsonl"),
          {"phase": "start", "version": VERSION, "anneal58": A.VERSION, "md80": M.VERSION,
           "files": len(files), "args": vars(a), "python": sys.version.split()[0]})
    if W == 1:
        res = [worker(jobs[0])]
    else:
        with mp.get_context().Pool(W) as pool:
            res = pool.map(worker, jobs)
    found = sorted({f["n"] for r in res for f in r["found"]})
    summary = {"version": VERSION, "minutes": round((time.time() - t0) / 60.0, 1),
               "files": len(files), "done": sum(r["done"] for r in res),
               "sizes_found": found, "workers": res}
    M.write_json(os.path.join(a.out, "summary_crossing.json"), summary)
    print("STATUS crossing v%d | files %d done %d | found %s | errors %d | %.1f min" % (
        VERSION, len(files), summary["done"], ",".join(str(x) for x in found) or "-",
        sum(1 for r in res if r["error"]), summary["minutes"]), flush=True)
    return summary


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("inputs", nargs="+", help="configuration files or glob patterns")
    ap.add_argument("--out", default="out")
    ap.add_argument("--minutes", type=float, default=120.0)
    ap.add_argument("--budget", type=float, default=240.0, help="seconds per configuration")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--vmax", type=int, default=VMAX)
    ap.add_argument("--nice", action="store_true")
    a = ap.parse_args(argv[1:])
    run(a)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
