# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19y: deletion descent from a structured certificate (pre-registered in PREREG_rules_al.md).

Every known shifted Lonely Runner counterexample with n >= 58 comes from a fixed-base rule with
shifts on a small finite menu (multiples of 1/4 plus beta/(N+1)). Every search for n = 58..94 so far
either used such menus (CP-SAT, SAT) or started from scratch (annealing, which stalled near
n = 55). This module tries the middle road: start from the published 79-runner certificate
(cover_n079.json), delete one runner, and re-anneal the shifts (and, sometimes, a speed) freely on
a fine rational grid s = j/K, K = 25920 = 2^6 3^4 5, which contains every shift of the 79-runner
certificate (denominators 4, 54, 81, 324) and the 1/80 steps of base N = 79. The goal radius is
R = 1/79, so an exact cover by the 78 remaining runners is a counterexample for n = 78.

Cost of a configuration at radius r: number of uncovered components of the circle (a point where
two open arcs only touch counts as one) plus lam times the uncovered measure. A move takes one
runner out, computes for every grid shift j (and for up to Q other unused speeds) how many of the
uncovered components its arcs would cover entirely and how much uncovered measure they would
cover, and resamples (speed, shift) from the heat-bath distribution exp(beta * score); the last
part of each restart is greedy. Every candidate cover is checked in exact rational arithmetic
(exact_first_gap is the sweep of verify_cover.py, rewritten here for grid shifts).
"""
import math
import random
import time
import traceback
from fractions import Fraction as F

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None

K = 25920  # 2^6 * 3^4 * 5
TOL = 1e-12

# The published 79-runner certificate (cover_n079.json, CC BY 4.0), speeds and shifts.
CERT79 = [
    (2, "0"), (3, "1/4"), (5, "83/324"), (6, "0"), (8, "80/81"), (9, "1/4"), (10, "0"),
    (12, "41/81"), (14, "0"), (15, "1/4"), (18, "0"), (22, "0"), (24, "41/81"), (26, "0"),
    (28, "0"), (30, "0"), (32, "53/54"), (34, "0"), (36, "0"), (38, "0"), (42, "0"), (44, "0"),
    (45, "1/4"), (46, "0"), (48, "41/81"), (50, "0"), (52, "0"), (54, "0"), (56, "0"), (58, "0"),
    (60, "41/81"), (62, "0"), (64, "0"), (66, "0"), (68, "0"), (70, "0"), (72, "0"), (74, "0"),
    (76, "0"), (78, "0"), (80, "80/81"), (82, "0"), (84, "0"), (86, "0"), (88, "0"), (90, "0"),
    (92, "0"), (94, "0"), (98, "0"), (100, "0"), (102, "0"), (104, "0"), (106, "0"), (108, "0"),
    (110, "0"), (112, "0"), (114, "0"), (116, "0"), (118, "0"), (122, "0"), (124, "0"),
    (126, "0"), (128, "0"), (130, "0"), (132, "0"), (134, "0"), (136, "0"), (138, "0"),
    (140, "0"), (142, "0"), (144, "0"), (146, "0"), (148, "0"), (150, "0"), (152, "0"),
    (154, "0"), (156, "0"), (158, "0"), (160, "1/81"),
]


def cert79():
    """The 79-runner certificate as (speed, j) with shift j/K exactly."""
    out = []
    for v, s in CERT79:
        x = (F(s) % 1) * K
        if x.denominator != 1:
            raise ValueError("shift %s of speed %d is not on the grid" % (s, v))
        out.append((v, int(x)))
    return out


# ---------------------------------------------------------------- exact check (standard library)

def exact_first_gap(runners, R):
    """None if the open arcs {t : ||v t + j/K|| < R} cover the circle, else an uncovered time
    (exact Fractions; same sweep as verify_cover.py)."""
    R = F(R)
    ivs = []
    for v, j in runners:
        s = F(int(j) % K, K)
        for k in range(-1, int(v) + 2):
            a = (k - s - R) / v
            b = (k - s + R) / v
            if b > 0 and a < 1:
                ivs.append((a, b))
    ivs.sort()
    c = F(0)
    best = None
    i = 0
    while c <= 1:
        while i < len(ivs) and ivs[i][0] < c:
            if best is None or ivs[i][1] > best:
                best = ivs[i][1]
            i += 1
        if best is None or best <= c:
            return c
        c = best
    return None


# ---------------------------------------------------------------- float machinery (numpy)

def arcs(v, j, r):
    s = (int(j) % K) / K
    k = np.arange(-1, int(v) + 2, dtype=np.float64)
    c = (k - s) / v
    h = r / v
    return c - h, c + h


def gaps_of(Ls, Rs):
    """Uncovered components in [0, 1): start points a and lengths g (g = 0 for a touching point,
    or an overlap below TOL, which is treated as a gap to stay on the safe side)."""
    order = np.argsort(Ls, kind="stable")
    L = Ls[order]
    Rr = Rs[order]
    run = np.maximum.accumulate(Rr)
    a = run[:-1]
    b = L[1:]
    m = (b >= a - TOL) & (a >= 0.0) & (a < 1.0)
    a = a[m]
    b = b[m]
    return a, np.maximum(b - a, 0.0)


def float_gaps(runners, r):
    Ls, Rs = [], []
    for v, j in runners:
        l, h = arcs(v, j, r)
        Ls.append(l)
        Rs.append(h)
    a, g = gaps_of(np.concatenate(Ls), np.concatenate(Rs))
    return len(a), float(g.sum())


def score(u, a, g, r, lam):
    """For speed u and every grid shift j: (number of gap components that one arc of u covers
    entirely, that number + lam * uncovered measure covered)."""
    if len(a) == 0:
        z = np.zeros(K)
        return z, z
    ph = np.mod(-u * a, 1.0)
    span = u * g
    ok = span < 2 * r
    lo = np.floor(K * (ph[ok] - r) + 1e-9).astype(np.int64) + 1
    hi = np.ceil(K * (ph[ok] - span[ok] + r) - 1e-9).astype(np.int64) - 1
    good = hi >= lo
    lo = lo[good] + K
    hi = hi[good] + K
    d = (np.bincount(lo, minlength=3 * K + 2)[:3 * K + 2]
         - np.bincount(hi + 1, minlength=3 * K + 2)[:3 * K + 2])
    c = np.cumsum(d)[:3 * K]
    full = (c[:K] + c[K:2 * K] + c[2 * K:3 * K]).astype(np.float64)
    # uncovered measure: spread each gap's measure over the phase bins of its points
    spc = np.minimum(span, 1.0 - 1e-9)
    st = np.floor(K * (ph - spc)).astype(np.int64)
    en = np.floor(K * ph).astype(np.int64)
    en = np.minimum(en, K - 1)
    st = np.maximum(st, en - K + 1)
    nb = en - st + 1
    w = g / nb
    dd = (np.bincount(st + K, weights=w, minlength=2 * K + 2)[:2 * K + 2]
          - np.bincount(en + K + 1, weights=w, minlength=2 * K + 2)[:2 * K + 2])
    cc = np.cumsum(dd)[:2 * K]
    dens = cc[:K] + cc[K:]
    W = int(r * K)
    ext = np.concatenate([dens[K - W:], dens, dens[:W]])
    cs = np.concatenate([[0.0], np.cumsum(ext)])
    meas = cs[2 * W + 1:2 * W + 1 + K] - cs[:K]
    return full, full + lam * meas


def pick(Ss, beta, rng, cur_j):
    m = max(float(S.max()) for S in Ss)
    if beta is None:
        if float(Ss[0][cur_j]) >= m - 1e-9:
            return 0, cur_j
        opts = []
        for ci, S in enumerate(Ss):
            for j in np.flatnonzero(S >= m - 1e-9)[:64]:
                opts.append((ci, int(j)))
        return rng.choice(opts)
    ws = [np.exp(beta * (S - m)) for S in Ss]
    tots = np.array([float(w.sum()) for w in ws])
    x = rng.random() * float(tots.sum())
    ci = int(np.searchsorted(np.cumsum(tots), x, side="right"))
    ci = min(ci, len(Ss) - 1)
    cw = np.cumsum(ws[ci])
    y = rng.random() * float(cw[-1])
    j = int(np.searchsorted(cw, y, side="right"))
    return ci, min(j, K - 1)


def smooth7(x):
    for p in (2, 3, 5, 7):
        while x % p == 0:
            x //= p
    return x == 1


def speed_pool(n):
    return sorted(set(range(1, 2 * (n + 2) + 1)) | {u for u in range(1, 4 * (n + 1) + 1) if smooth7(u)})


def anneal(start, r, R_exact, budget, seed, lam, beta0=8.0, beta1=40.0, greedy_frac=0.15,
           p_speed=0.15, Q=3, pool=None, max_exact=40):
    rng = random.Random(seed)
    runners = [[int(v), int(j)] for v, j in start]
    n = len(runners)
    Lr, Rr = [], []
    for v, j in runners:
        l, h = arcs(v, j, r)
        Lr.append(l)
        Rr.append(h)
    a0, g0 = gaps_of(np.concatenate(Lr), np.concatenate(Rr))
    best = (len(a0) + lam * float(g0.sum()), len(a0), float(g0.sum()), [tuple(x) for x in runners])
    start_cost = (len(a0), float(g0.sum()))
    t0 = time.time()
    moves = 0
    exact_calls = 0
    exact_fail = 0
    found = None
    found_less = None
    while True:
        el = time.time() - t0
        if el > budget:
            break
        frac = el / budget
        if frac > 1 - greedy_frac:
            beta = None
        else:
            beta = beta0 * (beta1 / beta0) ** (frac / (1 - greedy_frac))
        i = rng.randrange(n)
        Lo = np.concatenate(Lr[:i] + Lr[i + 1:])
        Ro = np.concatenate(Rr[:i] + Rr[i + 1:])
        a, g = gaps_of(Lo, Ro)
        moves += 1
        if len(a) == 0 and found_less is None and exact_calls < max_exact:
            exact_calls += 1
            others = [tuple(x) for q, x in enumerate(runners) if q != i]
            if exact_first_gap(others, R_exact) is None:
                found_less = others
        cands = [runners[i][0]]
        if pool and rng.random() < p_speed:
            used = set(x[0] for x in runners)
            free = [u for u in pool if u not in used]
            cands += rng.sample(free, min(Q, len(free)))
        Ss, Fs = [], []
        for u in cands:
            full, S = score(u, a, g, r, lam)
            Fs.append(full)
            Ss.append(S)
        ci, j = pick(Ss, beta, rng, runners[i][1])
        u = cands[ci]
        runners[i] = [u, j]
        Lr[i], Rr[i] = arcs(u, j, r)
        allcov = len(a) == 0 or float(Fs[ci][j]) >= len(a)
        if allcov or moves % 25 == 0:
            aa, gg = gaps_of(np.concatenate(Lr), np.concatenate(Rr))
            c = len(aa) + lam * float(gg.sum())
            if c < best[0]:
                best = (c, len(aa), float(gg.sum()), [tuple(x) for x in runners])
            if len(aa) == 0 and exact_calls < max_exact:
                exact_calls += 1
                if exact_first_gap(runners, R_exact) is None:
                    found = [tuple(x) for x in runners]
                    break
                exact_fail += 1
    return {"best": best, "found": found, "found_less": found_less, "moves": moves,
            "sec": time.time() - t0, "exact_calls": exact_calls, "exact_fail": exact_fail,
            "start": start_cost}


def fmt_runners(rs):
    return " ".join("%d:%d" % (v, j) for v, j in sorted(rs))


def probe_y1(label, budget=450, seed=19):
    out = ["REPORT %s K=%d" % (label, K)]
    t0 = time.time()
    try:
        if np is None:
            out.append("numpy missing")
            return "\n".join(out)
        c79 = cert79()
        # self-test: a deleted runner placed back at its own shift covers every gap it left
        r80 = 1.0 / 80
        nc, ms = float_gaps(c79, r80)
        out.append("SELF cert79 r=1/80 comps=%d meas=%.3g" % (nc, ms))
        idx = [q for q, x in enumerate(c79) if x[0] == 45][0]
        others = c79[:idx] + c79[idx + 1:]
        Ls = np.concatenate([arcs(v, j, r80)[0] for v, j in others])
        Rs = np.concatenate([arcs(v, j, r80)[1] for v, j in others])
        a, g = gaps_of(Ls, Rs)
        full, S = score(45, a, g, r80, 50.0 * 80)
        out.append("SELF del45 comps=%d full_at_own=%d max_full=%d argmax_S=%d own=%d"
                   % (len(a), int(full[c79[idx][1]]), int(full.max()), int(np.argmax(S)), c79[idx][1]))
        # sanity tier: re-find the n = 79 cover after 3 shifts are randomised
        rng = random.Random(seed)
        st = [list(x) for x in c79]
        moved = rng.sample(range(len(st)), 3)
        for q in moved:
            st[q][1] = rng.randrange(K)
        res = anneal(st, r80, F(1, 80), 40.0, seed, 50.0 * 80, pool=None)
        out.append("SANITY moved=%s start=%d/%.3g found=%s less=%s best=%d/%.3g moves=%d sec=%.0f exact=%d/%d"
                   % (",".join(str(c79[q][0]) for q in moved), res["start"][0], res["start"][1],
                      res["found"] is not None, res["found_less"] is not None, res["best"][1],
                      res["best"][2], res["moves"], res["sec"], res["exact_calls"], res["exact_fail"]))
        if res["found_less"] is not None:
            out.append("FOUND78at80 K=%d %s" % (K, fmt_runners(res["found_less"])))
        # main tier Y-78: delete one runner, anneal at R = 1/79
        n = 78
        r = 1.0 / 79
        lam = 50.0 * (n + 1)
        ranks = []
        for q in range(len(c79)):
            rest = c79[:q] + c79[q + 1:]
            nc, ms = float_gaps(rest, r)
            ranks.append((nc + lam * ms, nc, ms, c79[q][0], q))
        ranks.sort()
        out.append("DEL " + " ".join("%d:%d/%.2g" % (x[3], x[1], x[2]) for x in ranks[:8]))
        pool = speed_pool(n)
        left = budget - (time.time() - t0) - 10
        nres = 4
        per = max(20.0, left / nres)
        overall = None
        for k in range(nres):
            q = ranks[k][4]
            rest = c79[:q] + c79[q + 1:]
            res = anneal(rest, r, F(1, 79), per, seed + 100 + k, lam, pool=pool)
            b = res["best"]
            out.append("R%d del=%d start=%d/%.2g best=%d/%.3g moves=%d sec=%.0f exact=%d/%d found=%s less=%s"
                       % (k, c79[q][0], res["start"][0], res["start"][1], b[1], b[2], res["moves"],
                          res["sec"], res["exact_calls"], res["exact_fail"],
                          res["found"] is not None, res["found_less"] is not None))
            if res["found"] is not None:
                out.append("FOUND78 R=1/79 K=%d %s" % (K, fmt_runners(res["found"])))
                overall = ("found", res)
                break
            if res["found_less"] is not None:
                out.append("FOUND77 R=1/79 K=%d %s" % (K, fmt_runners(res["found_less"])))
            if overall is None or b[0] < overall[1]["best"][0]:
                overall = ("best", res)
        if overall is not None and overall[0] == "best":
            b = overall[1]["best"]
            out.append("BEST78 comps=%d meas=%.3g K=%d %s" % (b[1], b[2], K, fmt_runners(b[3])))
        out.append("STATUS %s found78=%s elapsed=%.0f" % (label, overall is not None and overall[0] == "found",
                                                          time.time() - t0))
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        out.append("ERROR " + " | ".join(tb[-6:]))
        out.append("STATUS %s error elapsed=%.0f" % (label, time.time() - t0))
    return "\n".join(out)
