# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""cnf_check.py: an independent solver for route 30's decided case (PREREG_rules_bk.md, BK-8..10).

CP-SAT said S4_L216 (3-smooth local rules in base 4 with W <= 216) is INFEASIBLE. Here the same
encoding (lrule.encode, unchanged) is written as plain CNF and given to a different solver
(Glucose 4.1 through PySAT), with a conflict budget:
  exactly-one / at-most-one groups -> one clause + sequential-counter at-most-one;
  gain constraint sum(removed) - sum(added) >= g -> one indicator y per added speed (x -> y for
  every shift x of that speed) and sequential-counter at-least  sum(removed) + sum(not y) >= g + #y.
  (y may be true without an added shift; that only lowers the gain, so the CNF is satisfiable
  exactly when the encoding is.)
Covering clauses are copied literally. The covering-length cuts are implied, so they are left out.

Checks (each result goes to /out/cnf_check.json as soon as it is known):
  P2_assumed : base 2, W 192, Poliakova's rule assumed literal by literal -> must be SAT.
  B2_t162    : base 2, W 192, top <= 162 -> CP-SAT proved 192 optimal (route 27): expect UNSAT.
  S4_L216    : base 4, W 216 -> expect UNSAT (route 30, CP-SAT).
A SAT answer is decoded to a rule and re-checked by lrule.local_check. Every error is recorded
and the script still exits 0, so the job's other steps run.
"""
import argparse
import json
import os
import time
import traceback

import lrule
import lrule_t


def to_cnf(enc):
    """(clauses, name -> var id, number of variables)."""
    from pysat.card import CardEnc, EncType
    names = sorted(enc["names"])
    vid = {n: i + 1 for i, n in enumerate(names)}
    top = len(names)
    cls = [[vid["TRUE"]]]

    def amo(lits):
        nonlocal top
        if len(lits) < 2:
            return
        c = CardEnc.atmost(lits=lits, bound=1, top_id=top, encoding=EncType.seqcounter)
        cls.extend([list(x) for x in c.clauses])
        top = max(top, c.nv)

    for g in enc["exactly_one"]:
        lits = [vid[x] for x in g]
        cls.append(list(lits))
        amo(lits)
    ys = []
    for g in enc["at_most_one"]:
        lits = [vid[x] for x in g]
        amo(lits)
        top += 1
        y = top
        ys.append(y)
        for x in lits:
            cls.append([-x, y])
    lits = [vid[x] for x in enc["gain_plus"]] + [-y for y in ys]
    bound = enc["gain"] + len(ys)
    if bound > len(lits):
        cls.append([])  # cannot reach the gain: unsatisfiable
    else:
        c = CardEnc.atleast(lits=lits, bound=bound, top_id=top, encoding=EncType.seqcounter)
        cls.extend([list(x) for x in c.clauses])
        top = max(top, c.nv)
    for cl in enc["clauses"]:
        cls.append([vid[n] if pos else -vid[n] for n, pos in cl])
    return cls, vid, top


def assume_rule(rule, enc, vid):
    """Assumptions fixing every named variable to the rule's assignment."""
    true = lrule.assignment(rule, enc)
    return [vid[n] if n in true else -vid[n] for n in sorted(vid)]


def check(enc, budget, assumptions=None, solver="g4"):
    from pysat.solvers import Solver
    t0 = time.time()
    cls, vid, nv = to_cnf(enc)
    rec = {"vars": nv, "clauses": len(cls), "build_s": round(time.time() - t0, 1),
           "solver": solver, "budget": budget}
    t1 = time.time()
    with Solver(name=solver, bootstrap_with=cls) as s:
        s.conf_budget(budget)
        r = s.solve_limited(assumptions=assumptions or [])
        rec["stats"] = s.accum_stats()
        model = s.get_model() if r else None
    rec["seconds"] = round(time.time() - t1, 1)
    rec["status"] = {True: "SAT", False: "UNSAT", None: "BUDGET"}[r]
    if model is not None:
        pos = {abs(v) for v in model if v > 0}
        true = {n for n, i in vid.items() if i in pos}
        rule = lrule.rule_from_true(true, enc)
        rec["rule"] = lrule.rule_json(rule)
        rec["enc_ok"] = list(lrule.eval_enc(enc, true))
        try:
            rec["local_ok"] = lrule.local_check(rule, enc["Lmax"], enc["base"])[0]
        except ValueError as ex:
            rec["local_ok"] = "invalid: %s" % ex
    return rec


CHECKS = (
    # tag, Lmax, base, smooth, budget, expect
    ("P2_assumed", 192, 2, 3, 1000000, "SAT"),
    ("B2_t162", 192, 2, [3, 162, 2, False], 5000000, "UNSAT"),
    ("S4_L216", 216, 4, 3, 20000000, "UNSAT"),
)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_cnf")
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--scale", type=float, default=1.0, help="multiplies every conflict budget")
    a = ap.parse_args(argv)
    lrule_t.install()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "cnf_check.json")
    res = {"checks": []}
    try:
        import pysat
        res["pysat"] = getattr(pysat, "__version__", "?")
    except Exception as ex:  # noqa: BLE001
        res["pysat_error"] = repr(ex)
    for tag, L, base, sm, budget, expect in CHECKS:
        if a.only and tag not in a.only:
            continue
        rec = {"tag": tag, "Lmax": L, "base": base, "smooth": sm, "expect": expect}
        try:
            enc = lrule.encode(L, 1, D=4, beta_den=2, beta_max=2, ratio=8, smooth=sm, base=base)
            assume = None
            if tag == "P2_assumed":
                cls_, vid, _nv = to_cnf(enc)
                del cls_
                assume = assume_rule(lrule.POLIAKOVA, enc, vid)
            rec.update(check(enc, int(budget * a.scale), assume))
            rec["as_expected"] = rec["status"] == expect
        except Exception as ex:  # noqa: BLE001
            rec["error"] = repr(ex)
            rec["trace"] = traceback.format_exc()[-1500:]
        res["checks"].append(rec)
        print("CNF %s %s expect=%s %ss" % (tag, rec.get("status", "ERROR"), expect,
                                           rec.get("seconds")), flush=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, default=str)


if __name__ == "__main__":
    main()
