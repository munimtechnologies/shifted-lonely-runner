# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19j (PREREG_rules_y.md): the odd-scaled copy menu at bases whose top speed is not smooth.

The n = 79 rule (cover_n079.json, base N = 80) splits into two copies of one pattern:

  * the 1-copy: touched 4, 8, 12, 16, 24, 32, 48, 96 (all 2^a 3^b), added 3, 9;
  * the 5-copy: touched 20, 40, 60, 80, 120, 160 = 5 x (4, 8, 12, 16, 24, 32), added 5, 15, 45
    = 5 x (1, 3, 9).

Its top speed 2N = 160 lies in the 5-copy, and 5 is exactly the part of N = 80 left after removing
the factors 2 and 3. Callens's n = 63 rule and the small n = 63 rule (N = 64) are the case m = 1.
Route 19i searched the 27 bases N in 59..95 with N - 1 open and 2N not 7-smooth, but its menu had
no speed of the m-copy at all (every touchable speed was 5-smooth), so the top trick was absent.

Menu j(D) at base N, with m = N with all factors 2 and 3 removed:

  touchable: route 19i's touchable speeds (5-smooth multiples of 4 up to 2N) plus the m-copy
             C(N) = {m 2^a 3^b <= 2N, a >= 2} together with the top speed 2N; s0 in {0, 1/2};
  added:     the divisors of D and m times the divisors of D, up to 2N + 1; s0 in {1/4, 3/4};
  offsets:   halves of delta on [-2, 2], exactly as routes 19g and 19i.

At N = 80 (m = 5), menu j(9) equals route 19g's menu g(45), which holds the n = 79 rule (sanity
tier j80d9). At N = 97 (m = 97) menu j(9) holds Poliakova's 9 -> 8 rule (sanity tier j97d9).
Search, exact fixed-N test and the four global checks are those of routes 19g and 19i, unchanged.
INFEASIBLE says only "no rule of gain >= 1 in menu j(D) at this base".

    python top_j.py --out OUT [--j1 DIR] [--istate FILE] [--hours 18] [--cap 900] [--workers 4]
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
import top_i as ti
import top_o as to

P5 = tg.P5
D_LIST_J = (81, 45, 27, 9)
BASES_J = ti.BASES_I
SANITY_J = {"j97d9": (97, 1, P5, 9),    # holds Poliakova's 9 -> 8 rule (n = 96, known)
            "j80d9": (80, 1, P5, 9)}    # equals menu g(45) at N = 80: holds the n = 79 rule
DECIDED = tg.DECIDED


def tag_j(N, D):
    return "j%dd%d" % (N, D)


def _tiers():
    T = dict(SANITY_J)
    order = list(SANITY_J)
    for D in D_LIST_J:
        for N in BASES_J:
            t = tag_j(N, D)
            T[t] = (N, 1, P5, D)
            order.append(t)
    return T, order


TIERS, ORDER = _tiers()


def m_of(N):
    """N with every factor 2 and 3 removed."""
    m = N
    for p in (2, 3):
        while m % p == 0:
            m //= p
    return m


def copy_touch(N):
    """The m-copy C(N): m 2^a 3^b <= 2N with a >= 2, plus the top speed 2N (sorted)."""
    m = m_of(N)
    out = {2 * N}
    a = 4
    while m * a <= 2 * N:
        v = m * a
        while v <= 2 * N:
            out.add(v)
            v *= 3
        a *= 2
    return sorted(out)


def added_j(N, D):
    """Divisors of D and m times the divisors of D, up to 2N + 1 (sorted)."""
    if D % 2 == 0 or D < 1:
        raise ValueError("D must be a positive odd number")
    m = m_of(N)
    ds = tg.divisors(D)
    return sorted({a for a in ds + [m * d for d in ds] if a <= 2 * N + 1})


def menu_j(N, D, P=P5):
    """(touch, fixed, added) of menu j(D) at base N."""
    touch_o, fixed_o, _added = to.pools_o(N, P)
    cs = set(copy_touch(N))
    touch = sorted(set(touch_o) | cs)
    fixed = [w for w in fixed_o if w not in cs]
    return touch, fixed, added_j(N, D)


def in_menu_j(rule, N, D, P=P5):
    """Does the rule lie in menu j(D) at base N? Returns (ok, reason)."""
    touch, _fixed, added = menu_j(N, D, P)
    tset, aset, bset = set(touch), set(added), set(to.betas_of("h"))
    for w in rule["removed"]:
        if int(w) not in tset:
            return False, "removed %s not touchable" % w
    for w, (s0, b) in rule["rephased"].items():
        if int(w) not in tset or tg.F(s0) not in tg.S0_TOUCH or tg.F(b) not in bset:
            return False, "rephased %s@%s,%s" % (w, s0, b)
    for a, (s0, b) in rule["added"].items():
        if int(a) not in aset or tg.F(s0) not in tg.S0_ADDED or tg.F(b) not in bset:
            return False, "added %s@%s,%s" % (a, s0, b)
    return True, "ok"


def copy_used(rule_json, N):
    """Copy items a rule uses: touched speeds in C(N) outside route 19i's touchable set, and added
    speeds that are m times a divisor (m > 1). Route 19i found every target menu INFEASIBLE, so a
    FOUND rule at a target base that uses no copy item would contradict it (reported as BUG)."""
    rule = rules_m.rule_from_json(rule_json)
    m = m_of(N)
    old = set(to.pools_o(N, P5)[0])
    cs = set(copy_touch(N)) - old
    used = sorted(w for w in list(rule["removed"]) + list(rule["rephased"]) if w in cs)
    adds = sorted(a for a in rule["added"] if m > 1 and a % m == 0)
    return used, adds


def cegar_j(N, g, P, D, deadline, workers=8, seed_classes=None, per_q=16, seed_per_q=3):
    """top_g.cegar_g with menu j(D) in place of menu g(D) (every other line unchanged)."""
    import top_p as tp

    t0 = time.time()
    rho = to.rho_of(N, g)
    touch, fixed, added = menu_j(N, D, P)
    tset = set(touch)
    betas = to.betas_of("h")
    clauses = {}

    def add_class(q, k):
        if q not in tset or (q, k) in clauses:
            return False
        clauses[(q, k)] = tg.class_clauses_g(q, k, N, rho, touch, fixed, added, tg.S0_TOUCH,
                                             tg.S0_ADDED, betas)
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
            break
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

def implied(state, tag, tiers=None):
    """(status, reason) if another decided tier settles this one, else None: a FOUND target at
    the same base makes it SKIP; a directly decided INFEASIBLE tier at the same base whose added
    set contains this tier's makes it INFEASIBLE (the touchable set does not depend on D)."""
    tiers = tiers or TIERS
    N, g, P, D = tiers[tag]
    if tag in SANITY_J:
        return None
    mine = set(added_j(N, D))
    for other, st in state.items():
        if other == tag or other not in tiers or other in SANITY_J:
            continue
        N2, g2, P2, D2 = tiers[other]
        if (N2, g2, P2) != (N, g, P):
            continue
        if st.get("status") == "FOUND":
            return "SKIP", "n=%d found by %s" % (N - g, other)
        if st.get("status") == "INFEASIBLE" and not st.get("implied_by") \
                and mine <= set(added_j(N2, D2)):
            return "INFEASIBLE", other
    return None


def seeds_for(tag, state, istate=None, per_q=10):
    """Class ids collected at the same base by other route-19j tiers and by route 19i."""
    N, g, P, _D = TIERS[tag]
    touch = set(menu_j(N, 1, P)[0])
    byq = {}
    pools = [(state, TIERS), (istate or {}, ti.TIERS)]
    for st_all, tiers in pools:
        for other, st in st_all.items():
            if other in tiers and tiers[other][:3] == (N, g, P):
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
        if st.get("status") == "INFEASIBLE" and t in SANITY_J:
            lines.append("BUG %s sanity tier INFEASIBLE: void every route-19j INFEASIBLE" % t)
        if st.get("status") != "FOUND":
            continue
        N, g, _P, _D = TIERS[t]
        word = "SANE" if t in SANITY_J else "RULE"
        if t not in SANITY_J:
            new.append(N - g)
        lines.append(("%s %s N=%d n=%d %s" % (word, t, N, N - g, tg.short_rule(st["rule"])))[:900])
        lines.append("CERT %s %s" % (t, json.dumps(st.get("cert"))[:300]))
        if st.get("copy") is not None:
            lines.append("COPY %s %s" % (t, json.dumps(st.get("copy"))))
        if st.get("consistency"):
            lines.append("BUG %s %s" % (t, st["consistency"]))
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


def step(state, order, t_end, cap, cap_sanity, workers, out_dir, log, istate=None):
    """Settle implied tiers, then run one turn of the next pending tier (as top_i.step)."""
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
    seeds = prev.get("classes") or seeds_for(tag, state, istate)
    c = cap_sanity if tag in SANITY_J else cap
    try:
        info = cegar_j(N, g, P, D, time.time() + min(c, left - 12), workers=workers,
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
            used, adds = copy_used(info["rule"], N)
            info["copy"] = {"touched": used, "added": adds}
        except Exception as e:
            used, adds = None, None
            info["copy"] = {"why": repr(e)[:80]}
        if not good:
            info["status"] = "BUG"
            info["why"] = ["fixed_check passed but a global check failed",
                           json.dumps(cert)[:160]]
        else:
            if tag not in SANITY_J and used is not None and not used and not adds:
                # a certified rule stays FOUND, but it means some route-19i INFEASIBLE was wrong
                info["consistency"] = "uses no copy item: contradicts route 19i"
            if tag not in SANITY_J:
                try:
                    info["neighbours"] = {str(k): v for k, v in
                                          ti.neighbours(info["rule"], N, g).items()}
                except Exception as e:
                    info["neighbours"] = {"why": repr(e)[:80]}
            with open(os.path.join(out_dir, "cert_%s.json" % tag), "w", encoding="utf-8") as f:
                json.dump({"tag": tag, "N": N, "n": N - g, "D": D, "rule": info["rule"],
                           "speeds": speeds, "shifts": [str(x) for x in shifts],
                           "cert": cert, "copy": info.get("copy"),
                           "neighbours": info.get("neighbours")}, f)
    state[tag] = info
    log("D %s %s turn=%d seeded=%d it=%d cls=%d added=%s solve=%s sec=%s" % (
        tag, info["status"][:4], info["turns"], info["seeded"], info.get("iterations", 0),
        len(info.get("classes") or []), info.get("n_added", "-"), info.get("solve_seconds", "-"),
        info.get("seconds", "-")))
    return tag


def _load_istate(path):
    if not path:
        return {}
    return rs._load(path, {}) or {}


def probe_j(label, budget=470, workers=8, cache=None, cap=180, cap_sanity=240, istate_path=None):
    """Gate probe: run pending tiers until the budget ends; return a short report."""
    t0 = time.time()
    t_end = t0 + budget
    cache = cache or os.path.join(tempfile.gettempdir(), "mv2-slr-j1")
    os.makedirs(cache, exist_ok=True)
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {}) or {}
    if istate_path is None:
        istate_path = os.path.join(tempfile.gettempdir(), "mv2-slr-i1", "state.json")
    istate = _load_istate(istate_path)
    ok, note = rs.ensure_ortools()
    head = ["REPORT %s" % label, "ortools=%s %s tiers=%d istate=%d" % (ok, note[:40], len(ORDER),
                                                                        len(istate))]
    diag = []
    while ok:
        tag = step(state, ORDER, t_end, cap, cap_sanity, workers, cache, diag.append, istate)
        rs._save(state_path, state)
        if tag is None:
            break
    return "\n".join(head + diag[-60:] + [report(state, ORDER, "elapsed=%.0f" %
                                                 (time.time() - t0))])


def run_long(out, j1_dir=None, istate_path=None, hours=18.0, cap=900, workers=4, max_rss_gb=3.0,
             max_turns=None):
    """Resumable long run over every route-19j tier (state written after every turn). If out has
    no state yet and j1_dir holds the gate cache, start from that state. istate_path: route 19i's
    final state.json, used only for seed classes."""
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "state.json")
    state = rs._load(state_path, {}) or {}
    seeded_from = "-"
    if not state and j1_dir:
        state = rs._load(os.path.join(j1_dir, "state.json"), {}) or {}
        seeded_from = "j1=%d" % len(state)
    istate = _load_istate(istate_path)
    t_end = time.time() + hours * 3600.0
    ok, note = rs.ensure_ortools() if (max_turns is None or max_turns > 0) else (True, "skip")
    tg._append(out, "START %s ortools=%s %s from=%s istate=%d tiers=%d cap=%d workers=%d "
                    "hours=%.1f" % (tg._now(), ok, note[:40], seeded_from, len(istate),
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
                   lambda s: tg._append(out, "%s %s" % (tg._now(), s)), istate)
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
    ap = argparse.ArgumentParser(description="Route 19j long run (odd-scaled copy menu)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--j1", default=None, help="copy of the gate cache mv2-slr-j1 (optional)")
    ap.add_argument("--istate", default=None, help="route 19i final state.json (seeds only)")
    ap.add_argument("--hours", type=float, default=18.0)
    ap.add_argument("--cap", type=int, default=900)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-rss-gb", type=float, default=3.0)
    a = ap.parse_args(argv)
    _state, why = run_long(a.out, a.j1, a.istate, a.hours, a.cap, a.workers, a.max_rss_gb)
    print(open(os.path.join(a.out, "report.txt"), encoding="utf-8").read())
    return 0 if why in ("all decided", "time", "max_turns") else 1


if __name__ == "__main__":
    sys.exit(main())
