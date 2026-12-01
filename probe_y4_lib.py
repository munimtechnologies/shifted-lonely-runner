# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19z: exact CP-SAT large-neighbourhood search around structured shifted Lonely Runner
certificates (pre-registered in PREREG_rules_an.md; replaces the annealers of routes 19y/19y2,
whose sanity tests failed: RESULTS_rules_al.md, RESULTS_rules_am.md).

One neighbourhood step: keep all runners but a free set fixed; take the part U of the circle that
the fixed runners leave uncovered; sample points of U (spacing a third of the shortest free arc,
plus exact counterexample points); ask CP-SAT for integer shifts j/K of the free runners that
cover as many sample points as possible (every coverage condition is an exact integer range of
j, computed in rational arithmetic whenever a float bound is within 1e-6 of an integer). If all
samples are covered, the whole configuration is checked: float gaps add their midpoints as new
samples, and a float cover is checked exactly in rational arithmetic (an exact gap point is added
as a new sample). The step ends with a candidate, with an exact cover, or with a proof (CP-SAT
status OPTIMAL and objective > 0) that no grid shifts of these free runners cover the sampled
points, hence none cover the circle.

The search accepts a step when the float cost (uncovered components + 50(n+1) x uncovered
measure) does not increase.
"""
import hashlib
import io
import json
import math
import os
import random
import tarfile
import time
import traceback
import urllib.request
from fractions import Fraction as F

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None

K = 25920  # grid of shifts j/K; 2^6 3^4 5 for the 79-runner certificate
TOL = 1e-12
REAL = 1e-10  # a float gap shorter than this is treated as a touching point


def set_K(k):
    global K
    K = int(k)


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
    """The 79-runner certificate as (speed, j) with shift j/K exactly (K must contain 324)."""
    out = []
    for v, s in CERT79:
        x = (F(s) % 1) * K
        if x.denominator != 1:
            raise ValueError("shift %s of speed %d is not on the grid" % (s, v))
        out.append((v, int(x)))
    return out


def fmt_runners(rs):
    return " ".join("%d:%d" % (v, j) for v, j in sorted(rs))


# ---------------------------------------------------------------- exact (standard library)

def exact_gap_fr(runners, R):
    """None if the open arcs {t : ||v t + s|| < R} (s a Fraction) cover the circle, else an
    uncovered time (exact; same sweep as verify_cover.py)."""
    R = F(R)
    ivs = []
    for v, s in runners:
        v = int(v)
        s = F(s) % 1
        for k in range(-1, v + 2):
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


def exact_first_gap(runners, R):
    return exact_gap_fr([(v, F(int(j) % K, K)) for v, j in runners], R)


def covers_exact(v, j, t, R):
    """True if runner (v, j/K) is strictly within R of an integer at the exact time t."""
    x = (v * F(t) + F(int(j) % K, K)) % 1
    return min(x, 1 - x) < F(R)


def cover_range(v, t, tf, r, R):
    """Integers j with ||v t + j/K|| < R, as a range lo..hi to be read mod K (hi - lo < K).
    t is a float and tf the exact Fraction it stands for; the exact value is used whenever a
    float bound is within 1e-6 of an integer."""
    zl = K * (-v * t - r)
    zh = K * (-v * t + r)
    if abs(zl - round(zl)) < 1e-6 or abs(zh - round(zh)) < 1e-6:
        zl = K * (-v * F(tf) - F(R))
        zh = K * (-v * F(tf) + F(R))
    return math.floor(zl) + 1, math.ceil(zh) - 1


def cyc(lo, hi):
    """The cyclic range lo..hi mod K as a sorted list of 1 or 2 closed intervals in [0, K-1]."""
    w = hi - lo
    if w < 0:
        return []
    if w >= K - 1:
        return [(0, K - 1)]
    a = lo % K
    b = a + w
    if b <= K - 1:
        return [(a, b)]
    return [(0, b - K), (a, K - 1)]


# ---------------------------------------------------------------- float machinery (numpy)

def arcs(v, j, r):
    s = (int(j) % K) / K
    k = np.arange(-1, int(v) + 2, dtype=np.float64)
    c = (k - s) / v
    h = r / v
    return c - h, c + h


def _stack(runners, r):
    Ls, Hs, Os = [], [], []
    for q, (v, j) in enumerate(runners):
        lo, hi = arcs(v, j, r)
        Ls.append(lo)
        Hs.append(hi)
        Os.append(np.full(len(lo), q, dtype=np.int64))
    return np.concatenate(Ls), np.concatenate(Hs), np.concatenate(Os)


def _gaps(L, H):
    order = np.argsort(L, kind="stable")
    L = L[order]
    H = H[order]
    run = np.maximum.accumulate(H)
    a = run[:-1]
    b = L[1:]
    m = (b >= a - TOL) & (a < 1.0) & (b > 0.0)
    a = np.maximum(a[m], 0.0)
    b = np.minimum(b[m], 1.0)
    return a, np.maximum(b, a)


def gap_list(runners, r):
    """Uncovered components (a_i, b_i) in [0, 1] of the union of open arcs (touching points
    included as components of length 0)."""
    L, H, _ = _stack(runners, r)
    return _gaps(L, H)


def cost_of(a, b, lam):
    return len(a) + lam * float((b - a).sum())


def real_count(a, b):
    return int(((b - a) > REAL).sum())


def private_meas(runners, r):
    L, H, O = _stack(runners, r)
    a, b = _gaps(L, H)
    base = float((b - a).sum())
    out = np.zeros(len(runners))
    for q in range(len(runners)):
        m = O != q
        a2, b2 = _gaps(L[m], H[m])
        out[q] = float((b2 - a2).sum()) - base
    return out


def choose_free(rs, r, a, b, k, rng, priv, force=()):
    """Free set: runners whose arcs nearly reach a few current gaps (smallest phase distance),
    then runners with the least private coverage, in random order among the lowest 2k."""
    V = np.array([float(v) for v, _ in rs])
    S = np.array([(int(j) % K) / K for _, j in rs])
    chosen = [int(q) for q in force]
    gaps = list(zip(a.tolist(), b.tolist()))
    rng.shuffle(gaps)
    per = 3
    for x, y in gaps[:max(1, k // (2 * per))]:
        t = (0.5 * (x + y)) % 1.0
        ph = np.mod(V * t + S, 1.0)
        d = np.minimum(ph, 1.0 - ph)
        cnt = 0
        for q in np.argsort(d, kind="stable")[:8].tolist():
            if q not in chosen and rng.random() < 0.8:
                chosen.append(q)
                cnt += 1
                if cnt >= per or len(chosen) >= k:
                    break
        if len(chosen) >= k:
            break
    low = np.argsort(priv, kind="stable")[:max(2 * k, 8)].tolist()
    rng.shuffle(low)
    for q in low:
        if len(chosen) >= k:
            break
        if q not in chosen:
            chosen.append(q)
    return chosen[:k]


# ---------------------------------------------------------------- CP-SAT neighbourhood

def _m(obj, snake, camel):
    f = getattr(obj, snake, None)
    return f if f is not None else getattr(obj, camel)


def sample_points(fixed, free_speeds, r, max_pts):
    a, b = gap_list(fixed, r)
    vmax = max(free_speeds)
    h = (2.0 * r / vmax) / 3.0
    total = float((b - a).sum())
    if total / h > max_pts:
        h = total / max_pts
    pts = []
    for x, y in zip(a.tolist(), b.tolist()):
        L = y - x
        if L <= REAL:
            continue
        m = int(L / h) + 1
        for q in range(m):
            t = x + (q + 0.5) * L / m
            pts.append((t, F(t)))
    return pts, len(a), total


def solve_points(rs, free, pts, r, R, time_limit, workers, seed):
    """CP-SAT: shifts of the free runners covering as many sample points as possible.
    Returns (status name, new runners or None, objective, n_lits)."""
    from ortools.sat.python import cp_model
    Dom = getattr(cp_model, "Domain", None)
    if Dom is None:
        from ortools.util.python.sorted_interval_list import Domain as Dom
    from_iv = _m(Dom, "from_intervals", "FromIntervals")
    md = cp_model.CpModel()
    nb = _m(md, "new_bool_var", "NewBoolVar")
    ni = _m(md, "new_int_var", "NewIntVar")
    bor = _m(md, "add_bool_or", "AddBoolOr")
    ind = _m(md, "add_linear_expression_in_domain", "AddLinearExpressionInDomain")
    hint = _m(md, "add_hint", "AddHint")
    J = {}
    for q in free:
        J[q] = ni(0, K - 1, "j%d" % q)
        hint(J[q], int(rs[q][1]) % K)
    lit = {}
    us = []
    for p, (t, tf) in enumerate(pts):
        ors = []
        for q in free:
            v = rs[q][0]
            lo, hi = cover_range(v, t, tf, r, R)
            iv = tuple(cyc(lo, hi))
            if not iv:
                continue
            key = (q, iv)
            bv = lit.get(key)
            if bv is None:
                bv = nb("c%d" % len(lit))
                c = ind(J[q], from_iv([list(x) for x in iv]))
                _m(c, "only_enforce_if", "OnlyEnforceIf")(bv)
                lit[key] = bv
            ors.append(bv)
        u = nb("u%d" % p)
        us.append(u)
        bor(ors + [u])
    if us:
        _m(md, "minimize", "Minimize")(sum(us))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(max(time_limit, 0.5))
    try:
        solver.parameters.num_workers = int(workers)
    except (AttributeError, ValueError):
        solver.parameters.num_search_workers = int(workers)
    try:
        solver.parameters.random_seed = int(seed) % 1000003
    except Exception:
        pass
    st = _m(solver, "solve", "Solve")(md)
    name = _m(solver, "status_name", "StatusName")(st)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return name, None, None, len(lit)
    val = _m(solver, "value", "Value")
    new = [tuple(x) for x in rs]
    for q in free:
        new[q] = (rs[q][0], int(val(J[q])))
    obj = int(round(_m(solver, "objective_value", "ObjectiveValue"))) if us else 0
    return name, new, obj, len(lit)


def step(rs, free, r, R, deadline, workers, seed, tl=8.0, max_pts=1500, max_it=8, max_exact=4):
    """One neighbourhood with point CEGAR. Returns a dict: kind in FOUND, PROVEN (OPTIMAL with
    objective > 0), BEST (objective > 0, not proven), ZERO (samples covered, circle not), NONE."""
    fs = set(free)
    fixed = [rs[q] for q in range(len(rs)) if q not in fs]
    pts, ncomp, umeas = sample_points(fixed, [rs[q][0] for q in free], r, max_pts)
    out = {"kind": "NONE", "rs": None, "obj": None, "it": 0, "pts0": len(pts), "U": umeas,
           "exact": 0, "lits": 0}
    extra = []
    for it in range(max_it):
        left = deadline - time.time()
        if left < 1.0:
            break
        out["it"] = it + 1
        name, new, obj, nl = solve_points(rs, free, pts + extra, r, R, min(tl, left), workers,
                                          seed + it)
        out["lits"] = nl
        if new is None:
            out["kind"] = "NONE:" + name
            return out
        out["rs"] = new
        out["obj"] = obj
        if obj > 0:
            out["kind"] = "PROVEN" if name == "OPTIMAL" else "BEST"
            return out
        a, b = gap_list(new, r)
        realm = (b - a) > REAL
        if realm.any():
            mids = (0.5 * (a[realm] + b[realm])).tolist()[:300]
            extra += [(t, F(t)) for t in mids]
            out["kind"] = "ZERO"
            continue
        if out["exact"] >= max_exact:
            out["kind"] = "ZERO"
            return out
        out["exact"] += 1
        g = exact_first_gap(new, R)
        if g is None:
            out["kind"] = "FOUND"
            return out
        if any(covers_exact(v, j, g, R) for v, j in fixed):
            out["kind"] = "ZERO"  # cannot happen for a true gap; stop rather than loop
            return out
        extra.append((float(g), g))
        out["kind"] = "ZERO"
    return out


def lns(start, r, R, budget, seed, ks=(10, 13, 16), workers=None, tl=6.0, force=(), max_pts=1500):
    """Large-neighbourhood search from `start` (list of (speed, j)). Returns a dict with the
    best configuration, its float cost and counters."""
    if workers is None:
        workers = max(1, min(6, os.cpu_count() or 2))
    rng = random.Random(seed)
    t0 = time.time()
    deadline = t0 + budget
    cur = [tuple(x) for x in start]
    n = len(cur)
    lam = 50.0 * (n + 1)
    a, b = gap_list(cur, r)
    cost = cost_of(a, b, lam)
    st = {"start": (len(a), float((b - a).sum())), "nb": 0, "proven": 0, "best_nb": 0, "zero": 0,
          "acc": 0, "imp": 0, "exact": 0, "found": None, "none": 0, "maxk": 0, "maxpts": 0}
    best = (cost, cur, len(a), float((b - a).sum()))
    while time.time() < deadline - 2.0:
        priv = private_meas(cur, r)
        k = rng.choice(ks)
        free = choose_free(cur, r, a, b, k, rng, priv, force)
        st["maxk"] = max(st["maxk"], len(free))
        res = step(cur, free, r, R, deadline - 1.0, workers, rng.randrange(1 << 20), tl=tl,
                   max_pts=max_pts)
        st["nb"] += 1
        st["exact"] += res["exact"]
        st["maxpts"] = max(st["maxpts"], res["pts0"])
        if res["kind"] == "FOUND":
            st["found"] = res["rs"]
            best = (0.0, res["rs"], 0, 0.0)
            break
        if res["kind"] == "PROVEN":
            st["proven"] += 1
        elif res["kind"] == "BEST":
            st["best_nb"] += 1
        elif res["kind"] == "ZERO":
            st["zero"] += 1
        else:
            st["none"] += 1
        new = res["rs"]
        if new is None:
            continue
        a2, b2 = gap_list(new, r)
        c2 = cost_of(a2, b2, lam)
        if c2 <= cost + 1e-12:
            if c2 < cost - 1e-12:
                st["imp"] += 1
            st["acc"] += 1
            cur, a, b, cost = new, a2, b2, c2
            if c2 < best[0]:
                best = (c2, cur, len(a2), float((b2 - a2).sum()))
        if len(a) == 0 or real_count(a, b) == 0:
            g = exact_first_gap(cur, R)
            st["exact"] += 1
            if g is None:
                st["found"] = cur
                best = (0.0, cur, 0, 0.0)
                break
    st["best"] = best
    st["sec"] = time.time() - t0
    return st


def lns_line(tag, name, st):
    b = st["best"]
    return ("%s %s start=%d/%.3g best=%d/%.3g nb=%d proven=%d bestnb=%d zero=%d none=%d acc=%d imp=%d "
            "exact=%d maxk=%d maxpts=%d sec=%.0f found=%s"
            % (tag, name, st["start"][0], st["start"][1], b[2], b[3], st["nb"], st["proven"],
               st["best_nb"], st["zero"], st["none"], st["acc"], st["imp"], st["exact"], st["maxk"],
               st["maxpts"], st["sec"], st["found"] is not None))


def deletion_ranks(cert, r, lam):
    ranks = []
    for q in range(len(cert)):
        a, b = gap_list(cert[:q] + cert[q + 1:], r)
        ranks.append((cost_of(a, b, lam), len(a), float((b - a).sum()), cert[q][0], q))
    ranks.sort()
    return ranks


# ---------------------------------------------------------------- probe Y4 (sanity + n = 78)

def perturbed79():
    """The same three randomised runners as probes Y1 and Y2 (speeds 9, 136, 30)."""
    c79 = cert79()
    rng = random.Random(19)
    st = [list(x) for x in c79]
    moved = rng.sample(range(len(st)), 3)
    for q in moved:
        st[q][1] = rng.randrange(K)
    return [tuple(x) for x in st], moved


def probe_y4(label, budget=450, seed=41):
    out = ["REPORT %s K=25920 cpu=%s" % (label, os.cpu_count())]
    t0 = time.time()
    summary = []
    try:
        if np is None:
            return "REPORT numpy missing"
        set_K(25920)
        c79 = cert79()
        pert, moved = perturbed79()
        a, b = gap_list(pert, 1.0 / 80)
        out.append("PERT moved=%s comps=%d real=%d meas=%.3g" % (
            ",".join(str(c79[q][0]) for q in moved), len(a), real_count(a, b), float((b - a).sum())))
        # S1: oracle neighbourhood = the 3 moved runners + 5 runners of least private coverage
        try:
            priv = private_meas(pert, 1.0 / 80)
            free = list(moved)
            for q in np.argsort(priv, kind="stable").tolist():
                if len(free) >= 8:
                    break
                if q not in free:
                    free.append(q)
            res = step(pert, free, 1.0 / 80, F(1, 80), time.time() + 40, max(1, min(6, os.cpu_count() or 2)),
                       seed, tl=20.0, max_it=12, max_exact=6)
            out.append("S1 free=%s kind=%s it=%d pts0=%d U=%.3g obj=%s exact=%d lits=%d sec=%.0f" % (
                ",".join(str(pert[q][0]) for q in free), res["kind"], res["it"], res["pts0"], res["U"],
                res["obj"], res["exact"], res["lits"], time.time() - t0))
            summary.append("S1=%s" % (res["kind"] == "FOUND"))
        except Exception:
            tb = traceback.format_exc().strip().splitlines()
            out.append("ERRS1 " + " | ".join(tb[-5:]))
            summary.append("S1=ERROR")
        # S2: blind LNS from the perturbed certificate
        try:
            st = lns(pert, 1.0 / 80, F(1, 80), 70.0, seed + 1)
            out.append(lns_line("S2", "pert79", st))
            summary.append("S2=%s" % (st["found"] is not None))
        except Exception:
            tb = traceback.format_exc().strip().splitlines()
            out.append("ERRS2 " + " | ".join(tb[-5:]))
            summary.append("S2=ERROR")
        # n = 78 at radius 1/79 from single deletions of the 79-runner certificate
        n = 78
        r = 1.0 / 79
        lam = 50.0 * (n + 1)
        ranks = deletion_ranks(c79, r, lam)
        out.append("DEL " + " ".join("%d:%d/%.2g" % (x[3], x[1], x[2]) for x in ranks[:6]))
        overall = None
        dels = [x[3] for x in ranks[:4]]
        for idx, d in enumerate(dels):
            left = budget - (time.time() - t0) - 10
            per = left / (len(dels) - idx)
            if per < 15:
                break
            start = [x for x in c79 if x[0] != d]
            try:
                st = lns(start, r, F(1, 79), per, seed + 10 + idx)
            except Exception:
                tb = traceback.format_exc().strip().splitlines()
                out.append("ERRL%d " % idx + " | ".join(tb[-5:]))
                continue
            out.append(lns_line("L%d" % idx, "del=%d" % d, st))
            if st["found"] is not None:
                out.append("FOUND78 R=1/79 K=%d %s" % (K, fmt_runners(st["found"])))
                overall = st
                break
            if overall is None or st["best"][0] < overall["best"][0]:
                overall = st
        if overall is not None and overall["found"] is None:
            bb = overall["best"]
            out.append("BEST78 comps=%d meas=%.3g K=%d %s" % (bb[2], bb[3], K, fmt_runners(bb[1])))
        f78 = overall is not None and overall["found"] is not None
        summary.append("found78=%s" % f78)
        if overall is not None:
            summary.append("best78=%d/%.3g" % (overall["best"][2], overall["best"][3]))
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        out.append("ERROR " + " | ".join(tb[-6:]))
    out.append("STATUS %s %s elapsed=%.0f" % (label, " ".join(summary), time.time() - t0))
    return "\n".join(out)


# ---------------------------------------------------------------- Callens's n = 63 certificate

CALLENS_URL = "https://zenodo.org/records/24051700/files/slr_ext_n63_2026-10-25.tar.gz?download=1"
CALLENS_MEMBER = "data/certificates/cert_n063.json"
CALLENS_SHA256 = "9ee9c38fd930f77034a2e1839347108f7206c1d11af7bc30b66e3daff3de78e9"


def fetch_callens(timeout=60):
    req = urllib.request.Request(CALLENS_URL, headers={"User-Agent": "shifted-lonely-runner-probe"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    names = [m.name for m in tf.getmembers() if m.isfile() and m.name.endswith(CALLENS_MEMBER)]
    if not names:
        other = [m.name for m in tf.getmembers() if "cert_n063" in m.name]
        raise ValueError("member not found; similar: %s" % other[:4])
    names.sort(key=len)
    raw = tf.extractfile(tf.getmember(names[0])).read()
    return raw, len(data), names[0]


SPEED_KEYS = ("v", "vs", "vel", "speed", "speeds", "velocity", "velocities")
SHIFT_KEYS = ("a", "as", "ai", "a_i", "s", "alpha", "alphas", "shift", "shifts", "phase", "phases",
              "offset", "offsets", "numerators")
DEN_KEYS = ("den", "denom", "denominator", "shift_denominator", "modulus", "q", "D", "M", "L")


def _is_speedkey(k):
    k = str(k).lower()
    return k in SPEED_KEYS or "veloc" in k or "speed" in k


def _is_shiftkey(k):
    k = str(k).lower()
    return k in SHIFT_KEYS or "shift" in k or "phase" in k


def _scalar(x):
    return isinstance(x, (int, float, str)) and not isinstance(x, bool)


def _walk(o, depth=0):
    yield o
    if depth > 6:
        return
    if isinstance(o, dict):
        for v in o.values():
            for z in _walk(v, depth + 1):
                yield z
    elif isinstance(o, list):
        for v in o[:400]:
            if isinstance(v, (dict, list)):
                for z in _walk(v, depth + 1):
                    yield z


def _raw_pairs(obj):
    cands = []
    for node in _walk(obj):
        if isinstance(node, dict):
            sk = [k for k, v in node.items() if _is_speedkey(k) and isinstance(v, list) and v and all(_scalar(y) for y in v)]
            hk = [k for k, v in node.items() if _is_shiftkey(k) and isinstance(v, list) and v and all(_scalar(y) for y in v)]
            for a in sk:
                for b in hk:
                    if len(node[a]) == len(node[b]):
                        cands.append((list(node[a]), list(node[b])))
            if len(node) >= 2 and all(str(k).isdigit() and _scalar(v) for k, v in node.items()):
                cands.append(([int(k) for k in node], [node[k] for k in node]))
        if isinstance(node, list) and len(node) >= 2:
            if all(isinstance(x, list) and len(x) >= 2 and _scalar(x[0]) and _scalar(x[1]) for x in node):
                cands.append(([x[0] for x in node], [x[1] for x in node]))
            if all(isinstance(x, dict) for x in node):
                ks = [k for k in node[0] if _is_speedkey(k)]
                hs = [k for k in node[0] if _is_shiftkey(k)]
                if ks and hs and all(ks[0] in x and hs[0] in x for x in node):
                    cands.append(([x[ks[0]] for x in node], [x[hs[0]] for x in node]))
    return cands


def _dens(obj):
    out = []
    for node in _walk(obj):
        if isinstance(node, dict):
            for k, v in node.items():
                if str(k) in DEN_KEYS or str(k).lower() in DEN_KEYS:
                    if isinstance(v, int) and not isinstance(v, bool) and v > 1:
                        out.append(v)
    return out


def parse_cert(obj, extra_dens=(520,)):
    """(runners as (speed, Fraction shift), description) for the first reading of the JSON whose
    runners cover the circle exactly at radius 1/(n+1). Raises ValueError if none does."""
    dens = []
    for d in _dens(obj) + list(extra_dens) + [1]:
        if d not in dens:
            dens.append(d)
    tried = []
    for speeds, shifts in _raw_pairs(obj):
        try:
            vs = [int(x) for x in speeds]
        except Exception:
            continue
        if len(set(vs)) != len(vs) or min(vs) <= 0:
            continue
        readings = []
        if all(isinstance(x, str) for x in shifts):
            try:
                readings.append(("str", [F(x) for x in shifts]))
            except Exception:
                pass
        elif all(isinstance(x, int) for x in shifts):
            for d in dens:
                readings.append(("int/%d" % d, [F(x, d) for x in shifts]))
        else:
            try:
                readings.append(("float", [F(str(x)).limit_denominator(100000) for x in shifts]))
            except Exception:
                pass
        for name, fr in list(readings):
            readings.append((name + "*v", [F(v) * s for v, s in zip(vs, fr)]))
        n = len(vs)
        for name, fr in readings:
            tried.append("%d:%s" % (n, name))
            rs = list(zip(vs, fr))
            if exact_gap_fr(rs, F(1, n + 1)) is None:
                return rs, "n=%d reading=%s" % (n, name)
    raise ValueError("no reading covers; tried %s" % ",".join(tried[:12]))


def grid_for(fracs, target=25000, cap=100000):
    l = 1
    for s in fracs:
        d = (F(s) % 1).denominator
        l = l * d // math.gcd(l, d)
    if l > cap:
        raise ValueError("lcm of denominators %d too large" % l)
    return l * max(1, target // l)


# ---------------------------------------------------------------- probe Y5 (n = 62, fallback n = 80)

def probe_y5(label, budget=450, seed=53):
    out = ["REPORT %s cpu=%s" % (label, os.cpu_count())]
    t0 = time.time()
    summary = []
    ok63 = False
    try:
        if np is None:
            return "REPORT numpy missing"
        try:
            raw, nbytes, member = fetch_callens()
            sha = hashlib.sha256(raw).hexdigest()
            out.append("NET ok tar=%d bytes=%d sha_ok=%s" % (nbytes, len(raw), sha == CALLENS_SHA256))
            head = raw[:200].decode("utf-8", "replace")
            out.append("HEAD " + "".join(ch if 32 <= ord(ch) < 127 else " " for ch in head))
            obj = json.loads(raw.decode("utf-8"))
            rs, desc = parse_cert(obj)
            Kc = grid_for([s for _, s in rs])
            set_K(Kc)
            c63 = [(v, int((F(s) % 1) * Kc)) for v, s in rs]
            n0 = len(c63)
            ex = exact_first_gap(c63, F(1, n0 + 1)) is None
            a, b = gap_list(c63, 1.0 / (n0 + 1))
            out.append("CERT %s maxv=%d K=%d exact_cover=%s float_comps=%d sec=%.0f"
                       % (desc, max(v for v, _ in c63), Kc, ex, len(a), time.time() - t0))
            ok63 = ex and len(a) == 0
        except Exception as e:
            out.append("ERROR63 %s: %s" % (type(e).__name__, str(e)[:200]))
        summary.append("cert63=%s" % ok63)
        if ok63:
            n = n0 - 1
            r = 1.0 / (n + 1)
            lam = 50.0 * (n + 1)
            ranks = deletion_ranks(c63, r, lam)
            out.append("DEL " + " ".join("%d:%d/%.2g" % (x[3], x[1], x[2]) for x in ranks[:6]))
            overall = None
            dels = [x[3] for x in ranks[:3]]
            for idx, d in enumerate(dels):
                left = budget - (time.time() - t0) - 10
                per = left / (len(dels) - idx)
                if per < 15:
                    break
                start = [x for x in c63 if x[0] != d]
                try:
                    st = lns(start, r, F(1, n + 1), per, seed + idx)
                except Exception:
                    tb = traceback.format_exc().strip().splitlines()
                    out.append("ERRC%d " % idx + " | ".join(tb[-5:]))
                    continue
                out.append(lns_line("C%d" % idx, "del=%d" % d, st))
                if st["found"] is not None:
                    out.append("FOUND%d R=1/%d K=%d %s" % (n, n + 1, K, fmt_runners(st["found"])))
                    overall = st
                    break
                if overall is None or st["best"][0] < overall["best"][0]:
                    overall = st
            if overall is not None and overall["found"] is None:
                bb = overall["best"]
                out.append("BEST%d comps=%d meas=%.3g K=%d %s" % (n, bb[2], bb[3], K, fmt_runners(bb[1])))
            if overall is not None:
                summary.append("found%d=%s best=%d/%.3g" % (n, overall["found"] is not None,
                                                           overall["best"][2], overall["best"][3]))
        else:
            # fallback: n = 80 at radius 1/81, the 79-runner certificate plus one new speed
            set_K(25920)
            c79 = cert79()
            n = 80
            r = 1.0 / 81
            a, b = gap_list(c79, r)
            out.append("C79AT81 comps=%d real=%d meas=%.3g" % (len(a), real_count(a, b), float((b - a).sum())))
            used = set(v for v, _ in c79)
            news = [u for u in (4, 16, 20, 40) if u not in used]
            overall = None
            for idx, u in enumerate(news):
                left = budget - (time.time() - t0) - 10
                per = left / (len(news) - idx)
                if per < 15:
                    break
                start = c79 + [(u, 0)]
                try:
                    st = lns(start, r, F(1, 81), per, seed + idx, force=(len(start) - 1,))
                except Exception:
                    tb = traceback.format_exc().strip().splitlines()
                    out.append("ERRA%d " % idx + " | ".join(tb[-5:]))
                    continue
                out.append(lns_line("A%d" % idx, "add=%d" % u, st))
                if st["found"] is not None:
                    out.append("FOUND80 R=1/81 K=%d %s" % (K, fmt_runners(st["found"])))
                    overall = st
                    break
                if overall is None or st["best"][0] < overall["best"][0]:
                    overall = st
            if overall is not None:
                summary.append("found80=%s best=%d/%.3g" % (overall["found"] is not None,
                                                           overall["best"][2], overall["best"][3]))
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        out.append("ERROR " + " | ".join(tb[-6:]))
    out.append("STATUS %s %s elapsed=%.0f" % (label, " ".join(summary), time.time() - t0))
    return "\n".join(out)
