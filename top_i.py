# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19i (PREREG_rules_x.md): divisor-ladder menus at bases whose top speed is untouched.

Routes 19d-19h only used bases N whose top speed 2N is 5- or 7-smooth (the "top trick"). Route
19i runs route 19g's exact search (top_g.cegar_g in menu g(D), unchanged) at the 27 bases N in
59..95 with N - 1 open and 2N not 7-smooth. There top_o.pools_o leaves 2N out of the touchable
speeds, so every rule searched here leaves the top speed alone, as Poliakova's uniform rules do
(arXiv:2609.23952). Sanity tier: N = 97, D = 45, which holds Poliakova's 9 -> 8 rule (n = 96).
INFEASIBLE says only "no rule of gain >= 1 in menu g(D) at this base".

    python top_i.py --out OUT [--i1 DIR] [--hours 18] [--cap 900] [--workers 4]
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
D_LIST_I = (45, 81, 135)
BASES_I = (95, 94, 93, 92, 91, 89, 88, 87, 86, 85, 83, 82, 79, 78, 77, 76, 74, 73, 71, 69, 68,
           67, 66, 65, 62, 61, 59)
SANITY_I = {"i97d45": (97, 1, P5, 45)}   # holds Poliakova's 9 -> 8 rule (n = 96, known)
DECIDED = tg.DECIDED


def tag_i(N, D):
    return "i%dd%d" % (N, D)


def _tiers():
    T = dict(SANITY_I)
    order = list(SANITY_I)
    for D in D_LIST_I:
        for N in BASES_I:
            t = tag_i(N, D)
            T[t] = (N, 1, P5, D)
            order.append(t)
    return T, order


TIERS, ORDER = _tiers()


def added_set(N, D, P=P5):
    return set(tg.menu_g(N, D, P)[2])


def implied(state, tag, tiers=None):
    """(status, reason) if another decided tier settles this one, else None (as top_g.implied)."""
    tiers = tiers or TIERS
    N, g, P, D = tiers[tag]
    if tag in SANITY_I:
        return None
    mine = added_set(N, D, P)
    for other, st in state.items():
        if other == tag or other not in tiers or other in SANITY_I:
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


def seeds_for(tag, state, per_q=10):
    """Class ids collected by other route-19i tiers at the same (N, g, P)."""
    N, g, P, _D = TIERS[tag]
    touch = set(to.pools_o(N, P)[0])
    byq = {}
    for other, st in state.items():
        if other in TIERS and TIERS[other][:3] == (N, g, P):
            for q, k in st.get("classes") or []:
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
    """Four exact global checks of a FOUND rule (as top_g.certify)."""
    import probe_t_lib as ptl
    import top_q as tq

    n = N - g
    full = tq.full_cert(rules_m.rule_from_json(rule_json), N, n)
    ok4, note4 = ptl.stand_alone(full, n)
    cert = {k: v for k, v in full.items() if k not in ("speeds", "shifts")}
    cert["stand_alone"] = ok4
    cert["stand_alone_note"] = note4
    return bool(full.get("ok") and ok4), cert, full.get("speeds"), full.get("shifts")


def neighbours(rule_json, N, g=1):
    """Prediction I-R4: does the same rule pass fixed_check at N - 1 and N + 1? Only for a
    rule that touches nothing above 2(N - 1). Returns {N': bool or None}."""
    rule = rules_m.rule_from_json(rule_json)
    _m, removed, reph, _added = rules_m._norm_rule(rule)
    top = max(list(removed) + list(reph))
    out = {}
    for N2 in (N - 1, N + 1):
        if top > 2 * N2:
            out[N2] = None
            continue
        try:
            out[N2] = bool(to.fixed_check(rule, N2, g=g)[0])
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
        if st.get("status") == "INFEASIBLE" and t in SANITY_I:
            lines.append("BUG %s sanity tier INFEASIBLE: void every route-19i INFEASIBLE" % t)
        if st.get("status") != "FOUND":
            continue
        N, g, _P, _D = TIERS[t]
        word = "SANE" if t in SANITY_I else "RULE"
        if t not in SANITY_I:
            new.append(N - g)
        lines.append(("%s %s N=%d n=%d %s" % (word, t, N, N - g, tg.short_rule(st["rule"])))[:900])
        lines.append("CERT %s %s" % (t, json.dumps(st.get("cert"))[:300]))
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


def step(state, order, t_end, cap, cap_sanity, workers, out_dir, log):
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
    seeds = prev.get("classes") or seeds_for(tag, state)
    c = cap_sanity if tag in SANITY_I else cap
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
            if tag not in SANITY_I:
                try:
                    info["neighbours"] = {str(k): v for k, v in
                                          neighbours(info["rule"], N, g).items()}
                except Exception as e:
                    info["neighbours"] = {"why": repr(e)[:80]}
            with open(os.path.join(out_dir, "cert_%s.json" % tag), "w", encoding="utf-8") as f:
                json.dump({"tag": tag, "N": N, "n": N - g, "D": D, "rule": info["rule"],
                           "speeds": speeds, "shifts": [str(x) for x in shifts],
                           "cert": cert, "neighbours": info.get("neighbours")}, f)
    state[tag] = info
    log("D %s %s turn=%d seeded=%d it=%d cls=%d added=%s solve=%s sec=%s" % (
        tag, info["status"][:4], info["turns"], info["seeded"], info.get("iterations", 0),
        len(info.get("classes") or []), info.get("n_added", "-"), info.get("solve_seconds", "-"),
        info.get("seconds", "-")))
    return tag


def probe_i(label, budget=470, workers=8, cache=None, cap=180, cap_sanity=240):
    """Gate probe: run pending tiers until the budget ends; return a short report."""
    t0 = time.time()
    t_end = t0 + budget
    cache = cache or os.path.join(tempfile.gettempdir(), "mv2-slr-i1")
    os.makedirs(cache, exist_ok=True)
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {}) or {}
    ok, note = rs.ensure_ortools()
    head = ["REPORT %s" % label, "ortools=%s %s tiers=%d" % (ok, note[:40], len(ORDER))]
    diag = []
    while ok:
        tag = step(state, ORDER, t_end, cap, cap_sanity, workers, cache, diag.append)
        rs._save(state_path, state)
        if tag is None:
            break
    return "\n".join(head + diag[-60:] + [report(state, ORDER, "elapsed=%.0f" %
                                                 (time.time() - t0))])


def run_long(out, i1_dir=None, hours=18.0, cap=900, workers=4, max_rss_gb=3.0, max_turns=None):
    """Resumable long run over every route-19i tier (state written after every turn). If out has
    no state yet and i1_dir holds the gate cache, start from that state."""
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "state.json")
    state = rs._load(state_path, {}) or {}
    seeded_from = "-"
    if not state and i1_dir:
        state = rs._load(os.path.join(i1_dir, "state.json"), {}) or {}
        seeded_from = "i1=%d" % len(state)
    t_end = time.time() + hours * 3600.0
    ok, note = rs.ensure_ortools() if (max_turns is None or max_turns > 0) else (True, "skip")
    tg._append(out, "START %s ortools=%s %s from=%s tiers=%d cap=%d workers=%d hours=%.1f" % (
        tg._now(), ok, note[:40], seeded_from, len(ORDER), cap, workers, hours))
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
    ap = argparse.ArgumentParser(description="Route 19i long run (bases with untouched top)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--i1", default=None, help="copy of the gate cache mv2-slr-i1 (optional)")
    ap.add_argument("--hours", type=float, default=18.0)
    ap.add_argument("--cap", type=int, default=900)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-rss-gb", type=float, default=3.0)
    a = ap.parse_args(argv)
    _state, why = run_long(a.out, a.i1, a.hours, a.cap, a.workers, a.max_rss_gb)
    print(open(os.path.join(a.out, "report.txt"), encoding="utf-8").read())
    return 0 if why in ("all decided", "time", "max_turns") else 1


if __name__ == "__main__":
    sys.exit(main())
