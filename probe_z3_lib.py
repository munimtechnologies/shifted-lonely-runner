# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19v: one added runner plus infinitesimal shift moves of the 79 old runners
(pre-registered in PREREG_rules_aq.md). Exact, standard library only.

Gate probe Z2 (RESULTS_rules_ap.md) showed that at radius R = 1/81 the 79-runner certificate leaves
189 closed uncovered components: 60 intervals and 129 single points, and that one added runner
covers everything left at any radius slightly above 1/81, but not at 1/81. A single point p is a
time at which some arcs end exactly at p (left touchers A_p) and others start exactly at p (right
touchers B_p).

First-order analysis. Move the shift of old runner u from s_u to s_u + u x_u. Its arcs move in time
by -x_u. For x small, the only places where coverage can change are the end points of uncovered
components (every other arc end lies strictly inside another open arc). An interval component
moves its ends by at most max |x|, which an added runner that covers it with an OPEN feasible arc
absorbs. A single point p not covered by the added runner becomes covered exactly when
max over b in B_p of x_b  >  min over a in A_p of x_a,
i.e. some right toucher moves earlier than some left toucher. So a first-order fix exists iff
there is a linear order of the touching runners in which, for every such point, some a in A_p
comes before some b in B_p (order_fix decides this exactly, by search with memo). Given an order,
x_u = rank(u) * eta for a small rational eta, and the 80-runner configuration is then checked by
an independent exact sweep (probe_z2_lib.covers). Nothing is claimed without that sweep.
"""
import time
import traceback
from fractions import Fraction as F

import probe_z2_lib as z2


class _Budget(Exception):
    pass


def split_comps(comps):
    """(single points sorted, interval components) of a component list."""
    pts = sorted(c for c, d in comps if c == d)
    pos = [(c, d) for c, d in comps if c != d]
    return pts, pos


def touchers(runners, p, R):
    """Speeds whose arc ends exactly at p (A, left touchers) and starts exactly at p (B)."""
    R = F(R)
    A, B = [], []
    for v, s in runners:
        y = (v * p + s) % 1
        if y == R:
            A.append(v)
        elif y == 1 - R:
            B.append(v)
    return A, B


def order_ok(cons, order):
    """True iff every constraint (A, B) has some a in A ranked before some b in B."""
    rank = {r: i for i, r in enumerate(order)}
    for a, b in cons:
        ra = [rank[x] for x in a if x in rank]
        rb = [rank[x] for x in b if x in rank]
        if not ra or not rb or min(ra) >= max(rb):
            return False
    return True


def order_fix(cons, node_budget=2000):
    """Exact search for a linear order of the runners named in cons (a list of (A, B)) such that
    every constraint has some a in A before some b in B. Returns (order, "ok"),
    (None, "impossible") or (None, "budget")."""
    cons = [(frozenset(a), frozenset(b)) for a, b in cons]
    for a, b in cons:
        if not a or not b or (a & b):
            return None, "impossible"
    nodes = sorted(set().union(*[a | b for a, b in cons])) if cons else []
    dead = set()
    count = [0]

    def rec(placed, order):
        unplaced = [r for r in nodes if r not in placed]
        if not unplaced:
            return order
        if placed in dead:
            return None
        count[0] += 1
        if count[0] > node_budget:
            raise _Budget()
        pending = [i for i, (a, b) in enumerate(cons) if not (a & placed)]
        inb = {}
        for i in pending:
            for r in cons[i][1]:
                if r not in placed:
                    inb.setdefault(r, []).append(i)
        free = [r for r in unplaced if r not in inb]
        res = None
        if free:
            # Runners in no pending B are always safe to place (they can only satisfy points).
            res = rec(placed | frozenset(free), order + free)
        else:
            for r in unplaced:
                # never place the last unplaced right toucher of a pending point
                if any(len(cons[i][1] - placed) == 1 for i in inb[r]):
                    continue
                res = rec(placed | frozenset([r]), order + [r])
                if res is not None:
                    break
        if res is None:
            dead.add(placed)
        return res

    try:
        res = rec(frozenset(), [])
    except _Budget:
        return None, "budget"
    if res is None:
        return None, "impossible"
    return res, "ok"


def find_cycle(cons):
    """A directed cycle a -> b among single-toucher constraints ({a}, {b}), or None."""
    g = {}
    for a, b in cons:
        if len(a) == 1 and len(b) == 1:
            x = list(a)[0]
            y = list(b)[0]
            g.setdefault(x, set()).add(y)
    color = {}
    for start in sorted(g):
        if start in color:
            continue
        color[start] = 1
        path = [start]
        stack = [iter(sorted(g.get(start, ())))]
        while stack:
            nxt = next(stack[-1], None)
            if nxt is None:
                color[path[-1]] = 2
                stack.pop()
                path.pop()
                continue
            c = color.get(nxt, 0)
            if c == 1:
                return path[path.index(nxt):] + [nxt]
            if c == 0:
                color[nxt] = 1
                path.append(nxt)
                stack.append(iter(sorted(g.get(nxt, ()))))
    return None


def point_arc(p, v, R):
    """Open arc (lo, lo + 2R) of shifts s with ||v p + s|| < R."""
    return z2.comp_arc(p, p, v, F(R))


def in_arc(s, arc):
    lo, hi = arc
    return lo < s < hi or lo < s + 1 < hi


def cells(W, arcs):
    """Midpoints (in [0, 1)) of the open cells into which the end points of arcs cut W, an open
    arc (lo, hi) with 0 <= lo < hi < 2, or the whole circle when W is None."""
    ends = set()
    for lo, hi in arcs:
        ends.add(lo % 1)
        ends.add(hi % 1)
    if W is None:
        e = sorted(ends)
        if not e:
            return [F(0)]
        out = []
        for i in range(len(e)):
            a = e[i]
            b = e[i + 1] if i + 1 < len(e) else e[0] + 1
            out.append(((a + b) / 2) % 1)
        return out
    lo, hi = W
    inner = sorted(set(x + m for x in ends for m in (0, 1) if lo < x + m < hi))
    b = [lo] + inner + [hi]
    return [((b[i] + b[i + 1]) / 2) % 1 for i in range(len(b) - 1)]


def build(runners, order, v, s, eta):
    """Old runners with shifts s_u + u * rank(u) * eta (rank in order; 0 if absent), plus the
    added runner (v, s) when v is not None."""
    rank = {r: i for i, r in enumerate(order)}
    out = [(u, (su + u * rank.get(u, 0) * eta) % 1) for u, su in runners]
    if v is not None:
        out.append((v, F(s) % 1))
    return out


ETAS = [F(1, 10 ** k) for k in (9, 12, 15, 20, 30)]


def verify(runners, R, order, v, s, etas=ETAS):
    """First eta for which the built configuration covers at R (exact sweep), else None."""
    for eta in etas:
        rs = build(runners, order, v, s, eta)
        if len(set(u for u, _ in rs)) != len(rs):
            return None, None
        if z2.covers(rs, R):
            return eta, rs
    return None, None


def fix_points(runners, R, node_budget=2000):
    """No added runner: can infinitesimal shift moves remove an uncovered set made only of single
    points? Returns dict with status and, if ok, the verified eta."""
    R = F(R)
    pts, pos = split_comps(z2.uncovered(runners, R))
    cons = [touchers(runners, p, R) for p in pts]
    out = {"points": len(pts), "intervals": len(pos), "cycle": find_cycle(cons)}
    order, st = order_fix(cons, node_budget)
    out["status"] = st
    out["order"] = order
    out["eta"] = None
    if st == "ok" and not pos:
        eta, _ = verify(runners, R, order, None, None)
        out["eta"] = eta
    return out


def search(runners, R, vlist, deadline=None, node_budget=2000, max_found=3, verify_found=True):
    """For each new speed v in vlist: the open arc W of shifts covering all interval components;
    each cell of W (cut by the single points' arcs) fixes which points the added runner covers;
    the rest must be fixed by order_fix. Returns a dict."""
    R = F(R)
    comps = z2.uncovered(runners, R)
    pts, pos = split_comps(comps)
    oc = z2.order_comps(pos)
    tch = [touchers(runners, p, R) for p in pts]
    used = set(v for v, _ in runners)
    res = {"points": len(pts), "intervals": len(pos), "speedsW": [], "found": [],
           "complete": True, "budget_cells": 0, "cells": 0,
           "multi": sum(1 for a, b in tch if len(a) > 1 or len(b) > 1),
           "touch_runners": len(set(x for a, b in tch for x in a + b))}
    for v in vlist:
        if deadline is not None and time.time() > deadline:
            res["complete"] = False
            break
        if v in used:
            continue
        if pos:
            W = z2.feasible_arc(oc, v, R)
            if W is None:
                continue
        else:
            W = None
        arcs = [point_arc(p, v, R) for p in pts]
        cs = cells(W, arcs)
        info = {"v": v, "width": (W[1] - W[0]) if W is not None else F(1), "cells": len(cs),
                "minbad": None, "st": {}, "cycle": None}
        for s in cs:
            res["cells"] += 1
            bad = [i for i in range(len(pts)) if not in_arc(s, arcs[i])]
            cons = [tch[i] for i in bad]
            order, st = order_fix(cons, node_budget)
            info["st"][st] = info["st"].get(st, 0) + 1
            if st == "budget":
                res["budget_cells"] += 1
            if info["minbad"] is None or len(bad) < info["minbad"]:
                info["minbad"] = len(bad)
                info["cycle"] = find_cycle(cons)
            if st == "ok":
                f = {"v": v, "s": s, "order": order, "bad": len(bad), "eta": None}
                if verify_found:
                    f["eta"], _ = verify(runners, R, order, v, s)
                res["found"].append(f)
                break
        res["speedsW"].append(info)
        if len(res["found"]) >= max_found:
            break
    return res


# ------------------------------------------------------------------ sanity toys

TOY_A = ([(1, F(0)), (2, F(1, 30))], F(31, 90))   # single point 59/90, A={2}, B={1}
TOY_B = ([(v, F(0)) for v in range(1, 7)], F(1, 7))  # points j/7, two-cycles a <-> 7-a


def sanity():
    """S3a: a single touching point fixed by a verified shift move (cover by construction).
    S3b: speeds 1..6 unshifted at 1/7 give two-cycles, so no first-order fix.
    S3c: the same plus one added runner of speed 7..13: only speed 7 works, verified."""
    lines = []
    ok = True
    rs, R = TOY_A
    a = fix_points(rs, R)
    good = (a["points"] == 1 and a["intervals"] == 0 and a["status"] == "ok"
            and a["eta"] is not None and not z2.covers(rs, R))
    ok = ok and good
    lines.append("S3a toy point fix: status=%s order=%s eta=%s -> %s" %
                 (a["status"], a["order"], a["eta"], "PASS" if good else "FAIL"))
    rs, R = TOY_B
    b = fix_points(rs, R)
    good = b["points"] == 6 and b["status"] == "impossible" and b["cycle"] is not None
    ok = ok and good
    lines.append("S3b toy cycle: status=%s cycle=%s -> %s" %
                 (b["status"], b["cycle"], "PASS" if good else "FAIL"))
    c = search(rs, R, range(7, 14), max_found=10)
    fv = [f["v"] for f in c["found"]]
    good = fv == [7] and c["found"][0]["eta"] is not None
    ok = ok and good
    lines.append("S3c toy extension: found=%s verified=%s -> %s" %
                 (fv, [f["eta"] is not None for f in c["found"]], "PASS" if good else "FAIL"))
    return ok, lines


# ------------------------------------------------------------------ the probe

def probe_z3(label="Z3", budget=420):
    t0 = time.time()
    deadline = t0 + budget - 20
    lines = ["REPORT %s route 19v (one added runner + infinitesimal shift moves), stdlib" % label]
    status = []
    try:
        s_ok, sl = sanity()
        lines.extend(sl)
        status.append("S3=%s" % ("PASS" if s_ok else "FAIL"))
        r79 = z2.runners_fr(z2.CERT79)
        R = F(1, 81)
        comps = z2.uncovered(r79, R)
        pts, pos = split_comps(comps)
        cons_all = [touchers(r79, p, R) for p in pts]
        sizes = {}
        for a, b in cons_all:
            k = "%dx%d" % (len(a), len(b))
            sizes[k] = sizes.get(k, 0) + 1
        lines.append("M0 U@1/81 points=%d intervals=%d toucher sizes (|A|x|B|:count) %s" %
                     (len(pts), len(pos), " ".join("%s:%d" % kv for kv in sorted(sizes.items()))))
        o0, st0 = order_fix(cons_all)
        lines.append("M0 points-only fix (no added runner): %s cycle=%s" %
                     (st0, find_cycle(cons_all)))
        vb, capped = z2.speed_bound(pos, R)
        res = search(r79, R, range(1, vb + 1), deadline=deadline)
        lines.append("M1 speeds 1..%d capped=%s complete=%s touch_runners=%d multi=%d cells=%d "
                     "budget_cells=%d speeds_with_open_W=%d" %
                     (vb, capped, res["complete"], res["touch_runners"], res["multi"],
                      res["cells"], res["budget_cells"], len(res["speedsW"])))
        for info in res["speedsW"][:10]:
            lines.append("M1 v=%d Wwidth=%.3e cells=%d minbad=%s st=%s cyc=%s" %
                         (info["v"], float(info["width"]), info["cells"], info["minbad"],
                          info["st"], info["cycle"]))
        if res["found"]:
            for f in res["found"]:
                rank = {r: i for i, r in enumerate(f["order"])}
                moved = ",".join("%d:%d" % (u, rank[u]) for u, _ in r79 if rank.get(u, 0) > 0)
                lines.append("M1 FOUND v=%d s=%s bad=%d eta=%s moved(u:rank)=%s" %
                             (f["v"], f["s"], f["bad"], f["eta"], moved))
            vf = [f for f in res["found"] if f["eta"] is not None]
            if vf:
                status.append("FOUND80 verified v=%d eta=%s" % (vf[0]["v"], vf[0]["eta"]))
            else:
                status.append("FIRST-ORDER-OK BUT NOT VERIFIED")
        elif not res["speedsW"]:
            status.append("NO-OPEN-W (intervals not coverable with slack at 1/81)")
        elif res["complete"] and res["budget_cells"] == 0:
            status.append("NONE80-first-order")
        else:
            status.append("UNDECIDED")
    except Exception:
        lines.append("ERROR " + traceback.format_exc()[-900:])
        status.append("ERROR")
    lines.append("STATUS %s elapsed=%.0f" % (" | ".join(status), time.time() - t0))
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover
    print(probe_z3())
