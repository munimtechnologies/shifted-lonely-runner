# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19v (PREREG_rules_ae.md): an independent re-check of INFEASIBLE fixed-base results.

Routes 19g-19n decide a finite menu INFEASIBLE when CP-SAT (top_p.solve_feas) finds no rule that
satisfies the class clauses collected for it (top_g.class_clauses_g over top_o.z_intervals). That
chain has three parts that could hide a bug: the clause builder, the CP-SAT model, and CP-SAT
itself. This module re-checks a decided tier with code written separately from all three:

  1. menu_v:      the menu (touchable, fixed, added speeds), rebuilt from its definition;
  2. intervals_v: for a runner (w, s0 + b delta) and a class (q, k), the z in [-1, 1] at which the
                  runner is within rho delta of an integer at t = (k + delta z)/q, from the
                  runner's position w t + s0 + b delta (exact fractions);
  3. clauses_v:   every elementary z-segment not covered by a fixed runner gives one clause (the
                  set of menu options covering it, or q left untouched), with a counting sweep;
  4. cnf_v:       a CNF of "a rule of gain >= g in the menu satisfies every clause": exactly one
                  of removed / untouched / one rephasing per touchable speed (pairwise), at most
                  one shift per added speed (pairwise), and removed - added >= g as a totalizer
                  (Bailleux-Boufkhad 2003), not the sequential counter of sat_f.py;
  5. CDCL SAT solvers (CaDiCaL, Glucose, ... via python-sat, sat_f.solve_portfolio) instead of
     CP-SAT.

UNSAT re-confirms the tier: no rule of gain >= g in the menu satisfies the clauses of the saved
class ids, hence none passes the exact fixed-base test. SAT would contradict the original run and
is reported as DISAGREE with the rule the solver proposes. A sanity tier holds a known rule (the
n = 79 variant found in menu h(405) at N = 80): the rule must satisfy every rebuilt clause, the CNF
with the rule's literals as units must be SAT, and with gain 2 demanded it must be UNSAT.
Where top_g / top_j import, the rebuilt menus and the minimal clause sets of each class are also
compared with the original builder's (a cross-check, not needed for the verdict).

What it does not re-check: that the class ids cover the exact fixed-base test (it does not need
to: clauses of any responsible class are necessary conditions, so UNSAT over a subset is a proof),
and the four global checks of FOUND rules (not used here).
"""
import json
import math
import os
import re
import tempfile
import time
from fractions import Fraction as F

HALVES = tuple(F(j, 2) for j in range(-4, 5))
S0_T = (F(0), F(1, 2))
S0_A = (F(1, 4), F(3, 4))


# ------------------------------------------------------------------ menus

def smooth5(x):
    for p in (2, 3, 5):
        while x % p == 0:
            x //= p
    return x == 1


def strip23(N):
    m = N
    for p in (2, 3):
        while m % p == 0:
            m //= p
    return m


def divs(D):
    return [a for a in range(1, D + 1) if D % a == 0]


def menu_v(kind, N, D):
    """(touch, fixed, added) of menu h(D) (= route 19g's g(D)) or j(D) at base N, 5-smooth."""
    top = 2 * N
    touch = set(w for w in range(4, top + 1, 4) if smooth5(w))
    if smooth5(top):
        touch.add(top)
    if kind == "j":
        m = strip23(N)
        touch.add(top)
        a = 4
        while m * a <= top:
            v = m * a
            while v <= top:
                touch.add(v)
                v *= 3
            a *= 2
        added = sorted(set(x for d in divs(D) for x in (d, m * d) if x <= top + 1))
    elif kind in ("h", "g"):
        added = [d for d in divs(D) if d <= top + 1]
    else:
        raise ValueError(kind)
    touch = sorted(touch)
    fixed = [w for w in range(2, top + 1, 2) if w not in touch]
    return touch, fixed, added


def parse_tag(tag):
    """'h75d2025' -> ('h', 75, 1, 2025); 'h80g2d225' -> ('h', 80, 2, 225); 'j75d45'."""
    mt = re.fullmatch(r"([hjg])(\d+)(?:g(\d+))?d(\d+)", tag)
    if not mt:
        raise ValueError(tag)
    return mt.group(1), int(mt.group(2)), int(mt.group(3) or 1), int(mt.group(4))


def rho_v(N, g):
    """rho = r (N + 1), r = 128 / (128 (n + 1) + 1), n = N - g."""
    n = N - g
    return F(128, 128 * (n + 1) + 1) * (N + 1)


def options(touch, added):
    """[(key, speed, s0, beta)]: ('u', w) untouched, ('e', w, s0, b) rephased, ('o', a, s0, b)."""
    out = []
    for w in touch:
        out.append((("u", w), w, F(0), F(0)))
        for s0 in S0_T:
            for b in HALVES:
                if s0 == 0 and b == 0:
                    continue
                out.append((("e", w, s0, b), w, s0, b))
    for a in added:
        for s0 in S0_A:
            for b in HALVES:
                out.append((("o", a, s0, b), a, s0, b))
    return out


# ------------------------------------------------------------------ clauses

def intervals_v(w, s0, b, q, k, N, rho):
    """Closed z-intervals of positive length in [-1, 1] on which the runner of speed w and shift
    s0 + b/(N+1) is within rho/(N+1) of an integer at time t = (k + z/(N+1))/q."""
    d = N + 1
    s0, b, rho = F(s0), F(b), F(rho)
    p0 = F(w * k, q) + s0 + b / d      # position at z = 0
    c = F(w, q * d)                    # d position / d z
    r = rho / d
    out = []
    for J in range(math.floor(p0 - c - r), math.ceil(p0 + c + r) + 1):
        lo = max((J - r - p0) / c, F(-1))
        hi = min((J + r - p0) / c, F(1))
        if lo < hi:
            out.append((lo, hi))
    return out


def clauses_v(q, k, N, rho, touch, fixed, added, opts=None):
    """Set of frozensets of option keys: one per elementary segment of [-1, 1] that no fixed
    runner covers (the options covering it; an empty set means q cannot be touched)."""
    opts = opts if opts is not None else options(touch, added)
    ivs = []
    fx = []
    for w in fixed:
        fx.extend(intervals_v(w, 0, 0, q, k, N, rho))
    for key, w, s0, b in opts:
        for lo, hi in intervals_v(w, s0, b, q, k, N, rho):
            ivs.append((lo, hi, key))
    pts = sorted({F(-1), F(1)} | {x for lo, hi, _ in ivs for x in (lo, hi)}
                 | {x for lo, hi in fx for x in (lo, hi)})
    idx = {p: i for i, p in enumerate(pts)}
    start = [[] for _ in pts]
    stop = [[] for _ in pts]
    fdelta = [0] * len(pts)
    for lo, hi, key in ivs:
        start[idx[lo]].append(key)
        stop[idx[hi]].append(key)
    for lo, hi in fx:
        fdelta[idx[lo]] += 1
        fdelta[idx[hi]] -= 1
    active = {}
    fcount = 0
    out = set()
    for j in range(len(pts) - 1):
        for key in stop[j]:
            active[key] -= 1
            if active[key] == 0:
                del active[key]
        for key in start[j]:
            active[key] = active.get(key, 0) + 1
        fcount += fdelta[j]
        if fcount == 0:
            out.add(frozenset(active))
    return out


def minimal(sets):
    """The inclusion-minimal members of a collection of sets (as a set of frozensets)."""
    kept = []
    for s in sorted(set(frozenset(x) for x in sets), key=len):
        if not any(t <= s for t in kept):
            kept.append(s)
    return set(kept)


def valid_class(q, k, touch):
    """A class id is usable when q is touchable, 0 <= k < q and gcd(k, q/2) = 1."""
    return q in touch and q % 2 == 0 and 0 <= k < q and math.gcd(k, q // 2) == 1


# ------------------------------------------------------------------ rules

def rule_keys(rule_json, touch, added):
    """(keys, removed, touched) of a rule given as JSON (removed list, rephased/added dicts of
    [s0, beta] strings). Raises ValueError if the rule leaves the menu."""
    removed = sorted(int(w) for w in rule_json.get("removed", []))
    reph = {int(w): (F(s0) % 1, F(b)) for w, (s0, b) in rule_json.get("rephased", {}).items()}
    add = {int(a): (F(s0) % 1, F(b)) for a, (s0, b) in rule_json.get("added", {}).items()}
    tset = set(touch)
    keys = set()
    for w in removed:
        if w not in tset:
            raise ValueError("removed %d not touchable" % w)
    for w, (s0, b) in reph.items():
        if w not in tset or s0 not in S0_T or b not in HALVES or (s0 == 0 and b == 0):
            raise ValueError("rephasing of %d outside the menu" % w)
        keys.add(("e", w, s0, b))
    for w in touch:
        if w not in reph and w not in removed:
            keys.add(("u", w))
    for a, (s0, b) in add.items():
        if a not in set(added) or s0 not in S0_A or b not in HALVES:
            raise ValueError("added %d outside the menu" % a)
        keys.add(("o", a, s0, b))
    return keys, removed, sorted(set(removed) | set(reph))


def violations(cls_by_class, keys, touched):
    """Classes (q, k) of touched q with a clause that the rule's keys do not meet."""
    tt = set(touched)
    bad = []
    for (q, k), cl in sorted(cls_by_class.items()):
        if q in tt and any(not (c & keys) for c in cl):
            bad.append((q, k))
    return bad


# ------------------------------------------------------------------ CNF

class Vars:
    def __init__(self):
        self.n = 0

    def new(self):
        self.n += 1
        return self.n


def at_most_one(lits, out):
    for i in range(len(lits)):
        for j in range(i + 1, len(lits)):
            out.append([-lits[i], -lits[j]])


def totalizer_at_most(lits, K, pool, out):
    """Clauses (fresh variables from pool) satisfiable exactly when at most K of lits are true.
    Upward totalizer: a node's output o[i-1] is forced true when at least i inputs below it are
    true (outputs truncated at K + 1); the root's output K + 1 is forbidden."""
    lits = list(lits)
    if K < 0:
        out.append([])
        return
    if K >= len(lits):
        return
    if K == 0:
        for x in lits:
            out.append([-x])
        return

    def build(xs):
        if len(xs) == 1:
            return [xs[0]]
        mid = len(xs) // 2
        a = build(xs[:mid])
        b = build(xs[mid:])
        size = min(len(a) + len(b), K + 1)
        o = [pool.new() for _ in range(size)]
        for i in range(len(a) + 1):
            for j in range(len(b) + 1):
                s = i + j
                if s < 1 or s > size:
                    continue
                cl = [o[s - 1]]
                if i:
                    cl.append(-a[i - 1])
                if j:
                    cl.append(-b[j - 1])
                out.append(cl)
        return o

    root = build(lits)
    if len(root) > K:
        out.append([-root[K]])


def cnf_v(cls_by_class, touch, added, g, opts=None):
    """(cnf, n_vars, var) where var maps ('r', w) and every option key to its variable."""
    opts = opts if opts is not None else options(touch, added)
    pool = Vars()
    var = {}
    for w in touch:
        var[("r", w)] = pool.new()
    for key, _w, _s0, _b in opts:
        var[key] = pool.new()
    cnf = []
    for (q, _k), cl in sorted(cls_by_class.items()):
        for c in sorted(cl, key=lambda s: sorted(map(repr, s))):
            cnf.append(sorted(set(var[key] for key in c) | {var[("u", q)]}))
    for w in touch:
        grp = [var[("r", w)]] + [var[key] for key, x, _s, _b in opts
                                 if x == w and key[0] in ("u", "e")]
        cnf.append(list(grp))
        at_most_one(grp, cnf)
    ys = []
    for a in added:
        grp = [var[key] for key, x, _s, _b in opts if key[0] == "o" and x == a]
        at_most_one(grp, cnf)
        y = pool.new()
        ys.append(y)
        for v in grp:
            cnf.append([-v, y])
        cnf.append([-y] + grp)
    # removed - added >= g  <=>  #(not removed) + #(added) <= |touch| - g
    totalizer_at_most([-var[("r", w)] for w in touch] + ys, len(touch) - g, pool, cnf)
    return cnf, pool.n, var


def rule_units(var, keys, removed, touch, added, opts):
    """Unit clauses fixing every primary variable to the rule's value."""
    units = []
    rem = set(removed)
    for w in touch:
        units.append([var[("r", w)] if w in rem else -var[("r", w)]])
    for key, _w, _s0, _b in opts:
        units.append([var[key] if key in keys else -var[key]])
    return units


def decode_v(model, var):
    """Rule JSON from a SAT model (list of true variables)."""
    T = set(v for v in model if v > 0)
    rule = {"m": 2, "removed": [], "rephased": {}, "added": {}}
    for key, v in var.items():
        if v not in T:
            continue
        if key[0] == "r":
            rule["removed"].append(key[1])
        elif key[0] == "e":
            rule["rephased"][str(key[1])] = [str(key[2]), str(key[3])]
        elif key[0] == "o":
            rule["added"][str(key[1])] = [str(key[2]), str(key[3])]
    rule["removed"].sort()
    return rule


# ------------------------------------------------------------------ probe

SANITY = "h80d405"
MAIN = ["j75d45", "h60d405", "h75d2025"]
FIRST_CAP = {"j75d45": 100, "h60d405": 150, "h75d2025": 150}
DONE = ("UNSAT", "SANE", "DISAGREE", "BAD", "INSANE")


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _save(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f)
    os.replace(tmp, path)


def sources(h1_path, h2_path, n1_path):
    """{tag: (classes, status, rule or None, implied_by)} from the three saved states."""
    out = {}
    for path in (h1_path, h2_path, n1_path):
        st = _load(path) if path else None
        for tag, info in (st or {}).items():
            try:
                parse_tag(tag)
            except ValueError:
                continue
            if not isinstance(info, dict):
                continue
            out[tag] = (info.get("classes") or [], info.get("status"), info.get("rule"),
                        info.get("implied_by"))
    return out


def order_of(src):
    rest = sorted(t for t, v in src.items() if v[1] == "INFEASIBLE" and not v[3]
                  and t not in MAIN and t != SANITY)
    return [SANITY] + MAIN + rest


def _xcheck(kind, N, g, D, classes, mine, t_stop):
    """Compare menus and minimal clause sets with top_g.class_clauses_g. Returns a short note."""
    try:
        import top_g as tg
        import top_o as to
        if kind == "j":
            import top_j as tj
            theirs_menu = tj.menu_j(N, D, tg.P5)
        else:
            theirs_menu = tg.menu_g(N, D, tg.P5)
    except Exception as e:
        return "xcheck=skip(%s)" % type(e).__name__
    tm = tuple(sorted(x) for x in theirs_menu)
    mm = tuple(sorted(x) for x in menu_v(kind, N, D))
    if tm != mm:
        return "xcheck=MENU_DIFF ours=%s theirs=%s" % (
            [len(x) for x in mm], [len(x) for x in tm])
    touch, fixed, added = theirs_menu
    rho = to.rho_of(N, g)
    if rho != rho_v(N, g):
        return "xcheck=RHO_DIFF"
    betas = to.betas_of("h")
    n_ok = n_bad = 0
    first_bad = ""
    for q, k in classes:
        if time.time() > t_stop:
            break
        th = tg.class_clauses_g(q, k, N, rho, touch, fixed, added, tg.S0_TOUCH, tg.S0_ADDED,
                                betas)
        a = minimal(frozenset(tuple(x) for x in c) for c in th)
        b = minimal(mine[(q, k)])
        if a == b:
            n_ok += 1
        else:
            n_bad += 1
            if not first_bad:
                first_bad = " first=(%d,%d) theirs=%d ours=%d" % (q, k, len(a), len(b))
    return "xcheck=%d/%d same%s" % (n_ok, n_ok + n_bad, first_bad)


def check_tier(tag, src, t_stop, cap, workdir, lib, solve=None):
    """Re-check one tier. Returns a dict with status UNSAT / UNKNOWN / DISAGREE / BAD (or for
    the sanity tier SANE / INSANE) and a one-line note."""
    import sat_f
    solve = solve or sat_f.solve_portfolio
    kind, N, g, D = parse_tag(tag)
    classes, status0, rule, _imp = src[tag]
    touch, fixed, added = menu_v(kind, N, D)
    cl_ids = [(int(q), int(k)) for q, k in classes]
    bad = [qk for qk in cl_ids if not valid_class(qk[0], qk[1], touch)]
    t0 = time.time()
    opts = options(touch, added)
    rho = rho_v(N, g)
    mine = {}
    for q, k in cl_ids:
        if time.time() > t_stop - 15:
            return {"tag": tag, "status": "UNKNOWN", "orig": status0, "n_classes": len(cl_ids),
                    "note": "time ran out while building clauses (%d of %d)" % (
                        len(mine), len(cl_ids))}
        if (q, k) not in mine and valid_class(q, k, touch):
            mine[(q, k)] = clauses_v(q, k, N, rho, touch, fixed, added, opts)
    t_build = time.time() - t0
    xc = _xcheck(kind, N, g, D, sorted(mine), mine, min(t_stop, time.time() + 0.25 * cap))
    cnf, nv, var = cnf_v(mine, touch, added, g, opts)
    info = {"tag": tag, "N": N, "g": g, "D": D, "orig": status0, "n_classes": len(cl_ids),
            "bad_ids": len(bad), "vars": nv, "clauses": len(cnf), "build_s": round(t_build, 1),
            "xcheck": xc}
    left = lambda: t_stop - time.time()
    if tag == SANITY:
        if not rule:
            info.update(status="INSANE", note="no saved rule")
            return info
        keys, removed, touched = rule_keys(rule, touch, added)
        viol = violations(mine, keys, touched)
        units = rule_units(var, keys, removed, touch, added, opts)
        st1, _m1, n1 = solve(cnf + units, nv, max(5, min(30, left() - 5)),
                             os.path.join(workdir, "s1"), lib=lib)
        cnf2, nv2, var2 = cnf_v(mine, touch, added, g + 1, opts)
        units2 = rule_units(var2, keys, removed, touch, added, opts)
        st2, _m2, n2 = solve(cnf2 + units2, nv2, max(5, min(30, left() - 5)),
                             os.path.join(workdir, "s2"), lib=lib)
        good = not viol and st1 == "SAT" and st2 == "UNSAT" and not bad
        info.update(status="SANE" if good else "INSANE",
                    note="rule_violations=%d units_g%d=%s units_g%d=%s" % (
                        len(viol), g, st1, g + 1, st2))
        return info
    if bad:
        info.update(status="BAD", note="invalid class ids %s" % bad[:3])
        return info
    st, model, note = solve(cnf, nv, max(5, min(cap, left() - 5)), os.path.join(workdir, tag),
                            lib=lib)
    info["solver"] = note.get("solver", "-")
    info["solve_s"] = note.get("seconds")
    if st == "UNSAT":
        info.update(status="UNSAT", note="re-confirmed")
    elif st == "SAT":
        rj = decode_v(model, var)
        msg = "solver proposes %s" % json.dumps(rj)[:300]
        try:
            import rules_m
            import top_o as to
            ok, fails = to.fixed_check(rules_m.rule_from_json(rj), N, g=g, rho=to.rho_of(N, g))
            msg += " fixed_check=%s fails=%d" % (ok, len(fails))
        except Exception as e:
            msg += " fixed_check=error %s" % type(e).__name__
        info.update(status="DISAGREE", note=msg)
    else:
        info.update(status="UNKNOWN", note="%s after %ss %s" % (
            st, note.get("seconds"), json.dumps(note.get("errors") or {})[:120]))
    return info


def implied_notes(src):
    """For INFEASIBLE tiers marked implied_by another tier: is the added set contained in it
    (same base, same gain, same touchable set) by our own menus?"""
    out = []
    for tag in sorted(src):
        cls, st, _r, imp = src[tag]
        if st != "INFEASIBLE" or not imp or imp not in src:
            continue
        try:
            k1, N1, g1, D1 = parse_tag(tag)
            k2, N2, g2, D2 = parse_tag(imp)
        except ValueError:
            continue
        m1, m2 = menu_v(k1, N1, D1), menu_v(k2, N2, D2)
        ok = (N1, g1) == (N2, g2) and m1[0] == m2[0] and set(m1[2]) <= set(m2[2])
        out.append("%s<=%s:%s" % (tag, imp, "ok" if ok else "NO"))
    return out


def probe_v(label, budget=440, cache=None, h1_path=None, h2_path=None, n1_path=None):
    """Gate probe: re-check pending tiers in order until the budget ends; short report."""
    import sat_f
    t0 = time.time()
    t_end = t0 + budget
    tmp = tempfile.gettempdir()
    cache = cache or os.path.join(tmp, "mv2-slr-v1")
    os.makedirs(cache, exist_ok=True)
    n1_path = n1_path or os.path.join(tmp, "mv2-slr-n1", "state.json")
    state_path = os.path.join(cache, "state.json")
    state = _load(state_path) or {}
    src = sources(h1_path, h2_path, n1_path)
    order = [t for t in order_of(src) if t in src]
    ok, note, lib = sat_f.ensure_pysat()
    head = ["REPORT %s" % label,
            "pysat=%s %s tiers=%d have=%s" % (ok, note[:60], len(order),
                                              ",".join(t for t in [SANITY] + MAIN if t in src))]
    lines = []
    tried_now = set()
    first = [SANITY] + MAIN
    while ok:
        pend = [t for t in order if state.get(t, {}).get("status") not in DONE
                and t not in tried_now]
        if not pend:
            break
        pend.sort(key=lambda t: (0 if t in first else 1, state.get(t, {}).get("tries", 0),
                                 order.index(t)))
        tag = pend[0]
        tried_now.add(tag)
        left = t_end - time.time()
        if left < 40:
            break
        tries = state.get(tag, {}).get("tries", 0)
        cap = FIRST_CAP.get(tag, 60) if tries == 0 else left - 20
        try:
            info = check_tier(tag, src, t_end - 10, cap, os.path.join(cache, "work"), lib)
        except Exception as e:
            info = {"tag": tag, "status": "ERROR", "note": repr(e)[:200]}
        info["tries"] = tries + 1
        state[tag] = info
        _save(state_path, state)
        lines.append("V %s %s orig=%s cls=%s bad=%s cnf=%s/%s build=%ss solve=%ss win=%s %s | %s" % (
            tag, info.get("status"), info.get("orig"), info.get("n_classes"),
            info.get("bad_ids"), info.get("vars"), info.get("clauses"), info.get("build_s"),
            info.get("solve_s", "-"), info.get("solver", "-"), info.get("xcheck", ""),
            info.get("note", ""))[:500 if tag in first else 220])
    imp = implied_notes(src)
    toks = " ".join("%s:%s" % (t, state.get(t, {}).get("status", "-")) for t in order
                    if t not in first)
    main = " ".join("%s:%s/%s/%s" % (t, state.get(t, {}).get("status", "-"),
                                     state.get(t, {}).get("solve_s", "-"),
                                     state.get(t, {}).get("xcheck", "-")[:40]) for t in first)
    tail = ["TIERS " + toks[:600], "IMPLIED " + " ".join(imp)[:400], "MAIN " + main[:600]]
    cnt = {}
    for t in order:
        s = state.get(t, {}).get("status", "-")
        cnt[s] = cnt.get(s, 0) + 1
    tail.append("STATUS %s elapsed=%.0f" % (" ".join("%s=%d" % kv for kv in sorted(cnt.items())),
                                            time.time() - t0))
    return "\n".join(head + lines + tail)
