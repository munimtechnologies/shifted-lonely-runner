# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19g (PREREG_rules_v.md): the exact fixed-N rule search in divisor-ladder menus.

Every gain-1 rule known at the even base 2, 4, ..., 2N shares one shape:

  * Poliakova's 9 -> 8 rule (arXiv:2609.23952; rules_m.POLIAKOVA_9_8) adds 3 and 9 at 1/4;
  * the small n = 63 rule (top_q.SIMPLE_63) adds 3 and 9 at 3/4;
  * Callens's n = 63 rule (Zenodo 24051700; top_o.CALLENS_63) adds 1, 3, 9, 27, 81 at 3/4;
  * the n = 79 rule (cover_n079.json) adds 3, 5, 9, 15, 45 at 1/4.

The added odd speeds are always divisors of ONE odd number D (9, 81, 45), all at shift 1/4 or
3/4 (plus a multiple of delta), and every rephased base speed has s0 = 0 or 1/2. This matches
Poliakova's construction, whose local rules act on copies of the base scaled by odd numbers.
Route 19g keeps everything exact from routes 19d/19e (the fixed-N closed-cover test
top_o.fixed_check at the slack radius, the class clauses, the CEGAR loop, the four exact global
checkers) and only shrinks the menu to

    menu g(D):  touchable speeds as in route 19d/19e (P-smooth multiples of 4 and the top 2N),
                rephased with s0 in {0, 1/2} and beta in halves on [-2, 2];
                added speeds: the divisors of D up to 2N + 1, with s0 in {1/4, 3/4} and beta in
                halves on [-2, 2].

Menu g(D) is a subset of route 19d's menu q (s0 in quarters for every runner, all P-smooth odd
speeds may be added), so FOUND here is FOUND there, and INFEASIBLE here says only "no rule in
menu g(D)". If the added set of g(D) is contained in the added set of g(D') at the same N, g and
P, then INFEASIBLE for D' implies INFEASIBLE for D (`implied`). The n = 79 rule lies in g(45) at
N = 80 (test_top_g.py checks this), so tier g80d45 is the sanity tier: it must come back FOUND.

Usage as a long run (state, logs and certificates in --out; --r1 and --t1 are copies of the gate
caches mv2-slr-r1 and mv2-slr-t1, used only to seed each tier with classes already collected):

    python top_g.py --out OUT [--r1 DIR] [--t1 DIR] [--hours 18] [--cap 900] [--workers 4]
"""
import argparse
import json
import os
import sys
import tempfile
import time
from fractions import Fraction as F

import rules_m
import rule_search_s as rs
import top_o as to

H = F(1, 2)
Q4 = F(1, 4)
P5 = (2, 3, 5)
P7 = (2, 3, 5, 7)
S0_TOUCH = (F(0), H)
S0_ADDED = (Q4, F(3, 4))
D_LIST = (45, 81, 135, 9, 27, 75, 63, 105, 15)

# (N, g, P): gain-g targets n = N - g in the open range 58..62, 64..78, 80..94. N with a P-smooth
# top speed 2N only (the top trick needs 2N touchable); 7-smooth where 7 divides N.
TARGET_BASES = [(72, 1, P5), (60, 1, P5), (75, 1, P5), (81, 1, P5), (90, 1, P5),
                (80, 2, P5), (64, 2, P5), (96, 2, P5),
                (63, 1, P7), (70, 1, P7), (84, 1, P7)]
SANITY = {"g80d45": (80, 1, P5, 45)}
DECIDED = ("FOUND", "INFEASIBLE", "BUG", "SKIP")


def tag_of(N, g, D):
    return "g%d%sd%d" % (N, "" if g == 1 else "g%d" % g, D)


def _tiers():
    T = dict(SANITY)
    order = list(SANITY)
    for D in D_LIST:
        for N, g, P in TARGET_BASES:
            t = tag_of(N, g, D)
            T[t] = (N, g, P, D)
            order.append(t)
    return T, order


TIERS, ORDER = _tiers()


def divisors(D):
    return [a for a in range(1, D + 1) if D % a == 0]


def menu_g(N, D, P):
    """(touch, fixed, added) of menu g(D) at base N."""
    if D % 2 == 0 or D < 1:
        raise ValueError("D must be a positive odd number")
    touch, fixed, _added = to.pools_o(N, P)
    added = [a for a in divisors(D) if a <= 2 * N + 1]
    return touch, fixed, added


def _sweep(ivs, const):
    """top_o.class_clauses_o's sweep: the distinct sets of keys over the elementary segments of
    [-1, 1] not covered by a fixed runner, minus sets implied by smaller ones."""
    pts = sorted({F(-1), F(1)} | {x for lo, hi, _ in ivs for x in (lo, hi)}
                 | {x for lo, hi in const for x in (lo, hi)})
    starts, ends = {}, {}
    for i, (lo, hi, _) in enumerate(ivs):
        starts.setdefault(lo, []).append(i)
        ends.setdefault(hi, []).append(i)
    cst, cen = {}, {}
    for lo, hi in const:
        cst[lo] = cst.get(lo, 0) + 1
        cen[hi] = cen.get(hi, 0) + 1
    mask = 0
    ccount = 0
    seen = set()
    for j in range(len(pts) - 1):
        p = pts[j]
        for i in ends.get(p, ()):
            mask &= ~(1 << i)
        for i in starts.get(p, ()):
            mask |= 1 << i
        ccount += cst.get(p, 0) - cen.get(p, 0)
        if ccount <= 0:
            seen.add(mask)
    uniq = set()
    for x in seen:
        keys = set()
        while x:
            low = x & -x
            keys.add(ivs[low.bit_length() - 1][2])
            x ^= low
        uniq.add(frozenset(keys))
    keysets = sorted(uniq, key=lambda ks: (len(ks), sorted(map(repr, ks))))
    if len(keysets) <= 400:
        kept = []
        for ks in keysets:
            if any(y <= ks for y in kept):
                continue
            kept.append(ks)
        keysets = kept
    return [sorted(ks, key=repr) for ks in keysets]


def class_clauses_g(q, k, N, rho, touch, fixed, added, s0_touch, s0_added, betas):
    """top_o.class_clauses_o with separate s0 menus for rephased base speeds and added speeds.
    With s0_touch == s0_added it returns exactly class_clauses_o's clauses (tested)."""
    ivs = []
    const = []
    zero = F(0)
    for w in fixed:
        for lo, hi in to.z_intervals(w, zero, zero, q, k, N, rho):
            if lo < hi:
                const.append((lo, hi))
    for w in touch:
        for lo, hi in to.z_intervals(w, zero, zero, q, k, N, rho):
            if lo < hi:
                ivs.append((lo, hi, ("u", w)))
        for s0 in s0_touch:
            for b in betas:
                if s0 == 0 and b == 0:
                    continue
                for lo, hi in to.z_intervals(w, s0, b, q, k, N, rho):
                    if lo < hi:
                        ivs.append((lo, hi, ("e", w, s0, b)))
    for a in added:
        for s0 in s0_added:
            for b in betas:
                for lo, hi in to.z_intervals(a, s0, b, q, k, N, rho):
                    if lo < hi:
                        ivs.append((lo, hi, ("o", a, s0, b)))
    return _sweep(ivs, const)


def in_menu(rule, N, D, P):
    """Does the rule lie in menu g(D) at base N? Returns (ok, reason)."""
    touch, _fixed, added = menu_g(N, D, P)
    tset, aset, bset = set(touch), set(added), set(to.betas_of("h"))
    for w in rule["removed"]:
        if w not in tset:
            return False, "removed %s not touchable" % w
    for w, (s0, b) in rule["rephased"].items():
        if w not in tset or F(s0) not in S0_TOUCH or F(b) not in bset:
            return False, "rephased %s@%s,%s" % (w, s0, b)
    for a, (s0, b) in rule["added"].items():
        if a not in aset or F(s0) not in S0_ADDED or F(b) not in bset:
            return False, "added %s@%s,%s" % (a, s0, b)
    return True, "ok"


def cegar_g(N, g, P, D, deadline, workers=8, seed_classes=None, per_q=16, seed_per_q=3):
    """top_p.cegar_p in menu g(D) (feasibility-only CP-SAT). Status FOUND (info['rule']),
    INFEASIBLE (no rule of gain >= g in menu g(D)), UNKNOWN or BUG."""
    import top_p as tp

    t0 = time.time()
    rho = to.rho_of(N, g)
    touch, fixed, added = menu_g(N, D, P)
    tset = set(touch)
    betas = to.betas_of("h")
    clauses = {}

    def add_class(q, k):
        if q not in tset or (q, k) in clauses:
            return False
        clauses[(q, k)] = class_clauses_g(q, k, N, rho, touch, fixed, added, S0_TOUCH,
                                          S0_ADDED, betas)
        return True

    for q in touch:
        for k in to._spread(rules_m.responsible_classes(q, 2), seed_per_q):
            add_class(q, k)
    for qk in seed_classes or []:
        add_class(int(qk[0]), int(qk[1]))
    it = 0
    solve_s = 0.0
    status = "UNKNOWN"
    info = {}
    while True:
        left = deadline - time.time()
        if left < 6:
            break
        it += 1
        ts = time.time()
        st, cand = tp.solve_feas(clauses, touch, g, left - 3, workers)
        solve_s += time.time() - ts
        if st == "INFEASIBLE":
            status = "INFEASIBLE"
            break
        if cand is None:
            break  # time ran out inside the solver
        ok, fails = to.fixed_check(cand, N, g=g, rho=rho)
        if ok:
            status = "FOUND"
            info["rule"] = rules_m.rule_to_json(cand)
            info["gain"] = rules_m.gain(cand)
            break
        if fails and not isinstance(fails[0], tuple):
            status = "BUG"
            info["why"] = [str(x) for x in fails[:2]]
            break
        byq = {}
        for q, k, _z in fails:
            byq.setdefault(q, []).append(k)
        new = 0
        for q, ks in byq.items():
            for k in to._spread(ks, per_q):
                new += add_class(q, k)
        if new == 0:
            status = "BUG"
            info["why"] = ["no new class", str(fails[:2])]
            break
    info.update({"status": status, "iterations": it, "n_classes": len(clauses),
                 "seconds": round(time.time() - t0, 1), "solve_seconds": round(solve_s, 1),
                 "n_touch": len(touch), "n_added": len(added),
                 "classes": sorted([list(x) for x in clauses])})
    return info


# ------------------------------------------------------------------ scheduling

def implied(state, tag):
    """(status, reason) if another decided tier settles this one, else None: a FOUND target at
    the same (N, g) makes it SKIP (that n is done); an INFEASIBLE tier at the same (N, g, P)
    whose added set contains this tier's makes it INFEASIBLE."""
    N, g, P, D = TIERS[tag]
    if tag in SANITY:
        return None
    mine = set(menu_g(N, D, P)[2])
    for other, st in state.items():
        if other == tag or other not in TIERS or other in SANITY:
            continue
        N2, g2, P2, D2 = TIERS[other]
        if (N2, g2, P2) != (N, g, P):
            continue
        if st.get("status") == "FOUND":
            return "SKIP", "n=%d found by %s" % (N - g, other)
        if st.get("status") == "INFEASIBLE" and not st.get("implied_by") \
                and mine <= set(menu_g(N2, D2, P2)[2]):
            return "INFEASIBLE", other
    return None


def seeds_for(tag, state, ext, per_q=10):
    """Class ids for a tier's first turn: classes other tiers at the same (N, g) collected, plus
    the matching gate-cache tier (ext: {tag: info} from mv2-slr-r1 / mv2-slr-t1). A class id is
    valid in any menu at the same N and g (its clauses are rebuilt from the menu)."""
    N, g, P, _D = TIERS[tag]
    touch = set(to.pools_o(N, P)[0])
    src = ("r%d" % N if g == 1 else "r%dg%d" % (N, g)) if P == P5 else "t%d" % N
    pool = list((ext.get(src) or {}).get("classes") or [])
    for other, st in state.items():
        if other in TIERS and TIERS[other][:3] == (N, g, P):
            pool.extend(st.get("classes") or [])
    byq = {}
    for q, k in pool:
        if int(q) in touch:
            byq.setdefault(int(q), set()).add(int(k))
    out = []
    for q in sorted(byq):
        for k in to._spread(sorted(byq[q]), per_q):
            out.append([q, k])
    return out


def pick(state, order):
    pend = [t for t in order if state.get(t, {}).get("status") not in DECIDED]
    if not pend:
        return None
    pend.sort(key=lambda t: (state.get(t, {}).get("turns", 0), order.index(t)))
    return pend[0]


def certify(tag, rule_json):
    """Four exact global checks of a FOUND rule (top_q.full_cert: both slr.py checkers and
    indep_cover; probe_t_lib.stand_alone: verify_cover). Returns (ok, cert, speeds, shifts)."""
    import probe_t_lib as ptl
    import top_q as tq

    N, g, _P, _D = TIERS[tag]
    n = N - g
    full = tq.full_cert(rules_m.rule_from_json(rule_json), N, n)
    ok4, note4 = ptl.stand_alone(full, n)
    cert = {k: v for k, v in full.items() if k not in ("speeds", "shifts")}
    cert["stand_alone"] = ok4
    cert["stand_alone_note"] = note4
    return bool(full.get("ok") and ok4), cert, full.get("speeds"), full.get("shifts")


def short_rule(rj):
    s = " ".join("%s@%s,%s" % (w, s0, b) for w, (s0, b) in rj["rephased"].items())
    a = " ".join("%s@%s,%s" % (w, s0, b) for w, (s0, b) in rj["added"].items())
    return "R=%s S=%s A=%s" % (",".join(str(x) for x in rj["removed"]), s, a)


def _tok(tag, st):
    if not st:
        return "%s:-" % tag
    return "%s:%s%d/%d" % (tag, st["status"][0], st.get("it_total", 0), st.get("sec_total", 0))


def report(state, order, why=""):
    toks = [_tok(t, state.get(t)) for t in order]
    lines = ["GIT " + " ".join(toks[i:i + 12]) for i in range(0, len(toks), 12)]
    new = []
    for t in order:
        st = state.get(t, {})
        if st.get("status") == "BUG":
            lines.append("BUG %s %s" % (t, " | ".join(st.get("why", []))[:240]))
        if st.get("status") == "INFEASIBLE" and t in SANITY:
            lines.append("BUG %s sanity tier INFEASIBLE: void every route-19g INFEASIBLE" % t)
        if st.get("status") != "FOUND":
            continue
        N, g, _P, _D = TIERS[t]
        word = "SANE" if t in SANITY else "RULE"
        if t not in SANITY:
            new.append(N - g)
        lines.append(("%s %s N=%d n=%d %s" % (word, t, N, N - g, short_rule(st["rule"])))[:900])
        lines.append("CERT %s %s" % (t, json.dumps(st.get("cert"))[:300]))
    cnt = {}
    for t in order:
        s = state.get(t, {}).get("status", "-")
        cnt[s] = cnt.get(s, 0) + 1
    its = sum(state.get(t, {}).get("it_total", 0) for t in order)
    sol = sum(state.get(t, {}).get("solve_total", 0) for t in order)
    lines.append("SPEED iterations=%d solve_s=%d per_it=%.1f" % (its, sol, sol / its if its else 0))
    lines.append("STATUS new_n=%s %s %s" % (new or "-", " ".join(
        "%s=%d" % (k, v) for k, v in sorted(cnt.items())), why))
    return "\n".join(lines)


def step(state, order, ext, t_end, cap, cap_sanity, workers, out_dir, log):
    """Settle implied tiers, then run one turn of the next pending tier. Returns the tag run,
    or None when nothing is pending or the time is too short."""
    changed = True
    while changed:
        changed = False
        for t in order:
            if state.get(t, {}).get("status") in DECIDED:
                continue
            imp = implied(state, t)
            if imp:
                prev = state.get(t, {})
                state[t] = dict(prev, status=imp[0], implied_by=imp[1])
                log("IMPLIED %s %s %s" % (t, imp[0], imp[1]))
                changed = True
    tag = pick(state, order)
    if tag is None:
        return None
    left = t_end - time.time()
    if left < 45:
        return None
    N, g, P, D = TIERS[tag]
    prev = state.get(tag, {})
    seeds = prev.get("classes")
    if not seeds:
        seeds = seeds_for(tag, state, ext)
    c = cap_sanity if tag in SANITY else cap
    try:
        info = cegar_g(N, g, P, D, time.time() + min(c, left - 12), workers=workers,
                       seed_classes=seeds)
    except Exception as e:
        info = {"status": "BUG", "why": [repr(e)[:160]], "iterations": 0, "seconds": 0,
                "solve_seconds": 0, "classes": prev.get("classes") or seeds or []}
    info["seeded"] = len(seeds or [])
    info["turns"] = prev.get("turns", 0) + 1
    info["it_total"] = prev.get("it_total", 0) + info.get("iterations", 0)
    info["sec_total"] = prev.get("sec_total", 0) + info.get("seconds", 0)
    info["solve_total"] = prev.get("solve_total", 0) + info.get("solve_seconds", 0)
    if info["status"] == "FOUND":
        try:
            good, cert, speeds, shifts = certify(tag, info["rule"])
        except Exception as e:
            good, cert, speeds, shifts = False, {"why": repr(e)[:120]}, None, None
        info["cert"] = cert
        if not good:
            info["status"] = "BUG"
            info["why"] = ["fixed_check passed but a global check failed",
                           json.dumps(cert)[:160]]
        else:
            with open(os.path.join(out_dir, "cert_%s.json" % tag), "w", encoding="utf-8") as f:
                json.dump({"tag": tag, "N": N, "n": N - g, "D": D, "rule": info["rule"],
                           "speeds": speeds, "shifts": [str(x) for x in shifts],
                           "cert": cert}, f)
    state[tag] = info
    log("D %s %s turn=%d seeded=%d it=%d cls=%d added=%s solve=%s sec=%s" % (
        tag, info["status"][:4], info["turns"], info["seeded"], info.get("iterations", 0),
        len(info.get("classes") or []), info.get("n_added", "-"), info.get("solve_seconds", "-"),
        info.get("seconds", "-")))
    return tag


def _ext(r1_dir, t1_dir):
    ext = {}
    for d in (r1_dir, t1_dir):
        if d:
            ext.update(rs._load(os.path.join(d, "state.json"), {}) or {})
    return ext


def probe_g(label, budget=470, workers=8, cache=None, r1_dir=None, t1_dir=None, cap=100,
            cap_sanity=150):
    """Gate probe: run pending tiers until the budget ends; return a short report whose last
    lines matter most."""
    t0 = time.time()
    t_end = t0 + budget
    tmp = tempfile.gettempdir()
    cache = cache or os.path.join(tmp, "mv2-slr-g1")
    r1_dir = r1_dir or os.path.join(tmp, "mv2-slr-r1")
    t1_dir = t1_dir or os.path.join(tmp, "mv2-slr-t1")
    os.makedirs(cache, exist_ok=True)
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {}) or {}
    ext = _ext(r1_dir, t1_dir)
    ok, note = rs.ensure_ortools()
    head = ["REPORT %s" % label, "ortools=%s %s ext=%d tiers=%d" % (ok, note[:40], len(ext),
                                                                   len(ORDER))]
    diag = []
    while ok:
        tag = step(state, ORDER, ext, t_end, cap, cap_sanity, workers, cache, diag.append)
        rs._save(state_path, state)
        if tag is None:
            break
    return "\n".join(head + diag[-40:] + [report(state, ORDER, "elapsed=%.0f" %
                                                 (time.time() - t0))])


# ------------------------------------------------------------------ long run

def rss_gb():
    try:
        with open("/proc/self/status", encoding="ascii") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) / 1048576.0
    except Exception:
        pass
    return 0.0


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _append(out, line):
    with open(os.path.join(out, "progress.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def _write(out, name, text):
    tmp = os.path.join(out, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    os.replace(tmp, os.path.join(out, name))


def run_long(out, r1_dir=None, t1_dir=None, hours=18.0, cap=900, workers=4, max_rss_gb=3.0,
             max_turns=None, order=None):
    """Resumable long run over every tier (state written after every turn)."""
    order = order or ORDER
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "state.json")
    state = rs._load(state_path, {}) or {}
    ext = _ext(r1_dir, t1_dir)
    t_end = time.time() + hours * 3600.0
    ok, note = rs.ensure_ortools() if (max_turns is None or max_turns > 0) else (True, "skip")
    _append(out, "START %s ortools=%s %s ext=%d tiers=%d cap=%d workers=%d hours=%.1f" % (
        _now(), ok, note[:40], len(ext), len(order), cap, workers, hours))
    why = "all decided"
    turns = 0
    while True:
        if not ok:
            why = "no ortools"
            break
        if max_turns is not None and turns >= max_turns:
            why = "max_turns"
            break
        if max_rss_gb and rss_gb() > max_rss_gb:
            why = "memory %.1f GB" % rss_gb()
            break
        if t_end - time.time() < 120:
            why = "time"
            break
        tag = step(state, order, ext, t_end - 60, cap, cap, workers, out,
                   lambda s: _append(out, "%s %s" % (_now(), s)))
        rs._save(state_path, state)
        _write(out, "report.txt", report(state, order))
        if tag is None:
            why = "all decided" if pick(state, order) is None else "time"
            break
        turns += 1
    rep = report(state, order, why)
    _write(out, "report.txt", rep)
    _write(out, "done.txt", "%s %s" % (_now(), why))
    _append(out, "END %s %s" % (_now(), why))
    return state, why


def main(argv=None):
    ap = argparse.ArgumentParser(description="Route 19g long run (divisor-ladder menus)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--r1", default=None, help="copy of the gate cache mv2-slr-r1")
    ap.add_argument("--t1", default=None, help="copy of the gate cache mv2-slr-t1")
    ap.add_argument("--hours", type=float, default=18.0)
    ap.add_argument("--cap", type=int, default=900)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-rss-gb", type=float, default=3.0)
    a = ap.parse_args(argv)
    _state, why = run_long(a.out, a.r1, a.t1, a.hours, a.cap, a.workers, a.max_rss_gb)
    print(open(os.path.join(a.out, "report.txt"), encoding="utf-8").read())
    return 0 if why in ("all decided", "time", "max_turns") else 1


if __name__ == "__main__":
    sys.exit(main())
