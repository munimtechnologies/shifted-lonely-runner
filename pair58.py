# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""pair58: the pair move for route 20 (toward a 58-runner counterexample to the shifted Lonely
Runner Conjecture; PREREG_rules_ax.md, gate probe Z11). Standard library only; builds on
anneal58.py v3 (the ratchet) and verify_cover.py (exact checks).

Why. F1Justin (github.com/1337isnot1337/solved-conjectures, issue 110) shows that a 58-runner cover
at radius 1/59 keeps at most 50 of the 57 speed-and-phase pairs of the published 57, and
RESULTS_rules_ar/as show that the covers we hold are locked against moves of one runner: after the
chain LP has equalised the tight points, several tiny gaps open at once just below gamma, and no
single runner can close them all. The pair move removes TWO runners and asks for two new (speed,
shift) choices that together cover everything left open.

The move. At radius R (just below the current gamma), remove runners i and j; the rest leaves
closed gaps G (float_gaps). A gap may be split between the two new runners: runner 1 (speed w1,
shift s1) covers part of G, and every piece of the residual G minus runner 1's arcs must lie inside
one arc of runner 2, which is an exact intersection of shift arcs (anneal58.feasible_shifts). For
runner 1 we try its two old speeds and k1 unused speeds (all of them when k1 is None), at sampled
shifts: for each of the longest anchor_gaps gaps, the shift whose arc starts just left of the gap
(covers as much of it as one arc can, from the left), the one whose arc ends just right of it, and
the one centred on it. For runner 2 every legal speed is tried exactly. So the move is a SAMPLED
search over runner 1's shift and an exact one over runner 2's; it is not exhaustive. Every accepted
move is re-checked on the whole circle (covers_float at R), then chain-polished, and kept only if
gamma falls. Speeds stay distinct and within 1..vmax.

Which pairs. The tiny gaps at R are bounded by arc ends of the "critical" runners (their distance
to the origin at a gap end is exactly R). Pairs inside the critical set come first, then a critical
runner with any other runner, up to max_pairs.

Ratchet2. Alternate: the single-runner ratchet of anneal58 v3 to its stall, then one pair step (eps
3e-3, 1e-3, 1e-4, 1e-5 of gamma, largest first), then single steps again, until no pair step works
or time runs out.
"""
import argparse
import json
import math
import os
import random
import sys
import time

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import anneal58 as A  # noqa: E402  (v3: ratchet, chain LP, exact margins)

PAIR_EPS = (3e-3, 1e-3, 1e-4, 1e-5)


# ----------------------------------------------------------------------------- geometry

def arcs_hitting(w, s, R, g0, g1):
    """The open arcs (a, b) in t of runner (w, s) at radius R that meet [g0, g1]: the integers m
    with w t + s in (m - R, m + R) for some t in [g0, g1]."""
    lo = w * g0 + s - R
    hi = w * g1 + s + R
    out = []
    m = math.floor(lo) + 1
    while m < hi:
        out.append(((m - R - s) / w, (m + R - s) / w))
        m += 1
    return out


def residual(gaps, w, s, R):
    """The closed pieces of the gaps that runner (w, s) does not cover at radius R."""
    out = []
    for g0, g1 in gaps:
        pieces = [(g0, g1)]
        for a, b in arcs_hitting(w, s, R, g0, g1):
            new = []
            for p0, p1 in pieces:
                if b <= p0 or a >= p1:
                    new.append((p0, p1))
                    continue
                if a > p0:
                    new.append((p0, a))
                if b < p1:
                    new.append((b, p1))
            pieces = new
        out.extend(pieces)
    return out


def critical_runners(v, s, R, tol=1e-10):
    """Runners whose distance to the origin is R (within tol) at an end of a gap left at radius R.
    Returns (sorted runner indices, gaps)."""
    gaps = A.float_gaps(v, s, R)
    crit = set()
    for g0, g1 in gaps:
        for t in (g0, g1):
            for i, (vi, si) in enumerate(zip(v, s)):
                if abs(A.dist(vi * t + si) - R) <= tol:
                    crit.add(i)
    return sorted(crit), gaps


def make_pairs(crit, n, max_pairs):
    """Pairs (i, j), i < j: both critical first, then one critical and one not; at most max_pairs."""
    cs = sorted(set(crit))
    out = []
    for a in range(len(cs)):
        for b in range(a + 1, len(cs)):
            out.append((cs[a], cs[b]))
    cset = set(cs)
    for i in cs:
        for j in range(n):
            if j not in cset:
                out.append((min(i, j), max(i, j)))
    return out[:max_pairs]


# ----------------------------------------------------------------------------- the pair move

def pair_repair(v, s, R, vmax, pairs, rng, k1=24, anchor_gaps=16, deadline=None):
    """The pair move at radius R (see the module notes). For the first pair in `pairs` that
    admits a move, the move with the widest shift piece for runner 2 among those tried.
    Returns (i, j, w1, s1, w2, s2, slack, tested) or None; tested counts the runner-1 shifts tried.
    A returned move covers the circle at R in floats (checked here)."""
    v = list(v)
    s = [x % 1.0 for x in s]
    n = len(v)
    used = set(v)
    free = [w for w in range(1, vmax + 1) if w not in used]
    tested = 0
    for i, j in pairs:
        if deadline is not None and time.time() > deadline:
            return None
        rest_v = [x for k, x in enumerate(v) if k != i and k != j]
        rest_s = [x for k, x in enumerate(s) if k != i and k != j]
        gaps = A.float_gaps(rest_v, rest_s, R)
        own = [v[i], v[j]]
        if not gaps:
            return (i, j, v[i], s[i], v[j], s[j], 1.0, tested)
        pool = own + free
        if k1 is None:
            w1s = own + free
        else:
            w1s = own + rng.sample(free, min(k1, len(free)))
        anchors = sorted(gaps, key=lambda g: g[0] - g[1])[:anchor_gaps]
        best = None
        for w1 in w1s:
            if deadline is not None and time.time() > deadline:
                break
            d = 1e-4 * R / w1
            seen = set()
            for g0, g1 in anchors:
                for s1 in ((-R - w1 * (g0 - d)) % 1.0, (R - w1 * (g1 + d)) % 1.0,
                           (-w1 * (g0 + g1) / 2.0) % 1.0):
                    key = round(s1, 12)
                    if key in seen:
                        continue
                    seen.add(key)
                    tested += 1
                    res = residual(gaps, w1, s1, R)
                    if not res:
                        other = v[j] if w1 == v[i] else v[i]
                        oth_s = s[j] if w1 == v[i] else s[i]
                        if best is None or 1.0 > best[6]:
                            best = (i, j, w1, s1, other, oth_s, 1.0)
                        continue
                    res.sort(key=lambda p: p[0] - p[1])
                    lmax = res[0][1] - res[0][0]
                    cap = 2.0 * R / lmax if lmax > 0 else float("inf")
                    for w2 in pool:
                        if w2 == w1 or w2 >= cap:
                            continue
                        pieces = A.feasible_shifts(w2, res, R)
                        if pieces:
                            p0, p1 = max(pieces, key=lambda p: p[1] - p[0])
                            if best is None or p1 - p0 > best[6]:
                                best = (i, j, w1, s1, w2, ((p0 + p1) / 2.0) % 1.0, p1 - p0)
        if best is not None:
            bi, bj, w1, s1, w2, s2, slack = best
            v2 = list(v)
            s2l = list(s)
            v2[bi], s2l[bi], v2[bj], s2l[bj] = w1, s1, w2, s2
            if len(set(v2)) == n and A.covers_float(v2, s2l, R):
                return (bi, bj, w1, s1, w2, s2, slack, tested)
    return None


def ratchet2(v, s, vmax, deadline, eps_list=A.RATCHET_EPS, pair_eps=PAIR_EPS, polish_rounds=3,
             max_pairs=60, k1=24, anchor_gaps=16, pair_seconds=60.0, seed=0):
    """Single-runner ratchet to its stall, then one pair step, repeated. Never raises gamma;
    speeds stay distinct and within 1..vmax. Returns (speeds, shifts, gamma, info)."""
    rng = random.Random(seed)
    v = list(v)
    s = [x % 1.0 for x in s]
    g = A.gamma_float(v, s)
    single = 0
    pair = 0
    tries = 0
    pair_calls = 0
    tested = 0
    speed_changes = 0
    last = []
    stall = False
    while time.time() < deadline:
        v1, s1, g1, inf = A.ratchet(v, s, vmax, deadline, eps_list, polish_rounds)
        tries += inf["tries"]
        if inf["steps"] and g1 < g:
            single += inf["steps"]
            speed_changes += inf["speed_changes"]
            v, s, g = v1, s1, g1
        if time.time() >= deadline:
            break
        ok = False
        for eps in pair_eps:
            if time.time() >= deadline:
                break
            R = g * (1.0 - eps)
            crit, _ = critical_runners(v, s, R)
            pairs = make_pairs(crit, len(v), max_pairs)
            pair_calls += 1
            rep = pair_repair(v, s, R, vmax, pairs, rng, k1, anchor_gaps,
                              min(deadline, time.time() + pair_seconds))
            if rep is None:
                continue
            i, j, w1, sa, w2, sb, slack, tt = rep
            tested += tt
            v2 = list(v)
            s2 = list(s)
            v2[i], s2[i], v2[j], s2[j] = w1, sa, w2, sb
            v3, s3, g3, _ = A.chain_polish(v2, s2, rounds=polish_rounds, deadline=deadline)
            if g3 < g * (1.0 - 1e-12):
                pair += 1
                old = (v[i], v[j])
                speed_changes += (w1 not in old) + (w2 not in old)
                last.append([eps, v[i], v[j], w1, w2, len(crit)])
                v, s, g = v3, s3, g3
                ok = True
                break
        if not ok:
            stall = time.time() < deadline
            break
    info = {"single_steps": single, "pair_steps": pair, "tries": tries, "pair_calls": pair_calls,
            "tested": tested, "speed_changes": speed_changes, "stall": stall, "last": last[-3:]}
    return v, s, g, info


# ----------------------------------------------------------------------------- probe Z11

def split_case():
    """Speeds 1, 2, 3 at radius 0.32 with runner 1 fixed at shift 0: the gap [0.32, 0.68] is
    longer than one arc of any free speed (2, 3, 4), so only a SPLIT between two new runners
    covers it. Returns pair_repair's answer."""
    return pair_repair([1, 2, 3], [0.0, 0.5, 0.5], 0.32, 4, [(1, 2)], random.Random(1), k1=None)


def impossible_case():
    """Radius 0.1: the gap [0.1, 0.9] has length 0.8, but two runners cover at most 0.4 of the
    circle. Must be None."""
    return pair_repair([1, 2, 3], [0.0, 0.5, 0.5], 0.1, 4, [(1, 2)], random.Random(1), k1=None)


def probe_z11(label="Z11", budget=370):
    """Gate probe Z11 (PREREG_rules_ax.md). Short report; the STATUS line comes last and repeats
    every number the predictions use."""
    t0 = time.time()
    out = ["REPORT %s pair58 v%d on anneal58 v%d, stdlib" % (label, VERSION, A.VERSION)]
    st = {"S1": "SKIP", "S2": "SKIP", "N1": "SKIP", "R1": "SKIP", "R2": "SKIP"}
    key = {"raw": "-", "pol": "-", "r1": "-", "r1s": "-", "r2": "-", "ps": "-", "ss": "-",
           "pc": "-", "sc": "-", "e57": "-", "stall": "-"}
    # S1: the split case is found and covers; the impossible case is refused
    a = split_case()
    ok_a = a is not None and A.covers_float([1, a[2], a[4]], [0.0, a[3], a[5]], 0.32)
    b = impossible_case()
    st["S1"] = "PASS" if (ok_a and b is None) else "FAIL"
    out.append("S1 split=%s impossible=%s -> %s" % (
        None if a is None else [a[2], a[4], round(a[6], 4)], b, st["S1"]))
    # S2: ratchet2 sanity on random 12-runner configurations
    rng = random.Random(11)
    bad = 0
    ps = 0
    for _ in range(3):
        v = rng.sample(range(1, 37), 12)
        s = [rng.random() for _ in v]
        g0 = A.gamma_float(v, s)
        v2, s2, g2, inf = ratchet2(v, s, 36, time.time() + 5.0, pair_seconds=2.0, max_pairs=20)
        ok = (g2 <= g0 * (1 + 1e-12) and len(set(v2)) == 12 and min(v2) >= 1 and max(v2) <= 36
              and A.covers_float(v2, s2, g2 * (1 + 1e-9))
              and abs(A.gamma_float(v2, s2) - g2) < 1e-12)
        bad += 0 if ok else 1
        ps += inf["pair_steps"]
    st["S2"] = "PASS" if bad == 0 else "FAIL"
    out.append("S2 n=12 ratchet2 bad=%d pair_steps=%d -> %s" % (bad, ps, st["S2"]))
    # N1: the published 57 (network), chain-polished
    try:
        v57, s57, info = A.load_base(57, None, timeout=15)
    except Exception as exc:
        v57 = None
        out.append("N1 load failed (%s: %s) -> SKIP" % (type(exc).__name__, str(exc)[:80]))
    if v57 is not None:
        ta = time.time()
        m_raw = A.margin_float(v57, s57)
        _, p57, g57, pinf = A.chain_polish(v57, s57, rounds=10, deadline=ta + 40)
        m_pol = 1.0 / g57 - 58
        st["N1"] = "PASS" if m_pol >= m_raw - 1e-9 else "FAIL"
        key["raw"] = "%.4f" % m_raw
        key["pol"] = "%.4f" % m_pol
        out.append("N1 n57 margin %.6f -> %.6f sec=%.0f -> %s" % (m_raw, m_pol, time.time() - ta,
                                                                 st["N1"]))
        # R1: the single-runner ratchet, at most 70 s
        ta = time.time()
        rv, rs, rg, rinf = A.ratchet(v57, p57, 228, ta + 70)
        m1 = 1.0 / rg - 58
        st["R1"] = "PASS" if (rg <= g57 * (1 + 1e-12) and len(set(rv)) == 57) else "FAIL"
        key["r1"] = "%.4f" % m1
        key["r1s"] = "%d/%d%s" % (rinf["steps"], rinf["tries"], "stall" if rinf["stall"] else "")
        out.append("R1 single steps=%d tries=%d stall=%s speed_changes=%d sec=%.0f -> %s" % (
            rinf["steps"], rinf["tries"], rinf["stall"], rinf["speed_changes"], time.time() - ta,
            st["R1"]))
        # R2: ratchet2 (pair moves) with the time left, keeping 35 s for the exact check
        ta = time.time()
        qv, qs, qg, qinf = ratchet2(rv, rs, 228, t0 + budget - 35, pair_seconds=60.0,
                                    max_pairs=60, seed=57)
        m2 = 1.0 / qg - 58
        e57, sf = A.exact_margin(qv, qs, m2)
        ok = (qg <= rg * (1 + 1e-12) and len(set(qv)) == 57 and max(qv) <= 228
              and e57 is not None)
        st["R2"] = "PASS" if ok else "FAIL"
        key.update({"r2": "%.4f" % m2, "ps": str(qinf["pair_steps"]),
                    "ss": str(qinf["single_steps"]), "pc": str(qinf["pair_calls"]),
                    "sc": str(qinf["speed_changes"]), "e57": str(e57), "stall": str(qinf["stall"])})
        out.append("R2 pair_steps=%d single_steps=%d pair_calls=%d tested=%d speed_changes=%d "
                   "stall=%s last=%s sec=%.0f -> %s" % (
                       qinf["pair_steps"], qinf["single_steps"], qinf["pair_calls"],
                       qinf["tested"], qinf["speed_changes"], qinf["stall"],
                       json.dumps(qinf["last"]), time.time() - ta, st["R2"]))
        if e57 is not None and m2 > m_pol + 1e-6:
            pairs = ["%d:%d" % (w, x.numerator * (10 ** 8 // x.denominator))
                     for w, x in zip(qv, sf)]
            out.append("BASE57 den=10^8 exact_margin>=%s %s" % (e57, ";".join(pairs)))
    out.append("elapsed=%.0f" % (time.time() - t0))
    out.append("STATUS S1=%s S2=%s N1=%s R1=%s R2=%s | m57 %s->%s | single->%s (%s) | "
               "pair->%s exact>=%s pair_steps=%s single_steps=%s pair_calls=%s speed_changes=%s "
               "stall=%s" % (st["S1"], st["S2"], st["N1"], st["R1"], st["R2"], key["raw"],
                             key["pol"], key["r1"], key["r1s"], key["r2"], key["e57"], key["ps"],
                             key["ss"], key["pc"], key["sc"], key["stall"]))
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    pr = sub.add_parser("probe")
    pr.add_argument("--budget", type=int, default=370)
    a = ap.parse_args(argv[1:])
    if a.cmd == "probe":
        print(probe_z11(budget=a.budget))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
