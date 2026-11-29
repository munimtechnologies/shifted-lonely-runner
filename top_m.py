# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19m (PREREG_rules_ab.md): fixed-base rules at modulus 6 (speeds in halves AND thirds).

Routes 19g-19l search rules on the even base 2, 4, ..., 2N (modulus 2): in the time scale of the
base 1, 2, ..., N every added runner has a speed a/2 (a half). Every known rule (Callens n = 63,
our n = 79, Poliakova's 9 -> 8) is of this kind. rules_m.py proves the fixed-N criterion for any
modulus m (base m, 2m, ..., mN) and the scaling lemma: multiplying every speed of a modulus-2
rule by 3 gives a modulus-6 rule that passes iff the original passes. So a modulus-6 search
holds every modulus-2 rule and in addition runners with speeds a/3 (thirds), which no fixed-N
search has offered.

Menu m(D) at base N (modulus M = 6), built from route 19j's copy menu j(D):

  touchable: 3 x (touchable speeds of menu j(D) at N), s0 in {0, 1/2} (as routes 19g-19l);
  added, halves type: 3 x (added speeds of menu j(D)), s0 in {1/4, 3/4} (as routes 19g-19l);
  added, thirds type: 2^k c (k >= 1, c in {1, m_of(N)}) up to 6N + 3, s0 in sixths and quarters;
  offsets:  halves of delta on [-2, 2] for every runner.

Fixed-N test (`fixed_check_m`): top_o.fixed_check with base 6, 12, ..., 6N and the classes
k in [0, q) with gcd(k, q/6) = 1 (rules_m.responsible_classes(q, 6)); the proof is top_o's with
m = 6 (rules_m.py docstring). Search: the CEGAR loop of routes 19g-19l with these clauses.
A FOUND rule is certified by the four exact global checks (top_i.certify, unchanged).
INFEASIBLE says only "no rule of gain >= 1 in menu m(D) at this base".

v2 (2026-11-29, after gate probe M1): seeds only change how fast a tier is decided, never its
answer. M1 showed that the bases route 19j never ran (N = 80, 63, ...) got no seeds, so the
sanity tier m80 ran unseeded. j_seeds now falls back to every cached entry at the same base
(route 19g's g80d45 holds the classes of the n = 79 rule itself), seeds are added to a tier's own
classes on every turn, the probe and the long run read several state files, and probe_m can give
chosen tiers (the sanity tier) a turn first.

    python top_m.py --out OUT [--m1 DIR] [--jstate FILE ...] [--hours 18] [--cap 900] [--workers 4]
"""
import argparse
import json
import os
import re
import sys
import tempfile
import time
from fractions import Fraction as F

import rules_m
import rule_search_s as rs
import top_g as tg
import top_i as ti
import top_j as tj
import top_o as to

M = 6
D_M = 45
S0_TOUCH = tg.S0_TOUCH                     # (0, 1/2)
S0_HALF = tg.S0_ADDED                      # (1/4, 3/4)
S0_THIRD = tuple(sorted({F(j, 6) for j in range(6)} | {F(1, 4), F(3, 4)}))
OPEN_N = [n for n in range(58, 95) if n not in (63, 79)]
FIRST = (63, 79, 95)                       # n = 62, 78, 94
BASES_M = FIRST + tuple(N for N in sorted((n + 1 for n in OPEN_N), reverse=True)
                        if N not in FIRST)
SANITY_M = {"m80": (80, 1)}                # holds 3 x the n = 79 rule
DECIDED = tg.DECIDED
GATE_CACHES = ("mv2-slr-g1", "mv2-slr-k1", "mv2-slr-j1")   # seed sources for probe_m
_KEY = re.compile(r"^[a-z]+(\d+)(?:g\d+)?d\d+$")


def tag_m(N):
    return "m%d" % N


def _tiers():
    T = dict(SANITY_M)
    order = list(SANITY_M)
    for N in BASES_M:
        T[tag_m(N)] = (N, 1)
        order.append(tag_m(N))
    return T, order


TIERS, ORDER = _tiers()


# ------------------------------------------------------------------ menu

def thirds_m(N):
    """Thirds-type added speeds 2^k c (k >= 1, c in {1, m_of(N)}) up to 6N + 3 (sorted)."""
    out = set()
    for c in {1, tj.m_of(N)}:
        v = 2 * c
        while v <= M * N + 3:
            out.add(v)
            v *= 2
    return sorted(out)


def halves_m(N, D=D_M):
    """Halves-type added speeds: 3 x menu j(D)'s added speeds (sorted)."""
    return [3 * a for a in tj.added_j(N, D)]


def menu_m(N, D=D_M):
    """(touch, fixed, added) of menu m(D) at base N; added maps speed -> tuple of s0."""
    touch_j = tj.menu_j(N, D)[0]
    touch = sorted(3 * w for w in touch_j)
    tset = set(touch)
    fixed = [w for w in range(M, M * N + 1, M) if w not in tset]
    added = {}
    for a in halves_m(N, D):
        added[a] = S0_HALF
    for a in thirds_m(N):
        added[a] = S0_THIRD
    return touch, fixed, added


def in_menu_m(rule, N, D=D_M):
    """Does the rule (modulus 6) lie in menu m(D) at base N? Returns (ok, reason)."""
    if int(rule.get("m", 2)) != M:
        return False, "modulus is not 6"
    touch, _fixed, added = menu_m(N, D)
    tset, bset = set(touch), set(to.betas_of("h"))
    for w in rule["removed"]:
        if int(w) not in tset:
            return False, "removed %s not touchable" % w
    for w, (s0, b) in rule["rephased"].items():
        if int(w) not in tset or F(s0) not in S0_TOUCH or F(b) not in bset:
            return False, "rephased %s@%s,%s" % (w, s0, b)
    for a, (s0, b) in rule["added"].items():
        if int(a) not in added or F(s0) not in added[int(a)] or F(b) not in bset:
            return False, "added %s@%s,%s" % (a, s0, b)
    return True, "ok"


def thirds_used(rule_json):
    """Prediction M-R4: the thirds-type (even) added speeds of a modulus-6 rule in JSON form."""
    rule = rules_m.rule_from_json(rule_json)
    return sorted(int(a) for a in rule["added"] if int(a) % 2 == 0)


# ------------------------------------------------------------------ exact fixed-N test

def runners_of_m(rule, N):
    """(speed, s0, beta) of every runner of the rule applied to the base m, 2m, ..., mN."""
    m, removed, reph, added = rules_m._norm_rule(rule)
    X = set(removed) | set(reph)
    if X and max(X) > m * N:
        raise ValueError("rule touches a speed above mN")
    rem = set(removed)
    out = []
    for w in range(m, m * N + 1, m):
        if w in rem:
            continue
        s0, b = reph.get(w, (F(0), F(0)))
        out.append((w, s0, b))
    for a in sorted(added):
        s0, b = added[a]
        out.append((a, s0, b))
    return out


def fixed_check_m(rule, N, g=None, rho=None):
    """top_o.fixed_check for any modulus m (exact closed-cover test at radius rho/(N+1)).
    Returns (ok, fails) with fails [(q, k, z), ...], or (False, [problems])."""
    probs = rules_m.shape_problems(rule)
    if probs:
        return False, probs
    m, removed, reph, added = rules_m._norm_rule(rule)
    if g is None:
        g = len(removed) - len(added)
    if rho is None:
        rho = to.rho_of(N, g)
    runners = runners_of_m(rule, N)
    fails = []
    for q in sorted(set(removed) | set(reph)):
        for k in rules_m.responsible_classes(q, m):
            iv = []
            for w, s0, b in runners:
                iv.extend(to.z_intervals(w, s0, b, q, k, N, rho))
            ok, z = rules_m.closed_cover(iv)
            if not ok:
                fails.append((q, k, z))
    return not fails, fails


def class_clauses_m(q, k, N, rho, touch, fixed, added, s0_touch, betas):
    """top_g.class_clauses_g with one s0 menu per added speed (added: speed -> s0 tuple)."""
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
    for a in sorted(added):
        for s0 in added[a]:
            for b in betas:
                for lo, hi in to.z_intervals(a, s0, b, q, k, N, rho):
                    if lo < hi:
                        ivs.append((lo, hi, ("o", a, s0, b)))
    return tg._sweep(ivs, const)


def cegar_m(N, g, deadline, workers=8, seed_classes=None, per_q=16, seed_per_q=3, D=D_M):
    """The CEGAR loop of routes 19g-19l on menu m(D) with the modulus-6 classes and test."""
    import top_p as tp

    t0 = time.time()
    rho = to.rho_of(N, g)
    touch, fixed, added = menu_m(N, D)
    tset = set(touch)
    betas = to.betas_of("h")
    clauses = {}

    def add_class(q, k):
        if q not in tset or (q, k) in clauses:
            return False
        clauses[(q, k)] = class_clauses_m(q, k, N, rho, touch, fixed, added, S0_TOUCH, betas)
        return True

    for q in touch:
        for k in to._spread(rules_m.responsible_classes(q, M), seed_per_q):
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
            break
        cand["m"] = M
        ok, fails = fixed_check_m(cand, N, g=g, rho=rho)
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

def base_of(key):
    """Base N of a cached tier name of routes 19g-19l (j80d9, g80g2d45, k80g1d9, l84d81, ...),
    or None (m-tiers and other names)."""
    mt = _KEY.match(str(key))
    return int(mt.group(1)) if mt else None


def j_seeds(N, jstate, per_q=6):
    """Classes collected at base N by the earlier routes (modulus 2), lifted to modulus 6: (q, k)
    gives (3q, k + q i) for i = 0, 1, 2 (the three modulus-6 classes over it). Route 19j's own
    j<N>d45 entry is used if it exists; otherwise every cached entry at base N (v2)."""
    st = jstate or {}
    key = "j%dd%d" % (N, D_M)
    if isinstance(st.get(key), dict):
        entries = [st[key]]
    else:
        entries = [v for k, v in sorted(st.items()) if base_of(k) == N and isinstance(v, dict)]
    touch = set(menu_m(N)[0])
    byq = {}
    for e in entries:
        for q, k in e.get("classes") or []:
            byq.setdefault(int(q), set()).add(int(k))
    out = []
    for q in sorted(byq):
        if 3 * q not in touch:
            continue
        for k in to._spread(sorted(byq[q]), per_q):
            for i in range(3):
                out.append([3 * q, k + q * i])
    return out


def merge_seeds(own, extra):
    """own classes first, then the extra ones not already there (as lists [q, k])."""
    out = [list(x) for x in own or []]
    have = {tuple(x) for x in out}
    for x in extra or []:
        if tuple(x) not in have:
            have.add(tuple(x))
            out.append(list(x))
    return out


def neighbours_m(rule_json, N, g=1):
    """Does the same rule pass fixed_check_m at N - 1 and N + 1? {N': bool or None}."""
    rule = rules_m.rule_from_json(rule_json)
    m, removed, reph, _added = rules_m._norm_rule(rule)
    top = max(list(removed) + list(reph))
    out = {}
    for N2 in (N - 1, N + 1):
        if top > m * N2:
            out[N2] = None
            continue
        try:
            out[N2] = bool(fixed_check_m(rule, N2, g=g)[0])
        except Exception:
            out[N2] = None
    return out


def _tok(tag, st):
    if not st:
        return "%s:-" % tag
    return "%s:%s%d/%d" % (tag, st["status"][0], st.get("it_total", 0), st.get("sec_total", 0))


def report(state, order, why=""):
    toks = [_tok(t, state.get(t)) for t in order]
    lines = ["IIT " + " ".join(toks[i:i + 10]) for i in range(0, len(toks), 10)]
    new = []
    for t in order:
        st = state.get(t, {})
        if st.get("status") == "BUG":
            lines.append("BUG %s %s" % (t, " | ".join(st.get("why", []))[:240]))
        if st.get("status") == "INFEASIBLE" and t in SANITY_M:
            lines.append("BUG %s sanity tier INFEASIBLE: void every route-19m INFEASIBLE" % t)
        if st.get("status") != "FOUND":
            continue
        N, g = TIERS[t]
        word = "SANE" if t in SANITY_M else "RULE"
        if t not in SANITY_M:
            new.append(N - g)
        lines.append(("%s %s N=%d n=%d %s" % (word, t, N, N - g, tg.short_rule(st["rule"])))[:900])
        lines.append("CERT %s %s" % (t, json.dumps(st.get("cert"))[:300]))
        if st.get("thirds") is not None:
            lines.append("THIRDS %s %s" % (t, json.dumps(st.get("thirds"))))
        if st.get("neighbours") is not None:
            lines.append("NEIGH %s %s" % (t, json.dumps(st.get("neighbours"))))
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


def step(state, order, t_end, cap, cap_sanity, workers, out_dir, log, jstate=None):
    """Run one turn of the next pending tier (fewest turns first)."""
    tag = tg.pick(state, order)
    if tag is None:
        return None
    left = t_end - time.time()
    if left < 45:
        return None
    N, g = TIERS[tag]
    prev = state.get(tag, {})
    seeds = merge_seeds(prev.get("classes"), j_seeds(N, jstate))
    c = cap_sanity if tag in SANITY_M else cap
    try:
        info = cegar_m(N, g, time.time() + min(c, left - 12), workers=workers, seed_classes=seeds)
    except Exception as e:
        info = {"status": "BUG", "why": [repr(e)[:160]], "iterations": 0, "seconds": 0,
                "solve_seconds": 0, "classes": seeds or []}
    info["seeded"] = len(seeds or [])
    info["turns"] = prev.get("turns", 0) + 1
    info["it_total"] = prev.get("it_total", 0) + info.get("iterations", 0)
    info["sec_total"] = prev.get("sec_total", 0) + info.get("seconds", 0)
    info["solve_total"] = prev.get("solve_total", 0) + info.get("solve_seconds", 0)
    if info["status"] == "FOUND":
        try:
            good, cert, speeds, shifts = ti.certify(N, g, info["rule"])
        except Exception as e:
            good, cert, speeds, shifts = False, {"why": repr(e)[:120]}, None, None
        info["cert"] = cert
        try:
            info["thirds"] = thirds_used(info["rule"])
        except Exception as e:
            info["thirds"] = {"why": repr(e)[:80]}
        if not good:
            info["status"] = "BUG"
            info["why"] = ["fixed_check_m passed but a global check failed",
                           json.dumps(cert)[:160]]
        else:
            if tag not in SANITY_M:
                try:
                    info["neighbours"] = {str(k): v for k, v in
                                          neighbours_m(info["rule"], N, g).items()}
                except Exception as e:
                    info["neighbours"] = {"why": repr(e)[:80]}
            with open(os.path.join(out_dir, "cert_%s.json" % tag), "w", encoding="utf-8") as f:
                json.dump({"tag": tag, "N": N, "g": g, "n": N - g, "m": M, "rule": info["rule"],
                           "speeds": speeds, "shifts": [str(x) for x in (shifts or [])],
                           "cert": cert, "thirds": info.get("thirds"),
                           "neighbours": info.get("neighbours")}, f)
    state[tag] = info
    log("D %s %s turn=%d seeded=%d it=%d cls=%d added=%s solve=%s sec=%s" % (
        tag, info["status"][:4], info["turns"], info["seeded"], info.get("iterations", 0),
        len(info.get("classes") or []), info.get("n_added", "-"), info.get("solve_seconds", "-"),
        info.get("seconds", "-")))
    return tag


def _load_jstate(path):
    """Merge one state file (a path) or several (a list of paths); missing files are skipped."""
    paths = [path] if isinstance(path, str) else list(path or [])
    out = {}
    for p in paths:
        if p and os.path.exists(p):
            d = rs._load(p, {}) or {}
            if isinstance(d, dict):
                out.update(d)
    return out


def probe_m(label, budget=470, workers=8, cache=None, cap=180, cap_sanity=180, jstate_path=None,
            focus=None):
    """Gate probe: one turn for each pending tier in `focus` first, then pending tiers until the
    budget ends; return a short report."""
    t0 = time.time()
    t_end = t0 + budget
    tmp = tempfile.gettempdir()
    cache = cache or os.path.join(tmp, "mv2-slr-m1")
    os.makedirs(cache, exist_ok=True)
    jstate = _load_jstate(jstate_path or [os.path.join(tmp, x, "state.json")
                                          for x in GATE_CACHES])
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {}) or {}
    ok, note = rs.ensure_ortools()
    head = ["REPORT %s" % label, "ortools=%s %s tiers=%d jstate=%d" % (ok, note[:40], len(ORDER),
                                                                       len(jstate))]
    diag = []
    for t in (focus or []) if ok else []:
        if t in TIERS and state.get(t, {}).get("status") not in DECIDED:
            step(state, [t], t_end, cap, cap_sanity, workers, cache, diag.append, jstate)
            rs._save(state_path, state)
    while ok:
        tag = step(state, ORDER, t_end, cap, cap_sanity, workers, cache, diag.append, jstate)
        rs._save(state_path, state)
        if tag is None:
            break
    return "\n".join(head + diag[-60:] + [report(state, ORDER, "elapsed=%.0f" %
                                                 (time.time() - t0))])


def run_long(out, m1_dir=None, jstate_path=None, hours=18.0, cap=900, workers=4, max_rss_gb=3.0,
             max_turns=None):
    """Resumable long run over every route-19m tier (state written after every turn)."""
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "state.json")
    state = rs._load(state_path, {}) or {}
    seeded_from = "-"
    if not state and m1_dir:
        state = rs._load(os.path.join(m1_dir, "state.json"), {}) or {}
        seeded_from = "m1=%d" % len(state)
    jstate = _load_jstate(jstate_path)
    t_end = time.time() + hours * 3600.0
    ok, note = rs.ensure_ortools() if (max_turns is None or max_turns > 0) else (True, "skip")
    tg._append(out, "START %s ortools=%s %s from=%s jstate=%d tiers=%d cap=%d workers=%d "
                    "hours=%.1f" % (tg._now(), ok, note[:40], seeded_from, len(jstate),
                                    len(ORDER), cap, workers, hours))
    why = "all decided"
    turns = 0
    while True:
        if not ok:
            why = "no ortools"
            break
        if max_turns is not None and turns >= max_turns:
            why = "max_turns"
            break
        if max_rss_gb and tg.rss_gb() > max_rss_gb:
            why = "memory %.1f GB" % tg.rss_gb()
            break
        if t_end - time.time() < 120:
            why = "time"
            break
        tag = step(state, ORDER, t_end - 60, cap, cap, workers, out,
                   lambda s: tg._append(out, "%s %s" % (tg._now(), s)), jstate)
        rs._save(state_path, state)
        tg._write(out, "report.txt", report(state, ORDER))
        if tag is None:
            why = "all decided" if tg.pick(state, ORDER) is None else "time"
            break
        turns += 1
    rep = report(state, ORDER, why)
    tg._write(out, "report.txt", rep)
    tg._write(out, "done.txt", "%s %s" % (tg._now(), why))
    tg._append(out, "END %s %s" % (tg._now(), why))
    return state, why


def main(argv=None):
    ap = argparse.ArgumentParser(description="Route 19m long run (modulus 6)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--m1", default=None, help="copy of the gate cache mv2-slr-m1 (optional)")
    ap.add_argument("--jstate", action="append", default=None,
                    help="state.json of an earlier route for seeds (repeatable, optional)")
    ap.add_argument("--hours", type=float, default=18.0)
    ap.add_argument("--cap", type=int, default=900)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-rss-gb", type=float, default=3.0)
    a = ap.parse_args(argv)
    _state, why = run_long(a.out, a.m1, a.jstate, a.hours, a.cap, a.workers, a.max_rss_gb)
    print(open(os.path.join(a.out, "report.txt"), encoding="utf-8").read())
    return 0 if why in ("all decided", "time", "max_turns") else 1


if __name__ == "__main__":
    sys.exit(main())
