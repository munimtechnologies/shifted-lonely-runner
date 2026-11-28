# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19h (PREREG_rules_w.md): two-ladder menus for gain 2.

Route 19g (top_g.py, PREREG_rules_v.md) searches menus g(D): rephased base speeds at s0 in
{0, 1/2}, added odd speeds the divisors of ONE odd D at s0 in {1/4, 3/4}. Its gate probes G1, G2
ruled out D = 45 and D = 81 at every target base and re-found the n = 79 rule in seconds. The two
known gain-1 ladders are 45 (the n = 79 rule at N = 80: 3, 5, 9, 15, 45) and 81 (Callens's
n = 63 rule at N = 64: 1, 3, 9, 27, 81). Route 19h asks whether a menu holding BOTH ladders at
once, D = lcm(45, 81) = 405, or the 5-heavy ladders D = 225 and D = 2025 (= lcm(81, 225)), allows
a rule of gain 2 at N = 80, 64, 96 (n = 78, 62, 94) or of gain 1 at the 5-smooth bases where
route 19g found nothing (N = 72, 60, 90, 75, 81; n = 71, 59, 89, 74, 80).

Everything exact is reused unchanged from route 19g: top_g.cegar_g (the CEGAR loop, top_g's
clause builder, top_o.fixed_check at the slack radius 128/(128(n+1)+1)) and the four exact global
checks of any FOUND rule (top_q.full_cert and verify_cover via probe_t_lib.stand_alone).
INFEASIBLE says only "no rule of gain >= g in menu g(D) at this base"; it is never a statement
about the conjecture.

    python top_h.py --out OUT [--r1 DIR] [--t1 DIR] [--g1 DIR] [--hours 20] [--cap 900] [--workers 2]
"""
import argparse
import json
import os
import sys
import tempfile
import time

import rules_m
import rule_search_s as rs
import top_g as tg
import top_o as to

P5 = tg.P5
D_LIST_H = (405, 225, 2025)
BASES_H = [(80, 2, P5), (64, 2, P5), (96, 2, P5),
           (72, 1, P5), (60, 1, P5), (90, 1, P5), (75, 1, P5), (81, 1, P5)]
SANITY_H = {"h80d405": (80, 1, P5, 405)}   # holds the n = 79 rule (it lies in g(45))
DECIDED = tg.DECIDED


def tag_h(N, g, D):
    return "h%d%sd%d" % (N, "" if g == 1 else "g%d" % g, D)


def _tiers():
    T = dict(SANITY_H)
    order = list(SANITY_H)
    for D in D_LIST_H:
        for N, g, P in BASES_H:
            t = tag_h(N, g, D)
            T[t] = (N, g, P, D)
            order.append(t)
    return T, order


TIERS, ORDER = _tiers()


def added_set(N, D, P=P5):
    return set(tg.menu_g(N, D, P)[2])


def implied(state, tag, tiers=None):
    """(status, reason) if another decided tier settles this one, else None (as top_g.implied):
    a FOUND target at the same (N, g) makes it SKIP; a directly decided INFEASIBLE tier at the
    same (N, g, P) whose added set contains this tier's makes it INFEASIBLE."""
    tiers = tiers or TIERS
    N, g, P, D = tiers[tag]
    if tag in SANITY_H:
        return None
    mine = added_set(N, D, P)
    for other, st in state.items():
        if other == tag or other not in tiers or other in SANITY_H:
            continue
        N2, g2, P2, D2 = tiers[other]
        if (N2, g2, P2) != (N, g, P):
            continue
        if st.get("status") == "FOUND":
            return "SKIP", "n=%d found by %s" % (N - g, other)
        if st.get("status") == "INFEASIBLE" and not st.get("implied_by") \
                and mine <= added_set(N2, D2, P2):
            return "INFEASIBLE", other
    return None


def seeds_for(tag, state, ext, g1_state=None, per_q=10):
    """Class ids for a tier's first turn: the gate caches of routes 19d/19e (ext), every route-19g
    tier at the same (N, g, P) (g1_state, keyed by top_g tags) and every route-19h tier at the same
    (N, g, P). A class id is valid in any menu at the same N and g (clauses are rebuilt)."""
    N, g, P, _D = TIERS[tag]
    touch = set(to.pools_o(N, P)[0])
    src = "r%d" % N if g == 1 else "r%dg%d" % (N, g)
    pool = list((ext.get(src) or {}).get("classes") or [])
    for other, st in (g1_state or {}).items():
        if other in tg.TIERS and tg.TIERS[other][:3] == (N, g, P):
            pool.extend(st.get("classes") or [])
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


def certify(N, g, rule_json):
    """Four exact global checks of a FOUND rule, as top_g.certify. Returns (ok, cert, speeds,
    shifts)."""
    import probe_t_lib as ptl
    import top_q as tq

    n = N - g
    full = tq.full_cert(rules_m.rule_from_json(rule_json), N, n)
    ok4, note4 = ptl.stand_alone(full, n)
    cert = {k: v for k, v in full.items() if k not in ("speeds", "shifts")}
    cert["stand_alone"] = ok4
    cert["stand_alone_note"] = note4
    return bool(full.get("ok") and ok4), cert, full.get("speeds"), full.get("shifts")


def _tok(tag, st):
    if not st:
        return "%s:-" % tag
    return "%s:%s%d/%d" % (tag, st["status"][0], st.get("it_total", 0), st.get("sec_total", 0))


def report(state, order, why=""):
    toks = [_tok(t, state.get(t)) for t in order]
    lines = ["HIT " + " ".join(toks[i:i + 9]) for i in range(0, len(toks), 9)]
    new = []
    for t in order:
        st = state.get(t, {})
        if st.get("status") == "BUG":
            lines.append("BUG %s %s" % (t, " | ".join(st.get("why", []))[:240]))
        if st.get("status") == "INFEASIBLE" and t in SANITY_H:
            lines.append("BUG %s sanity tier INFEASIBLE: void every route-19h INFEASIBLE" % t)
        if st.get("status") != "FOUND":
            continue
        N, g, _P, _D = TIERS[t]
        word = "SANE" if t in SANITY_H else "RULE"
        if t not in SANITY_H:
            new.append(N - g)
        lines.append(("%s %s N=%d n=%d %s" % (word, t, N, N - g, tg.short_rule(st["rule"])))[:900])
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


def step(state, order, ext, g1_state, t_end, cap, cap_sanity, workers, out_dir, log):
    """Settle implied tiers, then run one turn of the next pending tier (as top_g.step)."""
    changed = True
    while changed:
        changed = False
        for t in order:
            if state.get(t, {}).get("status") in DECIDED:
                continue
            imp = implied(state, t)
            if imp:
                state[t] = dict(state.get(t, {}), status=imp[0], implied_by=imp[1])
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
    seeds = prev.get("classes") or seeds_for(tag, state, ext, g1_state)
    c = cap_sanity if tag in SANITY_H else cap
    try:
        info = tg.cegar_g(N, g, P, D, time.time() + min(c, left - 12), workers=workers,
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
            good, cert, speeds, shifts = certify(N, g, info["rule"])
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


def probe_h(label, budget=470, workers=8, cache=None, r1_dir=None, t1_dir=None, g1_dir=None,
            cap=180, cap_sanity=150):
    """Gate probe: run pending tiers until the budget ends; return a short report."""
    t0 = time.time()
    t_end = t0 + budget
    tmp = tempfile.gettempdir()
    cache = cache or os.path.join(tmp, "mv2-slr-h1")
    r1_dir = r1_dir or os.path.join(tmp, "mv2-slr-r1")
    t1_dir = t1_dir or os.path.join(tmp, "mv2-slr-t1")
    g1_dir = g1_dir or os.path.join(tmp, "mv2-slr-g1")
    os.makedirs(cache, exist_ok=True)
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {}) or {}
    ext = _ext(r1_dir, t1_dir)
    g1_state = rs._load(os.path.join(g1_dir, "state.json"), {}) or {}
    ok, note = rs.ensure_ortools()
    head = ["REPORT %s" % label, "ortools=%s %s ext=%d g1=%d tiers=%d" % (
        ok, note[:40], len(ext), len(g1_state), len(ORDER))]
    diag = []
    while ok:
        tag = step(state, ORDER, ext, g1_state, t_end, cap, cap_sanity, workers, cache,
                   diag.append)
        rs._save(state_path, state)
        if tag is None:
            break
    return "\n".join(head + diag[-40:] + [report(state, ORDER, "elapsed=%.0f" %
                                                 (time.time() - t0))])


def run_long(out, r1_dir=None, t1_dir=None, g1_dir=None, hours=20.0, cap=900, workers=2,
             max_rss_gb=2.5, max_turns=None):
    """Resumable long run over every route-19h tier (state written after every turn)."""
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "state.json")
    state = rs._load(state_path, {}) or {}
    ext = _ext(r1_dir, t1_dir)
    g1_state = rs._load(os.path.join(g1_dir, "state.json"), {}) if g1_dir else {}
    g1_state = g1_state or {}
    t_end = time.time() + hours * 3600.0
    ok, note = rs.ensure_ortools() if (max_turns is None or max_turns > 0) else (True, "skip")
    tg._append(out, "START %s ortools=%s %s ext=%d g1=%d tiers=%d cap=%d workers=%d hours=%.1f"
               % (tg._now(), ok, note[:40], len(ext), len(g1_state), len(ORDER), cap, workers,
                  hours))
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
        tag = step(state, ORDER, ext, g1_state, t_end - 60, cap, cap, workers, out,
                   lambda s: tg._append(out, "%s %s" % (tg._now(), s)))
        rs._save(state_path, state)
        tg._write(out, "report.txt", report(state, ORDER))
        if tag is None:
            why = "all decided" if pick(state, ORDER) is None else "time"
            break
        turns += 1
    rep = report(state, ORDER, why)
    tg._write(out, "report.txt", rep)
    tg._write(out, "done.txt", "%s %s" % (tg._now(), why))
    tg._append(out, "END %s %s" % (tg._now(), why))
    return state, why


def main(argv=None):
    ap = argparse.ArgumentParser(description="Route 19h long run (two-ladder menus)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--r1", default=None, help="copy of the gate cache mv2-slr-r1")
    ap.add_argument("--t1", default=None, help="copy of the gate cache mv2-slr-t1")
    ap.add_argument("--g1", default=None, help="copy of the route-19g cache mv2-slr-g1")
    ap.add_argument("--hours", type=float, default=20.0)
    ap.add_argument("--cap", type=int, default=900)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--max-rss-gb", type=float, default=2.5)
    a = ap.parse_args(argv)
    _state, why = run_long(a.out, a.r1, a.t1, a.g1, a.hours, a.cap, a.workers, a.max_rss_gb)
    print(open(os.path.join(a.out, "report.txt"), encoding="utf-8").read())
    return 0 if why in ("all decided", "time", "max_turns") else 1


if __name__ == "__main__":
    sys.exit(main())
