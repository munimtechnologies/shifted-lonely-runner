# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""One SAT solver of route 19f's portfolio (sat_f.py), run as its own process so the parent can
stop it at a deadline on any platform.

    python sat_worker.py <file.cnf> <pysat solver name> <result.json> [<extra sys.path dir>]

Reads a DIMACS CNF, solves it with the named python-sat solver (CaDiCaL, Glucose, ...) and
writes {"status": "SAT" | "UNSAT" | "ERROR", "solver", "seconds", "model": [true vars]} to
result.json atomically (written to a .tmp file, then renamed).
"""
import json
import os
import sys
import time


def read_dimacs(path):
    clauses = []
    cur = []
    with open(path, encoding="ascii") as f:
        for line in f:
            s = line.strip()
            if not s or s[0] in "cp%":
                continue
            for tok in s.split():
                x = int(tok)
                if x == 0:
                    clauses.append(cur)
                    cur = []
                else:
                    cur.append(x)
    if cur:
        clauses.append(cur)
    return clauses


def main(argv):
    path, name, out = argv[1], argv[2], argv[3]
    if len(argv) > 4 and argv[4]:
        sys.path.insert(0, argv[4])
    t0 = time.time()
    try:
        clauses = read_dimacs(path)
        if any(len(c) == 0 for c in clauses):
            res = {"status": "UNSAT", "solver": name, "seconds": 0.0, "note": "empty clause"}
        else:
            from pysat.solvers import Solver
            with Solver(name=name, bootstrap_with=clauses) as s:
                r = s.solve()
                res = {"status": "SAT" if r else "UNSAT", "solver": name,
                       "seconds": round(time.time() - t0, 2)}
                if r:
                    res["model"] = [v for v in s.get_model() if v > 0]
    except Exception as e:  # reported to the parent, never hidden
        res = {"status": "ERROR", "solver": name, "why": repr(e)[:300],
               "seconds": round(time.time() - t0, 2)}
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(res, f)
    os.replace(tmp, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
