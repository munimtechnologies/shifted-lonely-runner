# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Gate probe Z5 (pre-registered in PREREG_rules_as.md). Exact, standard library only.

Part D: route d2a1 (delete two runners, add one; probe_z4_lib.pair_scan, unchanged) on the
63-runner cover cover_n063_simple.json at radius 1/63, i.e. toward n = 62, an open size.

Part E: route d1a2 (delete one runner, add two) on the 79-runner certificate at radius 1/81
(toward n = 80) and on the 63-runner cover at radius 1/65 (toward n = 64), both open sizes.

cover2(comps, v1, v2, R) decides exactly whether two runners of speeds v1, v2 (shifts free) can
cover a finite set of closed components with open arcs of radius R < 3/16:
  * s1 is swept over the cells between breakpoints (where an arc end of runner v1 meets a
    component end); inside a cell the pieces left uncovered by v1 have a fixed combinatorial type,
    and each piece [x, y] needs s2 in the open arc (-R - v2 x, R - v2 y) (mod 1);
  * every arc end is c (fixed) or an arc end of runner v1, so every bound is constant or has
    slope sigma = v2 / v1 in s1; after lifting the arcs to the real line (nearest lift at the
    sub-cell midpoint, valid while sigma * width <= 1/8 and 2R + 1/16 < 1/2) the condition
    max(lo) < min(hi) reduces to four linear inequalities in s1;
  * the feasible set of (s1, s2) is open, so testing open cells only loses nothing.
A found pair of shifts is re-checked by the independent exact sweep z2.covers.

d1a2 first applies an exact necessary filter that does not depend on the deleted runner: the
isolated points of the uncovered set U of ALL runners must each lie in an arc of one of the two
added runners (U grows when a runner is deleted). Then cover2 on U itself (again necessary), then
cover2 on U_u for each deletion u, with the added speeds outside the kept speeds.
"""
import math
import time
import traceback
from fractions import Fraction as F

import probe_z2_lib as z2
import probe_z4_lib as z4

# cover_n063_simple.json (MV2's own 63-runner cover, CC BY 4.0): the even speeds 2..128 without
# 8, 32 and 96, plus 3 and 9; shifts as listed, all others 0.
_S63 = {12: "33/65", 24: "33/65", 48: "33/65", 16: "127/130", 64: "64/65", 128: "1/65",
        3: "3/4", 9: "3/4"}
CERT63S = sorted([(v, _S63.get(v, "0")) for v in range(2, 129, 2) if v not in (8, 32, 96)] +
                 [(3, "3/4"), (9, "3/4")])


# ------------------------------------------------------------------ exact two-runner cover

def _pieces(c, d, v1, v2, R, m):
    """Pieces of [c, d] left uncovered by runner (v1, m), as affine forms of the s2-arc ends:
    (lo_const, lo_sloped, hi_const, hi_sloped); value = const + (sigma * s1 if sloped)."""
    out = []
    k0 = math.floor(v1 * c + m - R)
    k1 = math.ceil(v1 * d + m + R)
    x = c
    xk = None  # None: x is the fixed end c; else x is the right end of arc xk
    for k in range(k0, k1 + 1):
        a = (k - m - R) / v1
        b = (k - m + R) / v1
        if b <= x:
            continue
        if a >= d:
            break
        if a >= x:
            out.append(_form(x, xk, k, None, v1, v2, R))
        if b >= d:
            x = None
            break
        x = b
        xk = k
    if x is not None:
        out.append(_form(x, xk, None, d, v1, v2, R))
    return out


def _form(x, xk, yk, d, v1, v2, R):
    if xk is None:
        lo = (-R - v2 * x, False)
    else:
        lo = (-R - v2 * (xk + R) / v1, True)
    if yk is None:
        hi = (R - v2 * d, False)
    else:
        hi = (R - v2 * (yk - R) / v1, True)
    return lo[0], lo[1], hi[0], hi[1]


def _cell(comps, v1, v2, R, sig, al, be):
    m = (al + be) / 2
    ref = None
    A0 = A1 = B0 = B1 = None
    lb, ub = al, be
    for c, d in comps:
        for lC, lS, hC, hS in _pieces(c, d, v1, v2, R, m):
            lo_m = lC + (sig * m if lS else 0)
            if ref is None:
                ref = lo_m
                sh = 0
            else:
                sh = math.floor(ref - lo_m + F(1, 2))
            lC += sh
            hC += sh
            if lS:
                A1 = lC if A1 is None else max(A1, lC)
            else:
                A0 = lC if A0 is None else max(A0, lC)
            if hS:
                B1 = hC if B1 is None else min(B1, hC)
            else:
                B0 = hC if B0 is None else min(B0, hC)
            if A0 is not None and B0 is not None and not A0 < B0:
                return None
            if A1 is not None and B1 is not None and not A1 < B1:
                return None
            if A0 is not None and B1 is not None:
                lb = max(lb, (A0 - B1) / sig)
            if A1 is not None and B0 is not None:
                ub = min(ub, (B0 - A1) / sig)
            if not lb < ub:
                return None
    s1 = (lb + ub) / 2
    if ref is None:
        return s1 % 1, F(0)
    los = [x for x in (A0, None if A1 is None else A1 + sig * s1) if x is not None]
    his = [x for x in (B0, None if B1 is None else B1 + sig * s1) if x is not None]
    return s1 % 1, ((max(los) + min(his)) / 2) % 1


def cover2(comps, v1, v2, R, deadline=None):
    """Exact: (True, (s1, s2)) if runners (v1, s1), (v2, s2) cover every component with open arcs
    of radius R; (False, None) if no shifts do; (None, None) if the deadline passed."""
    R = F(R)
    if not comps:
        return True, (F(0), F(0))
    sig = F(v2, v1)
    bps = set()
    for c, d in comps:
        for e in (c, d):
            bps.add((R - v1 * e) % 1)
            bps.add((-R - v1 * e) % 1)
    B = sorted(bps)
    cells = [(B[i], B[i + 1]) for i in range(len(B) - 1)] + [(B[-1], B[0] + 1)]
    for al, be in cells:
        if deadline is not None and time.time() > deadline:
            return None, None
        w = be - al
        nsub = max(1, math.ceil(8 * sig * w))
        for t in range(nsub):
            r = _cell(comps, v1, v2, R, sig, al + w * t / nsub, al + w * (t + 1) / nsub)
            if r is not None:
                return True, r
    return False, None


# ------------------------------------------------------------------ delete one, add two

def point_windows(points, R, vmax):
    """For each speed v: the maximal sets (bitmasks over points) one runner of speed v can cover
    with an open arc of radius R, and the largest size. Exact integer arithmetic."""
    n = len(points)
    q = 1
    for p in points:
        q = q * p.denominator // math.gcd(q, p.denominator)
    M = q * R.denominator // math.gcd(q, R.denominator)
    T = 2 * R.numerator * (M // R.denominator)
    num = [(p.numerator * (M // p.denominator)) % M for p in points]
    wins, maxpop = {}, {}
    for v in range(1, vmax + 1):
        ph = [(-v * a) % M for a in num]
        order = sorted(range(n), key=ph.__getitem__)
        masks = set()
        for ii in range(n):
            i = order[ii]
            mk = 0
            for jj in range(n):
                j = order[(ii + jj) % n]
                if (ph[j] - ph[i]) % M < T:
                    mk |= 1 << j
                else:
                    break
            masks.add(mk)
        wins[v] = masks
        maxpop[v] = max(bin(x).count("1") for x in masks)
    return wins, maxpop, q


def d1a2(runners, R, vcap, deadline=None, max_found=3, pair_cap=5000):
    """Exact decision of 'delete one runner, add two runners of speeds <= vcap (any shifts)' at
    radius R. Returns a dict; found lists verified covers."""
    R = F(R)
    speeds = [v for v, _ in runners]
    S = set(speeds)
    full = z2.order_comps(z2.uncovered(runners, R))
    pts = [c for c, d in full if c == d]
    res = {"comps": len(full), "points": len(pts), "pairs": 0, "pt_pass": 0, "full_pass": 0,
           "checked": 0, "found": [], "complete": True, "q": None, "top": [], "lat": None,
           "cands": [], "pruned": 0}
    pairs =[(a, b) for a in range(1, vcap + 1) for b in range(a + 1, vcap + 1)
             if (a in S) + (b in S) <= 1]
    res["pairs"] = len(pairs)
    if pts:
        wins, maxpop, q = point_windows(pts, R, vcap)
        res["q"] = q
        res["top"] = sorted(((maxpop[v], v) for v in maxpop), reverse=True)[:6]
        res["lat"] = sum(1 for p in pts if (162 * p).denominator == 1)
        FULL = (1 << len(pts)) - 1
        surv = []
        for a, b in pairs:
            if maxpop[a] + maxpop[b] < len(pts):
                continue
            ok = False
            for w1 in wins[a]:
                need = FULL & ~w1
                for w2 in wins[b]:
                    if need & ~w2 == 0:
                        ok = True
                        break
                if ok:
                    break
            if ok:
                surv.append((a, b))
    else:
        surv = list(pairs)
    res["pt_pass"] = len(surv)
    if len(surv) > pair_cap:
        res["complete"] = False
        res["note"] = "point filter left %d pairs > cap %d" % (len(surv), pair_cap)
        return res
    surv2 = []
    for a, b in surv:
        st, _ = cover2(full, a, b, R, deadline)
        if st is None:
            res["complete"] = False
            res["note"] = "deadline in stage 2"
            return res
        if st:
            surv2.append((a, b))
    res["full_pass"] = len(surv2)
    res["cands"] = surv2[:12]
    for u in speeds:
        allowed = [(a, b) for a, b in surv2 if (a not in S or a == u) and (b not in S or b == u)]
        if not allowed:
            continue
        rest = [(v, s) for v, s in runners if v != u]
        cu = z2.order_comps(z2.uncovered(rest, R))
        lmax = max([d - c for c, d in cu], default=F(0))
        for a, b in allowed:
            # exact measure bound: inside a closed interval of length L a runner of speed v
            # covers at most 2RL + 4R/v, so two runners need L (1 - 4R) <= 4R (1/a + 1/b)
            if lmax * (1 - 4 * R) > 4 * R * (F(1, a) + F(1, b)):
                res["pruned"] = res.get("pruned", 0) + 1
                continue
            res["checked"] += 1
            st, wit = cover2(cu, a, b, R, deadline)
            if st is None:
                res["complete"] = False
                res["note"] = "deadline in stage 3"
                return res
            if st:
                s1, s2 = wit
                res["found"].append({"del": u, "v1": a, "s1": s1, "v2": b, "s2": s2,
                                     "cover": z2.covers(rest + [(a, s1), (b, s2)], R)})
                if len(res["found"]) >= max_found:
                    return res
    return res


# ------------------------------------------------------------------ sanity tiers

# Speeds 1..6 at shift 0 cover at any radius above 1/7. Speeds 1..4 alone do not.
TOY_Q = ([(1, F(0)), (2, F(0)), (3, F(0)), (4, F(0)), (7, F(1, 3))], F(1, 7) + F(1, 1000))


def sanity_cover2(seed=3, toys=8, grid=24, pairs_per_toy=8):
    """S6: cover2 against brute force on a grid of shift pairs. A grid cover must be matched by
    cover2 (no false negative); every cover2 witness must pass the exact sweep (no false
    positive); at least one grid positive."""
    import random
    rnd = random.Random(seed)
    inst = [([(1, F(0)), (2, F(0)), (3, F(0)), (4, F(0))], F(1, 7) + F(1, 1000))]
    for _ in range(toys - 1):
        sp = rnd.sample(range(1, 9), rnd.choice((3, 4)))
        inst.append(([(v, F(rnd.randrange(60), 60)) for v in sp],
                     F(13, 100) + F(rnd.randrange(0, 50), 1000)))
    miss = badw = pos = tested = 0
    for k, (rs, R) in enumerate(inst):
        comps = z2.order_comps(z2.uncovered(rs, R))
        used = set(v for v, _ in rs)
        free = [v for v in range(1, 10) if v not in used]
        prs = [(a, b) for a in free for b in free if a != b]
        rnd.shuffle(prs)
        if k == 0:
            prs = [(5, 6), (6, 5)] + [p for p in prs if p not in ((5, 6), (6, 5))]
        for a, b in prs[:pairs_per_toy]:
            tested += 1
            st, wit = cover2(comps, a, b, R)
            if st:
                if not z2.covers(rs + [(a, wit[0]), (b, wit[1])], R):
                    badw += 1
            grid_hit = False
            for i in range(grid):
                for j in range(grid):
                    s1 = F(i, grid)
                    s2 = F(j, grid)
                    if z2.covers(rs + [(a, s1), (b, s2)], R):
                        grid_hit = True
                        break
                if grid_hit:
                    break
            if grid_hit:
                pos += 1
                if not st:
                    miss += 1
    ok = miss == 0 and badw == 0 and pos > 0
    return ok, ["S6 cover2 vs grid: pairs=%d grid_positives=%d missed=%d bad_witness=%d -> %s"
                % (tested, pos, miss, badw, "PASS" if ok else "FAIL")]


def sanity_d1a2():
    """S7: on TOY_Q, deleting 7 and adding 5 and 6 must be found; every find must verify."""
    rs, R = TOY_Q
    r = d1a2(rs, R, 9, max_found=200)
    hit = any(f["del"] == 7 and {f["v1"], f["v2"]} == {5, 6} and f["cover"] for f in r["found"])
    ok = hit and all(f["cover"] for f in r["found"]) and r["complete"]
    return ok, ["S7 toy delete-one-add-two: found=%d hit(-7,+5,+6)=%s complete=%s -> %s"
                % (len(r["found"]), hit, r["complete"], "PASS" if ok else "FAIL")]


# ------------------------------------------------------------------ the probe

def _e_lines(tag, r):
    out = ["%s comps=%d points=%d q=%s lattice162=%s pairs=%d pt_pass=%d full_pass=%d pruned=%d "
           "checked=%d complete=%s %s" % (tag, r["comps"], r["points"], r["q"], r["lat"],
                                          r["pairs"], r["pt_pass"], r["full_pass"], r["pruned"],
                                          r["checked"], r["complete"], r.get("note", ""))]
    out.append("%s top point covers (count, v): %s cands: %s" %
               (tag, " ".join("%d@%d" % x for x in r["top"]),
                " ".join("%d+%d" % c for c in r["cands"])))
    for f in r["found"][:4]:
        out.append("%s FOUND del=%d +%d@%s +%d@%s cover=%s" %
                   (tag, f["del"], f["v1"], f["s1"], f["v2"], f["s2"], f["cover"]))
    return out


def _e_status(tag, n, r, sane):
    if any(f["cover"] for f in r["found"]):
        f = [f for f in r["found"] if f["cover"]][0]
        return "%s FOUND%d verified del=%d +%d +%d" % (tag, n, f["del"], f["v1"], f["v2"])
    if r["found"]:
        return "%s UNVERIFIED-FIND" % tag
    if r["complete"] and sane:
        return "%s NONE%d-d1a2" % (tag, n)
    return "%s INCOMPLETE" % tag


def probe_z5(label="Z5", budget=420):
    t0 = time.time()
    deadline = t0 + budget - 15
    lines = ["REPORT %s part D d2a1 on n63 (toward 62), part E d1a2 on n79 (toward 80) and n63 "
             "(toward 64), stdlib" % label]
    status = []
    try:
        p_ok, pl = z4.sanity_pairs()
        lines.extend(pl)
        c_ok, cl = sanity_cover2()
        lines.extend(cl)
        d_ok, dl = sanity_d1a2()
        lines.extend(dl)
        status.append("S45=%s S6=%s S7=%s" % tuple("PASS" if x else "FAIL"
                                                   for x in (p_ok, c_ok, d_ok)))
        lines.append("sanity sec=%.0f" % (time.time() - t0))
        r63 = z2.runners_fr(CERT63S)
        r79 = z2.runners_fr(z2.CERT79)
        c63 = z2.covers(r63, F(1, 64))
        lines.append("D0 cover_n063_simple (embedded, %d runners) covers at 1/64: %s; at 1/65: %s"
                     % (len(r63), c63, z2.covers(r63, F(1, 65))))
        # ---- part D
        if c63:
            tc = time.time()
            pr = z4.pair_scan(r63, F(1, 63), vcap=3000, deadline=deadline)
            lines.append("D1 redundant=%s useful_runners=%d vb_max=%d pairs=%d done=%d triples=%d "
                         "sweeps=%d capped_pairs=%d complete=%s sec=%.0f" %
                         (pr["redundant"], pr["useful_runners"], pr["vb_max"], pr["pairs"],
                          pr["pairs_done"], pr["triples"], pr["sweeps"], pr["capped_pairs"],
                          pr["complete"], time.time() - tc))
            lines.append("D1 first candidates (a,b,+v): %s" %
                         " ".join("%d,%d,+%d" % c for c in pr["cands"]))
            for f in pr["found"][:4]:
                lines.append("D1 FOUND del=%s v=%s s=%s cover=%s" % (f["del"], f["v"], f["s"], f["cover"]))
            good = [f for f in pr["found"] if f["cover"]]
            if good:
                status.append("D FOUND62 verified del=%s v=%s" % (good[0]["del"], good[0]["v"]))
            elif pr["complete"] and p_ok:
                status.append("D NONE62-d2a1%s" % (" (capped pairs=%d)" % pr["capped_pairs"]
                                                   if pr["capped_pairs"] else ""))
            else:
                status.append("D INCOMPLETE")
        else:
            status.append("D SKIPPED (embedded cover failed)")
        # ---- part E, n = 80
        sane = c_ok and d_ok
        te = time.time()
        r80 = d1a2(r79, F(1, 81), 324, deadline=deadline)
        lines.extend(_e_lines("E80", r80))
        lines.append("E80 sec=%.0f" % (time.time() - te))
        status.append(_e_status("E80", 80, r80, sane))
        # ---- part E, n = 64
        if c63 and time.time() < deadline - 30:
            te = time.time()
            r64 = d1a2(r63, F(1, 65), 260, deadline=deadline)
            lines.extend(_e_lines("E64", r64))
            lines.append("E64 sec=%.0f" % (time.time() - te))
            status.append(_e_status("E64", 64, r64, sane))
        else:
            status.append("E64 NOT-RUN")
    except Exception:
        lines.append("ERROR " + traceback.format_exc()[-900:])
        status.append("ERROR")
    lines.append("STATUS %s elapsed=%.0f" % (" | ".join(status), time.time() - t0))
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover
    print(probe_z5())
