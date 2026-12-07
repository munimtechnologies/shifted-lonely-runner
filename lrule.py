# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""lrule.py v3: routes 27-29 of MV2's shifted Lonely Runner search (PREREG_rules_bg.md,
PREREG_rules_bh.md, PREREG_rules_bi.md).

What is the smallest base a Poliakova-type local uniform rule needs?

Poliakova (arXiv:2609.23952, Proposition 4) shows that a uniform rule of gain g whose largest
removed or rephased speed is L gives E_n >= g, i.e. a shifted Lonely Runner counterexample, for
EVERY n >= L/2 - g. Her 9 -> 8 rule has L = 192, hence n >= 95. A local rule that needs only the
base 2..118 would settle all of 58..94 at once; any base below 192 settles a whole tail.

New in v3 (route 29, PREREG_rules_bi.md):
 * covering-length cuts. v2 could not decide even the speed cap 48 in 198 s (UNKNOWN at every
   cap, job slr-lrule-v2). If closed intervals cover a piece P of [-1, 1], their overlaps with P
   add up to at least |P|. For every touched q, duty class and piece P in CUT_PIECES this gives
   the linear constraint  sum_i ceil(S |I_i cap P|) x_i + S|P| kept_q >= S|P|  (S = CUT_SCALE).
   Rounding UP keeps it implied by the clauses, so it removes no rule; it only gives the
   solver's linear relaxation something to prune with. eval_enc checks the cuts too, so the
   tests confirm that Poliakova's rule satisfies them.
 * tiers may ask for linearization_level 2 (the cuts then sit in the LP of every worker).
 * time left over by a tier that finishes early passes to the following tiers.
 * solver statistics (conflicts, branches, wall time) are logged for every tier.

New in v2 (route 28): the base step is a parameter (base runners b, 2b, ..., bN; added runners
are the speeds that are not multiples of b); staircases of feasibility problems over growing speed
caps; native exactly-one / at-most-one; literal cap (TooBig).

Setting and criterion (base step b; proved here and in the PREREG files).
 * Base: runners b, 2b, ..., bN at shift 0 and delta = 1/(N + 1). By Dirichlet's theorem applied
   to b t it is a closed delta-cover: every t has a base speed q <= bN with ||q t|| <= delta.
 * A rule removes some base speeds, rephases some to shift alpha + beta*delta, and adds speeds
   that are not multiples of b at shift alpha + beta*delta. Gain g = #removed - #added.
 * The responsible runner of t is the smallest base speed q with ||q t|| <= delta. Write
   t = (k + delta z)/q, k an integer, |z| <= 1. If a base speed q2 < q has q2 k = 0 (mod q), then
   ||q2 t|| = delta |q2 z / q| <= delta and q is not responsible. So q is only ever responsible
   for its DUTIES: residues k such that no base q2 < q has q2 k = 0 (mod q) (is_duty). With
   q = b j these are exactly the k with gcd(k, j) = 1.
 * A present runner of speed w and shift alpha + beta delta sits at
   (w k / q + alpha) + delta (w z / q + beta). If w k/q + alpha is an integer and
   |w z / q + beta| <= 1 it is within delta, for every N. These are its HELPER intervals.
 * LOCAL CRITERION: for every touched q and duty k, the helper intervals of the runners present
   at base b..W cover z in [-1, 1]. Then for every N >= W/b the rule's N - g runners form a
   closed delta-cover (take the responsible q of t: untouched -> it covers t itself; touched ->
   a helper does), and delta = 1/(N + 1) < 1/(n + 1) with n = N - g. So E_n >= g for every
   n >= W/b - g.  (Poliakova's Definition 5 asks for helpers from the rule itself; we also let
   untouched base runners help, which is still a proof for a single application, Prop. 4.)
 * Duty classes: for gcd(k, q) = c, h = q/c, G = gcd(h, D) (D = denominator of the alphas), the
   helpers of (q, k) are exactly the multiples w of h/G, with required alpha = -(w/(h/G)) (k/c)/G
   (mod 1). So all duties with the same (c, (k/c) mod G) have the same helper options and the
   same z-geometry: one representative per class suffices (the exact checker still runs every k).

Encoding (exact for the finite menu: alphas in (1/D)Z, betas on a grid, helpers w <= ratio*q,
base speeds <= Lmax, added speeds <= Omax): one Boolean per runner state; per touched q and duty
class, closed intervals cover [-1, 1] iff some chosen interval contains -1 and extends right, and
every chosen interval ending at h < 1 is continued by a chosen interval J with lo(J) <= h < hi(J).
Every rule found is re-checked by local_check (every duty k, all runners, Fractions) and by a
direct exact cover check of the actual configuration for each N up to 96 + gain.

Standard library plus OR-Tools CP-SAT (only for solve()).
"""
import argparse
import gc
import json
import math
import os
import sys
import time
from fractions import Fraction as F
from math import gcd

VERSION = 3

ONE = F(1)
MONE = F(-1)

CUT_SCALE = 1000000
CUT_PIECES = ((F(-1), F(-1, 2)), (F(-1, 2), F(0)), (F(0), F(1, 2)), (F(1, 2), F(1)),
              (F(-1), F(1)))


class TooBig(Exception):
    """The encoding passed its literal cap."""


# ----------------------------------------------------------------------------------------------
# exact criterion

def is_duty(q, k, base=2):
    """True if the base speed q can be responsible at times t = (k + delta z)/q: no base speed
    q2 < q (a multiple of base) has q2 * k divisible by q."""
    k %= q
    for q2 in range(base, q, base):
        if (q2 * k) % q == 0:
            return False
    return True


def duties(q, base=2):
    return [k for k in range(q) if is_duty(q, k, base)]


def class_key(q, k, D):
    c = gcd(k, q)  # gcd(0, q) = q
    h = q // c
    G = gcd(h, D)
    return (c, (k // c) % G)


def duty_classes(q, D, base=2):
    """One representative duty k per class (see the module docstring)."""
    reps = {}
    for k in duties(q, base):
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


def overlap(iv, piece):
    """Length of the intersection of two closed intervals (0 if they are disjoint)."""
    ov = min(iv[1], piece[1]) - max(iv[0], piece[0])
    return ov if ov > 0 else F(0)


def cut_terms(opts, piece, scale=CUT_SCALE):
    """{name: ceil(scale * total overlap of that name's intervals with piece)} and the integer
    right-hand side scale * |piece|. Overlaps of intervals with the same name (only 'TRUE' can
    repeat: several untouched runners) are added, since each is a separate runner."""
    acc = {}
    for n, iv in opts:
        ov = overlap(iv, piece)
        if ov > 0:
            acc[n] = acc.get(n, F(0)) + ov
    terms = {n: int(math.ceil(scale * ov)) for n, ov in acc.items()}
    rhs = scale * (piece[1] - piece[0])
    if rhs.denominator != 1:
        raise ValueError("cut scale must make the piece length an integer")
    return terms, int(rhs)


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


def scale_rule(rule, m):
    """Every speed times m, same shifts. A local rule in base b becomes one in base b*m."""
    r = norm_rule(rule)
    return {"removed": [m * w for w in r["removed"]],
            "rephased": {m * w: ab for w, ab in r["rephased"].items()},
            "added": {m * w: ab for w, ab in r["added"].items()}}


def touched_max(rule):
    r = norm_rule(rule)
    t = set(r["removed"]) | set(r["rephased"])
    return max(t) if t else 0


def gain_of(rule):
    r = norm_rule(rule)
    return len(r["removed"]) - len(r["added"])


def validate(rule, base_max, base=2):
    """Raise ValueError if the rule is malformed for the base b..base_max."""
    r = norm_rule(rule)
    rem = set(r["removed"])
    for w in rem:
        if w % base or not base <= w <= base_max:
            raise ValueError("removed speed %d" % w)
    for w, (a, b) in r["rephased"].items():
        if w % base or not base <= w <= base_max or w in rem:
            raise ValueError("rephased speed %d" % w)
        if a == 0 and b == 0:
            raise ValueError("rephased speed %d keeps shift 0" % w)
    for w in r["added"]:
        if w % base == 0 or w < 1:
            raise ValueError("added speed %d" % w)
    return r


def present(rule, base_max, base=2):
    """speed -> (alpha, beta) of every runner present at the base b..base_max."""
    r = norm_rule(rule)
    rem = set(r["removed"])
    run = {}
    for e in range(base, base_max + 1, base):
        if e in rem:
            continue
        run[e] = r["rephased"].get(e, (F(0), F(0)))
    for o, sh in r["added"].items():
        run[o] = sh
    return run


def local_check(rule, base_max, base=2):
    """Exact local criterion at the base b..base_max, every duty k separately, every present
    runner as a helper (no menu limits). Returns (ok, first failure or None)."""
    r = validate(rule, base_max, base)
    run = present(r, base_max, base)
    touched = sorted(set(r["removed"]) | set(r["rephased"]))
    for q in touched:
        for k in duties(q, base):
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


def threshold_W(rule, Wcap, base=2):
    """Smallest multiple W of base, W >= L (largest touched speed), with local_check at base
    b..W, or None."""
    W = touched_max(rule)
    W += (-W) % base
    W = max(W, base)
    while W <= Wcap:
        ok, _ = local_check(rule, W, base)
        if ok:
            return W
        W += base
    return None


# ----------------------------------------------------------------------------------------------
# direct exact check of one configuration

def config(rule, N, base=2):
    """Speeds and exact shifts of the rule applied to the base b..bN, delta = 1/(N + 1)."""
    r = norm_rule(rule)
    d = F(1, N + 1)
    rem = set(r["removed"])
    speeds, shifts = [], []
    for e in range(base, base * N + 1, base):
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


def direct_check(rule, N, base=2):
    speeds, shifts, d = config(rule, N, base)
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


def encode(Lmax, gain, D=4, beta_den=2, beta_max=2, ratio=8, smooth=None, Omax=None, base=2,
           max_literals=None, cuts=False):
    """Solver-independent encoding. Names: 'TRUE'; 'k:e' kept, 'r:e' removed, 'p:e:A:B' base
    speed e rephased to alpha = A/D, beta = B/beta_den; 'a:o:A:B' non-base speed o added.
    With cuts, enc['cuts'] holds (escape name, rhs, {name: coef}) covering-length cuts.
    Raises TooBig when the clause literals pass max_literals."""
    betas = beta_grid(beta_den, beta_max)
    BD = beta_den
    alphas = [F(a, D) for a in range(D)]
    Omax = Lmax if Omax is None else Omax
    bases = list(range(base, Lmax + 1, base))
    touch = [e for e in bases if smooth_ok(e, smooth)]
    tset = set(touch)
    odds = [o for o in range(1, Omax + 1) if o % base and smooth_ok(o, smooth)]
    oset = set(odds)
    kept = {e: ("k:%d" % e if e in tset else "TRUE") for e in bases}
    names = {"TRUE"}
    exactly_one, at_most_one, clauses, cut_list = [], [], [], []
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
    nlit = 0
    wtop = max(Lmax, Omax)
    for q in touch:
        esc = ("k:%d" % q, True)
        for k in duty_classes(q, D, base):
            n_classes += 1
            opts = []
            for w in range(1, min(ratio * q, wtop) + 1):
                isb = (w % base == 0)
                if isb:
                    if w > Lmax:
                        continue
                elif w not in oset:
                    continue
                a = alpha_req(w, k, q)
                if (a * D).denominator != 1:
                    continue
                if isb:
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
            first = [esc] + [pos[n] for n, (lo, hi) in opts if lo <= -1 < hi]
            clauses.append(first)
            nlit += len(first)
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
                nlit += 2 + len(cont)
            if cuts:
                for piece in CUT_PIECES:
                    terms, rhs = cut_terms(opts, piece)
                    cut_list.append((esc[0], rhs, terms))
            if max_literals is not None and nlit > max_literals:
                raise TooBig("more than %d literals at q = %d" % (max_literals, q))
    return {
        "Lmax": Lmax, "gain": gain, "D": D, "beta_den": beta_den, "beta_max": beta_max,
        "ratio": ratio, "smooth": smooth, "Omax": Omax, "base": base, "touch": touch, "odds": odds,
        "names": names, "exactly_one": exactly_one, "at_most_one": at_most_one,
        "clauses": clauses, "n_classes": n_classes, "cuts": cut_list,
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
        "addable": len(enc["odds"]),
        "cuts": len(enc.get("cuts", [])),
        "cut_terms": sum(len(c[2]) for c in enc.get("cuts", [])),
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
    for esc, rhs, terms in enc.get("cuts", []):
        lhs = sum(c for n, c in terms.items() if n in true) + (rhs if esc in true else 0)
        if lhs < rhs:
            return False, "cut %s %d < %d" % (esc, lhs, rhs)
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


def _stat(solver, snake, camel):
    """A solver statistic across OR-Tools versions (property in new ones, method in old)."""
    for nm in (snake, camel):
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


def _bound(solver):
    """best objective bound across OR-Tools versions."""
    return _stat(solver, "best_objective_bound", "BestObjectiveBound")


def _group(md, add, snake, camel, lits, exactly):
    """Native exactly-one / at-most-one when the model has it, else the linear form."""
    f = getattr(md, snake, None) or getattr(md, camel, None)
    if f is not None:
        try:
            f(lits)
            return
        except Exception:  # noqa: BLE001
            pass
    if exactly:
        add(sum(lits) == 1)
    else:
        add(sum(lits) <= 1)


def _wsum(cp_model, vs, cs):
    """Weighted sum of Booleans across OR-Tools versions."""
    le = cp_model.LinearExpr
    f = getattr(le, "weighted_sum", None) or getattr(le, "WeightedSum", None)
    if f is not None:
        try:
            return f(vs, cs)
        except Exception:  # noqa: BLE001
            pass
    return sum(c * v for v, c in zip(vs, cs))


def solve(enc, time_limit, workers, hint=None, minimise_L=True, lin=None):
    """Returns dict(status, rule or None, L, bound, seconds, stats). With minimise_L False it is a
    plain feasibility problem (status OPTIMAL then only means: a rule was found)."""
    from ortools.sat.python import cp_model
    md = cp_model.CpModel()
    nb = _m(md, "new_bool_var", "NewBoolVar")
    add = _m(md, "add", "Add")
    bor = _m(md, "add_bool_or", "AddBoolOr")
    V = {}
    for name in sorted(enc["names"]):
        V[name] = nb(name)
    NV = {}

    def lit(n, pos):
        if pos:
            return V[n]
        x = NV.get(n)
        if x is None:
            x = NV[n] = _neg(V[n])
        return x

    add(V["TRUE"] == 1)
    for g in enc["exactly_one"]:
        _group(md, add, "add_exactly_one", "AddExactlyOne", [V[x] for x in g], True)
    for g in enc["at_most_one"]:
        _group(md, add, "add_at_most_one", "AddAtMostOne", [V[x] for x in g], False)
    add(sum(V[x] for x in enc["gain_plus"]) - sum(V[x] for x in enc["gain_minus"]) >= enc["gain"])
    for cl in enc["clauses"]:
        bor([lit(n, pos) for n, pos in cl])
    for esc, rhs, terms in enc.get("cuts", []):
        names = sorted(terms)
        vs = [V[n] for n in names] + [V[esc]]
        cs = [terms[n] for n in names] + [rhs]
        add(_wsum(cp_model, vs, cs) >= rhs)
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
    if lin is not None:
        try:
            solver.parameters.linearization_level = int(lin)
        except (AttributeError, ValueError):
            pass
    t0 = time.time()
    status = _m(solver, "solve", "Solve")(md)
    secs = time.time() - t0
    name = _m(solver, "status_name", "StatusName")(status)
    out = {"status": name, "rule": None, "L": None, "bound": None, "seconds": round(secs, 1),
           "solver": {"conflicts": _stat(solver, "num_conflicts", "NumConflicts"),
                      "branches": _stat(solver, "num_branches", "NumBranches"),
                      "wall": _stat(solver, "wall_time", "WallTime")}}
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

HINTS = {"P2": (POLIAKOVA, 1), "P4": (POLIAKOVA, 2)}  # name -> (rule, speed factor)


def _stairs(family, base, gain, steps, D=4, beta_den=2, ratio=8, cuts=False, lin=None):
    return [{"tag": "%s_L%d" % (family, L), "family": family, "base": base, "Lmax": L,
             "gain": gain, "D": D, "beta_den": beta_den, "beta_max": 2, "ratio": ratio,
             "smooth": None, "minutes": m, "minimise": False, "cuts": cuts, "lin": lin}
            for L, m in steps]


TIERS = (
    # sanity: the 3-smooth menu at Lmax 192 must hold Poliakova's rule (hinted); expect L = 192
    [{"tag": "A192s3", "family": "A192s3", "base": 2, "Lmax": 192, "gain": 1, "D": 4,
      "beta_den": 2, "beta_max": 2, "ratio": 8, "smooth": 3, "minutes": 8, "minimise": True,
      "hint": "P2"}]
    # route 27 as a staircase: base 2, every speed, gain 1. W <= 118 would settle 58..94.
    + _stairs("B2", 2, 1, [(48, 2), (64, 3), (96, 6), (118, 12), (150, 14), (190, 30)])
    # base 2, gain 2: W <= 120 would settle 58..94, W <= 192 gives n >= 94
    + _stairs("G2", 2, 2, [(120, 8), (192, 20)])
    # route 28. sanity: Poliakova's rule doubled is a base-4 rule with L = 384
    + [{"tag": "A384s3b4", "family": "A384s3b4", "base": 4, "Lmax": 384, "gain": 1, "D": 4,
        "beta_den": 2, "beta_max": 2, "ratio": 8, "smooth": 3, "minutes": 6, "minimise": True,
        "hint": "P4"}]
    # base 4 (quarter speeds): W <= 236 settles 58..94, W <= 380 gives n >= 94
    + _stairs("B4", 4, 1, [(236, 20), (380, 35)])
    # base 3 (thirds), alphas in sixths: W <= 177 settles 58..94, W <= 285 gives n >= 94
    + _stairs("B3", 3, 1, [(177, 15), (285, 30)], D=6)
    # base 3, alphas in ninths, helpers up to 4q
    + _stairs("B3n", 3, 1, [(177, 20), (285, 30)], D=9, ratio=4)
    # base 4, alphas in eighths, helpers up to 4q
    + _stairs("B4e", 4, 1, [(236, 20), (380, 30)], D=8, ratio=4)
    # route 29: B2's menu with covering-length cuts and LP level 2, from small caps up
    + [{"tag": "A192s3c", "family": "A192s3c", "base": 2, "Lmax": 192, "gain": 1, "D": 4,
        "beta_den": 2, "beta_max": 2, "ratio": 8, "smooth": 3, "minutes": 4, "minimise": True,
        "hint": "P2", "cuts": True, "lin": 2}]
    + _stairs("C2", 2, 1, [(16, 3), (24, 4), (32, 6), (40, 10), (48, 20), (64, 30), (96, 45),
                           (118, 60)], cuts=True, lin=2)
)

MAX_LITERALS = 6000000


def log(path, rec):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, sort_keys=True, default=str) + "\n")


def verify_rule(rule, Wcap, nmax=96, seconds=900, base=2):
    """local_check, threshold W, direct exact checks for N = W/base .. nmax + gain."""
    t0 = time.time()
    g = gain_of(rule)
    W = threshold_W(rule, Wcap, base)
    rec = {"W": W, "local_ok": W is not None, "gain": g, "base": base, "direct": []}
    if W is None:
        return rec
    N0 = W // base
    for N in range(N0, nmax + g + 1):
        if time.time() - t0 > seconds:
            rec["direct_stopped_at"] = N
            break
        rec["direct"].append(direct_check(rule, N, base))
    rec["n_from"] = N0 - g
    rec["direct_all_ok"] = all(d["ok"] for d in rec["direct"])
    rec["new_sizes"] = [d["n"] for d in rec["direct"] if d["ok"] and 58 <= d["n"] <= 94
                        and d["n"] not in (63, 79, 80, 82, 83)]
    return rec


def time_share(left, minutes_this, minutes_rest):
    """Seconds for a tier: its share of the time left (minus a 60 s reserve), at least 60 s.
    minutes_rest counts this tier and every later one, so time a tier does not use passes on."""
    usable = left - 60
    tl = usable * minutes_this / max(minutes_rest, 1e-9)
    return max(min(tl, usable), 60)


def run(out_dir, minutes, workers, only=None, max_literals=MAX_LITERALS):
    os.makedirs(out_dir, exist_ok=True)
    jl = os.path.join(out_dir, "lrule.jsonl")
    t_end = time.time() + 60 * minutes
    log(jl, {"start": True, "version": VERSION, "minutes": minutes, "workers": workers,
             "only": only, "python": sys.version.split()[0]})
    try:
        import ortools
        log(jl, {"ortools": getattr(ortools, "__version__", "?")})
    except Exception as ex:  # noqa: BLE001
        log(jl, {"ortools_error": repr(ex)})
    summary = {"version": VERSION, "tiers": []}
    status_parts = []
    tiers = [t for t in TIERS if only is None or t["tag"] in only or t["family"] in only]
    found = set()
    for i, t in enumerate(tiers):
        left = t_end - time.time()
        if t["family"] in found:
            status_parts.append("%s=skipped(found)" % t["tag"])
            continue
        if left < 120:
            status_parts.append("%s=skipped(time)" % t["tag"])
            continue
        rest = sum(t2["minutes"] for t2 in tiers[i:] if t2["family"] not in found)
        tl = time_share(left, t["minutes"], rest)
        tb = time.time()
        base = t["base"]
        print("TIER %s building" % t["tag"], flush=True)
        log(jl, {"building": t["tag"]})
        rec = {"tag": t["tag"], "tier": t}
        try:
            enc = encode(t["Lmax"], t["gain"], D=t["D"], beta_den=t["beta_den"],
                         beta_max=t["beta_max"], ratio=t["ratio"], smooth=t["smooth"], base=base,
                         max_literals=max_literals, cuts=bool(t.get("cuts")))
        except TooBig as ex:
            rec.update({"status": "TOO_BIG", "error": str(ex),
                        "build_s": round(time.time() - tb, 1)})
            log(jl, rec)
            summary["tiers"].append({k: rec.get(k) for k in ("tag", "status", "error")})
            status_parts.append("%s=TOO_BIG" % t["tag"])
            print("TIER %s TOO_BIG %s" % (t["tag"], ex), flush=True)
            continue
        stats = enc_stats(enc)
        stats["build_s"] = round(time.time() - tb, 1)
        hint, hint_ok = None, None
        if t.get("hint"):
            hrule, factor = HINTS[t["hint"]]
            hint = scale_rule(hrule, factor)
            hint_ok = eval_enc(enc, assignment(hint, enc))
        print("TIER %s build %s hint_ok=%s time_limit=%.0f" % (t["tag"], stats, hint_ok, tl), flush=True)
        try:
            res = solve(enc, tl, workers, hint=hint, minimise_L=bool(t.get("minimise")),
                        lin=t.get("lin"))
        except Exception as ex:  # noqa: BLE001
            res = {"status": "ERROR", "error": repr(ex), "rule": None}
        rec.update({"stats": stats, "hint_ok": hint_ok, "time_limit": round(tl, 1),
                    "status": res["status"], "L": res.get("L"), "bound": res.get("bound"),
                    "seconds": res.get("seconds"), "error": res.get("error"),
                    "solver": res.get("solver"),
                    "enc_ok": res.get("enc_ok"), "enc_why": res.get("enc_why")})
        del enc
        gc.collect()
        if res.get("rule") is not None:
            rule = res["rule"]
            rec["rule"] = rule_json(rule)
            rec["rule_fmt"] = fmt_rule(rule)
            rec["gain_real"] = gain_of(rule)
            ver = verify_rule(rule, t["Lmax"] + 2 * base,
                              seconds=max(60, min(900, t_end - time.time() - 60)), base=base)
            rec["verify"] = ver
            with open(os.path.join(out_dir, "rule_%s.json" % t["tag"]), "w", encoding="utf-8") as fh:
                json.dump({"tag": t["tag"], "rule": rule_json(rule), "rule_fmt": fmt_rule(rule),
                           "L": res.get("L"), "verify": ver, "tier": t}, fh, indent=1,
                          sort_keys=True, default=str)
            print("RULE %s base=%d L=%s %s W=%s local_ok=%s direct_all_ok=%s new_sizes=%s" % (
                t["tag"], base, res.get("L"), fmt_rule(rule), ver.get("W"), ver.get("local_ok"),
                ver.get("direct_all_ok"), ver.get("new_sizes")), flush=True)
            if ver.get("local_ok") and not t.get("hint"):
                found.add(t["family"])
        log(jl, rec)
        summary["tiers"].append({k: rec.get(k) for k in ("tag", "status", "L", "bound", "seconds",
                                                          "time_limit", "stats", "solver",
                                                          "rule_fmt", "verify", "error")})
        status_parts.append("%s=%s%s" % (t["tag"], rec["status"],
                                         "" if rec.get("L") is None else " L=%s" % rec["L"]))
        print("TIER %s status=%s L=%s bound=%s t=%ss" % (t["tag"], rec["status"], rec.get("L"),
                                                       rec.get("bound"), rec.get("seconds")), flush=True)
        with open(os.path.join(out_dir, "summary_lrule.json"), "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=1, sort_keys=True, default=str)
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
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", nargs="*", default=None,
                    help="tier tags or families (A192s3, B2, G2, A384s3b4, B4, B3, B3n, B4e, "
                         "A192s3c, C2)")
    ap.add_argument("--max-literals", type=int, default=MAX_LITERALS)
    a = ap.parse_args(argv)
    run(a.out, a.minutes, a.workers, a.only, a.max_literals)


if __name__ == "__main__":
    main()
