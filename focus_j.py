# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19n (PREREG_rules_ad.md): the last copy menu at N = 75, j(45) (n = 74).

Route 19j's copy menu j(D) (top_j.py) at N = 75 has copy factor m = 25. After routes 19h and 19h2,
j(9) (inside h(225)) and j(27), j(81) (inside h(2025)) are INFEASIBLE at N = 75. j(45) adds the
speed 125, which no tested menu at N = 75 holds; its other added speeds are exactly h(225)'s, so
any rule in it must add 125 (checked here after every turn; a rule without 125 is a BUG).

This module adds the tier j75d45 to top_j's tier table and runs top_j.step unchanged (same CEGAR
loop, exact fixed-N test, four exact global checks of any FOUND rule) on two tiers: the sanity
tier j80d9 (holds the n = 79 rule) and j75d45. The first turn of j75d45 is seeded with the class
ids route 19h collected at N = 75 (seeds only change speed, never the answer). INFEASIBLE says
only "no rule of gain >= 1 in menu j(45) at N = 75"; it is never a statement about the conjecture.

    python focus_j.py --out OUT [--hstate runs/h2/state.json] [--hours 40] [--cap 14400]
                      [--workers 4] [--max-rss-gb 3.5]
"""
import argparse
import os
import sys
import tempfile
import time

import rules_m
import rule_search_s as rs
import top_g as tg
import top_j as tj

TARGET = "j75d45"
SANITY = "j80d9"
SEED_TIERS = ("h75d2025", "h75d405", "h75d225")
MUST_ADD = 125
HERE = os.path.dirname(os.path.abspath(__file__))
H_STATE = os.path.join(HERE, "runs", "h2", "state.json")


def setup():
    """Register the tier j75d45 in top_j.TIERS (top_j.step reads it there) and return the order."""
    tj.TIERS[TARGET] = (75, 1, tj.P5, 45)
    return [SANITY, TARGET]


def h_seeds(path=H_STATE):
    """Class ids [q, k] of route 19h's tiers at N = 75 (deduplicated, touchable q only)."""
    st = rs._load(path, {}) if path else {}
    st = st or {}
    touch = set(tj.menu_j(75, 45)[0])
    out, seen = [], set()
    for t in SEED_TIERS:
        for qk in (st.get(t) or {}).get("classes") or []:
            q, k = int(qk[0]), int(qk[1])
            if q in touch and (q, k) not in seen:
                seen.add((q, k))
                out.append([q, k])
    return out


def prime(state, seeds):
    """Give j75d45 its seeds for the first turn (top_j.step uses a tier's own classes first)."""
    if TARGET not in state:
        state[TARGET] = {"status": "PENDING", "classes": list(seeds), "turns": 0,
                         "primed": len(seeds)}
    return state


def check_125(state):
    """N-R4: a FOUND j75d45 rule must add the runner 125. Returns True, False or None (no rule)."""
    st = state.get(TARGET) or {}
    if st.get("status") != "FOUND" or not st.get("rule"):
        return None
    rule = rules_m.rule_from_json(st["rule"])
    ok = MUST_ADD in [int(a) for a in rule["added"]]
    if not ok:
        st["consistency"] = "rule adds no 125: contradicts h75d225 INFEASIBLE (route 19h)"
    return ok


def probe_n(label, budget=470, workers=8, cache=None, cap=330, cap_sanity=120, h_state=H_STATE):
    """Gate probe: run the two tiers until the budget ends; return a short report."""
    order = setup()
    t0 = time.time()
    t_end = t0 + budget
    cache = cache or os.path.join(tempfile.gettempdir(), "mv2-slr-n1")
    os.makedirs(cache, exist_ok=True)
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {}) or {}
    seeds = h_seeds(h_state)
    prime(state, seeds)
    ok, note = rs.ensure_ortools()
    head = ["REPORT %s" % label, "ortools=%s %s seeds=%d tiers=%d" % (ok, note[:40], len(seeds),
                                                                     len(order))]
    diag = []
    while ok:
        tag = tj.step(state, order, t_end, cap, cap_sanity, workers, cache, diag.append)
        check_125(state)
        rs._save(state_path, state)
        if tag is None:
            break
    return "\n".join(head + diag[-40:] + [tj.report(state, order, "elapsed=%.0f" %
                                                    (time.time() - t0))])


def run_long(out, h_state=H_STATE, hours=40.0, cap=14400, workers=4, max_rss_gb=3.5,
             max_turns=None):
    """Resumable long run over the two tiers (state written after every turn)."""
    order = setup()
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "state.json")
    state = rs._load(state_path, {}) or {}
    seeds = h_seeds(h_state)
    prime(state, seeds)
    t_end = time.time() + hours * 3600.0
    ok, note = rs.ensure_ortools() if (max_turns is None or max_turns > 0) else (True, "skip")
    tg._append(out, "START %s ortools=%s %s seeds=%d tiers=%d cap=%d workers=%d hours=%.1f" % (
        tg._now(), ok, note[:40], len(seeds), len(order), cap, workers, hours))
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
        tag = tj.step(state, order, t_end - 60, cap, min(cap, 900), workers, out,
                      lambda s: tg._append(out, "%s %s" % (tg._now(), s)))
        check_125(state)
        rs._save(state_path, state)
        tg._write(out, "report.txt", tj.report(state, order))
        if tag is None:
            why = "all decided" if tj.pick(state, order) is None else "time"
            break
        turns += 1
    rep = tj.report(state, order, why)
    tg._write(out, "report.txt", rep)
    tg._write(out, "done.txt", "%s %s" % (tg._now(), why))
    tg._append(out, "END %s %s" % (tg._now(), why))
    return state, why


def main(argv=None):
    ap = argparse.ArgumentParser(description="Route 19n: copy menu j(45) at N = 75")
    ap.add_argument("--out", required=True)
    ap.add_argument("--hstate", default=H_STATE, help="route 19h/19h2 state.json (seeds only)")
    ap.add_argument("--hours", type=float, default=40.0)
    ap.add_argument("--cap", type=int, default=14400)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-rss-gb", type=float, default=3.5)
    a = ap.parse_args(argv)
    _state, why = run_long(a.out, a.hstate, a.hours, a.cap, a.workers, a.max_rss_gb)
    print(open(os.path.join(a.out, "report.txt"), encoding="utf-8").read())
    return 0 if why in ("all decided", "time", "max_turns") else 1


if __name__ == "__main__":
    sys.exit(main())
