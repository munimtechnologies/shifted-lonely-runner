# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""cnf_y.py: route 36 of MV2's shifted Lonely Runner search (PREREG_rules_bp.md).

Route 35 (RESULTS_rules_bo.md) answered, by Glucose 4.1 on the cut-free CNF:
  every speed, base 2: no local rule of gain >= 1 with W <= 56 (split and unsplit);
  3-smooth, base 6:    none with W < 576 (Poliakova's rule tripled is the smallest).
This route climbs the every-speed base-2 staircase toward Poliakova's W = 192, asks base 4 with
alphas in EIGHTHS, and re-runs route 35's decided questions with two other SAT solvers.

Two kinds of check:
  cut-free  lrule.encode (f79a515) with lrule_t's top split (5a80dfa) as plain CNF through
            cnf_check.to_cnf (5a80dfa, unchanged). Depends on no lemma and no earlier cap.
  layer     the same CNF plus the odd-part lemma's layer cuts (LEMMA_odd_part.md): for every odd
            d >= 3 that divides some touchable base speed,
                #(removed speeds divisible by d) <= #(added speeds divisible by d).
            Sound when the d-part of every rule in the tier lands inside a cap decided WITHOUT
            cuts in the same menu, i.e. max(W, Omax) <= cap * d (lrule_u.check_premise). The
            caps used: 56 (route 35, C2_L56_all) from the start; 64 if this job's own cut-free
            C2_L64_all, or all five cut-free C2_L64 pieces, come back UNSAT.
            Encoding: one exact indicator z_o <-> OR(shifts of added speed o) per added speed,
            then CardEnc.atmost(removed_d + [not z_o for o in added_d], bound = #added_d).

Checks run in parallel (--workers processes), each with a conflict budget AND a wall-clock limit;
a check that hits either ends as BUDGET or TIME. Each result goes to /out/cnf_y.json as soon as
it is known. A SAT answer is decoded and re-checked by lrule.eval_enc and the exact
lrule.local_check. Every error is recorded and the script still exits 0.
"""
import argparse
import json
import multiprocessing
import os
import threading
import time
import traceback
from math import gcd

import cnf_check
import lrule
import lrule_t

MENU4 = {"D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8}
MENU8 = {"D": 8, "beta_den": 2, "beta_max": 2, "ratio": 8}
CAP0 = 56          # decided without cuts: route 35, C2_L56_all (Glucose UNSAT)
CAP1 = 64          # becomes usable only if this job decides it without cuts
BIG = 10 ** 9      # conflict budget when the wall clock is the real limit


def spec(tag, L, base, smooth, expect, seconds, menu=None, budget=BIG, factor=None, cuts=None,
         solver="g4", unlimited_ok=False, why=""):
    """One check. cuts: None (cut-free), or the cap the layer cuts rest on (or "sanity": every
    odd d, premise not claimed, only used with a rule assumed that must satisfy every cut)."""
    return {"tag": tag, "Lmax": L, "base": base, "smooth": smooth, "expect": expect,
            "seconds": seconds, "menu": dict(menu or MENU4), "budget": budget, "factor": factor,
            "cuts": cuts, "solver": solver, "unlimited_ok": unlimited_ok, "why": why}


def pieces64():
    """W = 64, every speed, base 2, split by the largest touched speed: top <= 56 (helpers
    58..64 present), or top forced to 58, 60, 62, 64. Together equivalent to C2_L64_all."""
    out = [spec("C2_L64_t56", 64, 2, [None, 56, 2, False], "UNSAT", 1800)]
    for t in (58, 60, 62, 64):
        out.append(spec("C2_L64_t%d" % t, 64, 2, [None, t, 2, True], "UNSAT", 1800))
    return out


INITIAL = (
    [spec("P4e_assumed", 384, 4, 3, "SAT", 600, menu=MENU8, budget=2000000, factor=2,
          why="base 4, eighths: Poliakova's rule doubled must be found when assumed"),
     spec("P2c_assumed", 192, 2, None, "SAT", 600, budget=2000000, factor=1, cuts="sanity",
          why="every layer cut must admit Poliakova's rule"),
     spec("M22_S6w570_all", 570, 6, 3, "UNSAT", 1200, budget=50000000, solver="m22",
          why="second solver (MiniSat 2.2) on route 35's base-6 question"),
     spec("CD19_S6w570_all", 570, 6, 3, "UNSAT", 1200, budget=50000000, solver="cd19",
          unlimited_ok=True, why="third solver (CaDiCaL 1.9.5) on route 35's base-6 question"),
     spec("M22_C2_L56_all", 56, 2, None, "UNSAT", 1800, budget=100000000, solver="m22",
          why="second solver on route 35's every-speed cap 56"),
     spec("CD19_C2_L56_all", 56, 2, None, "UNSAT", 1800, budget=100000000, solver="cd19",
          unlimited_ok=True, why="third solver on route 35's every-speed cap 56"),
     spec("C2_L64_all", 64, 2, None, "UNSAT", 5400, why="cut-free cap 64"),
     spec("C2c_L64", 64, 2, None, "UNSAT", 3600, cuts=CAP0, why="layer cuts on cap 56"),
     spec("C2c_L80", 80, 2, None, "UNSAT", 3600, cuts=CAP0),
     spec("C2c_L96", 96, 2, None, "UNSAT", 3600, cuts=CAP0),
     spec("C2c_L118", 118, 2, None, "UNSAT", 5400, cuts=CAP0,
          why="a rule with W <= 118 would reach every open size 58..94"),
     spec("S4e_L380", 380, 4, 3, "UNSAT", 3600, menu=MENU8,
          why="base 4, 3-smooth, alphas in eighths, the whole question below the doubled rule"),
     spec("C2c_L168", 168, 2, None, "UNSAT", 5400, cuts=CAP0,
          why="the largest W the cap 56 supports (3 * 56)")]
    + pieces64()
)

# queued at the FRONT once the cap 64 is decided without cuts
AFTER_CAP64 = (
    spec("C2c_L190", 190, 2, None, "UNSAT", 7200, cuts=CAP1,
         why="every W below Poliakova's 192; needs the cap 64 (3 * 64 = 192)"),
    spec("C2_L72_all", 72, 2, None, "UNSAT", 5400, why="cut-free cap 72"),
)


# ----------------------------------------------------------------------------------------------
# layer cuts in CNF

def odd_layers(enc):
    """Odd d >= 3 dividing at least one touchable base speed."""
    out = []
    for d in range(3, enc["Lmax"] + 1, 2):
        if any(e % d == 0 for e in enc["touch"]):
            out.append(d)
    return out


def premise_ok(enc, cap, d):
    """The layer cut for d is sound in this tier: the lemma applies (gcd(d, base * D) = 1) and
    every d-part lands inside the cut-free cap (lrule_u.check_premise, same test)."""
    if d < 2 or gcd(d, enc["base"] * enc["D"]) != 1:
        return False
    omax = enc.get("Omax") or enc["Lmax"]
    return max(enc["Lmax"], omax) <= cap * d


def group_speed(g):
    """The speed of an added-speed group of shift names 'a:<speed>:<alpha>:<beta>'."""
    return int(g[0].split(":")[1])


def add_layer_cuts(enc, cls, vid, top, ds):
    """Append the layer cuts for every d in ds to the clause list. Returns (top, used)."""
    from pysat.card import CardEnc, EncType
    z = {}
    for g in enc["at_most_one"]:
        if not g:
            continue
        top += 1
        zv = top
        lits = [vid[x] for x in g]
        for x in lits:
            cls.append([-x, zv])          # a shift of o is used -> z_o
        cls.append([-zv] + lits)          # z_o -> some shift of o is used
        z[group_speed(g)] = zv
    used = []
    for d in ds:
        R = [vid["r:%d" % e] for e in enc["touch"] if e % d == 0 and ("r:%d" % e) in vid]
        if not R:
            continue
        Z = [zv for o, zv in sorted(z.items()) if o % d == 0]
        if not Z:
            for r in R:
                cls.append([-r])          # nothing to pay for a removed multiple of d
        else:
            c = CardEnc.atmost(lits=R + [-zv for zv in Z], bound=len(Z), top_id=top,
                               encoding=EncType.seqcounter)
            cls.extend([list(x) for x in c.clauses])
            top = max(top, c.nv)
        used.append(d)
    return top, used


# ----------------------------------------------------------------------------------------------
# one check

def solve(cls, solver, budget, seconds, assumptions, unlimited_ok):
    """(result True/False/None, stats, model, timed_out, mode)."""
    from pysat.solvers import Solver
    fired = []
    with Solver(name=solver, bootstrap_with=cls) as s:
        mode = "limited"
        try:
            s.conf_budget(budget)
        except NotImplementedError:
            mode = "no-budget"

        def stop():
            fired.append(1)
            try:
                s.interrupt()
            except Exception:  # noqa: BLE001
                pass

        t = threading.Timer(seconds, stop)
        t.daemon = True
        t.start()
        try:
            try:
                r = s.solve_limited(assumptions=assumptions or [], expect_interrupt=True)
            except NotImplementedError:
                if not unlimited_ok:
                    raise
                mode = "unlimited"
                r = s.solve(assumptions=assumptions or [])
        finally:
            t.cancel()
            t.join()
        try:
            stats = s.accum_stats()
        except Exception:  # noqa: BLE001
            stats = None
        model = s.get_model() if r else None
    return r, stats, model, bool(fired), mode


def run_spec(sp, deadline=None):
    lrule_t.install()
    rec = {k: sp[k] for k in ("tag", "Lmax", "base", "smooth", "expect", "menu", "budget",
                              "cuts", "solver", "why")}
    t0 = time.time()
    try:
        m = sp["menu"]
        enc = lrule.encode(sp["Lmax"], 1, D=m["D"], beta_den=m["beta_den"],
                           beta_max=m["beta_max"], ratio=m["ratio"], smooth=sp["smooth"],
                           base=sp["base"])
        rec.update({"touch": len(enc["touch"]), "odds": len(enc["odds"]),
                    "duty_classes": enc["n_classes"], "forced_top": enc.get("forced_top")})
        cls, vid, nv = cnf_check.to_cnf(enc)
        rec["vars_base"], rec["clauses_base"] = nv, len(cls)
        if sp["cuts"] is not None:
            ds = odd_layers(enc)
            if sp["cuts"] != "sanity":
                bad = [d for d in ds if not premise_ok(enc, sp["cuts"], d)]
                if bad:
                    raise ValueError("layer premise fails for d = %s (cap %s)" % (bad[:5], sp["cuts"]))
            nv, used = add_layer_cuts(enc, cls, vid, nv, ds)
            rec["layer_ds"] = used
        rec["vars"], rec["clauses"] = nv, len(cls)
        assume = None
        if sp["factor"]:
            rule = lrule.POLIAKOVA if sp["factor"] == 1 else lrule.scale_rule(lrule.POLIAKOVA,
                                                                              sp["factor"])
            ok, why = lrule.eval_enc(enc, lrule.assignment(rule, enc))
            rec["assumed_rule_eval"] = [ok, why]
            assume = cnf_check.assume_rule(rule, enc, vid)
        secs = sp["seconds"]
        if deadline is not None:
            secs = max(5.0, min(secs, deadline - time.time()))
        rec["seconds_limit"] = round(secs, 1)
        t1 = time.time()
        r, stats, model, timed_out, mode = solve(cls, sp["solver"], sp["budget"], secs, assume,
                                                 sp["unlimited_ok"])
        rec["seconds"] = round(time.time() - t1, 1)
        rec["stats"], rec["mode"] = stats, mode
        rec["status"] = {True: "SAT", False: "UNSAT"}.get(r, "TIME" if timed_out else "BUDGET")
        if model is not None:
            pos = {v for v in model if v > 0}
            true = {n for n, i in vid.items() if i in pos}
            rule = lrule.rule_from_true(true, enc)
            rec["rule"] = lrule.rule_json(rule)
            rec["enc_ok"] = list(lrule.eval_enc(enc, true))
            try:
                rec["local_ok"] = lrule.local_check(rule, enc["Lmax"], enc["base"])[0]
            except ValueError as ex:
                rec["local_ok"] = "invalid: %s" % ex
        rec["as_expected"] = rec["status"] == sp["expect"]
    except Exception as ex:  # noqa: BLE001
        rec["error"] = repr(ex)
        rec["trace"] = traceback.format_exc()[-1500:]
    rec["wall_s"] = round(time.time() - t0, 1)
    return rec


def _work(args):
    sp, deadline = args
    return run_spec(sp, deadline)


# ----------------------------------------------------------------------------------------------
# driver

def cap64_decided(results):
    """True when the every-speed base-2 cap 64 is decided without cuts by this job."""
    by = {r["tag"]: r.get("status") for r in results}
    if by.get("C2_L64_all") == "UNSAT":
        return True
    tags = [p["tag"] for p in pieces64()]
    return all(by.get(t) == "UNSAT" for t in tags)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_cnf_y")
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--minutes", type=float, default=450.0, help="the whole job's wall clock")
    ap.add_argument("--scale", type=float, default=1.0, help="multiplies every time limit")
    a = ap.parse_args(argv)
    lrule_t.install()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "cnf_y.json")
    start = time.time()
    deadline = start + 60.0 * a.minutes - 90.0
    res = {"route": 36, "menus": {"quarters": MENU4, "eighths": MENU8}, "cap0": CAP0,
           "workers": a.workers, "minutes": a.minutes, "checks": [], "cap64": False,
           "not_run": []}
    try:
        import pysat
        res["pysat"] = getattr(pysat, "__version__", "?")
    except Exception as ex:  # noqa: BLE001
        res["pysat_error"] = repr(ex)
    here = os.path.dirname(os.path.abspath(__file__))
    fetched = os.path.join(here, "fetched.json")
    if os.path.exists(fetched):
        with open(fetched, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)

    def keep(sp):
        return not a.only or sp["tag"] in a.only

    def scaled(sp):
        sp = dict(sp)
        sp["seconds"] = sp["seconds"] * a.scale
        return sp

    def dump():
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)

    queue = [scaled(s) for s in INITIAL if keep(s)]
    after_added = False
    ctx = multiprocessing.get_context("fork")
    pool = ctx.Pool(a.workers, maxtasksperchild=1)
    pending = {}
    try:
        while True:
            while queue and len(pending) < a.workers and time.time() < deadline - 30:
                sp = queue.pop(0)
                pending[sp["tag"]] = pool.apply_async(_work, ((sp, deadline),))
                print("CNFY start %s" % sp["tag"], flush=True)
            if not pending:
                break                     # nothing running and nothing more may start
            done = [t for t, ar in pending.items() if ar.ready()]
            if not done:
                if time.time() > deadline + 60:
                    break                 # a worker overran its own limit (or died)
                time.sleep(5)
                continue
            for t in done:
                ar = pending.pop(t)
                try:
                    rec = ar.get()
                except Exception as ex:  # noqa: BLE001
                    rec = {"tag": t, "error": repr(ex)}
                res["checks"].append(rec)
                print("CNFY %s %s expect=%s %ss" % (t, rec.get("status", "ERROR"),
                                                    rec.get("expect"), rec.get("seconds")),
                      flush=True)
            if not after_added and cap64_decided(res["checks"]):
                after_added = True
                res["cap64"] = True
                queue = [scaled(s) for s in AFTER_CAP64 if keep(s)] + queue
            dump()
    finally:
        res["not_run"] = [s["tag"] for s in queue]
        res["unfinished"] = sorted(pending)
        res["elapsed_s"] = round(time.time() - start, 1)
        dump()
        pool.terminate()
        pool.join()


if __name__ == "__main__":
    main()
