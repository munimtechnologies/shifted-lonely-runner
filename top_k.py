# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19k (PREREG_rules_z.md): gain 2 in route 19j's odd-scaled copy menu, at base N = n + 2.

Routes 19g, 19i and 19j searched every open case n at its natural base N = n + 1 with gain-1
rules. A gain-g rule at base N gives n = N - g, so every open n has a second base N = n + 2 with
gain 2, and there the copy menu uses a different m (N with its factors 2 and 3 removed). Menu,
exact class clauses, CEGAR loop, fixed-N test and the four global checks are those of route 19j
(top_j.menu_j, top_j.cegar_j with g = 2, top_i.certify), unchanged. Gain 2 was searched before only
at N = 64, 80 and 96 (routes 19g, 19h); those bases are left out. INFEASIBLE says only "no rule of
gain >= 2 in menu j(D) at this base".

    python top_k.py --out OUT [--k1 DIR] [--jstate FILE] [--hours 18] [--cap 900] [--workers 4]
"""
import argparse
import json
import os
import sys
import tempfile
import time

import rule_search_s as rs
import top_g as tg
import top_i as ti
import top_j as tj
import top_o as to

P5 = tg.P5
D_LIST_K = (81, 45, 27, 9)
OPEN_N = tuple(n for n in range(58, 95) if n not in (63, 79))
DONE_G2 = (64, 80, 96)   # gain-2 bases already searched by routes 19g and 19h
BASES_K = tuple(n + 2 for n in sorted(OPEN_N, reverse=True) if n + 2 not in DONE_G2)
SANITY_K = {"k97g1d9": (97, 1, P5, 9),    # Poliakova's 9 -> 8 rule (n = 96, known)
            "k80g1d9": (80, 1, P5, 9)}    # the n = 79 rule
DECIDED = tg.DECIDED


def tag_k(N, D):
    return "k%dg2d%d" % (N, D)


def _tiers():
    T = dict(SANITY_K)
    order = list(SANITY_K)
    for D in D_LIST_K:
        for N in BASES_K:
            t = tag_k(N, D)
            T[t] = (N, 2, P5, D)
            order.append(t)
    return T, order


TIERS, ORDER = _tiers()


def implied(state, tag):
    """(status, reason) if another decided tier settles this one, else None (as top_j.implied):
    a FOUND target at the same base makes it SKIP; a directly decided INFEASIBLE target at the
    same base whose added set contains this tier's makes it INFEASIBLE."""
    N, g, P, D = TIERS[tag]
    if tag in SANITY_K:
        return None
    mine = set(tj.added_j(N, D))
    for other, st in state.items():
        if other == tag or other not in TIERS or other in SANITY_K:
            continue
        N2, g2, P2, D2 = TIERS[other]
        if (N2, g2, P2) != (N, g, P):
            continue
        if st.get("status") == "FOUND":
            return "SKIP", "n=%d found by %s" % (N - g, other)
        if st.get("status") == "INFEASIBLE" and not st.get("implied_by") \
                and mine <= set(tj.added_j(N2, D2)):
            return "INFEASIBLE", other
    return None


def seeds_for(tag, state, jstate=None, per_q=10):
    """Class ids collected at the same base N by other route-19k tiers and by route 19j."""
    N, g, P, _D = TIERS[tag]
    touch = set(tj.menu_j(N, 1, P)[0])
    byq = {}
    pools = [(state, TIERS, g), (jstate or {}, tj.TIERS, 1)]
    for st_all, tiers, gg in pools:
        for other, st in st_all.items():
            if other in tiers and tiers[other][:3] == (N, gg, P):
                for q, k in st.get("classes") or []:
                    if int(q) in touch:
                        byq.setdefault(int(q), set()).add(int(k))
    out = []
    for q in sorted(byq):
        for k in to._spread(sorted(byq[q]), per_q):
            out.append([q, k])
    return out


def pick(state, order):
    return tj.pick(state, order)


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
        if st.get("status") == "INFEASIBLE" and t in SANITY_K:
            lines.append("BUG %s sanity tier INFEASIBLE: void every route-19k INFEASIBLE" % t)
        if st.get("status") != "FOUND":
            continue
        N, g, _P, _D = TIERS[t]
        word = "SANE" if t in SANITY_K else "RULE"
        if t not in SANITY_K:
            new.append(N - g)
        lines.append(("%s %s N=%d n=%d %s" % (word, t, N, N - g, tg.short_rule(st["rule"])))[:900])
        lines.append("CERT %s %s" % (t, json.dumps(st.get("cert"))[:300]))
        if st.get("copy") is not None:
            lines.append("COPY %s %s" % (t, json.dumps(st.get("copy"))))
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
    """Settle implied tiers, then run one turn of the next pending tier (as top_j.step)."""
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
    seeds = prev.get("classes") or seeds_for(tag, state, jstate)
    c = cap_sanity if tag in SANITY_K else cap
    try:
        info = tj.cegar_j(N, g, P, D, time.time() + min(c, left - 12), workers=workers,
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
            good, cert, speeds, shifts = ti.certify(N, g, info["rule"])
        except Exception as e:
            good, cert, speeds, shifts = False, {"why": repr(e)[:120]}, None, None
        info["cert"] = cert
        try:
            used, adds = tj.copy_used(info["rule"], N)
            info["copy"] = {"touched": used, "added": adds}
        except Exception as e:
            info["copy"] = {"why": repr(e)[:80]}
        if not good:
            info["status"] = "BUG"
            info["why"] = ["fixed_check passed but a global check failed",
                           json.dumps(cert)[:160]]
        else:
            if tag not in SANITY_K:
                try:
                    info["neighbours"] = {str(k): v for k, v in
                                          ti.neighbours(info["rule"], N, g).items()}
                except Exception as e:
                    info["neighbours"] = {"why": repr(e)[:80]}
            with open(os.path.join(out_dir, "cert_%s.json" % tag), "w", encoding="utf-8") as f:
                json.dump({"tag": tag, "N": N, "g": g, "n": N - g, "D": D, "rule": info["rule"],
                           "speeds": speeds, "shifts": [str(x) for x in (shifts or [])],
                           "cert": cert, "copy": info.get("copy"),
                           "neighbours": info.get("neighbours")}, f)
    state[tag] = info
    log("D %s %s turn=%d seeded=%d it=%d cls=%d added=%s solve=%s sec=%s" % (
        tag, info["status"][:4], info["turns"], info["seeded"], info.get("iterations", 0),
        len(info.get("classes") or []), info.get("n_added", "-"), info.get("solve_seconds", "-"),
        info.get("seconds", "-")))
    return tag


def _load(path):
    if not path:
        return {}
    return rs._load(path, {}) or {}


def probe_k(label, budget=470, workers=8, cache=None, cap=180, cap_sanity=120, jstate_path=None):
    """Gate probe: run pending tiers until the budget ends; return a short report."""
    t0 = time.time()
    t_end = t0 + budget
    cache = cache or os.path.join(tempfile.gettempdir(), "mv2-slr-k1")
    os.makedirs(cache, exist_ok=True)
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {}) or {}
    if jstate_path is None:
        jstate_path = os.path.join(tempfile.gettempdir(), "mv2-slr-j1", "state.json")
    jstate = _load(jstate_path)
    ok, note = rs.ensure_ortools()
    head = ["REPORT %s" % label, "ortools=%s %s tiers=%d jstate=%d" % (ok, note[:40], len(ORDER),
                                                                       len(jstate))]
    diag = []
    while ok:
        tag = step(state, ORDER, t_end, cap, cap_sanity, workers, cache, diag.append, jstate)
        rs._save(state_path, state)
        if tag is None:
            break
    return "\n".join(head + diag[-60:] + [report(state, ORDER, "elapsed=%.0f" %
                                                 (time.time() - t0))])


def run_long(out, k1_dir=None, jstate_path=None, hours=18.0, cap=900, workers=4, max_rss_gb=3.0,
             max_turns=None):
    """Resumable long run over every route-19k tier (state written after every turn). If out has
    no state yet and k1_dir holds the gate cache, start from that state. jstate_path: route 19j's
    state.json, used only for seed classes."""
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "state.json")
    state = rs._load(state_path, {}) or {}
    seeded_from = "-"
    if not state and k1_dir:
        state = rs._load(os.path.join(k1_dir, "state.json"), {}) or {}
        seeded_from = "k1=%d" % len(state)
    jstate = _load(jstate_path)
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
            why = "all decided" if pick(state, ORDER) is None else "time"
            break
        turns += 1
    rep = report(state, ORDER, why)
    tg._write(out, "report.txt", rep)
    tg._write(out, "done.txt", "%s %s" % (tg._now(), why))
    tg._append(out, "END %s %s" % (tg._now(), why))
    return state, why


def main(argv=None):
    ap = argparse.ArgumentParser(description="Route 19k long run (gain 2, odd-scaled copy menu)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--k1", default=None, help="copy of the gate cache mv2-slr-k1 (optional)")
    ap.add_argument("--jstate", default=None, help="route 19j state.json (seeds only)")
    ap.add_argument("--hours", type=float, default=18.0)
    ap.add_argument("--cap", type=int, default=900)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-rss-gb", type=float, default=3.0)
    a = ap.parse_args(argv)
    _state, why = run_long(a.out, a.k1, a.jstate, a.hours, a.cap, a.workers, a.max_rss_gb)
    print(open(os.path.join(a.out, "report.txt"), encoding="utf-8").read())
    return 0 if why in ("all decided", "time", "max_turns") else 1


if __name__ == "__main__":
    sys.exit(main())
