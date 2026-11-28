# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19f (PREREG_rules_u.md): the exact fixed-N rule search with a CDCL SAT backend.

Routes 19d/19e (top_r.py, probe_t_lib.py) run the counterexample-guided search top_p.cegar_p:
CP-SAT proposes a rule that satisfies the clauses collected so far, the exact closed-cover test
top_o.fixed_check accepts it or returns uncovered classes, and their clauses are added. By
28 Nov 2026 every solver call took 150-430 s, and on Inspiron one call at N = 63 (252 classes)
ran a full hour without an answer. The model is purely Boolean (clauses, exactly-one groups,
at-most-one groups and one cardinality constraint), the kind of problem on which dedicated CDCL
SAT solvers are often much faster than CP-SAT.

This module builds the SAME model as top_p.solve_feas as a CNF and solves it with a portfolio
of python-sat solvers (CaDiCaL 1.9.5, Glucose 4, MapleChrono, Lingeling), each in its own
process; the first answer wins and the rest are stopped.

Encoding (variables are positive integers):
  rem[w], unt[w] for each touchable speed w; opt[key] for each rephasing key ('e', w, s0, beta)
  and each added-speed key ('o', a, s0, beta) that occurs in some clause.
  1. every collected clause: some key true, or unt[q] (q the class's touched speed);
  2. for each touchable w: exactly one of rem[w], unt[w] and its rephasings
     (one clause for 'at least one' plus a sequential-counter 'at most one');
  3. for each added speed a: at most one of its options, and opt -> y[a];
  4. sum(rem) - sum(y) >= g, written as #(not rem) + #(y) <= |touch| - g (sequential counter,
     Sinz 2005).
A CP-SAT solution gives a CNF solution with y[a] = OR(options of a); a CNF solution gives a rule
whose number of added speeds is at most sum(y), so its gain is at least g. Hence SAT here means
CP-SAT's model is feasible and UNSAT means it is infeasible: INFEASIBLE has the same meaning as
in routes 19c-19e (no rule of gain >= g in the finite menu satisfies the collected clauses, so
none passes top_o.fixed_check). A FOUND rule never depends on this module: it must pass
top_o.fixed_check and then four exact global checkers (top_q.full_cert, verify_cover).
test_sat_f.py checks the encodings by brute force.
"""
import importlib
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WORKER = os.path.join(HERE, "sat_worker.py")
PORTFOLIO = ["cadical195", "glucose4", "maplechrono", "lingeling"]


# ------------------------------------------------------------------ CNF encoding

class Pool:
    """Fresh positive variable ids."""

    def __init__(self, start=0):
        self.n = start

    def new(self):
        self.n += 1
        return self.n


def at_most_k(xs, K, pool, out):
    """Append to `out` clauses that, with fresh auxiliary variables from `pool`, are satisfiable
    exactly when at most K of the literals xs are true (sequential counter, Sinz 2005).
    s[i][j] (0-based) is forced true when at least j + 1 of xs[0..i] are true."""
    xs = list(xs)
    n = len(xs)
    if K < 0:
        out.append([])
        return
    if K >= n:
        return
    if K == 0:
        for x in xs:
            out.append([-x])
        return
    s = [[pool.new() for _ in range(K)] for _ in range(n - 1)]
    out.append([-xs[0], s[0][0]])
    for j in range(1, K):
        out.append([-s[0][j]])
    for i in range(1, n - 1):
        out.append([-xs[i], s[i][0]])
        out.append([-s[i - 1][0], s[i][0]])
        for j in range(1, K):
            out.append([-xs[i], -s[i - 1][j - 1], s[i][j]])
            out.append([-s[i - 1][j], s[i][j]])
        out.append([-xs[i], -s[i - 1][K - 1]])
    out.append([-xs[n - 1], -s[n - 2][K - 1]])


def build_cnf(clauses, touch, min_gain):
    """CNF of top_p.solve_feas's model. clauses: {(q, k): [[key, ...], ...]} with keys as in
    top_o.class_clauses_o. Returns (cnf, n_vars, varmap)."""
    pool = Pool()
    cnf = []
    touch = list(touch)
    rem = {w: pool.new() for w in touch}
    unt = {w: pool.new() for w in touch}
    opt = {}

    def lit(key):
        key = tuple(key)
        if key[0] == "u":
            return unt[key[1]]
        if key not in opt:
            opt[key] = pool.new()
        return opt[key]

    for (q, _k), cls in sorted(clauses.items()):
        for keys in cls:
            cnf.append([lit(key) for key in keys] + [unt[q]])
    by_base = {w: [] for w in touch}
    by_added = {}
    for key, var in opt.items():
        if key[0] == "e":
            by_base.setdefault(key[1], []).append(var)
        else:
            by_added.setdefault(key[1], []).append(var)
    for w in touch:
        grp = [rem[w], unt[w]] + by_base[w]
        cnf.append(list(grp))
        at_most_k(grp, 1, pool, cnf)
    ys = []
    for a in sorted(by_added):
        vs = by_added[a]
        at_most_k(vs, 1, pool, cnf)
        y = pool.new()
        ys.append(y)
        for v in vs:
            cnf.append([-v, y])
    at_most_k([-rem[w] for w in touch] + ys, len(touch) - min_gain, pool, cnf)
    return cnf, pool.n, {"rem": rem, "unt": unt, "opt": opt}


def decode(model, varmap, touch):
    """Rule (dict as in top_p.solve_feas) from a model given as the list of true variables."""
    T = set(v for v in model if v > 0)
    rule = {"m": 2, "removed": [w for w in touch if varmap["rem"][w] in T],
            "rephased": {}, "added": {}}
    for key, var in varmap["opt"].items():
        if var in T:
            if key[0] == "e":
                rule["rephased"][key[1]] = (key[2], key[3])
            else:
                rule["added"][key[1]] = (key[2], key[3])
    return rule


def write_dimacs(path, cnf, n_vars):
    with open(path, "w", encoding="ascii") as f:
        f.write("p cnf %d %d\n" % (n_vars, len(cnf)))
        for c in cnf:
            f.write(" ".join(str(x) for x in c))
            f.write(" 0\n" if c else "0\n")


# ------------------------------------------------------------------ solving

def ensure_pysat(timeout=300, target=None):
    """Import python-sat; if missing, pip-install it into a temp folder.
    Returns (ok, note, extra_path) where extra_path goes on the workers' sys.path."""
    try:
        importlib.import_module("pysat.solvers")
        return True, "preinstalled", ""
    except Exception:
        pass
    target = target or os.path.join(tempfile.gettempdir(), "mv2-pysat")
    if target not in sys.path:
        sys.path.insert(0, target)
    importlib.invalidate_caches()
    try:
        importlib.import_module("pysat.solvers")
        return True, "cached", target
    except Exception:
        pass
    t0 = time.time()
    cmd = [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
           "--no-warn-script-location", "--upgrade", "--target", target, "python-sat"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, errors="replace",
                           timeout=timeout)
        note = "pip rc=%d %ds %s" % (p.returncode, time.time() - t0,
                                     (p.stderr or p.stdout or "")[-200:].replace("\n", " "))
    except Exception as e:  # pragma: no cover - depends on the host
        return False, "pip failed: %r" % (e,), target
    importlib.invalidate_caches()
    for name in [k for k in sys.modules if k == "pysat" or k.startswith("pysat.")]:
        del sys.modules[name]
    try:
        importlib.import_module("pysat.solvers")
        return True, note[:120], target
    except Exception as e:
        return False, (note + " import: %r" % (e,))[:300], target


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def solve_portfolio(cnf, n_vars, time_limit, workdir, solvers=None, lib=""):
    """Solve with every solver of the portfolio in parallel processes until one answers or the
    time limit passes. Returns (status 'SAT'|'UNSAT'|'UNKNOWN'|'ERROR', model|None, note)."""
    solvers = list(solvers or PORTFOLIO)
    os.makedirs(workdir, exist_ok=True)
    path = os.path.join(workdir, "f.cnf")
    write_dimacs(path, cnf, n_vars)
    t0 = time.time()
    procs = []
    for name in solvers:
        out = os.path.join(workdir, "res_%s.json" % name)
        for p in (out, out + ".tmp"):
            if os.path.exists(p):
                os.remove(p)
        cmd = [sys.executable, WORKER, path, name, out, lib or ""]
        pr = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        procs.append((name, out, pr))
    errors = {}
    result = None

    def scan():
        for name, out, _pr in procs:
            r = _read(out) if os.path.exists(out) else None
            if not r:
                continue
            if r.get("status") in ("SAT", "UNSAT"):
                return name, r
            if r.get("status") == "ERROR":
                errors[name] = r.get("why", "")[:100]
        return None

    try:
        while result is None and time.time() - t0 < time_limit:
            time.sleep(0.25)
            result = scan()
            if result is None and all(pr.poll() is not None for _n, _o, pr in procs):
                result = scan()
                break
    finally:
        for _n, _o, pr in procs:
            if pr.poll() is None:
                try:
                    pr.kill()
                except Exception:
                    pass
        for _n, _o, pr in procs:
            try:
                pr.wait(timeout=15)
            except Exception:
                pass
    note = {"seconds": round(time.time() - t0, 1), "errors": errors}
    if result is None:
        if len(errors) == len(solvers):
            return "ERROR", None, note
        return "UNKNOWN", None, note
    name, r = result
    note["solver"] = name
    note["solver_seconds"] = r.get("seconds")
    return r["status"], r.get("model"), note


# ------------------------------------------------------------------ CEGAR

def cegar_f(N, g, P, kind, dens, deadline, seed_classes=None, per_q=16, seed_per_q=3,
            workdir=None, lib="", solvers=None):
    """top_p.cegar_p with the SAT portfolio. Status FOUND (info['rule']), INFEASIBLE, UNKNOWN
    or BUG."""
    import rules_m
    import top_o as to

    t0 = time.time()
    workdir = workdir or os.path.join(tempfile.gettempdir(), "mv2-slr-f1", "work")
    rho = to.rho_of(N, g)
    touch, fixed, added = to.pools_o(N, P)
    tset = set(touch)
    s0s = to.s0_menu(dens)
    betas = to.betas_of(kind)
    clauses = {}

    def add_class(q, k):
        if q not in tset or (q, k) in clauses:
            return False
        clauses[(q, k)] = to.class_clauses_o(q, k, N, rho, touch, fixed, added, s0s, betas)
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
    wins = {}
    size = (0, 0)
    while True:
        left = deadline - time.time()
        if left < 8:
            break
        it += 1
        cnf, nv, vm = build_cnf(clauses, touch, g)
        size = (nv, len(cnf))
        ts = time.time()
        st, model, note = solve_portfolio(cnf, nv, deadline - time.time() - 4, workdir,
                                          solvers, lib)
        solve_s += time.time() - ts
        if note.get("errors"):
            info["solver_errors"] = note["errors"]
        if st in ("SAT", "UNSAT"):
            wins[note.get("solver", "-")] = wins.get(note.get("solver", "-"), 0) + 1
        if st == "UNSAT":
            status = "INFEASIBLE"
            break
        if st == "ERROR":
            status = "BUG"
            info["why"] = ["every solver failed", json.dumps(note.get("errors"))[:200]]
            break
        if st != "SAT":
            break  # time ran out inside the solvers
        cand = decode(model, vm, touch)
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
                 "n_touch": len(touch), "cnf_vars": size[0], "cnf_clauses": size[1],
                 "wins": wins, "classes": sorted([list(x) for x in clauses])})
    return info


# ------------------------------------------------------------------ probe

P5 = (2, 3, 5)
P7 = (2, 3, 5, 7)
# tag: (N, g, P, seed cache, seed tag). f64 is the from-scratch sanity tier (CP-SAT re-found a
# 63-runner rule there in 48 s); f80 must re-find a rule because the n = 79 rule of
# cover_n079.json lies in this menu (CP-SAT left it undecided after 879 s).
TIERS = {"f64": (64, 1, P5, None, None),
         "f80": (80, 1, P7, "mv2-slr-t1", "t80"),
         "f63": (63, 1, P7, "mv2-slr-t1", "t63"),
         "f70": (70, 1, P7, "mv2-slr-t1", "t70"),
         "f84": (84, 1, P7, "mv2-slr-t1", "t84"),
         "f80g2": (80, 2, P5, "mv2-slr-r1", "r80g2")}
for _N in (60, 75, 90, 72, 81):
    TIERS["f%d" % _N] = (_N, 1, P5, "mv2-slr-r1", "r%d" % _N)
SANITY = ["f64", "f80"]
ORDER = ["f64", "f80", "f63", "f70", "f84", "f80g2", "f60", "f75", "f90", "f72", "f81"]
CAPS = {"f64": 90, "f80": 150}
CAP = 240


def _tok(tag, st):
    if not st:
        return "%s:-" % tag
    return "%s:%s%d/%d" % (tag, st["status"][0], st.get("it_total", 0), st.get("sec_total", 0))


def probe_f(label, budget=470, cache=None):
    """Run pending tiers (fewest turns first) with the SAT portfolio, certify any FOUND tier
    with four exact checkers, and return a short report whose last lines matter most."""
    import rules_m
    import rule_search_s as rs
    import top_q as tq
    import probe_t_lib as ptl

    t0 = time.time()
    t_end = t0 + budget
    tmp = tempfile.gettempdir()
    cache = cache or os.path.join(tmp, "mv2-slr-f1")
    os.makedirs(cache, exist_ok=True)
    state_path = os.path.join(cache, "state.json")
    state = rs._load(state_path, {})
    seeds_src = {c: rs._load(os.path.join(tmp, c, "state.json"), {})
                 for c in ("mv2-slr-t1", "mv2-slr-r1")}
    head = ["REPORT %s" % label]
    ok, note, lib = ensure_pysat()
    head.append("pysat=%s %s t1=%d r1=%d" % (ok, note[:90], len(seeds_src["mv2-slr-t1"]),
                                             len(seeds_src["mv2-slr-r1"])))
    if ok:
        st, _m, nt = solve_portfolio([[1, 2], [-1], [-2]], 2, 60, os.path.join(cache, "smoke"),
                                     lib=lib)
        head.append("SMOKE unsat_instance=%s errors=%s" % (st, json.dumps(nt.get("errors"))[:200]))
        ok = st == "UNSAT"
    diag = []
    while ok:
        pend = [t for t in ORDER if state.get(t, {}).get("status") not in
                ("FOUND", "INFEASIBLE", "BUG")]
        if not pend:
            break
        pend.sort(key=lambda t: (state.get(t, {}).get("turns", 0), ORDER.index(t)))
        tag = pend[0]
        N, g, P, src, stag = TIERS[tag]
        left = t_end - time.time()
        if left < 45:
            break
        prev = state.get(tag, {})
        seeds = prev.get("classes")
        if seeds is None:
            seeds = ((seeds_src.get(src) or {}).get(stag) or {}).get("classes") or [] \
                if src else []
        try:
            info = cegar_f(N, g, P, tq.KIND, tq.DENS_Q,
                           time.time() + min(CAPS.get(tag, CAP), left - 12),
                           seed_classes=seeds, workdir=os.path.join(cache, "work"), lib=lib)
        except Exception as e:
            info = {"status": "BUG", "why": [repr(e)[:160]], "iterations": 0, "seconds": 0,
                    "solve_seconds": 0, "classes": prev.get("classes", seeds or [])}
        info["seeded"] = len(seeds or [])
        info["turns"] = prev.get("turns", 0) + 1
        info["it_total"] = prev.get("it_total", 0) + info.get("iterations", 0)
        info["sec_total"] = prev.get("sec_total", 0) + info.get("seconds", 0)
        info["solve_total"] = prev.get("solve_total", 0) + info.get("solve_seconds", 0)
        if info["status"] == "FOUND":
            n = N - g
            try:
                full = tq.full_cert(rules_m.rule_from_json(info["rule"]), N, n)
                ok4, note4 = ptl.stand_alone(full, n)
            except Exception as e:
                full, ok4, note4 = {"ok": False, "why": repr(e)[:120]}, False, "error"
            info["cert"] = {k: v for k, v in full.items() if k not in ("speeds", "shifts")}
            info["cert"]["stand_alone"] = ok4
            info["cert"]["stand_alone_note"] = note4
            if not (full.get("ok") and ok4):
                info["status"] = "BUG"
                info["why"] = ["fixed_check passed but a global check failed",
                               json.dumps(info["cert"])[:160]]
            else:
                with open(os.path.join(cache, "cert_%s.json" % tag), "w",
                          encoding="utf-8") as f:
                    json.dump({"tag": tag, "N": N, "n": n, "rule": info["rule"],
                               "speeds": full["speeds"],
                               "shifts": [str(x) for x in full["shifts"]],
                               "cert": info["cert"]}, f)
        state[tag] = info
        rs._save(state_path, state)
        diag.append("D %s %s turn=%d seeded=%d it=%d cls=%d cnf=%s/%s solve=%s sec=%s win=%s%s" % (
            tag, info["status"][:4], info["turns"], info["seeded"], info.get("iterations", 0),
            len(info.get("classes") or []), info.get("cnf_vars", "-"),
            info.get("cnf_clauses", "-"), info.get("solve_seconds", "-"),
            info.get("seconds", "-"), json.dumps(info.get("wins", {})),
            (" errs=" + json.dumps(info["solver_errors"])[:160]) if info.get("solver_errors")
            else ""))
    toks = " ".join(_tok(t, state.get(t)) for t in ORDER)
    tail = []
    new = []
    for t in ORDER:
        st = state.get(t, {})
        if st.get("status") == "BUG":
            tail.append("BUG %s %s" % (t, " | ".join(st.get("why", []))[:240]))
        if st.get("status") == "INFEASIBLE" and t in SANITY:
            tail.append("BUG %s sanity tier INFEASIBLE: void every route-19f INFEASIBLE" % t)
        if st.get("status") != "FOUND":
            continue
        N, g = TIERS[t][0], TIERS[t][1]
        word = "SANE" if t in SANITY else "RULE"
        if t not in SANITY:
            new.append(N - g)
        tail.append(("%s %s N=%d n=%d %s" % (word, t, N, N - g, _short(st["rule"])))[:900])
        tail.append("CERT %s %s" % (t, json.dumps(st.get("cert"))[:300]))
    cnt = {}
    for t in ORDER:
        s = state.get(t, {}).get("status", "-")
        cnt[s] = cnt.get(s, 0) + 1
    tail.append("STATUS new_n=%s %s elapsed=%.0f" % (new or "-", " ".join(
        "%s=%d" % (k, v) for k, v in sorted(cnt.items())), time.time() - t0))
    return "\n".join(head + diag + ["FIT " + toks] + tail)


def _short(rj):
    s = " ".join("%s@%s,%s" % (w, s0, b) for w, (s0, b) in rj["rephased"].items())
    a = " ".join("%s@%s,%s" % (w, s0, b) for w, (s0, b) in rj["added"].items())
    return "R=%s S=%s A=%s" % (",".join(str(x) for x in rj["removed"]), s, a)
