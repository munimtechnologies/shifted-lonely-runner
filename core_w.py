# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19w (PREREG_rules_af.md): small unsat cores of INFEASIBLE fixed-base tiers.

A tier is INFEASIBLE when no rule of gain >= g in its finite menu satisfies the clauses of the
class ids (q, k) collected for it (routes 19g-19n; re-checked by verify_v.py, route 19v). Each
class (q, k) stands for one time window t near k/q at which the touched speed q must not leave
the runner set lonelier than 1/(N+1). This module asks: how few of those windows already rule
the whole menu out?

Method. verify_v.cnf_v builds the menu's CNF without class clauses (exactly-one groups and the
gain totalizer). Each class gets a selector variable s; every clause c of the class becomes
(not s) or c or u(q). Solving under the assumption that a subset of selectors is true is the same
as solving with only those classes. A CDCL solver (Glucose 4 via python-sat, incremental, so
learned clauses are kept between calls) returns a core (a subset of the assumed classes that is
already UNSAT). shrink() trims it by re-solving on the core and then removes classes one at a time
(deletion-based minimisation): a class whose removal makes the rest SAT is necessary; a class
whose removal keeps it UNSAT is dropped together with everything outside the new core. A class
found necessary stays necessary in every smaller UNSAT subset, so the result is a minimal core
(every class necessary) when no call timed out, else a PARTIAL core (still UNSAT, maybe not
minimal). The final core is re-solved from scratch, without selectors, by the SAT portfolio
(sat_f.solve_portfolio) as an independent confirmation.

Reading. A minimal core of K classes says: already K time windows forbid every rule of the stated
gain in the menu. It is a certificate small enough to print, and it shows which touched speeds
(q) and which times block the shape. It says nothing outside the finite menu.
"""
import json
import os
import tempfile
import threading
import time

import verify_v as vv


# ------------------------------------------------------------------ CNF with selectors

def guarded_cnf(mine, touch, added, g, opts=None):
    """(cnf, n_vars, var, sel): verify_v's structural CNF plus every class clause guarded by
    the class's selector. sel maps (q, k) -> selector variable (numbered after all others)."""
    opts = opts if opts is not None else vv.options(touch, added)
    cnf, nv, var = vv.cnf_v({}, touch, added, g, opts)
    sel = {}
    for i, qk in enumerate(sorted(mine)):
        s = nv + 1 + i
        sel[qk] = s
        q = qk[0]
        for c in sorted(mine[qk], key=lambda st: sorted(map(repr, st))):
            cnf.append([-s] + sorted(set(var[key] for key in c) | {var[("u", q)]}))
    return cnf, nv + len(sel), var, sel


# ------------------------------------------------------------------ shrinking (pure)

def shrink(ids, oracle, t_stop, per_call, first_limit, core=None, necessary=(),
           clock=time.time):
    """Deletion-based core minimisation.

    oracle(subset, limit) -> ('UNSAT', core_subset) | ('SAT', None) | ('UNKNOWN', None).
    Starts from `core` (a saved, earlier core) when given, else from `ids`. Returns a dict with
    status MINIMAL (every member necessary), PARTIAL (UNSAT but not every member tested), SAT
    (the full set is satisfiable), UNKNOWN (first call undecided), or BUG (a saved core came
    back SAT), plus core, necessary, calls."""
    nec = set(tuple(x) for x in necessary)
    calls = 0

    def left():
        return t_stop - clock()

    start = [tuple(x) for x in (core if core else ids)]
    st, c = oracle(start, max(1.0, min(first_limit, left())))
    calls += 1
    if st == "SAT":
        return {"status": "BUG" if core else "SAT", "core": start, "necessary": sorted(nec),
                "calls": calls}
    if st != "UNSAT":
        return {"status": "PARTIAL" if core else "UNKNOWN", "core": start,
                "necessary": sorted(nec), "calls": calls}
    cs = set(tuple(x) for x in c)
    cur = [x for x in start if x in cs]
    for _ in range(3):                      # trim: core of the core
        if left() < 1 or not cur:
            break
        st, c = oracle(cur, max(1.0, min(per_call, left())))
        calls += 1
        if st == "SAT":
            return {"status": "BUG", "core": cur, "necessary": sorted(nec), "calls": calls}
        if st != "UNSAT":
            break
        cs = set(tuple(x) for x in c)
        if len(cs) >= len(cur):
            break
        cur = [x for x in cur if x in cs]
    unk = set()
    while True:
        todo = [y for y in cur if y not in nec and y not in unk]
        if not todo or left() < 1:
            break
        x = todo[0]
        trial = [y for y in cur if y != x]
        st, c = oracle(trial, max(1.0, min(per_call, left())))
        calls += 1
        if st == "UNSAT":
            cs = set(tuple(y) for y in c)
            cur = [y for y in trial if y in cs]
        elif st == "SAT":
            nec.add(x)
        else:
            unk.add(x)
    status = "MINIMAL" if all(y in nec for y in cur) else "PARTIAL"
    return {"status": status, "core": cur, "necessary": sorted(y for y in nec if y in set(cur)),
            "calls": calls}


# ------------------------------------------------------------------ pysat oracle

class SelOracle:
    """Incremental python-sat solver over guarded_cnf; call it with a list of class ids."""

    def __init__(self, cnf, sel, name="glucose4"):
        from pysat.solvers import Solver
        self.s = Solver(name=name, bootstrap_with=cnf)
        self.sel = sel
        self.back = {v: qk for qk, v in sel.items()}
        self.seconds = 0.0

    def __call__(self, subset, limit):
        assumptions = [self.sel[tuple(x)] for x in subset]
        timer = threading.Timer(max(0.5, limit), self.s.interrupt)
        t0 = time.time()
        timer.start()
        try:
            res = self.s.solve_limited(assumptions=assumptions, expect_interrupt=True)
        finally:
            timer.cancel()
            self.seconds += time.time() - t0
        try:
            self.s.clear_interrupt()
        except Exception:
            pass
        if res is None:
            return "UNKNOWN", None
        if res:
            return "SAT", None
        core = self.s.get_core() or []
        return "UNSAT", [self.back[v] for v in core if v in self.back]

    def close(self):
        try:
            self.s.delete()
        except Exception:
            pass


def build_tier(tag, src):
    """(touch, added, g, N, mine, classes_in_src) for a tier in verify_v.sources output."""
    kind, N, g, D = vv.parse_tag(tag)
    classes = src[tag][0]
    touch, fixed, added = vv.menu_v(kind, N, D)
    opts = vv.options(touch, added)
    rho = vv.rho_v(N, g)
    mine = {}
    for q, k in classes:
        qk = (int(q), int(k))
        if qk not in mine and vv.valid_class(qk[0], qk[1], touch):
            mine[qk] = vv.clauses_v(qk[0], qk[1], N, rho, touch, fixed, added, opts)
    return touch, added, g, N, mine, opts


def q_summary(core):
    """'q:count' tokens of a core, by q."""
    cnt = {}
    for q, _k in core:
        cnt[q] = cnt.get(q, 0) + 1
    return ",".join("%d:%d" % (q, cnt[q]) for q in sorted(cnt))


def core_tier(tag, src, t_stop, per_call, first_limit, prev, workdir, lib, name="glucose4",
              recheck=True):
    """Compute (or continue) a small core for one tier. prev: earlier state entry or None."""
    import sat_f
    t0 = time.time()
    touch, added, g, N, mine, opts = build_tier(tag, src)
    cnf, nv, var, sel = guarded_cnf(mine, touch, added, g, opts)
    info = {"tag": tag, "n_classes": len(mine), "vars": nv, "clauses": len(cnf),
            "build_s": round(time.time() - t0, 1), "solver": name}
    prev = prev or {}
    if prev.get("status") not in ("PARTIAL",):    # resume only from a core shown UNSAT
        prev = {"calls_total": prev.get("calls_total", 0)}
    oracle = SelOracle(cnf, sel, name)
    try:
        res = shrink(sorted(mine), oracle, t_stop - 20, per_call, first_limit,
                     core=prev.get("core"), necessary=prev.get("necessary", ()))
    finally:
        oracle.close()
    info.update(res)
    info["core"] = [list(x) for x in res["core"]]
    info["necessary"] = [list(x) for x in res["necessary"]]
    info["calls_total"] = prev.get("calls_total", 0) + res["calls"]
    info["solve_s"] = round(oracle.seconds, 1)
    info["qs"] = q_summary(res["core"])
    if recheck and res["status"] in ("MINIMAL", "PARTIAL") and t_stop - time.time() > 15:
        sub = {tuple(x): mine[tuple(x)] for x in res["core"]}
        c2, nv2, _v2 = vv.cnf_v(sub, touch, added, g, opts)
        st, _m, note = sat_f.solve_portfolio(c2, nv2, max(5, min(120, t_stop - time.time() - 8)),
                                             os.path.join(workdir, tag + "_re"), lib=lib)
        info["recheck"] = "%s/%ss/%s" % (st, note.get("seconds"), note.get("solver", "-"))
    info["sec"] = round(time.time() - t0, 1)
    return info


# ------------------------------------------------------------------ probe

SANITY = "h80d405"
ORDER = ["j75d45", "h60d225", "h64g2d225", "h60d405"]
DONE = ("MINIMAL", "SAT", "BUG")


def probe_w(label, budget=440, cache=None, h1_path=None, h2_path=None, n1_path=None,
            order=None, per_call=30, first_limit=200):
    """Gate probe: sanity (the full class set of h80d405 must be SAT), then cores of the tiers in
    `order`, resuming from the cache. Short report; the last lines matter most."""
    import sat_f
    t0 = time.time()
    t_end = t0 + budget
    tmp = tempfile.gettempdir()
    cache = cache or os.path.join(tmp, "mv2-slr-w1")
    os.makedirs(cache, exist_ok=True)
    n1_path = n1_path or os.path.join(tmp, "mv2-slr-n1", "state.json")
    state_path = os.path.join(cache, "state.json")
    state = vv._load(state_path) or {}
    src = vv.sources(h1_path, h2_path, n1_path)
    order = [t for t in (order or ORDER) if t in src]
    ok, note, lib = sat_f.ensure_pysat()
    head = ["REPORT %s" % label, "pysat=%s %s tiers=%s" % (ok, note[:60], ",".join(order))]
    lines = []
    if ok and SANITY in src and state.get(SANITY, {}).get("status") != "SANE":
        try:
            # the known n = 79-family rule, fixed by unit clauses, must satisfy the guarded CNF
            # with every selector on (SAT), and must fail it at gain g + 1 (UNSAT)
            touch, added, g, N, mine, opts = build_tier(SANITY, src)
            keys, removed, _touched = vv.rule_keys(src[SANITY][2], touch, added)
            got = []
            for gg in (g, g + 1):
                cnf, _nv, var, sel = guarded_cnf(mine, touch, added, gg, opts)
                cnf = cnf + vv.rule_units(var, keys, removed, touch, added, opts)
                orc = SelOracle(cnf, sel)
                try:
                    got.append(orc(sorted(mine), 60)[0])
                finally:
                    orc.close()
            good = got == ["SAT", "UNSAT"]
            state[SANITY] = {"status": "SANE" if good else "INSANE", "units_g": got,
                             "n_classes": len(mine)}
        except Exception as e:
            state[SANITY] = {"status": "ERROR", "note": repr(e)[:200]}
        vv._save(state_path, state)
    sane = state.get(SANITY, {})
    head.append("SANITY %s %s" % (SANITY, json.dumps(sane)[:200]))
    if sane.get("status") != "SANE":
        ok = False
    for tag in order:
        if not ok:
            break
        prev = state.get(tag)
        if prev and prev.get("status") in DONE:
            continue
        left = t_end - time.time()
        if left < 45:
            break
        try:
            info = core_tier(tag, src, t_end - 5, per_call, first_limit, prev,
                             os.path.join(cache, "work"), lib)
        except Exception as e:
            info = dict(prev or {}, tag=tag, error=repr(e)[:200])
        state[tag] = info
        vv._save(state_path, state)
        lines.append(("W %s %s core=%s/%s nec=%s calls=%s solve=%ss sec=%s recheck=%s qs=%s%s" % (
            tag, info.get("status"), len(info.get("core") or []), info.get("n_classes"),
            len(info.get("necessary") or []), info.get("calls"), info.get("solve_s"),
            info.get("sec"), info.get("recheck", "-"), info.get("qs", "-"),
            (" error=" + info["error"]) if info.get("error") else ""))[:400])
    tail = []
    for tag in order:
        st = state.get(tag, {})
        if st.get("core") and st.get("status") in ("MINIMAL", "PARTIAL"):
            tail.append(("CORE %s %s %s" % (tag, st["status"], json.dumps(st["core"],
                                                                      separators=(",", ":"))))[:700])
    tail.append("STATUS %s elapsed=%.0f" % (" ".join(
        "%s:%s/%d" % (t, state.get(t, {}).get("status", "-"), len(state.get(t, {}).get("core")
                                                                  or []))
        for t in order), time.time() - t0))
    return "\n".join(head + lines + tail)
