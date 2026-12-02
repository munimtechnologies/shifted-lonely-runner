# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Gate probe Z4 (pre-registered in PREREG_rules_ar.md). Exact, standard library only.

Part B, route 19v re-decided. Gate probe Z3 (RESULTS_rules_aq.md) stopped on its node budget in the
only cell it had to decide, although its own report printed a two-cycle 10 -> 152 -> 10 among
single-toucher constraints, which already rules that cell out. order_fix2 decides the same ordering
question with a complete search that cannot stall on such a cycle: an order exists iff one pair
(a, b) in A_p x B_p can be chosen per point so that the chosen edges a -> b form an acyclic graph.
Constraints already implied by a path are skipped, forced edges come first, and a chosen edge is
never allowed to close a cycle.

Part C, route 19d (new): delete two runners of the 79-runner certificate and add one runner of any
speed and shift (including a deleted speed at a new shift), at radius 1/79, i.e. a 78-runner cover,
a size open today. Exact and complete over all 3,081 pairs. For each runner u, C_u = the closed
uncovered set of the other 78 runners, and W_u(v) = the open arc of shifts with which a runner of
speed v covers every component of C_u. C_a and C_b lie inside U_ab, the uncovered set of the 77
runners left after deleting a and b, so a speed v can work for the pair only if W_a(v) and W_b(v)
meet; only those (a, b, v) get the exact computation on U_ab, and any arc found is re-checked by an
independent exact sweep of the 78-runner set. A runner of speed v covers a component of length L
only if v L < 2R, which bounds every useful speed.
"""
import math
import random
import time
import traceback
from fractions import Fraction as F

import probe_z2_lib as z2
import probe_z3_lib as z3

ALL = "ALL"


class _Budget(Exception):
    pass


# ------------------------------------------------------------------ part B: exact ordering

def order_fix2(cons, node_budget=10 ** 6):
    """Exact: a linear order of the runners named in cons (a list of (A, B)) in which every
    constraint has some a in A ranked before some b in B. Returns (order, "ok"),
    (None, "impossible") or (None, "budget")."""
    cons = [(frozenset(a), frozenset(b)) for a, b in cons]
    for a, b in cons:
        if not a or not b or (a & b):
            return None, "impossible"
    nodes = sorted(set().union(*[a | b for a, b in cons])) if cons else []
    choices = [sorted((x, y) for x in a for y in b) for a, b in cons]
    idx = sorted(range(len(cons)), key=lambda i: (len(choices[i]), i))
    cnt = {}
    adj = {n: set() for n in nodes}
    count = [0]

    def reaches(x, y):
        if x == y:
            return True
        seen = {x}
        stack = [x]
        while stack:
            u = stack.pop()
            for w in adj[u]:
                if w == y:
                    return True
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        return False

    def add(x, y):
        cnt[(x, y)] = cnt.get((x, y), 0) + 1
        adj[x].add(y)

    def remove(x, y):
        cnt[(x, y)] -= 1
        if cnt[(x, y)] == 0:
            del cnt[(x, y)]
            adj[x].discard(y)

    def rec(k):
        if k == len(idx):
            return True
        count[0] += 1
        if count[0] > node_budget:
            raise _Budget()
        ch = choices[idx[k]]
        for x, y in ch:
            if reaches(x, y):
                return rec(k + 1)
        for x, y in ch:
            if reaches(y, x):
                continue
            add(x, y)
            if rec(k + 1):
                return True
            remove(x, y)
        return False

    try:
        ok = rec(0)
    except _Budget:
        return None, "budget"
    if not ok:
        return None, "impossible"
    indeg = {n: 0 for n in nodes}
    for x in nodes:
        for y in adj[x]:
            indeg[y] += 1
    ready = sorted(n for n in nodes if indeg[n] == 0)
    order = []
    while ready:
        x = ready.pop(0)
        order.append(x)
        for y in sorted(adj[x]):
            indeg[y] -= 1
            if indeg[y] == 0:
                ready.append(y)
        ready.sort()
    if len(order) != len(nodes):
        return None, "error"
    return order, "ok"


def fix_points2(runners, R):
    """As probe_z3_lib.fix_points, with the exact order_fix2."""
    R = F(R)
    pts, pos = z3.split_comps(z2.uncovered(runners, R))
    cons = [z3.touchers(runners, p, R) for p in pts]
    out = {"points": len(pts), "intervals": len(pos), "cycle": z3.find_cycle(cons)}
    order, st = order_fix2(cons)
    out["status"] = st
    out["order"] = order
    out["eta"] = None
    if st == "ok" and not pos:
        out["eta"], _ = z3.verify(runners, R, order, None, None)
    return out


def search2(runners, R, vlist, deadline=None, max_found=3):
    """As probe_z3_lib.search, with the exact order_fix2; also counts cells ruled out by a
    two-or-more cycle of single-toucher constraints."""
    R = F(R)
    comps = z2.uncovered(runners, R)
    pts, pos = z3.split_comps(comps)
    oc = z2.order_comps(pos)
    tch = [z3.touchers(runners, p, R) for p in pts]
    used = set(v for v, _ in runners)
    res = {"points": len(pts), "intervals": len(pos), "speedsW": [], "found": [],
           "complete": True, "budget_cells": 0, "cells": 0, "impossible_cells": 0,
           "cycle_cells": 0}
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
        arcs = [z3.point_arc(p, v, R) for p in pts]
        cs = z3.cells(W, arcs)
        info = {"v": v, "width": (W[1] - W[0]) if W is not None else F(1), "cells": len(cs),
                "minbad": None, "st": {}, "cycle": None}
        for s in cs:
            res["cells"] += 1
            bad = [i for i in range(len(pts)) if not z3.in_arc(s, arcs[i])]
            cons = [tch[i] for i in bad]
            order, st = order_fix2(cons)
            info["st"][st] = info["st"].get(st, 0) + 1
            cyc = z3.find_cycle(cons)
            if st == "budget":
                res["budget_cells"] += 1
            if st == "impossible":
                res["impossible_cells"] += 1
                if cyc is not None:
                    res["cycle_cells"] += 1
            if info["minbad"] is None or len(bad) < info["minbad"]:
                info["minbad"] = len(bad)
                info["cycle"] = cyc
            if st == "ok":
                f = {"v": v, "s": s, "order": order, "bad": len(bad), "eta": None}
                f["eta"], _ = z3.verify(runners, R, order, v, s)
                res["found"].append(f)
                break
        res["speedsW"].append(info)
        if len(res["found"]) >= max_found:
            break
    return res


def sanity2():
    """The three toys of PREREG_rules_aq.md (S3a, S3b, S3c), decided with order_fix2."""
    lines = []
    ok = True
    rs, R = z3.TOY_A
    a = fix_points2(rs, R)
    good = (a["points"] == 1 and a["intervals"] == 0 and a["status"] == "ok"
            and a["eta"] is not None and not z2.covers(rs, R))
    ok = ok and good
    lines.append("S3a toy point fix: status=%s order=%s eta=%s -> %s" %
                 (a["status"], a["order"], a["eta"], "PASS" if good else "FAIL"))
    rs, R = z3.TOY_B
    b = fix_points2(rs, R)
    good = b["points"] == 6 and b["status"] == "impossible" and b["cycle"] is not None
    ok = ok and good
    lines.append("S3b toy cycle: status=%s cycle=%s -> %s" %
                 (b["status"], b["cycle"], "PASS" if good else "FAIL"))
    c = search2(rs, R, range(7, 14), max_found=10)
    fv = [f["v"] for f in c["found"]]
    good = fv == [7] and c["found"][0]["eta"] is not None and c["budget_cells"] == 0
    ok = ok and good
    lines.append("S3c toy extension: found=%s verified=%s -> %s" %
                 (fv, [f["eta"] is not None for f in c["found"]], "PASS" if good else "FAIL"))
    return ok, lines


# ------------------------------------------------------------------ part C: delete two, add one

def lmax_of(comps):
    return max([d - c for c, d in comps], default=F(0))


def vbound(L, R, vcap):
    """(largest speed v with v L < 2R, capped at vcap; capped flag)."""
    if L <= 0:
        return vcap, True
    vb = math.ceil(2 * F(R) / L) - 1
    if vb > vcap:
        return vcap, True
    return vb, False


def meet_all(x, y):
    if x is None or y is None:
        return None
    if x == ALL:
        return y
    if y == ALL:
        return x
    return z2.meet(x, y)


def single_arcs(runners, R, vcap):
    """{u: (C_u ordered, vb_u, capped_u, {v: W_u(v)} or None when C_u is empty)}."""
    R = F(R)
    out = {}
    for u, _ in runners:
        rest = [(v, s) for v, s in runners if v != u]
        comps = z2.order_comps(z2.uncovered(rest, R))
        if not comps:
            out[u] = (comps, vcap, True, None)
            continue
        vb, capped = vbound(lmax_of(comps), R, vcap)
        arcs = {}
        for v in range(1, vb + 1):
            w = z2.feasible_arc(comps, v, R)
            if w is not None:
                arcs[v] = w
        out[u] = (comps, vb, capped, arcs)
    return out


def _w(entry, v):
    arcs = entry[3]
    if arcs is None:
        return ALL
    return arcs.get(v)


def pair_scan(runners, R, vcap=3000, deadline=None, max_sweeps=800):
    """Exact decision of 'delete two runners, add one' at radius R (see module doc).
    Returns a dict; found lists every (del, v, s, cover) with a non-empty exact shift arc."""
    R = F(R)
    speeds = [v for v, _ in runners]
    sa = single_arcs(runners, R, vcap)
    res = {"redundant": [u for u in speeds if not sa[u][0]], "pairs": 0, "pairs_done": 0,
           "triples": 0, "sweeps": 0, "found": [], "complete": True, "capped_pairs": 0,
           "cands": [], "vb_max": max(sa[u][1] for u in speeds),
           "useful_runners": sum(1 for u in speeds if sa[u][3] is None or sa[u][3])}
    for u in res["redundant"]:
        rest = [(v, s) for v, s in runners if v != u]
        res["found"].append({"del": (u,), "v": None, "s": None, "cover": z2.covers(rest, R)})
    pairs = [(a, b) for i, a in enumerate(speeds) for b in speeds[i + 1:]]
    res["pairs"] = len(pairs)
    for a, b in pairs:
        if deadline is not None and time.time() > deadline:
            res["complete"] = False
            break
        ea, eb = sa[a], sa[b]
        vb = min(ea[1], eb[1])
        if ea[2] and eb[2]:
            res["capped_pairs"] += 1
        used = set(speeds) - {a, b}
        if ea[3] is None and eb[3] is None:
            vs = range(1, vb + 1)
        elif ea[3] is None:
            vs = sorted(eb[3])
        elif eb[3] is None:
            vs = sorted(ea[3])
        else:
            vs = sorted(set(ea[3]) & set(eb[3]))
        U = None
        rest = None
        for v in vs:
            if v > vb or v in used:
                continue
            if meet_all(_w(ea, v), _w(eb, v)) is None:
                continue
            res["triples"] += 1
            if len(res["cands"]) < 12:
                res["cands"].append((a, b, v))
            if U is None:
                if res["sweeps"] >= max_sweeps:
                    res["complete"] = False
                    break
                rest = [(x, s) for x, s in runners if x != a and x != b]
                U = z2.order_comps(z2.uncovered(rest, R))
                res["sweeps"] += 1
            if not U:
                s = F(0)
            else:
                arc = z2.feasible_arc(U, v, R)
                if arc is None:
                    continue
                s = ((arc[0] + arc[1]) / 2) % 1
            res["found"].append({"del": (a, b), "v": v, "s": s,
                                 "cover": z2.covers(rest + [(v, s)], R), "ncomps": len(U)})
        res["pairs_done"] += 1
    return res


def direct_pairs(runners, R, vcap):
    """Brute force for the sanity tier: every pair, every speed 1..vcap, exact on U_ab."""
    R = F(R)
    speeds = [v for v, _ in runners]
    out = set()
    for i, a in enumerate(speeds):
        for b in speeds[i + 1:]:
            rest = [(x, s) for x, s in runners if x != a and x != b]
            U = z2.order_comps(z2.uncovered(rest, R))
            used = set(speeds) - {a, b}
            for v in range(1, vcap + 1):
                if v in used:
                    continue
                if not U or z2.feasible_arc(U, v, R) is not None:
                    out.add((a, b, v))
    return out


# Speeds 1, 2, 3 at shift 0 plus speed 4 at shift 0 cover at 1/4 - 1/1000 (4 runners, radius
# above 1/5), and speeds 1, 2, 3 alone do not (t = 1/4). So deleting 5 and 6 and adding 4 works.
TOY_P = ([(1, F(0)), (2, F(0)), (3, F(0)), (5, F(1, 3)), (6, F(1, 5))], F(1, 4) - F(1, 1000))


def sanity_pairs(seed=5, trials=20, vcap=12):
    """S4: on TOY_P the scan must find (5, 6, add 4) with a verified cover.
    S5: on TOY_P and random toys the pruned scan must equal brute force (direct_pairs) exactly,
    with at least one positive, and every found shift must pass the exact sweep."""
    lines = []
    rs, R = TOY_P
    pr = pair_scan(rs, R, vcap=vcap)
    hit = any(f["del"] == (5, 6) and f["v"] == 4 and f["cover"] for f in pr["found"])
    s4 = hit and all(f["cover"] for f in pr["found"])
    lines.append("S4 toy delete-two-add-one: found=%d hit(5,6,+4)=%s -> %s" %
                 (len(pr["found"]), hit, "PASS" if s4 else "FAIL"))
    rnd = random.Random(seed)
    toys = [TOY_P]
    for _ in range(trials):
        speeds = rnd.sample(range(1, 11), 5)
        toys.append(([(v, F(rnd.randrange(60), 60)) for v in speeds],
                     F(1, 4) - F(rnd.randrange(1, 60), 1000)))
    mism = pos = badc = 0
    for rs, R in toys:
        pr = pair_scan(rs, R, vcap=vcap)
        got = set((f["del"][0], f["del"][1], f["v"]) for f in pr["found"] if len(f["del"]) == 2)
        exp = direct_pairs(rs, R, vcap)
        mism += len(got ^ exp)
        pos += len(exp)
        badc += sum(1 for f in pr["found"] if not f["cover"])
    s5 = mism == 0 and pos > 0 and badc == 0
    lines.append("S5 pruned vs brute force: toys=%d mismatches=%d positives=%d bad_covers=%d -> %s" %
                 (len(toys), mism, pos, badc, "PASS" if s5 else "FAIL"))
    return s4 and s5, lines


# ------------------------------------------------------------------ the probe

def probe_z4(label="Z4", budget=420):
    t0 = time.time()
    deadline = t0 + budget - 20
    lines = ["REPORT %s part B route 19v re-decided (order_fix2), part C route 19d n=78, stdlib" % label]
    status = []
    try:
        s_ok, sl = sanity2()
        lines.extend(sl)
        p_ok, pl = sanity_pairs()
        lines.extend(pl)
        status.append("S3=%s S4S5=%s" % ("PASS" if s_ok else "FAIL", "PASS" if p_ok else "FAIL"))
        r79 = z2.runners_fr(z2.CERT79)
        # ---- part B
        R = F(1, 81)
        pts, pos = z3.split_comps(z2.uncovered(r79, R))
        cons_all = [z3.touchers(r79, p, R) for p in pts]
        o0, st0 = order_fix2(cons_all)
        cyc0 = z3.find_cycle(cons_all)
        lines.append("B0 points-only (no added runner): %s cycle=%s" % (st0, cyc0))
        if cyc0:
            for x, y in zip(cyc0, cyc0[1:]):
                ps = [p for p, (a, b) in zip(pts, cons_all) if a == [x] and b == [y]]
                lines.append("B0 edge %d->%d at t=%s" % (x, y, ",".join(str(p) for p in ps[:4])))
        vb, capped = z2.speed_bound(pos, R)
        res = search2(r79, R, range(1, vb + 1), deadline=deadline)
        lines.append("B1 speeds 1..%d capped=%s complete=%s cells=%d budget_cells=%d "
                     "impossible_cells=%d cycle_cells=%d speeds_with_open_W=%d" %
                     (vb, capped, res["complete"], res["cells"], res["budget_cells"],
                      res["impossible_cells"], res["cycle_cells"], len(res["speedsW"])))
        for info in res["speedsW"][:6]:
            lines.append("B1 v=%d Wwidth=%.3e cells=%d minbad=%s st=%s cyc=%s" %
                         (info["v"], float(info["width"]), info["cells"], info["minbad"],
                          info["st"], info["cycle"]))
        vf = [f for f in res["found"] if f["eta"] is not None]
        if vf:
            f = vf[0]
            rank = {r: i for i, r in enumerate(f["order"])}
            moved = ",".join("%d:%d" % (u, rank[u]) for u, _ in r79 if rank.get(u, 0) > 0)
            lines.append("B1 FOUND v=%d s=%s eta=%s moved(u:rank)=%s" % (f["v"], f["s"], f["eta"], moved))
            status.append("B FOUND80 verified v=%d" % f["v"])
        elif res["found"]:
            status.append("B FIRST-ORDER-OK BUT NOT VERIFIED")
        elif not res["speedsW"]:
            status.append("B NO-OPEN-W")
        elif res["complete"] and res["budget_cells"] == 0 and s_ok:
            status.append("B NONE80-first-order")
        else:
            status.append("B UNDECIDED")
        # ---- part C
        R79 = F(1, 79)
        tc = time.time()
        lines.append("C0 cert79 covers at 1/79: %s" % z2.covers(r79, R79))
        pr = pair_scan(r79, R79, vcap=3000, deadline=deadline)
        lines.append("C1 redundant=%s useful_runners=%d vb_max=%d pairs=%d done=%d triples=%d "
                     "sweeps=%d capped_pairs=%d complete=%s sec=%.0f" %
                     (pr["redundant"], pr["useful_runners"], pr["vb_max"], pr["pairs"],
                      pr["pairs_done"], pr["triples"], pr["sweeps"], pr["capped_pairs"],
                      pr["complete"], time.time() - tc))
        lines.append("C1 first candidates (a,b,+v): %s" %
                     " ".join("%d,%d,+%d" % c for c in pr["cands"]))
        for f in pr["found"][:6]:
            lines.append("C1 FOUND del=%s v=%s s=%s cover=%s" % (f["del"], f["v"], f["s"], f["cover"]))
        good = [f for f in pr["found"] if f["cover"]]
        if good:
            f = good[0]
            status.append("C FOUND78 verified del=%s v=%s" % (f["del"], f["v"]))
        elif pr["complete"] and p_ok:
            status.append("C NONE78-d2a1%s" % (" (capped pairs=%d)" % pr["capped_pairs"]
                                               if pr["capped_pairs"] else ""))
        else:
            status.append("C INCOMPLETE")
    except Exception:
        lines.append("ERROR " + traceback.format_exc()[-900:])
        status.append("ERROR")
    lines.append("STATUS %s elapsed=%.0f" % (" | ".join(status), time.time() - t0))
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover
    print(probe_z4())
