# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lrule.py v1: route 27 of MV2's shifted Lonely Runner search (PREREG_rules_bg.md).

What is the smallest largest-touched-speed L of a Poliakova-type local uniform rule?

Poliakova (arXiv:2609.23952, Proposition 4) shows that a uniform rule of gain g whose largest
removed or rephased speed is L gives E_n >= g, i.e. a shifted Lonely Runner counterexample, for
EVERY n >= L/2 - g. Her 9 -> 8 rule has L = 192, hence n >= 95. A local rule with L <= 118 would
settle all of 58..94 at once; any L < 192 settles a whole tail of open sizes. Earlier MV2 searches
(routes 2, 10, 11) ruled out L <= 190 only for 3- and 5-smooth speeds; the all-speed menu was too
big for their encoding. This file uses a compact exact encoding by duty classes.

Setting and criterion (proved in the docstrings below and in PREREG_rules_bg.md).
 * Base: runners 2, 4, ..., 2N at shift 0 and delta = 1/(N + 1). By Dirichlet's theorem it is a
   closed delta-cover: every t has an even speed q <= 2N with ||q t|| <= delta.
 * A rule removes some even speeds, rephases some to shift alpha + beta*delta, adds odd speeds at
   shift alpha + beta*delta. Gain g = #removed - #added.
 * The responsible runner of t is the smallest even q with ||q t|| <= delta. Write
   t = (k + delta z)/q, k an integer, |z| <= 1. If an even q2 < q has q2 k = 0 (mod q), then
   ||q2 t|| = delta |q2 z / q| <= delta and q is not responsible. So q is only ever responsible
   for its DUTIES: residues k such that no even q2 < q has q2 k = 0 (mod q) (is_duty).
 * A present runner of speed w and shift alpha + beta delta sits at
   (w k / q + alpha) + delta (w z / q + beta). If w k/q + alpha is an integer and
   |w z / q + beta| <= 1 it is within delta, for every N. These are its HELPER intervals.
 * LOCAL CRITERION: for every touched q and duty k, the helper intervals of the runners present
   at base 2..W cover z in [-1, 1]. Then for every N >= W/2 the rule's N - g runners form a
   closed delta-cover (take the responsible q of t: untouched -> it covers t itself; touched ->
   a helper does), and delta = 1/(N + 1) < 1/(n + 1) with n = N - g. So E_n >= g for every
   n >= W/2 - g.  (Poliakova's Definition 5 asks for helpers from the rule itself; we also let
   untouched base runners help, which is still a proof for a single application, Prop. 4.)
 * Duty classes: for gcd(k, q) = c, h = q/c, G = gcd(h, D) (D = denominator of the alphas), the
   helpers of (q, k) are exactly the multiples w of h/G, with required alpha = -(w/(h/G)) (k/c)/G
   (mod 1). So all duties with the same (c, (k/c) mod G) have the same helper options and the
   same z-geometry: one representative per class suffices (the exact checker still runs every k).

Encoding (exact for the finite menu: alphas in (1/D)Z, betas on a grid, helpers w <= ratio*q,
even speeds <= Lmax, odd speeds <= Omax): one Boolean per runner state; per touched q and duty
class, closed intervals cover [-1, 1] iff some chosen interval contains -1 and extends right, and
every chosen interval ending at h < 1 is continued by a chosen interval J with lo(J) <= h < hi(J).
Objective: minimise L. Every rule found is re-checked by local_check (every duty k, all runners,
Fractions) and by a direct exact cover check of the actual configuration for each N up to 96.

Standard library plus OR-Tools CP-SAT (only for solve()).
"""
import argparse
import json
import os
import sys
import time
from fractions import Fraction as F
from math import gcd

VERSION = 1

ONE = F(1)
MONE = F(-1)


# ----------------------------------------------------------------------------------------------
# exact criterion

def is_duty(q, k):
    """True if the even speed q can be responsible at times t = (k + delta z)/q: no even
    q2 < q has q2 * k divisible by q."""
    k %= q
    for q2 in range(2, q, 2):
        if (q2 * k) % q == 0:
            return False
    return True


def duties(q):
    return [k for k in range(q) if is_duty(q, k)]


def class_key(q, k, D):
    c = gcd(k, q)  # gcd(0, q) = q
    h = q // c
    G = gcd(h, D)
    return (c, (k // c) % G)


def duty_classes(q, D):
    """One representative duty k per class (see the module docstring)."""
    reps = {}
    for k in duties(q):
        key = class_key(q, k, D)
        if key not in reps:
            reps[key] = k
    return [reps[key] for key in sorted(reps)]


def alpha_req(w, k, q):
    """The alpha in [0, 1) with w k / q + alpha an integer."""
    return F(-w * k, q) % 1


def interval(w, q, beta):
    """{z in [-1, 1] : |w z / q + beta| <= 1} as (lo, hi), or None if empty."""
    lo = max(MONE, (-1 - beta) * q / w)
    hi = min(ONE, (1 - beta) * q / w)
    if lo > hi:
        return None
    return (lo, hi)


def covers(ivs, lo=MONE, hi=ONE):
    """Do the closed intervals ivs cover the closed interval [lo, hi]?"""
    reach = None
    for a, b in sorted(ivs):
        if reach is None:
            if a > lo:
                return False
            reach = b
        elif a > reach:
            return False
        elif b > reach:
            reach = b
        if reach >= hi:
            return True
    return False


def norm_rule(rule):
    """{'removed': [...], 'rephased': {w: (alpha, beta)}, 'added': {w: (alpha, beta)}} with ints
    and Fractions; accepts the JSON form (string keys, string fractions)."""
    rem = sorted(set(int(x) for x in rule.get("removed", [])))
    rp = {}
    for w, ab in dict(rule.get("rephased", {})).items():
        rp[int(w)] = (F(ab[0]) % 1, F(ab[1]))
    ad = {}
    for w, ab in dict(rule.get("added", {})).items():
        ad[int(w)] = (F(ab[0]) % 1, F(ab[1]))
    return {"removed": rem, "rephased": rp, "added": ad}


def rule_json(rule):
    r = norm_rule(rule)
    return {
        "removed": r["removed"],
        "rephased": {str(w): [str(a), str(b)] for w, (a, b) in sorted(r["rephased"].items())},
        "added": {str(w): [str(a), str(b)] for w, (a, b) in sorted(r["added"].items())},
    }


def fmt_rule(rule):
    r = norm_rule(rule)
    rp = ";".join("%d:%s,%s" % (w, a, b) for w, (a, b) in sorted(r["rephased"].items()))
    ad = ";".join("%d:%s,%s" % (w, a, b) for w, (a, b) in sorted(r["added"].items()))
    return "R=%s S={%s} A={%s}" % (r["removed"], rp, ad)


def touched_max(rule):
    r = norm_rule(rule)
    t = set(r["removed"]) | set(r["rephased"])
    return max(t) if t else 0


def validate(rule, base_max):
    """Raise ValueError if the rule is malformed for the base 2..base_max."""
    r = norm_rule(rule)
    rem = set(r["removed"])
    for w in rem:
        if w % 2 or not 2 <= w <= base_max:
            raise ValueError("removed speed %d" % w)
    for w, (a, b) in r["rephased"].items():
        if w % 2 or not 2 <= w <= base_max or w in rem:
            raise ValueError("rephased speed %d" % w)
        if a == 0 and b == 0:
            raise ValueError("rephased speed %d keeps shift 0" % w)
    for w in r["added"]:
        if w % 2 == 0 or w < 1:
            raise ValueError("added speed %d" % w)
    return r


def present(rule, base_max):
    """speed -> (alpha, beta) of every runner present at the base 2..base_max."""
    r = norm_rule(rule)
    rem = set(r["removed"])
    run = {}
    for e in range(2, base_max + 1, 2):
        if e in rem:
            continue
        run[e] = r["rephased"].get(e, (F(0), F(0)))
    for o, sh in r["added"].items():
        run[o] = sh
    return run


def local_check(rule, base_max):
    """Exact local criterion at the base 2..base_max, every duty k separately, every present
    runner as a helper (no menu limits). Returns (ok, first failure or None)."""
    r = validate(rule, base_max)
    run = present(r, base_max)
    touched = sorted(set(r["removed"]) | set(r["rephased"]))
    for q in touched:
        for k in duties(q):
            ivs = []
            for w, (a, b) in run.items():
                if (F(w * k, q) + a).denominator != 1:
                    continue
                iv = interval(w, q, b)
                if iv is not None:
                    ivs.append(iv)
            if not covers(ivs):
                return False, {"q": q, "k": k}
    return True, None


def threshold_W(rule, Wcap):
    """Smallest even W >= L (largest touched speed) with local_check at base 2..W, or None."""
    W = touched_max(rule)
    W += W % 2
    while W <= Wcap:
        ok, _ = local_check(rule, W)
        if ok:
            return W
        W += 2
    return None


# ----------------------------------------------------------------------------------------------
# direct exact check of one configuration

def config(rule, N):
    """Speeds and exact shifts of the rule applied to the base 2..2N, delta = 1/(N + 1)."""
    r = norm_rule(rule)
    d = F(1, N + 1)
    rem = set(r["removed"])
    speeds, shifts = [], []
    for e in range(2, 2 * N + 1, 2):
        if e in rem:
            continue
        a, b = r["rephased"].get(e, (F(0), F(0)))
        speeds.append(e)
        shifts.append((a + b * d) % 1)
    for o in sorted(r["added"]):
        a, b = r["added"][o]
        speeds.append(o)
        shifts.append((a + b * d) % 1)
    return speeds, shifts, d


def closed_cover(speeds, shifts, rad):
    """Exact: is every t in [0, 1] within rad (closed) of a time where some v t + s is an
    integer, i.e. is min_i ||v_i t + s_i|| <= rad for all t?"""
    ivs = []
    for v, s in zip(speeds, shifts):
        h = rad / v
        for j in range(v):
            c = ((j - s) / v) % 1
            lo, hi = c - h, c + h
            if lo < 0:
                ivs.append((lo + 1, ONE))
                ivs.append((F(0), hi))
            elif hi > 1:
                ivs.append((lo, ONE))
                ivs.append((F(0), hi - 1))
            else:
                ivs.append((lo, hi))
    return covers(ivs, F(0), ONE)


def direct_check(rule, N):
    speeds, shifts, d = config(rule, N)
    if len(set(speeds)) != len(speeds):
        return {"N": N, "ok": False, "why": "repeated speed"}
    return {"N": N, "n": len(speeds), "ok": closed_cover(speeds, shifts, d)}


# ----------------------------------------------------------------------------------------------
# encoding

def smooth_ok(w, P):
    if P is None:
        return True
    x = w
    for p in range(2, P + 1):
        while x % p == 0:
            x //= p
    return x == 1


def beta_grid(den, bmax):
    return [F(i, den) for i in range(-bmax * den, bmax * den + 1)]


def st(prefix, w, a, b, D, BD):
    return "%s:%d:%d:%d" % (prefix, w, int(a * D), int(b * BD))


def encode(Lmax, gain, D=4, beta_den=2, beta_max=2, ratio=8, smooth=None, Omax=None):
    """Solver-independent encoding. Names: 'TRUE'; 'k:e' kept, 'r:e' removed, 'p:e:A:B' even
    e rephased to alpha = A/D, beta = B/beta_den; 'a:o:A:B' odd o added."""
    betas = beta_grid(beta_den, beta_max)
    BD = beta_den
    alphas = [F(a, D) for a in range(D)]
    Omax = Lmax if Omax is None else Omax
    evens = list(range(2, Lmax + 1, 2))
    touch = [e for e in evens if smooth_ok(e, smooth)]
    tset = set(touch)
    odds = [o for o in range(1, Omax + 1, 2) if smooth_ok(o, smooth)]
    oset = set(odds)
    kept = {e: ("k:%d" % e if e in tset else "TRUE") for e in evens}
    names = {"TRUE"}
    exactly_one, at_most_one, clauses = [], [], []
    for e in touch:
        grp = ["k:%d" % e, "r:%d" % e]
        for a in alphas:
            for b in betas:
                if a == 0 and b == 0:
                    continue
                grp.append(st("p", e, a, b, D, BD))
        exactly_one.append(grp)
        names.update(grp)
    for o in odds:
        grp = [st("a", o, a, b, D, BD) for a in alphas for b in betas]
        at_most_one.append(grp)
        names.update(grp)
    n_classes = 0
    wtop = max(Lmax, Omax)
    for q in touch:
        esc = ("k:%d" % q, True)
        for k in duty_classes(q, D):
            n_classes += 1
            opts = []
            for w in range(1, min(ratio * q, wtop) + 1):
                if w % 2 == 0:
                    if w > Lmax:
                        continue
                elif w not in oset:
                    continue
                a = alpha_req(w, k, q)
                if (a * D).denominator != 1:
                    continue
                if w % 2 == 0:
                    if a == 0 and w != q:
                        iv = interval(w, q, F(0))
                        if iv is not None:
                            opts.append((kept[w], iv))
                    if w in tset:
                        for b in betas:
                            if a == 0 and b == 0:
                                continue
                            iv = interval(w, q, b)
                            if iv is not None:
                                opts.append((st("p", w, a, b, D, BD), iv))
                else:
                    for b in betas:
                        iv = interval(w, q, b)
                        if iv is not None:
                            opts.append((st("a", w, a, b, D, BD), iv))
            pos = {}
            for n, _iv in opts:
                if n not in pos:
                    pos[n] = (n, True)  # one shared tuple per literal keeps the clause lists small
            clauses.append([esc] + [pos[n] for n, (lo, hi) in opts if lo <= -1 < hi])
            sopts = sorted(opts, key=lambda x: x[1][0])
            for n, (lo, hi) in opts:
                if hi >= 1:
                    continue
                cont = []
                for m, (lo2, hi2) in sopts:
                    if lo2 > hi:
                        break
                    if hi2 > hi:
                        cont.append(pos[m])
                clauses.append([esc, (n, False)] + cont)
    return {
        "Lmax": Lmax, "gain": gain, "D": D, "beta_den": beta_den, "beta_max": beta_max,
        "ratio": ratio, "smooth": smooth, "Omax": Omax, "touch": touch, "odds": odds,
        "names": names, "exactly_one": exactly_one, "at_most_one": at_most_one,
        "clauses": clauses, "n_classes": n_classes,
        "gain_plus": ["r:%d" % e for e in touch],
        "gain_minus": [x for g in at_most_one for x in g],
    }


def enc_stats(enc):
    return {
        "vars": len(enc["names"]),
        "clauses": len(enc["clauses"]),
        "literals": sum(len(c) for c in enc["clauses"]),
        "classes": enc["n_classes"],
        "touchable": len(enc["touch"]),
        "odds": len(enc["odds"]),
    }


def assignment(rule, enc):
    """The set of true names for a rule (names outside the menu included, so eval flags them)."""
    r = norm_rule(rule)
    D, BD = enc["D"], enc["beta_den"]
    true = {"TRUE"}
    rem = set(r["removed"])
    for e in enc["touch"]:
        if e in rem:
            true.add("r:%d" % e)
        elif e in r["rephased"]:
            a, b = r["rephased"][e]
            true.add(st("p", e, a, b, D, BD) if (a * D).denominator == 1 and (b * BD).denominator == 1
                     else "off-menu:%d" % e)
        else:
            true.add("k:%d" % e)
    for e in sorted(rem | set(r["rephased"])):
        if e not in set(enc["touch"]):
            true.add("off-menu:%d" % e)
    for o, (a, b) in r["added"].items():
        true.add(st("a", o, a, b, D, BD) if (a * D).denominator == 1 and (b * BD).denominator == 1
                 else "off-menu:%d" % o)
    return true


def eval_enc(enc, true):
    """Check an assignment against the encoding without a solver. Returns (ok, why)."""
    bad = sorted(x for x in true if x not in enc["names"])
    if bad:
        return False, "not in menu: %s" % bad[:4]
    for g in enc["exactly_one"]:
        if sum(1 for x in g if x in true) != 1:
            return False, "exactly_one %s" % g[0]
    for g in enc["at_most_one"]:
        if sum(1 for x in g if x in true) > 1:
            return False, "at_most_one %s" % g[0]
    gain = sum(1 for x in enc["gain_plus"] if x in true) - sum(1 for x in enc["gain_minus"] if x in true)
    if gain < enc["gain"]:
        return False, "gain %d" % gain
    for cl in enc["clauses"]:
        if not any((n in true) == pos for n, pos in cl):
            return False, "clause %s" % (cl[:3],)
    return True, None


def rule_from_true(true, enc):
    D, BD = enc["D"], enc["beta_den"]
    rule = {"removed": [], "rephased": {}, "added": {}}
    for x in true:
        p = x.split(":")
        if p[0] == "r":
            rule["removed"].append(int(p[1]))
        elif p[0] == "p":
            rule["rephased"][int(p[1])] = (F(int(p[2]), D), F(int(p[3]), BD))
        elif p[0] == "a":
            rule["added"][int(p[1])] = (F(int(p[2]), D), F(int(p[3]), BD))
    return norm_rule(rule)


# ----------------------------------------------------------------------------------------------
# CP-SAT

def _m(obj, snake, camel):
    f = getattr(obj, snake, None)
    return f if f is not None else getattr(obj, camel)


def _neg(v):
    for nm in ("Not", "negated"):
        f = getattr(v, nm, None)
        if f is not None:
            return f()
    return ~v


def _bound(solver):
    """best objective bound across OR-Tools versions (property in new ones, method in old)."""
    for nm in ("best_objective_bound", "BestObjectiveBound"):
        try:
            b = getattr(solver, nm)
        except Exception:  # noqa: BLE001
            continue
        try:
            b = b() if callable(b) else b
            return float(b)
        except Exception:  # noqa: BLE001
            continue
    return None


def solve(enc, time_limit, workers, hint=None, minimise_L=True):
    """Returns dict(status, rule or None, L, bound, seconds)."""
    from ortools.sat.python import cp_model
    md = cp_model.CpModel()
    nb = _m(md, "new_bool_var", "NewBoolVar")
    add = _m(md, "add", "Add")
    bor = _m(md, "add_bool_or", "AddBoolOr")
    V = {}
    for name in sorted(enc["names"]):
        V[name] = nb(name)
    add(V["TRUE"] == 1)
    for g in enc["exactly_one"]:
        add(sum(V[x] for x in g) == 1)
    for g in enc["at_most_one"]:
        add(sum(V[x] for x in g) <= 1)
    add(sum(V[x] for x in enc["gain_plus"]) - sum(V[x] for x in enc["gain_minus"]) >= enc["gain"])
    for cl in enc["clauses"]:
        bor([V[n] if pos else _neg(V[n]) for n, pos in cl])
    Lv = None
    if minimise_L:
        Lv = _m(md, "new_int_var", "NewIntVar")(0, enc["Lmax"], "L")
        for e in enc["touch"]:
            add(Lv + e * V["k:%d" % e] >= e)
        _m(md, "minimize", "Minimize")(Lv)
    if hint is not None:
        ah = _m(md, "add_hint", "AddHint")
        ht = assignment(hint, enc)
        for name, var in V.items():
            ah(var, 1 if name in ht else 0)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(max(time_limit, 1.0))
    try:
        solver.parameters.num_workers = int(workers)
    except (AttributeError, ValueError):
        solver.parameters.num_search_workers = int(workers)
    t0 = time.time()
    status = _m(solver, "solve", "Solve")(md)
    secs = time.time() - t0
    name = _m(solver, "status_name", "StatusName")(status)
    out = {"status": name, "rule": None, "L": None, "bound": None, "seconds": round(secs, 1)}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        val = _m(solver, "value", "Value")
        true = {n for n, var in V.items() if val(var)}
        out["rule"] = rule_from_true(true, enc)
        out["L"] = touched_max(out["rule"])
        if minimise_L:
            out["bound"] = _bound(solver)
        ok, why = eval_enc(enc, true)
        out["enc_ok"] = ok
        out["enc_why"] = why
    return out


# ----------------------------------------------------------------------------------------------
# runs

POLIAKOVA = {  # arXiv:2609.23952, Section 3 (Theorem 7): local, gain 1, L = 192
    "removed": [8, 32, 192],
    "rephased": {12: ("1/2", "1/2"), 24: ("1/2", "1/2"), 48: ("1/2", "1/2"), 96: ("1/2", "1/2"),
                 16: ("0", "-1"), 64: ("0", "-1")},
    "added": {3: ("1/4", "0"), 9: ("1/4", "0")},
}

TIERS = [
    # sanity: 3-smooth menu at Lmax 192 must hold Poliakova's rule (hinted); expect L = 192
    {"tag": "A192s3", "Lmax": 192, "gain": 1, "D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8,
     "smooth": 3, "minutes": 12, "hint": True},
    # main: every speed, gain 1, L <= 190
    {"tag": "B190", "Lmax": 190, "gain": 1, "D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8,
     "smooth": None, "minutes": 70},
    {"tag": "C190g2", "Lmax": 190, "gain": 2, "D": 4, "beta_den": 2, "beta_max": 2, "ratio": 8,
     "smooth": None, "minutes": 35},
    {"tag": "E190b4", "Lmax": 190, "gain": 1, "D": 4, "beta_den": 4, "beta_max": 2, "ratio": 8,
     "smooth": None, "minutes": 40},
    # last, because it is the biggest encoding (alphas in twelfths; helpers only up to 6q)
    {"tag": "D190a12", "Lmax": 190, "gain": 1, "D": 12, "beta_den": 2, "beta_max": 2, "ratio": 6,
     "smooth": None, "minutes": 45},
]


def log(path, rec):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, sort_keys=True) + "\n")


def verify_rule(rule, gain, Wcap, nmax=96, seconds=900):
    """local_check, threshold W, direct exact checks for N = W/2 .. nmax + gain."""
    t0 = time.time()
    W = threshold_W(rule, Wcap)
    rec = {"W": W, "local_ok": W is not None, "direct": []}
    if W is None:
        return rec
    N0 = (W + 1) // 2
    for N in range(N0, nmax + gain + 1):
        if time.time() - t0 > seconds:
            rec["direct_stopped_at"] = N
            break
        rec["direct"].append(direct_check(rule, N))
    rec["n_from"] = N0 - gain
    rec["direct_all_ok"] = all(d["ok"] for d in rec["direct"])
    rec["new_sizes"] = [d["n"] for d in rec["direct"] if d["ok"] and 58 <= d["n"] <= 94
                        and d["n"] not in (63, 79, 80, 82, 83)]
    return rec


def run(out_dir, minutes, workers, only=None):
    os.makedirs(out_dir, exist_ok=True)
    jl = os.path.join(out_dir, "lrule.jsonl")
    t_end = time.time() + 60 * minutes
    log(jl, {"start": True, "version": VERSION, "minutes": minutes, "workers": workers,
             "python": sys.version.split()[0]})
    try:
        import ortools
        log(jl, {"ortools": getattr(ortools, "__version__", "?")})
    except Exception as ex:  # noqa: BLE001
        log(jl, {"ortools_error": repr(ex)})
    summary = {"version": VERSION, "tiers": []}
    status_parts = []
    tiers = [t for t in TIERS if only is None or t["tag"] in only]
    total = sum(t["minutes"] for t in tiers)
    for t in tiers:
        left = t_end - time.time()
        if left < 120:
            status_parts.append("%s=skipped" % t["tag"])
            continue
        tl = min(60 * t["minutes"] * (60 * minutes / max(60 * total, 1)), left - 60)
        tl = max(tl, 60)
        tb = time.time()
        print("TIER %s building" % t["tag"], flush=True)
        log(jl, {"building": t["tag"]})
        enc = encode(t["Lmax"], t["gain"], D=t["D"], beta_den=t["beta_den"],
                     beta_max=t["beta_max"], ratio=t["ratio"], smooth=t["smooth"])
        stats = enc_stats(enc)
        stats["build_s"] = round(time.time() - tb, 1)
        hint = POLIAKOVA if t.get("hint") else None
        hint_ok = None
        if hint is not None:
            hint_ok = eval_enc(enc, assignment(hint, enc))
        print("TIER %s build %s hint_ok=%s time_limit=%.0f" % (t["tag"], stats, hint_ok, tl), flush=True)
        try:
            res = solve(enc, tl, workers, hint=hint)
        except Exception as ex:  # noqa: BLE001
            res = {"status": "ERROR", "error": repr(ex), "rule": None}
        rec = {"tag": t["tag"], "tier": t, "stats": stats, "hint_ok": hint_ok,
               "status": res["status"], "L": res.get("L"), "bound": res.get("bound"),
               "seconds": res.get("seconds"), "error": res.get("error"),
               "enc_ok": res.get("enc_ok"), "enc_why": res.get("enc_why")}
        if res.get("rule") is not None:
            rule = res["rule"]
            rec["rule"] = rule_json(rule)
            rec["rule_fmt"] = fmt_rule(rule)
            rec["gain_real"] = len(rule["removed"]) - len(rule["added"])
            ver = verify_rule(rule, t["gain"], max(t["Lmax"], 192),
                              seconds=max(60, min(900, t_end - time.time() - 60)))
            rec["verify"] = ver
            with open(os.path.join(out_dir, "rule_%s.json" % t["tag"]), "w", encoding="utf-8") as fh:
                json.dump({"tag": t["tag"], "rule": rule_json(rule), "rule_fmt": fmt_rule(rule),
                           "L": res.get("L"), "verify": ver, "tier": t}, fh, indent=1, sort_keys=True)
            print("RULE %s L=%s %s W=%s local_ok=%s direct_all_ok=%s new_sizes=%s" % (
                t["tag"], res.get("L"), fmt_rule(rule), ver.get("W"), ver.get("local_ok"),
                ver.get("direct_all_ok"), ver.get("new_sizes")), flush=True)
        log(jl, rec)
        summary["tiers"].append({k: rec.get(k) for k in ("tag", "status", "L", "bound", "seconds",
                                                          "stats", "rule_fmt", "verify", "error")})
        status_parts.append("%s=%s%s" % (t["tag"], rec["status"],
                                         "" if rec.get("L") is None else " L=%s" % rec["L"]))
        print("TIER %s status=%s L=%s bound=%s t=%ss" % (t["tag"], rec["status"], rec.get("L"),
                                                       rec.get("bound"), rec.get("seconds")), flush=True)
    with open(os.path.join(out_dir, "summary_lrule.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True, default=str)
    line = "STATUS lrule v%d | %s" % (VERSION, " | ".join(status_parts))
    print(line, flush=True)
    log(jl, {"status_line": line})
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out_lrule")
    ap.add_argument("--minutes", type=float, default=200)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args(argv)
    run(a.out, a.minutes, a.workers, a.only)


if __name__ == "__main__":
    main()
