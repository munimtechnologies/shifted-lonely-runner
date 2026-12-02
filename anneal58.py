# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""anneal58: a search for a 58-runner counterexample to the shifted Lonely Runner Conjecture
(route 20; probe Z7 and run Z8 of PREREG_rules_au.md, probe Z9 and run Z8 v2 of
PREREG_rules_av.md, probe Z10 of PREREG_rules_aw.md). Standard library only.

Written from scratch for MV2's shifted-lonely-runner repo. It follows the strategy that the
authors of the n = 55..57 certificates (tomdif, github.com/1337isnot1337/solved-conjectures,
issue 110 and PR #660) describe in prose: grow a certificate one runner at a time, and only from
a STRONG base (margin E = 1/gamma - (n+1) of about 0.5 or more at n - 1). That repository has no
licence, so no code of theirs is used. Their published n = 57 certificate is downloaded at run time
as a starting point, with credit, and is never redistributed here.

Conventions. Runner i has integer speed v_i and shift s_i; its distance to the origin at time t is
||v_i t + s_i|| (distance to the nearest integer). gamma(v, s) = max_t min_i ||v_i t + s_i||. The
n runners are a counterexample when gamma < 1/(n+1), i.e. when the open arcs of radius 1/(n+1)
cover the circle. Every claimed cover is re-checked exactly with Fractions (verify_cover.py).

Engine.
* Grid heat bath. The circle of times is a grid of M points; cnt[k] counts the runners within
  radius r of the origin at time k/M (r a little below 1/(n+1)). Energy E = number of uncovered grid
  points. A move takes one runner out and redraws its shift (and sometimes its speed) from the
  Gibbs distribution exp(covered/T) over the whole continuous range of shifts; the coverage of the
  uncovered points as a function of the shift is piecewise constant and is computed exactly by
  sorting 2|U| events.
* Continuous step. When the grid is covered, the cover is checked on the real circle in floats. If
  small gaps remain, an exact single-runner repair asks, for every runner and every speed it could
  take, whether one shift closes every gap at once (an intersection of arcs). Then exact check.
* Chain LP (v2). Runner i's arcs have centres (j - s_i)/v_i + Q, i.e. K - y_i with
  y_i = s_i/v_i and K = j/v_i + Q a fixed rational. Take a cyclic chain of arcs that covers the
  circle, each overlapping the next and the last overlapping the first shifted by 1. Any shifts
  that keep every consecutive pair overlapping still cover the circle (the union of the chain is
  connected and contains [c, c + 1]). Overlap of arcs X, Y at radius R is
  |c_Y - c_X| < R (1/v_X + 1/v_Y): two difference constraints y_t - y_u <= C + R H. So the
  smallest radius that this chain allows, over ALL shifts jointly, is a minimum cycle ratio
  problem on a graph with one node per runner: R* = max over cycles of (-sum C)/(sum H). We find it
  by bisection with Bellman-Ford, take the shifts from the potentials, re-chain and repeat. When
  R* < 1/(n+1) the shifts are rebuilt EXACTLY by Bellman-Ford in Fractions at a rational radius
  between R* and 1/(n+1), and verify_cover.py checks the result.
* Ratchet (new in v3). A continuous descent of gamma. At radius R = gamma (1 - eps), just below
  the current gamma, the uncovered set is a few tiny gaps. The best single-runner change (any
  runner, its own speed or any unused speed up to vmax, and a shift) that covers every gap at R
  while the other runners stay put is found exactly by try_repair; then the chain LP polishes all
  shifts. A step is kept only if gamma (floats) strictly falls, and eps adapts (largest first).
  Unlike the grid, it sees gaps of any width, and unlike the polishes it may change speeds.
* Exact margins (v3). exact_margin rounds the shifts to a fixed denominator and checks with
  verify_cover that the arcs of radius 1/(n + 1 + m) cover, for m a little below the float margin.
* Strengthen then grow. Stage A re-anneals the n - 1 base toward margin >= 0.5. Stage B adds the
  runner whose best shift covers most of what is left, re-anneals, refines the grid, repairs and
  chain-polishes.
"""
import argparse
import json
import math
import os
import random
import sys
import time
from fractions import Fraction as F

VERSION = 3
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import verify_cover  # noqa: E402  (MV2's own exact checker, standard library only)

CERT_URL = ("https://raw.githubusercontent.com/1337isnot1337/solved-conjectures/main/"
            "results/shifted-lonely-runner-counterexamples/certificates.json")
GAMMA57_REF = F(43021, 2500000)  # their stated gamma for n = 57 (PR #660)

INC = bytes((i + 1) & 255 for i in range(256))
DEC = bytes((i - 1) & 255 for i in range(256))

DEFAULTS = {
    "M": 2 ** 17, "M_max": 2 ** 20, "sweeps": 1200, "T0": 16.0, "T0_strengthen": 4.0,
    "T1": 0.25, "T_refine": 2.0, "ps": 0.03, "k_speeds": 24, "vmax_factor": 4,
    "grid_margin": 0.15, "add_margin": 0.15, "strong": 0.5, "repair_e": 40, "frac_a": 0.35,
    "kick": 3, "p_continue": 0.3, "polish_rounds": 6,
}

RATCHET_EPS = (3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5)


# ----------------------------------------------------------------------------- basics

def dist(x):
    x = x % 1.0
    return min(x, 1.0 - x)


def arc_ranges(v, s, r, M):
    """Half-open index ranges [lo, hi) of grid points k/M (0 <= k < M) with ||v k/M + s|| < r
    (up to float rounding at the ends)."""
    h = r / v
    out = []
    for j in range(v):
        c = ((j - s) / v) % 1.0
        lo = math.floor((c - h) * M) + 1
        hi = math.ceil((c + h) * M)
        if lo < 0:
            out.append((lo + M, M))
            out.append((0, hi))
        elif hi > M:
            out.append((lo, M))
            out.append((0, hi - M))
        else:
            out.append((lo, hi))
    return out


def shift_profile(w, pts, r, M):
    """Coverage of the grid points pts by a runner of speed w as a function of its shift s in
    [0, 1): a list of segments (x0, x1, count). Point k is covered iff s lies in the open arc
    (-phi_k - r, -phi_k + r) mod 1 with phi_k = (w k mod M)/M."""
    L = 2.0 * r
    ev = []
    base = 0
    for k in pts:
        a = (((-w * k) % M) / M - r) % 1.0
        b = a + L
        ev.append((a, 1))
        if b >= 1.0:
            base += 1
            ev.append((b - 1.0, -1))
        else:
            ev.append((b, -1))
    ev.sort()
    segs = []
    c = base
    x = 0.0
    for pos, d in ev:
        if pos > x:
            segs.append((x, pos, c))
            x = pos
        c += d
    if x < 1.0:
        segs.append((x, 1.0, c))
    return segs


def gibbs_pick(cands, T, rng):
    """cands: list of (count, length, payload). Weight length * exp(count / T); T <= 0 means
    the longest segment among those with the largest count."""
    cmax = max(c for c, _, _ in cands)
    if T <= 0:
        return max((x for x in cands if x[0] == cmax), key=lambda x: x[1])
    ws = []
    tot = 0.0
    for c, ln, _ in cands:
        wgt = ln * math.exp((c - cmax) / T)
        ws.append(wgt)
        tot += wgt
    u = rng.random() * tot
    acc = 0.0
    for wgt, x in zip(ws, cands):
        acc += wgt
        if acc >= u:
            return x
    return cands[-1]


class Grid:
    def __init__(self, M, r, speeds, shifts):
        self.M = M
        self.r = r
        self.v = list(speeds)
        self.s = [x % 1.0 for x in shifts]
        self.cnt = bytearray(M)
        for v, s in zip(self.v, self.s):
            self._add(v, s, INC)

    def _add(self, v, s, table):
        cnt = self.cnt
        for lo, hi in arc_ranges(v, s, self.r, self.M):
            if hi > lo:
                cnt[lo:hi] = cnt[lo:hi].translate(table)

    def energy(self):
        return self.cnt.count(0)

    def zeros(self):
        cnt = self.cnt
        out = []
        k = cnt.find(0)
        while k >= 0:
            out.append(k)
            k = cnt.find(0, k + 1)
        return out

    def heat_bath(self, i, T, rng, speed_pool=None):
        """Redraw runner i (shift, and speed from speed_pool if given). Returns the count of
        newly covered points chosen and the number of points open without runner i."""
        v, s = self.v[i], self.s[i]
        self._add(v, s, DEC)
        pts = self.zeros()
        if not pts:
            self._add(v, s, INC)
            return 0, 0
        pool = speed_pool if speed_pool else [v]
        cands = []
        for w in pool:
            for x0, x1, c in shift_profile(w, pts, self.r, self.M):
                cands.append((c, x1 - x0, (w, x0, x1)))
        c, _, (w, x0, x1) = gibbs_pick(cands, T, rng)
        if T > 0:
            ns = (x0 + (x1 - x0) * (0.05 + 0.9 * rng.random())) % 1.0
        else:
            ns = ((x0 + x1) / 2.0) % 1.0
        self.v[i] = w
        self.s[i] = ns
        self._add(w, ns, INC)
        return c, len(pts)


def anneal(grid, sweeps, T0, T1, rng, vmax=0, ps=0.0, k_speeds=24, deadline=None,
           stop_at_zero=True):
    """Geometric schedule T0 -> T1 over the sweeps. Returns (best_E, (speeds, shifts), sweeps)."""
    n = len(grid.v)
    best_e = grid.energy()
    best = (list(grid.v), list(grid.s))
    if best_e == 0 and stop_at_zero:
        return best_e, best, 0
    for sw in range(sweeps):
        if deadline is not None and time.time() > deadline:
            return best_e, best, sw
        T = T0 * (T1 / T0) ** (sw / max(1, sweeps - 1))
        order = list(range(n))
        rng.shuffle(order)
        for i in order:
            pool = None
            if vmax and rng.random() < ps:
                used = set(grid.v)
                free = [w for w in range(1, vmax + 1) if w not in used]
                pool = [grid.v[i]] + rng.sample(free, min(k_speeds, len(free)))
            grid.heat_bath(i, T, rng, pool)
        e = grid.energy()
        if e < best_e:
            best_e = e
            best = (list(grid.v), list(grid.s))
            if e == 0 and stop_at_zero:
                return best_e, best, sw + 1
    return best_e, best, sweeps


# ----------------------------------------------------------------------------- continuous

def float_intervals(speeds, shifts, R):
    out = []
    for v, s in zip(speeds, shifts):
        h = R / v
        for j in range(v):
            c = ((j - s) / v) % 1.0
            a, b = c - h, c + h
            out.append((a, b))
            if a < 0:
                out.append((a + 1.0, b + 1.0))
            if b > 1:
                out.append((a - 1.0, b - 1.0))
    out.sort()
    return out


def float_gaps(speeds, shifts, R):
    """Closed gaps [g0, g1] of [0, 1] in which no runner is closer than R (floats)."""
    gaps = []
    reach = 0.0
    for a, b in float_intervals(speeds, shifts, R):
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


def covers_float(speeds, shifts, R):
    reach = 0.0
    for a, b in float_intervals(speeds, shifts, R):
        if a >= reach:
            return False
        if b > reach:
            reach = b
            if reach > 1.0:
                return True
    return False


def gamma_float(speeds, shifts, lo=0.0, hi=0.5, iters=48):
    """max_t min_i ||v_i t + s_i|| by bisection on the covering radius."""
    for _ in range(iters):
        mid = (lo + hi) / 2.0
        if covers_float(speeds, shifts, mid):
            hi = mid
        else:
            lo = mid
    return hi


def margin_float(speeds, shifts):
    return 1.0 / gamma_float(speeds, shifts) - (len(speeds) + 1)


def feasible_shifts(w, gaps, R):
    """Pieces [lo, hi) of shifts s for which a runner (w, s) is closer than R throughout every
    gap: w*[g0, g1] + s must lie inside one arc (j - R, j + R)."""
    pieces = [(0.0, 1.0)]
    for g0, g1 in gaps:
        L = 2.0 * R - w * (g1 - g0)
        if L <= 0:
            return []
        st = (-R - w * g0) % 1.0
        arcs = [(st, st + L)] if st + L <= 1.0 else [(st, 1.0), (0.0, st + L - 1.0)]
        new = []
        for p0, p1 in pieces:
            for q0, q1 in arcs:
                lo, hi = max(p0, q0), min(p1, q1)
                if hi > lo:
                    new.append((lo, hi))
        pieces = new
        if not pieces:
            return []
    return pieces


def try_repair(speeds, shifts, R, vmax=0):
    """Single-runner repair at radius R: the (i, w, s, slack) with the widest feasible shift
    piece over every runner i and every speed w it may take, or None."""
    speeds = list(speeds)
    shifts = list(shifts)
    used = set(speeds)
    free = [w for w in range(1, vmax + 1) if w not in used] if vmax else []
    best = None
    for i in range(len(speeds)):
        gaps = float_gaps(speeds[:i] + speeds[i + 1:], shifts[:i] + shifts[i + 1:], R)
        if not gaps:
            return (i, speeds[i], shifts[i], 1.0)
        for w in [speeds[i]] + free:
            pieces = feasible_shifts(w, gaps, R)
            if pieces:
                p0, p1 = max(pieces, key=lambda p: p[1] - p[0])
                if best is None or p1 - p0 > best[3]:
                    best = (i, w, ((p0 + p1) / 2.0) % 1.0, p1 - p0)
    return best


def center_polish(speeds, shifts, rounds=3):
    """Coordinate polish: move each runner to the middle of the shifts that keep the cover at
    the current gamma (never raises gamma). Returns (speeds, shifts, gamma)."""
    v = list(speeds)
    s = list(shifts)
    g = gamma_float(v, s)
    for _ in range(rounds):
        R = g * (1.0 + 1e-9)
        old = list(s)
        for i in range(len(v)):
            gaps = float_gaps(v[:i] + v[i + 1:], s[:i] + s[i + 1:], R)
            if not gaps:
                continue
            pieces = feasible_shifts(v[i], gaps, R)
            if pieces:
                p0, p1 = max(pieces, key=lambda p: p[1] - p[0])
                s[i] = ((p0 + p1) / 2.0) % 1.0
        if not covers_float(v, s, R):
            s = old
            break
        g2 = gamma_float(v, s, hi=min(0.5, R * 1.01))
        improved = g2 < g * (1.0 - 1e-12)
        g = g2
        if not improved:
            break
    return v, s, g


def exact_cert(speeds, shifts, n=None, label=""):
    """Round the shifts to a rational and check exactly; returns a verify_cover certificate dict
    or None."""
    n = len(speeds) if n is None else n
    if len(set(speeds)) != len(speeds) or len(speeds) != n:
        return None
    R = F(1, n + 1)
    for D in (10 ** 6, 10 ** 8, 10 ** 10):
        sf = [F(round(x * D), D) % 1 for x in shifts]
        if verify_cover.first_gap(list(speeds), sf, R) is None:
            cert = {"n": n, "R": "1/%d" % (n + 1),
                    "runners": [[int(a), str(b)] for a, b in zip(speeds, sf)],
                    "found_by": "anneal58 v%d %s" % (VERSION, label),
                    "gamma_float": gamma_float(list(speeds), [float(x) for x in sf])}
            facts = verify_cover.check_certificate(cert)
            if facts["counterexample"]:
                return cert
    return None


def check_and_repair(speeds, shifts, vmax=0, label=""):
    n = len(speeds)
    R0 = 1.0 / (n + 1)
    if covers_float(speeds, shifts, R0 * (1.0 - 1e-12)):
        cert = exact_cert(speeds, shifts, n, label)
        if cert:
            return cert
    rep = try_repair(speeds, shifts, R0 * (1.0 - 1e-9), vmax)
    if rep:
        i, w, sh, _ = rep
        v2 = list(speeds)
        s2 = list(shifts)
        v2[i] = w
        s2[i] = sh
        if covers_float(v2, s2, R0 * (1.0 - 1e-12)):
            return exact_cert(v2, s2, n, label + " repaired")
    return None


# ----------------------------------------------------------------------------- chain LP (v2)

def chain_arcs(speeds, shifts, R):
    """Arcs (a, b, i, j, Q) sorted by a: runner i's arc j has centre (j - s_i)/v_i + Q with Q an
    integer and half-width R/v_i; copies shifted by -1, 0, +1 so every arc near [0, 1] appears."""
    arcs = []
    for i, (v, s) in enumerate(zip(speeds, shifts)):
        h = R / v
        for j in range(v):
            base = (j - s) / v
            c = base % 1.0
            q = int(round(c - base))
            for e in (-1, 0, 1):
                a = c + e - h
                b = c + e + h
                if b > -0.5 and a < 1.5:
                    arcs.append((a, b, i, j, q + e))
    arcs.sort()
    return arcs


def greedy_chain(speeds, shifts, R):
    """A cyclic chain of arcs that covers the circle at radius R: each arc overlaps the next and
    the last overlaps the first shifted by +1. None if the arcs do not cover (floats)."""
    arcs = chain_arcs(speeds, shifts, R)
    start = None
    for x in arcs:
        if x[0] <= 0.0 < x[1] and (start is None or x[1] > start[1]):
            start = x
    if start is None:
        return None
    chain = [start]
    reach = start[1]
    target = start[0] + 1.0
    k = 0
    cand = None
    while reach <= target:
        while k < len(arcs) and arcs[k][0] < reach:
            if cand is None or arcs[k][1] > cand[1]:
                cand = arcs[k]
            k += 1
        if cand is None or cand[1] <= reach:
            return None
        chain.append(cand)
        reach = cand[1]
    return chain


def chain_edges(speeds, chain):
    """Difference constraints y_t - y_u <= C + R*H (y_i = s_i / v_i) that keep every consecutive
    pair of the chain overlapping: {(u, t): (C, H)} in Fractions, smallest C per pair (H depends
    only on the pair). A self-loop (u, u) means R >= -C/H."""
    def K(x, extra=0):
        return F(x[3], speeds[x[2]]) + x[4] + extra

    pairs = [(X, Y, 0) for X, Y in zip(chain, chain[1:])]
    pairs.append((chain[-1], chain[0], 1))
    best = {}
    for X, Y, ey in pairs:
        x, y = X[2], Y[2]
        H = F(1, speeds[x]) + F(1, speeds[y])
        KX, KY = K(X), K(Y, ey)
        # c_Y - c_X <= R H  <=>  y_x - y_y <= K_X - K_Y + R H   (edge y -> x)
        # c_X - c_Y <= R H  <=>  y_y - y_x <= K_Y - K_X + R H   (edge x -> y)
        for u, t, C in ((y, x, KX - KY), (x, y, KY - KX)):
            old = best.get((u, t))
            if old is None or C < old[0]:
                best[(u, t)] = (C, H)
    return best


def _bf(nn, edges, R, eps=1e-14):
    """Bellman-Ford from a virtual source (all potentials 0) on float edges (u, t, C, H) with
    weight C + R H. Returns the potentials, or None if a negative cycle is found."""
    d = [0.0] * nn
    for _ in range(nn + 1):
        changed = False
        for u, t, c, h in edges:
            x = d[u] + c + R * h
            if x < d[t] - eps:
                d[t] = x
                changed = True
        if not changed:
            return d
    return None


def chain_min_radius(speeds, chain, R0, iters=44):
    """Smallest radius (float, from above) at which some shifts keep this chain overlapping,
    with the potentials y at that radius. R0 must be feasible. Returns (R, y, cons) or None."""
    cons = chain_edges(speeds, chain)
    nn = len(speeds)
    ef = [(u, t, float(C), float(H)) for (u, t), (C, H) in cons.items()]
    lo = 1.0 / (2 * nn) * (1.0 - 1e-9)  # n arc families of total length 2R must cover length 1
    for (u, t), (C, H) in cons.items():
        if u == t:
            lo = max(lo, float(-C / H))
    hi = R0
    y = _bf(nn, ef, hi)
    if y is None:
        return None
    for _ in range(iters):
        if hi - lo <= 1e-16:
            break
        mid = (lo + hi) / 2.0
        d = _bf(nn, ef, mid)
        if d is None:
            lo = mid
        else:
            hi, y = mid, d
    return hi, y, cons


def chain_polish(speeds, shifts, rounds=6, tol=1e-12, deadline=None):
    """Joint polish of every shift: chain LP, move to its optimum, re-chain, repeat. Never
    raises gamma. Returns (speeds, shifts, gamma, info)."""
    v = list(speeds)
    s = [x % 1.0 for x in shifts]
    g = gamma_float(v, s)
    info = {"gamma0": g, "rounds": 0}
    for r in range(rounds):
        if deadline is not None and time.time() > deadline:
            info["stop"] = "time"
            break
        R0 = g * (1.0 + 1e-9)
        chain = greedy_chain(v, s, R0)
        if chain is None:
            info["stop"] = "no chain"
            break
        res = chain_min_radius(v, chain, R0)
        if res is None:
            info["stop"] = "infeasible"
            break
        hi, y, cons = res
        nodes = {x[2] for x in chain}
        s2 = [((vi * y[i]) % 1.0) if i in nodes else s[i] for i, vi in enumerate(v)]
        g2 = gamma_float(v, s2)
        info.update({"rounds": r + 1, "chain_len": len(chain), "edges": len(cons),
                     "r_lp": hi})
        if not g2 < g * (1.0 - tol):
            info["stop"] = "no gain"
            break
        s, g = s2, g2
    info["gamma"] = g
    return v, s, g, info


def chain_exact_cert(speeds, shifts, label=""):
    """If the chain LP at this configuration reaches below 1/(n+1), build shifts at a rational
    radius between the two (first rounded floats, then exact Bellman-Ford in Fractions) and check
    them with verify_cover. Returns a certificate dict or None."""
    n = len(speeds)
    if len(set(speeds)) != n:
        return None
    Rn = F(1, n + 1)
    s = [x % 1.0 for x in shifts]
    g = gamma_float(speeds, s)
    R0 = g * (1.0 + 1e-9)
    chain = greedy_chain(speeds, s, R0)
    if chain is None:
        return None
    res = chain_min_radius(speeds, chain, R0)
    if res is None:
        return None
    hi, _, cons = res
    gap = float(Rn) - hi
    if gap <= 1e-13:
        return None
    D = int(math.ceil(2.0 / gap)) + 1
    R_use = Rn - F(1, D)
    nodes = {x[2] for x in chain}
    ef = [(u, t, float(C), float(H)) for (u, t), (C, H) in cons.items()]
    y = _bf(n, ef, float(R_use))
    if y is not None:
        sf = [((vi * y[i]) % 1.0) if i in nodes else s[i] for i, vi in enumerate(speeds)]
        cert = exact_cert(speeds, sf, n, label + " chain")
        if cert:
            return cert
    ee = [(u, t, C + R_use * H) for (u, t), (C, H) in cons.items()]
    dq = [F(0)] * n
    ok = False
    for _ in range(n + 1):
        changed = False
        for u, t, w in ee:
            x = dq[u] + w
            if x < dq[t]:
                dq[t] = x
                changed = True
        if not changed:
            ok = True
            break
    if not ok:
        return None
    sx = [(speeds[i] * dq[i]) % 1 if i in nodes else F(round(s[i] * 10 ** 6), 10 ** 6) % 1
          for i in range(n)]
    cert = {"n": n, "R": "1/%d" % (n + 1),
            "runners": [[int(a), str(b)] for a, b in zip(speeds, sx)],
            "found_by": "anneal58 v%d %s chain-exact" % (VERSION, label),
            "gamma_float": gamma_float(list(speeds), [float(x) for x in sx])}
    if verify_cover.check_certificate(cert)["counterexample"]:
        return cert
    return None


# ----------------------------------------------------------------------------- ratchet (v3)

def round_shifts(shifts, den=10 ** 8):
    """Shifts rounded to exact rationals with denominator den (reduced)."""
    return [F(int(round((x % 1.0) * den)), den) % 1 for x in shifts]


def margin_ok(speeds, shifts_exact, m):
    """Exact: do the open arcs of radius 1/(n + 1 + m) cover the circle? m is a float, read as
    an exact rational with 6 decimals; shifts_exact are Fractions."""
    n = len(speeds)
    mm = F(int(round(m * 10 ** 6)), 10 ** 6)
    return verify_cover.first_gap(list(speeds), list(shifts_exact), 1 / (n + 1 + mm)) is None


def exact_margin(speeds, shifts, m_float, den=10 ** 8):
    """The first of the candidate margins 98%, 90%, 50% and 0% of m_float (floored to 3
    decimals) at which the arcs cover exactly, with the shifts rounded to den.
    Returns (m or None, exact shifts)."""
    sf = round_shifts(shifts, den)
    tried = []
    for f in (0.98, 0.9, 0.5, 0.0):
        m = math.floor(max(0.0, m_float) * f * 1000) / 1000
        if m in tried:
            continue
        tried.append(m)
        if margin_ok(speeds, sf, m):
            return m, sf
    return None, sf


def ratchet(speeds, shifts, vmax, deadline, eps_list=RATCHET_EPS, polish_rounds=3):
    """Continuous descent of gamma (see the module notes). Never raises gamma; speeds stay
    distinct and within 1..vmax (a runner keeps its own speed or takes an unused one).
    Returns (speeds, shifts, gamma, info)."""
    v = list(speeds)
    s = [x % 1.0 for x in shifts]
    g = gamma_float(v, s)
    hist = []
    start = 0
    stall = False
    tries = 0
    while time.time() < deadline:
        ok = False
        for k in range(start, len(eps_list)):
            if time.time() > deadline:
                break
            R = g * (1.0 - eps_list[k])
            tries += 1
            rep = try_repair(v, s, R, vmax)
            if rep is None:
                continue
            i, w, sh, slack = rep
            v2 = list(v)
            s2 = list(s)
            v2[i] = w
            s2[i] = sh
            if not covers_float(v2, s2, R):
                continue
            v3, s3, g3, _ = chain_polish(v2, s2, rounds=polish_rounds, deadline=deadline)
            if g3 < g * (1.0 - 1e-12):
                hist.append((eps_list[k], v[i], w))
                v, s, g = v3, s3, g3
                start = max(0, k - 1)
                ok = True
                break
        if not ok:
            stall = time.time() <= deadline
            break
    info = {"steps": len(hist), "tries": tries, "stall": stall,
            "speed_changes": sum(1 for _, a, b in hist if a != b),
            "last": [[e, a, b] for e, a, b in hist[-5:]]}
    return v, s, g, info


# ----------------------------------------------------------------------------- moves

def add_runner(speeds, shifts, r, M, vmax, rng, top=5):
    """Add the unused speed whose best shift covers most of the grid points left open at radius r
    (chosen at random among the top few). Returns (speeds, shifts, open_points, covered)."""
    g = Grid(M, r, speeds, shifts)
    pts = g.zeros()
    used = set(speeds)
    scored = []
    for w in range(1, vmax + 1):
        if w in used:
            continue
        if not pts:
            scored.append((0, rng.random(), w, rng.random()))
            continue
        segs = shift_profile(w, pts, r, M)
        x0, x1, c = max(segs, key=lambda z: (z[2], z[1] - z[0]))
        scored.append((c, x1 - x0, w, ((x0 + x1) / 2.0) % 1.0))
    scored.sort(reverse=True)
    c, _, w, sh = rng.choice(scored[:top])
    return list(speeds) + [w], list(shifts) + [sh], len(pts), c


def kick(speeds, shifts, k, vmax, rng):
    v = list(speeds)
    s = list(shifts)
    used = set(v)
    for i in rng.sample(range(len(v)), k):
        free = [w for w in range(1, vmax + 1) if w not in used]
        w = rng.choice(free)
        used.discard(v[i])
        used.add(w)
        v[i] = w
        s[i] = rng.random()
    return v, s


def grow_try(v, s, cfg, rng, deadline, label):
    """One stage-B try on an n-runner state (already grown). Returns (info, cert, best_state)."""
    n = len(v)
    vmax = cfg["vmax_factor"] * n
    M = cfg["M"]
    r = 1.0 / (n + 1 + cfg["grid_margin"])
    g = Grid(M, r, v, s)
    info = {"e_start": g.energy()}
    best_e, (bv, bs), used = anneal(g, cfg["sweeps"], cfg["T0"], cfg["T1"], rng, vmax, cfg["ps"],
                                    cfg["k_speeds"], deadline)
    info.update({"best_e": best_e, "sweeps": used})
    cert = None
    while best_e == 0:
        cert = check_and_repair(bv, bs, vmax, label)
        if cert or M * 4 > cfg["M_max"]:
            break
        M *= 4
        g = Grid(M, r, bv, bs)
        best_e, (bv, bs), u2 = anneal(g, cfg["sweeps"] // 2, cfg["T_refine"], cfg["T1"], rng,
                                      vmax, cfg["ps"], cfg["k_speeds"], deadline)
        info["refined_M"] = M
        info["refined_e"] = best_e
    if cert is None and 0 < best_e <= cfg["repair_e"]:
        cert = check_and_repair(bv, bs, vmax, label)
    if cert is None and cfg.get("polish_rounds", 0) > 0:
        pv, pss, pg, pinfo = chain_polish(bv, bs, cfg["polish_rounds"])
        info["polish"] = {"rounds": pinfo["rounds"], "stop": pinfo.get("stop"),
                          "margin0": round(1.0 / pinfo["gamma0"] - (n + 1), 6)}
        bv, bs = pv, pss
        if pg < (1.0 / (n + 1)) * (1.0 - 1e-12):
            cert = (chain_exact_cert(bv, bs, label) or
                    check_and_repair(bv, bs, vmax, label + " chain"))
    info["margin_float"] = round(margin_float(bv, bs), 6)
    return info, cert, (bv, bs)


def strengthen_try(v, s, cfg, rng, deadline):
    """One stage-A try: re-anneal an (n-1)-runner base at the radius of the target margin, then
    centre and chain-polish."""
    n = len(v)
    vmax = cfg["vmax_factor"] * n
    r = 1.0 / (n + 1 + cfg["strong"] + cfg["grid_margin"])
    g = Grid(cfg["M"], r, v, s)
    e0 = g.energy()
    best_e, (bv, bs), used = anneal(g, cfg["sweeps"], cfg["T0_strengthen"], cfg["T1"], rng, vmax,
                                    cfg["ps"], cfg["k_speeds"], deadline)
    bv, bs, gam = center_polish(bv, bs, rounds=1)
    m_centre = 1.0 / gam - (n + 1)
    if cfg.get("polish_rounds", 0) > 0:
        bv, bs, gam, _ = chain_polish(bv, bs, cfg["polish_rounds"])
    return {"e_start": e0, "best_e": best_e, "sweeps": used, "margin_centre": round(m_centre, 6),
            "margin_float": round(1.0 / gam - (n + 1), 6)}, (bv, bs, 1.0 / gam - (n + 1))


# ----------------------------------------------------------------------------- base

def load_base(n=57, path=None, timeout=30):
    """Their published n-runner certificate (speeds, float shifts, info), from a local copy of
    certificates.json or downloaded from CERT_URL. A file with keys speeds and shifts (as written
    by this program, e.g. base57_seed58.json) is also accepted."""
    data = None
    src = None
    cands = [path] if path else []
    cands += [os.path.join("/data", "certificates.json"), os.path.join(HERE, "certificates.json")]
    for p in cands:
        if p and os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
            src = p
            break
    if isinstance(data, dict) and "speeds" in data and "shifts" in data:
        speeds = [int(x) for x in data["speeds"]]
        shifts = [float(x) % 1.0 for x in data["shifts"]]
        g = gamma_float(speeds, shifts)
        return speeds, shifts, {"source": src, "n": len(speeds), "gamma_float": g,
                                "margin_float": 1.0 / g - (len(speeds) + 1),
                                "max_speed": max(speeds)}
    if data is None:
        import urllib.request
        with urllib.request.urlopen(CERT_URL, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        src = CERT_URL
    entry = [e for e in data if int(e["n"]) == n][0]
    speeds = [int(x) for x in entry["speeds"]]
    den = int(entry["shift_den"])
    shifts = [int(x) / den for x in entry["shift_num"]]
    g_plus = gamma_float(speeds, shifts)
    g_minus = gamma_float(speeds, [(-x) % 1.0 for x in shifts])
    ref = float(F(entry["gamma"]))
    sign = 1
    if abs(g_minus - ref) < abs(g_plus - ref):
        shifts = [(-x) % 1.0 for x in shifts]
        sign = -1
    info = {"source": src, "n": n, "gamma_ref": entry["gamma"], "gamma_plus": g_plus,
            "gamma_minus": g_minus, "sign": sign,
            "margin_ref": 1.0 / ref - (n + 1), "max_speed": max(speeds)}
    return speeds, shifts, info


# ----------------------------------------------------------------------------- run (Z8)

def log_line(path, text):
    with open(path, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def worker(job):
    seed, base_v, base_s, cfg, out_dir, t_end = job
    rng = random.Random(seed)
    logp = os.path.join(out_dir, "log_seed%d.txt" % seed)
    n0 = len(base_v)
    t_start = time.time()
    m_raw = margin_float(base_v, base_s)
    pv, ps0, pg, pinfo = chain_polish(base_v, base_s, 2 * max(1, cfg.get("polish_rounds", 1)))
    m0 = 1.0 / pg - (n0 + 1)
    t_a = time.time() + cfg["frac_a"] * (t_end - time.time())
    pool = [(m0, list(pv), list(ps0))]
    log_line(logp, "START seed=%d n0=%d base_margin=%.6f polished=%.6f polish=%s cfg=%s" % (
        seed, n0, m_raw, m0, json.dumps(pinfo), json.dumps(cfg)))
    with open(os.path.join(out_dir, "base%d_polished_seed%d.json" % (n0, seed)), "w") as f:
        json.dump({"margin_float": m0, "speeds": pv, "shifts": ps0}, f)
    k = 0
    # stage A: strengthen the base
    while time.time() < t_a and pool[0][0] < cfg["strong"]:
        k += 1
        mb, bv, bs = pool[0] if rng.random() < 0.5 else rng.choice(pool)
        if rng.random() < 0.3:
            bv, bs = kick(bv, bs, 2, cfg["vmax_factor"] * n0, rng)
        info, (nv, ns, m) = strengthen_try(bv, bs, cfg, rng, t_a)
        if m > 0:
            pool.append((m, nv, ns))
            pool.sort(key=lambda z: -z[0])
            del pool[6:]
        log_line(logp, "A%d %s pool_best=%.6f t=%.0f" % (k, json.dumps(info), pool[0][0],
                                                         time.time() - t_start))
    with open(os.path.join(out_dir, "base%d_seed%d.json" % (n0, seed)), "w") as f:
        json.dump({"margin_float": pool[0][0], "speeds": pool[0][1], "shifts": pool[0][2]}, f)
    # stage B: grow to n0 + 1
    best58 = None
    found = None
    k = 0
    while time.time() < t_end and found is None:
        if any(x.startswith("found_") for x in os.listdir(out_dir)):
            log_line(logp, "STOP another worker found a cover")
            break
        k += 1
        if best58 is not None and rng.random() < cfg["p_continue"]:
            v, s = kick(best58[1], best58[2], cfg["kick"], cfg["vmax_factor"] * (n0 + 1), rng)
            how = "continue+kick"
        else:
            mb, bv, bs = pool[0] if rng.random() < 0.6 else rng.choice(pool)
            v, s, npts, cov = add_runner(bv, bs, 1.0 / (n0 + 2 + cfg["add_margin"]), cfg["M"],
                                         cfg["vmax_factor"] * (n0 + 1), rng)
            how = "add v=%d open=%d covered=%d base_margin=%.4f" % (v[-1], npts, cov, mb)
        info, cert, (bv, bs) = grow_try(v, s, cfg, rng, t_end, "seed%d try%d" % (seed, k))
        if best58 is None or info["margin_float"] > best58[0]:
            best58 = (info["margin_float"], bv, bs)
        log_line(logp, "B%d %s %s best_margin=%.6f t=%.0f" % (k, how, json.dumps(info),
                                                              best58[0], time.time() - t_start))
        if cert:
            found = cert
            with open(os.path.join(out_dir, "found_n%03d_seed%d.json" % (cert["n"], seed)),
                      "w") as f:
                json.dump(cert, f, indent=1)
            log_line(logp, "FOUND n=%d" % cert["n"])
    if best58 is not None:
        with open(os.path.join(out_dir, "best%d_seed%d.json" % (n0 + 1, seed)), "w") as f:
            json.dump({"margin_float": best58[0], "speeds": best58[1], "shifts": best58[2]}, f)
    return {"seed": seed, "base_margin_raw": m_raw, "base_margin_polished": m0,
            "pool_best": pool[0][0], "best58_margin": None if best58 is None else best58[0],
            "found": found is not None, "tries_a": None, "tries_b": k}


def run(args):
    os.makedirs(args.out_dir, exist_ok=True)
    cfg = dict(DEFAULTS)
    if args.sweeps:
        cfg["sweeps"] = args.sweeps
    v, s, info = load_base(args.base_n, args.base)
    with open(os.path.join(args.out_dir, "base_info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print("BASE", json.dumps(info), flush=True)
    t_end = time.time() + 60.0 * args.minutes
    jobs = [(args.seed + 1000 * w, v, s, cfg, args.out_dir, t_end) for w in range(args.workers)]
    if args.workers == 1:
        res = [worker(jobs[0])]
    else:
        import multiprocessing as mp
        with mp.Pool(args.workers) as p:
            res = p.map(worker, jobs)
    summary = {"version": VERSION, "base": info, "workers": res,
               "found": any(r["found"] for r in res)}
    with open(os.path.join(args.out_dir, "summary_z8.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("SUMMARY", json.dumps(summary), flush=True)
    return 0


# ----------------------------------------------------------------------------- probes

def small_cover(speeds_fixed, n, vmax, seconds, seed, M=4096, margin=0.3):
    """Anneal n runners (speeds fixed, or free up to vmax from a random start) toward a cover at
    1/(n+1). Returns (cert or None, tries, seconds)."""
    rng = random.Random(seed)
    t0 = time.time()
    tries = 0
    while time.time() - t0 < seconds:
        tries += 1
        if speeds_fixed:
            v = list(speeds_fixed)
        else:
            v = rng.sample(range(1, vmax + 1), n)
        s = [rng.random() for _ in range(n)]
        g = Grid(M, 1.0 / (n + 1 + margin), v, s)
        e, (bv, bs), _ = anneal(g, 400, 8.0, 0.2, rng, 0 if speeds_fixed else vmax, 0.1, 24,
                                t0 + seconds)
        if e == 0:
            cert = check_and_repair(bv, bs, 0 if speeds_fixed else vmax, "small")
            if cert:
                return cert, tries, time.time() - t0
    return None, tries, time.time() - t0


def probe_z7(label="Z7", budget=400):
    """Probe Z7 as run on 2026-12-02 with v1 (kept for the record). Its S2 premise was wrong:
    speeds 1..5 cannot be covered at 1/6 (see RESULTS_rules_au.md)."""
    t0 = time.time()
    out = ["REPORT %s anneal58 v%d, stdlib" % (label, VERSION)]
    st = {}
    p79 = os.path.join(HERE, "cover_n079.json")
    if os.path.isfile(p79):
        with open(p79, encoding="utf-8") as f:
            c79 = json.load(f)
        v79 = [int(a) for a, _ in c79["runners"]]
        s79 = [float(F(b)) for _, b in c79["runners"]]
        g79 = gamma_float(v79, s79)
        ok = abs(g79 - 82 / 6561) < 1e-9 and covers_float(v79, s79, 1 / 80)
        st["S1"] = "PASS" if ok else "FAIL"
        out.append("S1 cert79 gamma_float=%.12f exact 82/6561=%.12f covers_float(1/80)=%s -> %s"
                   % (g79, 82 / 6561, covers_float(v79, s79, 1 / 80), st["S1"]))
    else:
        st["S1"] = "SKIP"
        out.append("S1 cover_n079.json missing -> SKIP")
    cert, tries, sec = small_cover([1, 2, 3, 4, 5], 5, 0, 30, 5)
    st["S2"] = "PASS" if cert else "FAIL"
    out.append("S2 n=5 speeds 1..5: found=%s tries=%d sec=%.1f -> %s" % (
        cert is not None, tries, sec, st["S2"]))
    cert, tries, sec = small_cover(None, 7, 21, 60, 7)
    st["S3"] = "PASS" if cert else "FAIL"
    out.append("S3 n=7 free speeds<=21: found=%s tries=%d sec=%.1f -> %s" % (
        cert is not None, tries, sec, st["S3"]))
    out.append("elapsed=%.0f" % (time.time() - t0))
    out.append("STATUS S1=%s S2=%s S3=%s" % (st["S1"], st["S2"], st["S3"]))
    return "\n".join(out)


def _cert_lists(cert):
    return [int(a) for a, _ in cert["runners"]], [float(F(b)) for _, b in cert["runners"]]


def probe_z9(label="Z9", budget=380):
    """Gate probe Z9 (PREREG_rules_av.md): sanity of the chain LP, then the chain-polished margins
    of MV2's 79-runner certificate and of the published 57-runner certificate, then grow-to-58
    tries with the time left."""
    t0 = time.time()
    out = ["REPORT %s anneal58 v%d chain LP, stdlib" % (label, VERSION)]
    st = {}
    # S1: n = 7 cover (free speeds <= 21, seed 7), chain polish, exact chain certificate
    cert, tries, sec = small_cover(None, 7, 21, 60, 7)
    if cert:
        v, s = _cert_lists(cert)
        g0 = gamma_float(v, s)
        _, s2, g2, inf = chain_polish(v, s, rounds=8)
        c2 = chain_exact_cert(v, s2, "probe S1")
        ok = (g2 <= g0 * (1 + 1e-12) and covers_float(v, s2, g2 * (1 + 1e-9)) and c2 is not None)
        st["S1"] = "PASS" if ok else "FAIL"
        out.append("S1 n=7 speeds=%s margin %.6f -> %.6f rounds=%d stop=%s exact=%s -> %s" % (
            sorted(v), 1 / g0 - 8, 1 / g2 - 8, inf["rounds"], inf.get("stop"),
            c2 is not None, st["S1"]))
        if c2:
            out.append("S1 exact cert runners=%s" % json.dumps(c2["runners"]))
    else:
        st["S1"] = "FAIL"
        out.append("S1 no n=7 cover found -> FAIL")
    # S2: random configurations: the polish never raises gamma and its claim holds in floats
    rng = random.Random(92)
    bad = 0
    gains = []
    for _ in range(6):
        v = rng.sample(range(1, 37), 12)
        s = [rng.random() for _ in v]
        g0 = gamma_float(v, s)
        _, s2, g2, _ = chain_polish(v, s, rounds=6)
        if not (g2 <= g0 * (1 + 1e-12) and covers_float(v, s2, g2 * (1 + 1e-9))):
            bad += 1
        gains.append(round(g0 / g2, 4))
    st["S2"] = "PASS" if bad == 0 else "FAIL"
    out.append("S2 random n=12: bad=%d gamma0/gamma=%s -> %s" % (bad, gains, st["S2"]))
    # P79: MV2's 79-runner certificate
    p79 = os.path.join(HERE, "cover_n079.json")
    if os.path.isfile(p79):
        with open(p79, encoding="utf-8") as f:
            v, s = _cert_lists(json.load(f))
        ta = time.time()
        _, s2, g2, inf = chain_polish(v, s, rounds=10, deadline=t0 + 0.35 * budget)
        c2 = chain_exact_cert(v, s2, "probe P79")
        st["P79"] = "PASS" if c2 is not None else "FAIL"
        out.append("P79 margin %.6f -> %.6f gamma=%.12f rounds=%d stop=%s chain_len=%s edges=%s "
                   "exact=%s sec=%.0f -> %s" % (
                       1 / (82 / 6561) - 80, 1 / g2 - 80, g2, inf["rounds"], inf.get("stop"),
                       inf.get("chain_len"), inf.get("edges"), c2 is not None, time.time() - ta,
                       st["P79"]))
    else:
        st["P79"] = "SKIP"
        out.append("P79 cover_n079.json missing -> SKIP")
    # N1: the published 57-runner certificate (network)
    base = None
    try:
        v57, s57, info = load_base(57, None, timeout=15)
        ta = time.time()
        m_raw = margin_float(v57, s57)
        _, p57, g57, inf = chain_polish(v57, s57, rounds=10, deadline=t0 + 0.62 * budget)
        c57 = chain_exact_cert(v57, p57, "probe N1")
        st["N1"] = "PASS" if c57 is not None else "FAIL"
        out.append("N1 n57 margin %.6f -> %.6f rounds=%d stop=%s chain_len=%s edges=%s "
                   "exact=%s sec=%.0f -> %s" % (m_raw, 1 / g57 - 58, inf["rounds"], inf.get("stop"),
                                                inf.get("chain_len"), inf.get("edges"),
                                                c57 is not None, time.time() - ta, st["N1"]))
        base = (v57, p57)
    except Exception as exc:
        st["N1"] = "SKIP"
        out.append("N1 n57 failed (%s: %s) -> SKIP" % (type(exc).__name__, str(exc)[:120]))
    # N2: grow to 58 from the polished 57 with the time left (M = 2^15)
    found = None
    if base:
        cfg = dict(DEFAULTS)
        cfg.update({"M": 2 ** 15, "M_max": 2 ** 17, "sweeps": 120, "T0": 4.0, "polish_rounds": 4})
        rng = random.Random(58)
        k = 0
        best = None
        while found is None:
            left = budget - (time.time() - t0)
            if left < 60:
                break
            k += 1
            v, s, npts, cov = add_runner(base[0], base[1], 1.0 / 59.15, cfg["M"], 232, rng)
            info, cert, (bv, bs) = grow_try(v, s, cfg, rng, time.time() + left - 45, "probe N2")
            best = info["margin_float"] if best is None else max(best, info["margin_float"])
            out.append("N2 try%d add v=%d open=%d covered=%d %s" % (k, v[-1], npts, cov,
                                                                   json.dumps(info)))
            if cert:
                found = cert
                out.append("N2 FOUND n=58 cert=%s" % json.dumps(cert))
        out.append("N2 tries=%d best58_margin=%s found=%s" % (k, best, found is not None))
    out.append("elapsed=%.0f" % (time.time() - t0))
    out.append("STATUS S1=%s S2=%s P79=%s N1=%s N2=%s" % (
        st["S1"], st["S2"], st["P79"], st["N1"], "FOUND" if found else "NONE"))
    return "\n".join(out)


def probe_z10(label="Z10", budget=380):
    """Gate probe Z10 (PREREG_rules_aw.md). The publish ledger keeps only the TAIL of a report
    (Z9 lost its head), so this report is short and every key number is repeated in the STATUS
    line, which comes last. S1: ratchet sanity on random 12-runner configurations. S2: the exact
    margin test on MV2's 79-runner certificate (gamma = 82/6561 exactly). P79: chain-polished
    margin of the 79 with an exact lower bound. N1: chain-polished margin of the published 57.
    R1: the ratchet on the polished 57 with the time left, its exact margin bound, and the
    ratcheted base itself (BASE57 line, shifts as numerators over 10^8)."""
    t0 = time.time()
    out = ["REPORT %s anneal58 v%d ratchet, stdlib" % (label, VERSION)]
    st = {"S1": "SKIP", "S2": "SKIP", "P79": "SKIP", "N1": "SKIP", "R1": "SKIP"}
    key = {"p79": "-", "e79": "-", "n1raw": "-", "n1pol": "-", "r1": "-", "e57": "-",
           "steps": "-", "spd": "-"}
    # S1: ratchet sanity
    rng = random.Random(10)
    bad = 0
    gains = []
    for _ in range(3):
        v = rng.sample(range(1, 37), 12)
        s = [rng.random() for _ in v]
        g0 = gamma_float(v, s)
        v2, s2, g2, inf = ratchet(v, s, 36, time.time() + 4.0)
        ok = (g2 <= g0 * (1 + 1e-12) and len(set(v2)) == 12 and min(v2) >= 1 and max(v2) <= 36
              and covers_float(v2, s2, g2 * (1 + 1e-9))
              and abs(gamma_float(v2, s2) - g2) < 1e-12)
        bad += 0 if ok else 1
        gains.append("%d:%.3f" % (inf["steps"], g0 / g2))
    st["S1"] = "PASS" if bad == 0 else "FAIL"
    out.append("S1 n=12 ratchet bad=%d steps:gain=%s -> %s" % (bad, ",".join(gains), st["S1"]))
    # S2 and P79: MV2's 79-runner certificate
    p79 = os.path.join(HERE, "cover_n079.json")
    if os.path.isfile(p79):
        with open(p79, encoding="utf-8") as f:
            c79 = json.load(f)
        v79 = [int(a) for a, _ in c79["runners"]]
        sf79 = [F(b) for _, b in c79["runners"]]
        a = margin_ok(v79, sf79, 0.012)
        b = margin_ok(v79, sf79, 0.0123)
        st["S2"] = "PASS" if (a and not b) else "FAIL"
        out.append("S2 cert79 exact covers at 1/80.012=%s at 1/80.0123=%s -> %s" % (a, b, st["S2"]))
        ta = time.time()
        _, p79s, g79, inf = chain_polish(v79, [float(x) for x in sf79], rounds=10,
                                         deadline=ta + 45)
        m79 = 1.0 / g79 - 80
        e79, _ = exact_margin(v79, p79s, m79)
        st["P79"] = "PASS" if e79 is not None else "FAIL"
        key["p79"] = "%.4f" % m79
        key["e79"] = str(e79)
        out.append("P79 margin 0.012195 -> %.6f exact>=%s rounds=%d stop=%s sec=%.0f -> %s" % (
            m79, e79, inf["rounds"], inf.get("stop"), time.time() - ta, st["P79"]))
    # N1 and R1: the published 57-runner certificate (network)
    try:
        v57, s57, info = load_base(57, None, timeout=15)
    except Exception as exc:
        v57 = None
        out.append("N1 load failed (%s: %s) -> SKIP" % (type(exc).__name__, str(exc)[:80]))
    if v57 is not None:
        ta = time.time()
        m_raw = margin_float(v57, s57)
        _, p57, g57, inf = chain_polish(v57, s57, rounds=10, deadline=ta + 45)
        m_pol = 1.0 / g57 - 58
        st["N1"] = "PASS" if m_pol >= m_raw - 1e-9 else "FAIL"
        key["n1raw"] = "%.4f" % m_raw
        key["n1pol"] = "%.4f" % m_pol
        out.append("N1 n57 sign=%s margin %.6f -> %.6f rounds=%d stop=%s sec=%.0f -> %s" % (
            info.get("sign"), m_raw, m_pol, inf["rounds"], inf.get("stop"), time.time() - ta,
            st["N1"]))
        ta = time.time()
        rv, rs, rg, rinf = ratchet(v57, p57, 4 * 57, t0 + budget - 30)
        m_r = 1.0 / rg - 58
        e57, sf = exact_margin(rv, rs, m_r)
        ok = (rg <= g57 * (1 + 1e-12) and len(set(rv)) == 57 and max(rv) <= 228
              and e57 is not None)
        st["R1"] = "PASS" if ok else "FAIL"
        key["r1"] = "%.4f" % m_r
        key["e57"] = str(e57)
        key["steps"] = "%d/%d" % (rinf["steps"], rinf["tries"])
        key["spd"] = str(rinf["speed_changes"])
        new = sorted(set(rv) - set(v57))
        out.append("R1 ratchet steps=%d tries=%d stall=%s speed_changes=%d new_speeds=%s "
                   "last=%s sec=%.0f" % (rinf["steps"], rinf["tries"], rinf["stall"],
                                         rinf["speed_changes"], new, json.dumps(rinf["last"]),
                                         time.time() - ta))
        if e57 is not None and m_r > m_pol + 1e-6:
            pairs = ["%d:%d" % (w, x.numerator * (10 ** 8 // x.denominator))
                     for w, x in zip(rv, sf)]
            out.append("BASE57 den=10^8 exact_margin>=%s %s" % (e57, ";".join(pairs)))
    out.append("elapsed=%.0f" % (time.time() - t0))
    out.append("STATUS S1=%s S2=%s P79=%s N1=%s R1=%s | m79 0.0122->%s exact>=%s | m57 %s->%s "
               "ratchet->%s exact>=%s steps=%s speed_changes=%s" % (
                   st["S1"], st["S2"], st["P79"], st["N1"], st["R1"], key["p79"], key["e79"],
                   key["n1raw"], key["n1pol"], key["r1"], key["e57"], key["steps"], key["spd"]))
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    pr = sub.add_parser("probe")
    pr.add_argument("--budget", type=int, default=380)
    pr.add_argument("--which", default="z10")
    rn = sub.add_parser("run")
    rn.add_argument("--out-dir", required=True)
    rn.add_argument("--minutes", type=float, default=60)
    rn.add_argument("--workers", type=int, default=1)
    rn.add_argument("--seed", type=int, default=58)
    rn.add_argument("--base-n", type=int, default=57)
    rn.add_argument("--base", default=None)
    rn.add_argument("--sweeps", type=int, default=0)
    a = ap.parse_args(argv[1:])
    if a.cmd == "probe":
        if a.which == "z10":
            print(probe_z10(budget=a.budget))
        elif a.which == "z9":
            print(probe_z9(budget=a.budget))
        else:
            print(probe_z7(budget=a.budget))
        return 0
    if a.cmd == "run":
        return run(a)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
