# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19w: can ONE added runner turn a known shifted Lonely Runner cover into a cover for the
next size? Exact decision (pre-registered in PREREG_rules_ap.md). Standard library only.

Setting. Runners (v_i, s_i) cover at radius R when the open arcs {t : ||v_i t + s_i|| < R} cover
the circle R/Z. The 79-runner certificate cover_n079.json covers at 1/80; its loneliest moment is
exactly 82/6561 (Lean-checked, RESULTS_rules_ak.md), and 1/81 = 81/6561 < 82/6561, so at radius
1/81 it leaves a closed uncovered set U (finitely many closed intervals, some possibly single
points). An 80th runner (v, s) with v not among the 79 speeds gives a counterexample for n = 80
exactly when its open arcs of radius 1/81 contain all of U.

Decision for one speed v. A closed component [c, d] of U lies inside one open arc of runner (v, s)
iff for some integer k:  k - R < v c + s  and  v d + s < k + R,  i.e. s lies in the open arc
(-R - v c, R - v d) mod 1, of width 2R - v (d - c) (empty when v (d - c) >= 2R). The feasible
shifts are the intersection of these arcs over all components; each arc is shorter than 1/2, so
the intersection of two of them is one arc or empty. Every number is a Fraction. A non-empty
intersection gives a shift that is then checked by a separate exact sweep of all 80 runners.

Speeds: a component of length L > 0 needs v L < 2R, so v < 2R / Lmax bounds every useful speed.
If U has only single points, there is no such bound and the scan stops at VCAP (reported).
"""
import json
import math
import os
import time
import traceback
from fractions import Fraction as F

VCAP = 300000

# The published 79-runner certificate (cover_n079.json, CC BY 4.0).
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


def runners_fr(pairs):
    return [(int(v), F(s) % 1) for v, s in pairs]


def load_cert(path):
    """Runners [(v, Fraction s)] from a certificate in either repository format:
    {"runners": [[v, "s"], ...]} or {"speeds": [...], "shifts": [...]}."""
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if "runners" in d:
        return runners_fr(d["runners"])
    return runners_fr(list(zip(d["speeds"], d["shifts"])))


# ------------------------------------------------------------------ exact sweeps

def time_intervals(runners, R):
    """Open time intervals (a, b) in which some runner is within R of an integer; every interval
    that meets [0, 1] (as in verify_cover.py)."""
    R = F(R)
    out = []
    for v, s in runners:
        for j in range(-1, v + 2):
            a = (j - s - R) / v
            b = (j - s + R) / v
            if b > 0 and a < 1:
                out.append((a, b))
    out.sort()
    return out


def covers(runners, R):
    """Exact: True iff the open arcs of radius R cover the circle (independent short sweep)."""
    ivs = time_intervals(runners, R)
    c = F(0)
    best = None
    i = 0
    while c <= 1:
        while i < len(ivs) and ivs[i][0] < c:
            if best is None or ivs[i][1] > best:
                best = ivs[i][1]
            i += 1
        if best is None or best <= c:
            return False
        c = best
    return True


def uncovered(runners, R):
    """The closed uncovered set as a list of components (c, d), c <= d, exact. Components are
    read on [0, 1); one that wraps through 0 is returned once as (c, 1 + d)."""
    ivs = time_intervals(runners, R)
    n = len(ivs)
    comps = []
    c = F(0)
    best = None
    i = 0
    while c < 1:
        while i < n and ivs[i][0] < c:
            if best is None or ivs[i][1] > best:
                best = ivs[i][1]
            i += 1
        if best is not None and best > c:
            c = best
            continue
        # c is uncovered: every interval with left end < c ends at or before c.
        nxt = ivs[i][0] if i < n else F(1)
        end = min(nxt, F(1))
        comps.append((c, end))
        if end >= 1:
            break
        c = end
        while i < n and ivs[i][0] <= c:
            if best is None or ivs[i][1] > best:
                best = ivs[i][1]
            i += 1
        if best is None or best <= c:
            raise RuntimeError("sweep error at %s" % c)
        c = best
    if len(comps) >= 2 and comps[0][0] == 0 and comps[-1][1] == 1:
        first = comps.pop(0)
        last = comps.pop()
        comps.append((last[0], 1 + first[1]))
    return comps


def is_uncovered_point(runners, t, R):
    t = F(t)
    for v, s in runners:
        x = (v * t + s) % 1
        if min(x, 1 - x) < R:
            return False
    return True


# ------------------------------------------------------------------ one added runner

def comp_arc(c, d, v, R):
    """Open arc (lo, hi), lo in [0, 1), of shifts s with ||v t + s|| < R on all of [c, d];
    None if empty."""
    w = 2 * R - v * (d - c)
    if w <= 0:
        return None
    lo = (-R - v * c) % 1
    return lo, lo + w


def meet(cur, new):
    L, H = cur
    a, b = new
    for m in (-1, 0, 1):
        lo = max(L, a + m)
        hi = min(H, b + m)
        if lo < hi:
            return lo, hi
    return None


def feasible_arc(comps, v, R):
    """Exact: the open arc of shifts s for which runner (v, s) covers every component, or None.
    comps should be ordered most restrictive first (longest first) for early exit."""
    cur = None
    for c, d in comps:
        arc = comp_arc(c, d, v, R)
        if arc is None:
            return None
        cur = arc if cur is None else meet(cur, arc)
        if cur is None:
            return None
    return cur


def order_comps(comps):
    return sorted(comps, key=lambda cd: (-(cd[1] - cd[0]), cd[0]))


def speed_bound(comps, R):
    lmax = max(d - c for c, d in comps)
    if lmax <= 0:
        return VCAP, True
    vb = math.ceil(2 * F(R) / lmax) - 1  # largest v with v * lmax < 2R
    return min(vb, VCAP), vb > VCAP


def scan(runners, R, vmax=None, deadline=None, verify_max=20, stop_first=False):
    """All speeds v (1..vmax, not already used) with a non-empty feasible arc; the first
    verify_max of them get the arc midpoint checked by an exact sweep of the extended runner set
    (cover None = not checked). stop_first stops at the first checked cover. Returns a dict."""
    R = F(R)
    comps = uncovered(runners, R)
    used = set(v for v, _ in runners)
    if not comps:
        return {"comps": 0, "already_covers": True, "hits": [], "vmax": 0, "capped": False,
                "complete": True}
    oc = order_comps(comps)
    vb, capped = speed_bound(comps, R)
    if vmax is not None and vmax < vb:
        vb, capped = vmax, True
    hits = []
    complete = True
    v_done = 0
    for v in range(1, vb + 1):
        if deadline is not None and (v & 255) == 0 and time.time() > deadline:
            complete = False
            break
        v_done = v
        if v in used:
            continue
        arc = feasible_arc(oc, v, R)
        if arc is None:
            continue
        s = ((arc[0] + arc[1]) / 2) % 1
        ok = covers(runners + [(v, s)], R) if len(hits) < verify_max else None
        hits.append({"v": v, "lo": arc[0] % 1, "width": arc[1] - arc[0], "s": s, "cover": ok})
        if stop_first and ok:
            break
    return {"comps": len(comps), "already_covers": False, "hits": hits, "vmax": vb,
            "v_done": v_done, "capped": capped, "complete": complete,
            "lmax": max(d - c for c, d in comps),
            "measure": sum(d - c for c, d in comps),
            "points": sum(1 for c, d in comps if c == d)}


def depth_profile(comps, R, vlist, used):
    """Float diagnostic: for each speed v, the largest number of components that ONE shift s
    covers (max depth of the open arcs on the circle). Returns sorted [(depth, v)]."""
    r = float(R)
    fc = [(float(c), float(d)) for c, d in comps]
    out = []
    for v in vlist:
        if v in used:
            continue
        ev = []
        for c, d in fc:
            w = 2 * r - v * (d - c)
            if w <= 0:
                continue
            lo = (-r - v * c) % 1.0
            hi = lo + w
            if hi <= 1.0:
                ev.append((lo, 1))
                ev.append((hi, -1))
            else:
                ev.append((lo, 1))
                ev.append((1.0, -1))
                ev.append((0.0, 1))
                ev.append((hi - 1.0, -1))
        ev.sort(key=lambda e: (e[0], e[1]))  # closings (-1) before openings at equal points
        dep = best = 0
        for _, e in ev:
            dep += e
            if dep > best:
                best = dep
        out.append((best, v))
    out.sort(key=lambda x: (-x[0], x[1]))
    return out


def tight_base_points(comps, q=162):
    """How many components contain a point j/q (the tight times of the base speeds 2..160)."""
    k = 0
    for c, d in comps:
        j = math.ceil(c * q)
        if F(j, q) <= d:
            k += 1
    return k


# ------------------------------------------------------------------ sanity tiers

def sanity_deletions(runners, R, picks):
    """S1: delete one runner (v0, s0); the scan of the other runners at radius R must report v0
    with s0 inside its feasible arc and an exact cover. Returns list of (v0, ok, note)."""
    res = []
    for v0 in picks:
        rest = [(v, s) for v, s in runners if v != v0]
        s0 = [s for v, s in runners if v == v0][0]
        comps = order_comps(uncovered(rest, R))
        arc = feasible_arc(comps, v0, F(R))
        inside = False
        if arc is not None:
            lo, hi = arc
            for m in (-1, 0, 1):
                if lo < s0 + m < hi:
                    inside = True
        sc = scan(rest, R, vmax=400)
        hit = [h for h in sc["hits"] if h["v"] == v0]
        ok = inside and bool(hit) and hit[0]["cover"] and covers(rest + [(v0, s0)], R)
        res.append((v0, ok, "comps=%d hits=%s" % (len(comps), [h["v"] for h in sc["hits"]][:8])))
    return res


def sanity_grid(seed=7, trials=5, grid=89, vmax=14):
    """S2: brute force on small random instances: for every (v, s) on a grid, the predicted
    feasibility (s in the exact arc) must equal an exact sweep of the extended set."""
    import random
    rnd = random.Random(seed)
    bad = 0
    checked = 0
    positives = 0
    # Arcs must stay shorter than 1/2 (R < 1/4); with 4 runners a cover needs R > 1/5 (the
    # first instance is speeds 1, 2, 3 at shift 0, completed by speed 4 at shift 0).
    for trial in range(trials):
        if trial == 0:
            speeds = [1, 2, 3]
            rs = [(1, F(0)), (2, F(0)), (3, F(0))]
            R = F(1, 4) - F(1, 1000)
        else:
            speeds = rnd.sample(range(1, 13), 3)
            rs = [(v, F(rnd.randrange(60), 60)) for v in speeds]
            R = F(1, 4) - F(rnd.randrange(1, 20), 1000)
        comps = order_comps(uncovered(rs, R))
        if not comps:
            continue
        for v in range(1, vmax + 1):
            if v in speeds:
                continue
            arc = feasible_arc(comps, v, R)
            for g in range(grid):
                s = F(2 * g + 1, 2 * grid)
                pred = False
                if arc is not None:
                    for k in (-1, 0, 1):
                        if arc[0] < s + k < arc[1]:
                            pred = True
                act = covers(rs + [(v, s)], R)
                checked += 1
                positives += 1 if act else 0
                if pred != act:
                    bad += 1
    return bad, checked, positives


# ------------------------------------------------------------------ the probe

def _fr(x, unit=6561):
    return "%.6f/%d" % (float(x) * unit, unit)


def extension_radius(runners, lo, hi, steps, deadline):
    """Bisection on R for 'one added runner covers'. lo infeasible, hi feasible (both exact).
    Returns (lo, hi, steps_done, note)."""
    done = 0
    note = ""
    for _ in range(steps):
        if time.time() > deadline:
            note = "deadline"
            break
        mid = (lo + hi) / 2
        sc = scan(runners, mid, deadline=deadline, stop_first=True)
        if not sc["complete"]:
            note = "deadline in scan"
            break
        if sc["capped"]:
            note = "capped scan at R=%s" % _fr(mid)
        good = any(h["cover"] for h in sc["hits"]) or sc["already_covers"]
        if good:
            hi = mid
        else:
            lo = mid
        done += 1
    return lo, hi, done, note


def probe_z2(label="Z2", budget=420, base_dir=None):
    t0 = time.time()
    deadline = t0 + budget
    lines = ["REPORT %s route 19w (one added runner), stdlib only" % label]
    status = []
    try:
        base_dir = base_dir or os.path.dirname(os.path.abspath(__file__))
        r79 = runners_fr(CERT79)
        p = os.path.join(base_dir, "cover_n079.json")
        if os.path.exists(p):
            same = sorted(load_cert(p)) == sorted(r79)
            lines.append("cover_n079.json matches embedded copy: %s" % same)
        R80 = F(1, 80)
        R81 = F(1, 81)
        lines.append("S0 cert79 covers at 1/80: %s; at 82/6561: %s" %
                     (covers(r79, R80), covers(r79, F(82, 6561))))
        # S1 deletion sanity
        s1 = sanity_deletions(r79, R80, [9, 3, 45, 160, 2])
        s1_ok = all(ok for _, ok, _ in s1)
        for v0, ok, note in s1:
            lines.append("S1 del %d ok=%s %s" % (v0, ok, note))
        # S2 brute-force grid sanity
        bad, checked, pos = sanity_grid()
        s2_ok = bad == 0 and pos > 0
        lines.append("S2 grid mismatches=%d checked=%d positives=%d" % (bad, checked, pos))
        status.append("S1=%s S2=%s" % ("PASS" if s1_ok else "FAIL", "PASS" if s2_ok else "FAIL"))
        # M1: cover_n079 + one runner at 1/81
        targets = [("M1 cover_n079", r79)]
        pj = os.path.join(base_dir, "lean", "cert_j80d9.json")
        if os.path.exists(pj):
            targets.append(("M2 cert_j80d9", load_cert(pj)))
        else:
            lines.append("M2 skipped: lean/cert_j80d9.json not found")
        for name, rs in targets:
            tt = time.time()
            comps = uncovered(rs, R81)
            sc = scan(rs, R81, deadline=deadline)
            lines.append("%s U@1/81: comps=%d points=%d measure=%.3e lmax=%.3e tight162=%d" %
                         (name, len(comps), sc.get("points", 0), float(sc.get("measure", 0)),
                          float(sc.get("lmax", 0)), tight_base_points(comps)))
            lines.append("%s scan vmax=%d v_done=%s capped=%s complete=%s hits=%d sec=%.1f" %
                         (name, sc["vmax"], sc.get("v_done"), sc["capped"], sc["complete"],
                          len(sc["hits"]), time.time() - tt))
            found = [h for h in sc["hits"] if h["cover"]]
            for h in sc["hits"][:6]:
                lines.append("%s HIT v=%d s=%s width=%s cover=%s" %
                             (name, h["v"], h["s"], h["width"], h["cover"]))
            if found:
                h = found[0]
                status.append("%s FOUND80 v=%d s=%s" % (name.split()[0], h["v"], h["s"]))
            elif sc["complete"]:
                status.append("%s NONE80%s" % (name.split()[0], " (capped)" if sc["capped"] else ""))
            else:
                status.append("%s INCOMPLETE" % name.split()[0])
            # float diagnostic: best single speeds
            used = set(v for v, _ in rs)
            oc = order_comps(comps)
            vl = list(range(1, min(sc["vmax"], 1200) + 1))
            if time.time() < deadline - 60:
                prof = depth_profile(oc, R81, vl, used)[:5]
                lines.append("%s depth top (covered comps of %d, v): %s" %
                             (name, len(comps), " ".join("%d@%d" % x for x in prof)))
                if 162 not in used:
                    d162 = depth_profile(oc, R81, [162], used)
                    lines.append("%s depth v=162: %s" % (name, d162[0][0] if d162 else "-"))
        # M3: extension radius of cover_n079 (smallest R where one runner suffices)
        if time.time() < deadline - 30 and "M1 NONE80" in " ".join(status):
            hi = F(82, 6561)
            sc = scan(r79, hi, deadline=deadline, stop_first=True)
            good = sc["already_covers"] or any(h["cover"] for h in sc["hits"])
            lines.append("M3 at R=82/6561 one runner suffices: %s (hits=%d)" %
                         (good, len(sc["hits"])))
            if good:
                lo, hi2, k, note = extension_radius(r79, R81, hi, 18, deadline - 10)
                lines.append("M3 bracket R* in (%s, %s] after %d steps %s" %
                             (_fr(lo), _fr(hi2), k, note))
                status.append("M3 R*~%s n_equiv~%.3f" % (_fr(hi2), 1 / float(hi2) - 1))
    except Exception:
        lines.append("ERROR " + traceback.format_exc()[-900:])
        status.append("ERROR")
    lines.append("STATUS %s elapsed=%.0f" % (" | ".join(status), time.time() - t0))
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover
    print(probe_z2())
