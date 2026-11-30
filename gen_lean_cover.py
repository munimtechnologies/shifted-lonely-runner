# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19x (PREREG_rules_ag.md, amended in PREREG_rules_ah.md, PREREG_rules_ai.md,
PREREG_rules_aj.md and RESULTS_rules_ai.md): turn a shifted Lonely Runner certificate (integer
speeds, rational shifts) into a Lean 4 file whose main theorem says that at EVERY real time some
runner is within delta of an integer, with delta < 1/(n+1), so the n runners violate the shifted
Lonely Runner Conjecture.

Version 4 (2026-11-30): two additions, nothing else changes.
- --sharp-core PATH (lean/SLRSharp.lean): if the exact loneliest moment was found, the file gets a
  second part AFTER the version-3 text: the generic sharpness lemmas, then sharp_ok, attained and
  exact_gap, which prove in Lean that the loneliest moment is exactly delta (attained at t*).
  The version-3 text is written first, byte for byte as before, so its sha256 can be checked on
  the first bytes of the new file.
- load_cert also reads the "runners": [[v, "s"], ...] form of cover_n079.json.

Version 3 (2026-11-30): the generated file ends with `#print axioms` of the main theorem, so
the Lean log itself lists the trust base (native_decide adds the compiler to the kernel). The
generic proof lean/SLRCover.lean version 3 fixes the one name Lean rejected in version 2.

Version 2 (2026-11-30). Version 1 used the fixed radius delta = 1/81 for the 79-runner certificate;
the publish gate showed that [0, 1) is NOT covered at 1/81 (first hole just after t = 1/160). The
certificate only promises an OPEN cover at 1/80. So version 2 computes, exactly, the loneliest
moment of the configuration,
    gap = max over t of min over runners of ||v t + s||,
and uses delta = gap (a CLOSED cover at radius gap exists by definition of the maximum).
For the 79-runner certificate this is gap = 82/6561 at t* = 6479/13122 (gate probe X1 and the
Inspiron run, 2026-11-30), 1/524880 below 1/80.

Exact gap. f(t) = min_i ||v_i t + s_i|| is piecewise linear and 1-periodic. f <= d everywhere iff
the closed windows of radius d cover [0, 1) (greedy_chain). Bisection on d brings lo < gap <= hi
to within 1/(2 Q^2), where Q = L * 2 * vmax and L is the lcm of the shift denominators: every
local maximum of f is where a rising piece v_i t + c_i meets a falling piece -(v_j t + c_j), so
gap = (v_j c_i - v_i c_j)/(v_i + v_j) and its time t* = -(c_i + c_j)/(v_i + v_j) both have
denominators at most Q. Continued fractions (Fraction.limit_denominator) then recover gap and t*
uniquely, and the result is CHECKED exactly, independent of this argument: the closed cover at
radius gap exists (so f <= gap everywhere) and f(t*) == gap (so the maximum is attained). If that
check fails, delta falls back to hi (still a valid closed-cover radius) and exact is False.

Cover and Lean. For each runner (v, s) and integer k, the closed window
    [(k - s - delta)/v, (k - s + delta)/v]
is where |v t + s - k| <= delta. A greedy chain picks, at each step, the window that starts at or
before the covered point cur and reaches furthest. check_chain() re-checks the chain the same way
the Lean function chainOk does; sampled_gap() is a third, brute-force check at many rational times.
The Lean file is lean/SLRCover.lean (generic soundness proof, copied verbatim) plus the instance.

Usage: python gen_lean_cover.py CERT.json --name SLR79 --out SLR79.lean [--delta auto|p/q]
       [--sharp-core lean/SLRSharp.lean]
"""
import argparse
import json
import math
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, "lean", "SLRCover.lean")
CHUNK = 100
VERSION = 4


def load_cert(path):
    """(n, runners) from a certificate JSON with 'speeds' and 'shifts' (strings like '41/81'),
    or with 'runners' as a list of [speed, shift] pairs."""
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if "speeds" in d:
        speeds = [int(v) for v in d["speeds"]]
        shifts = [F(str(s)) for s in d["shifts"]]
    else:
        speeds = [int(p[0]) for p in d["runners"]]
        shifts = [F(str(p[1])) for p in d["runners"]]
    if len(speeds) != len(shifts):
        raise ValueError("speeds and shifts differ in length")
    return len(speeds), list(zip(speeds, shifts))


def windows(runners, delta):
    """All closed windows (a, b, v, s, k) meeting [0, 1), sorted by start, longer first."""
    delta = F(delta)
    out = []
    for v, s in runners:
        if v <= 0:
            raise ValueError("speeds must be positive")
        for k in range(math.floor(s - delta) - 1, math.ceil(v + s + delta) + 2):
            a = (k - s - delta) / v
            b = (k - s + delta) / v
            if b < 0 or a >= 1:
                continue
            out.append((a, b, v, s, k))
    out.sort(key=lambda w: (w[0], -w[1]))
    return out


def greedy_chain(runners, delta):
    """(chain, None) if [0, 1) is covered, else (None, cur) with cur the first uncovered point
    (every point just after cur is uncovered)."""
    wins = windows(runners, delta)
    cur = F(0)
    chain = []
    i = 0
    while cur < 1:
        best = None
        while i < len(wins) and wins[i][0] <= cur:
            if best is None or wins[i][1] > best[1]:
                best = wins[i]
            i += 1
        if best is None or best[1] <= cur:
            return None, cur
        chain.append(best)
        cur = best[1]
    return chain, None


def check_chain(runners, delta, chain):
    """Mirror of Lean's chainOk: True iff the chain proves [0, 1) covered."""
    delta = F(delta)
    rs = set((int(v), F(s)) for v, s in runners)
    cur = F(0)
    for a, b, v, s, k in chain:
        if not (a <= cur and a <= b and (v, s) in rs):
            return False
        for t in (a, b):
            x = v * t + s - k
            if not (-delta <= x <= delta):
                return False
        cur = max(cur, b)
    return cur >= 1


def dist(x):
    """Distance of a Fraction to the nearest integer."""
    f = x - math.floor(x)
    return min(f, 1 - f)


def fvalue(runners, t):
    """min over runners of ||v t + s|| at the rational time t (exact)."""
    return min(dist(v * t + s) for v, s in runners)


def sharp_check(runners, t, d):
    """Mirror of Lean's sharpOk: every runner has frac(x) >= d and 1 - frac(x) >= d."""
    t = F(t)
    d = F(d)
    for v, s in runners:
        x = v * t + F(s)
        m = math.floor(x)
        if not (d <= x - m and d <= m + 1 - x):
            return False
    return True


def sampled_gap(runners, m=5000):
    """max over t = (2j+1)/(2m), j < m, of min over runners of ||v t + s|| (exact)."""
    worst = F(0)
    for j in range(m):
        g = fvalue(runners, F(2 * j + 1, 2 * m))
        if g > worst:
            worst = g
    return worst


def denominator_bound(runners):
    """Q = L * 2 * vmax, L = lcm of the shift denominators (see the module docstring)."""
    L = 1
    for _v, s in runners:
        d = F(s).denominator
        L = L * d // math.gcd(L, d)
    return L * 2 * max(v for v, _ in runners)


def exact_gap(runners, hi=None):
    """Loneliest moment of the configuration, exactly. Returns a dict with
    exact (bool), gap and t_star (Fractions or None), delta (a closed-cover radius: gap if exact,
    else the bisection's upper end), lo, hi, Q and the number of bisection steps."""
    hi = F(1, 2) if hi is None else F(hi)
    if greedy_chain(runners, hi)[0] is None:
        raise ValueError("no closed cover at the starting radius %s" % hi)
    Q = denominator_bound(runners)
    eps = F(1, 2 * Q * Q)
    lo = F(0)
    steps = 0
    while hi - lo >= eps:
        mid = (lo + hi) / 2
        if greedy_chain(runners, mid)[0] is not None:
            hi = mid
        else:
            lo = mid
        steps += 1
    rep = {"Q": Q, "steps": steps, "lo": lo, "hi": hi, "exact": False, "gap": None,
           "t_star": None, "delta": hi}
    chain_lo, hole = greedy_chain(runners, lo)
    if chain_lo is not None or hole is None:
        return rep
    g = hi.limit_denominator(Q)
    t_star = hole.limit_denominator(Q)
    if lo < g <= hi and greedy_chain(runners, g)[0] is not None and fvalue(runners, t_star) == g:
        rep.update(exact=True, gap=g, t_star=t_star, delta=g)
    return rep


def qlit(x):
    x = F(x)
    if x.denominator == 1:
        return "(%d : ℚ)" % x.numerator
    return "(%d/%d : ℚ)" % (x.numerator, x.denominator)


def lean_text(runners, delta, chain, name, n, core_text):
    """The instance file: core text, then runners, segments and the final theorems."""
    delta = F(delta)
    d = "(%d/%d : ℚ)" % (delta.numerator, delta.denominator)
    lines = [core_text.rstrip(), "", "namespace %s" % name, "", "open SLRCover", ""]
    lines.append("/-- The %d runners (speed, shift). -/" % n)
    lines.append("def runners : List (ℕ × ℚ) := [")
    lines.append(",\n".join("  (%d, %s)" % (v, qlit(s)) for v, s in runners))
    lines.append("]")
    lines.append("")
    names = []
    for c in range(0, len(chain), CHUNK):
        nm = "segs_%d" % (c // CHUNK)
        names.append(nm)
        lines.append("def %s : List Seg := [" % nm)
        lines.append(",\n".join("  ⟨%s, %s, %d, %s, (%d : ℤ)⟩" % (qlit(a), qlit(b), v, qlit(s), k)
                                for a, b, v, s, k in chain[c:c + CHUNK]))
        lines.append("]")
        lines.append("")
    lines.append("/-- %d segments covering [0, 1). -/" % len(chain))
    lines.append("def segs : List Seg := " + " ++ ".join(names))
    lines.append("")
    lines += [
        "theorem chain_ok : chainOk runners %s 0 segs = true := by native_decide" % d,
        "",
        "theorem runners_length : runners.length = %d := by" % n,
        "  first | rfl | decide | native_decide",
        "",
        "theorem runners_nodup : (runners.map Prod.fst).Nodup := by native_decide",
        "",
        "theorem runners_pos : ∀ p ∈ runners, 0 < p.1 := by native_decide",
        "",
        "/-- At every real time some runner is within %d/%d of an integer. -/" % (
            delta.numerator, delta.denominator),
        "theorem cover : ∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,",
        "    |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| ≤ ((%s : ℚ) : ℝ) :=" % d,
        "  fun t => covered_all runners %s segs chain_ok t" % d,
        "",
        "/-- The radius is below 1/(%d+1). -/" % n,
        "theorem delta_lt : ((%s : ℚ) : ℝ) < 1 / ((%d : ℝ) + 1) := by" % (d, n),
        "  first",
        "    | norm_num",
        "    | (have h : %s < 1 / ((%d : ℚ) + 1) := by norm_num" % (d, n),
        "       exact_mod_cast h)",
        "    | (have h : %s < 1 / ((%d : ℚ) + 1) := by norm_num" % (d, n),
        "       have h' := (Rat.cast_lt (K := ℝ)).mpr h",
        "       push_cast at h' ⊢",
        "       linarith)",
        "",
        "/-- The shifted Lonely Runner Conjecture fails for these %d runners: distinct positive" % n,
        "integer speeds, and at every real time some runner is closer than 1/(%d+1) to an" % n,
        "integer. -/",
        "theorem not_shifted_lonely :",
        "    runners.length = %d ∧ (runners.map Prod.fst).Nodup ∧ (∀ p ∈ runners, 0 < p.1) ∧" % n,
        "    ∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,",
        "      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| < 1 / ((%d : ℝ) + 1) := by" % n,
        "  refine ⟨runners_length, runners_nodup, runners_pos, ?_⟩",
        "  intro t",
        "  obtain ⟨p, hp, k, hk⟩ := cover t",
        "  exact ⟨p, hp, k, lt_of_le_of_lt hk delta_lt⟩",
        "",
        "end %s" % name,
        "",
        "-- The trust base, printed into the Lean log (native_decide adds the compiler).",
        "#print axioms %s.not_shifted_lonely" % name,
        "",
    ]
    return "\n".join(lines)


def sharp_text(name, t_star, gap, sharp_core_text):
    """Second part (version 4): generic sharpness lemmas, then the instance theorems saying
    that at t_star no runner is closer than gap, so the loneliest moment is exactly gap."""
    gap = F(gap)
    t_star = F(t_star)
    d = qlit(gap)
    t = qlit(t_star)
    lines = [
        "",
        "-- Part 2 (gen_lean_cover.py version 4): the loneliest moment is attained.",
        sharp_core_text.strip(),
        "",
        "namespace %s" % name,
        "",
        "open SLRSharp",
        "",
        "theorem sharp_ok : sharpOk runners %s %s = true := by native_decide" % (t, d),
        "",
        "/-- At t* = %d/%d every runner is at least %d/%d from every integer. -/" % (
            t_star.numerator, t_star.denominator, gap.numerator, gap.denominator),
        "theorem attained : ∀ p ∈ runners, ∀ k : ℤ,",
        "    ((%s : ℚ) : ℝ) ≤ |(p.1 : ℝ) * ((%s : ℚ) : ℝ) + (p.2 : ℝ) - (k : ℝ)| :=" % (d, t),
        "  sharp_sound runners _ _ sharp_ok",
        "",
        "/-- The loneliest moment of these runners is exactly %d/%d: every time is covered at" % (
            gap.numerator, gap.denominator),
        "that radius, and at t* no runner is closer. -/",
        "theorem exact_gap :",
        "    (∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,",
        "      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| ≤ ((%s : ℚ) : ℝ)) ∧" % d,
        "    (∃ t : ℝ, ∀ p ∈ runners, ∀ k : ℤ,",
        "      ((%s : ℚ) : ℝ) ≤ |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)|) :=" % d,
        "  ⟨cover, ⟨((%s : ℚ) : ℝ), attained⟩⟩" % t,
        "",
        "end %s" % name,
        "",
        "#print axioms %s.exact_gap" % name,
        "",
    ]
    return "\n".join(lines)


def build(cert_path, delta, name, out_path, core_path=CORE, samples=5000, sharp_core=None):
    """Returns a dict report; writes out_path only if every Python check passes.
    delta is a Fraction, or None / "auto" for the exact gap. With sharp_core (a path to
    lean/SLRSharp.lean) and an exact gap, part 2 (sharpness) is appended."""
    t0 = time.time()
    n, runners = load_cert(cert_path)
    bound = F(1, n + 1)
    rep = {"n": n, "distinct": len(set(v for v, _ in runners)) == n, "bound": str(bound),
           "version": VERSION}
    ex = None
    if delta is None or delta == "auto":
        if greedy_chain(runners, bound)[0] is None:
            rep.update(covered=False, delta="-", delta_below_bound=False, ok=False,
                       note="no closed cover even at 1/(n+1): not a counterexample")
            return rep
        ex = exact_gap(runners, hi=bound)
        delta = ex["delta"]
        rep["gap_exact"] = ex["exact"]
        rep["gap"] = str(ex["gap"]) if ex["gap"] is not None else "-"
        rep["t_star"] = str(ex["t_star"]) if ex["t_star"] is not None else "-"
        rep["gap_float"] = float(ex["gap"]) if ex["gap"] is not None else None
        rep["bisect_steps"] = ex["steps"]
        rep["Q"] = ex["Q"]
        rep["margin_vs_bound"] = str(bound - delta)
    delta = F(delta)
    rep["delta"] = str(delta)
    rep["delta_below_bound"] = delta < bound
    chain, hole = greedy_chain(runners, delta)
    rep["covered"] = chain is not None
    if chain is None:
        rep["first_uncovered_after"] = str(hole)
        rep["ok"] = False
        return rep
    rep["segments"] = len(chain)
    rep["chain_check"] = check_chain(runners, delta, chain)
    sg = sampled_gap(runners, samples) if samples else None
    rep["sampled_gap"] = str(sg) if sg is not None else "-"
    rep["sampled_ok"] = sg is None or sg <= delta
    good = rep["distinct"] and rep["delta_below_bound"] and rep["chain_check"] and rep["sampled_ok"]
    rep["ok"] = good
    sharp = False
    if sharp_core:
        sharp = bool(ex is not None and ex["exact"] and sharp_check(runners, ex["t_star"], delta))
        rep["sharp"] = sharp
        rep["sharp_check"] = sharp
    if good and out_path:
        with open(core_path, encoding="utf-8") as f:
            core = f.read()
        text = lean_text(runners, delta, chain, name, n, core)
        rep["part1_chars"] = len(text)
        if sharp:
            with open(sharp_core, encoding="utf-8") as f:
                score = f.read()
            text = text + sharp_text(name, ex["t_star"], delta, score)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        rep["out"] = out_path
        rep["lean_lines"] = text.count("\n") + 1
    rep["seconds"] = round(time.time() - t0, 2)
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--delta", default="auto", help="auto (exact gap) or a fraction p/q")
    ap.add_argument("--name", default="SLR79")
    ap.add_argument("--out", default="SLR79.lean")
    ap.add_argument("--core", default=CORE)
    ap.add_argument("--sharp-core", default=None,
                    help="lean/SLRSharp.lean: also prove in Lean that the gap is attained")
    ap.add_argument("--samples", type=int, default=5000)
    a = ap.parse_args(argv)
    delta = None if a.delta == "auto" else F(a.delta)
    rep = build(a.cert, delta, a.name, a.out, a.core, a.samples, a.sharp_core)
    print(json.dumps(rep, sort_keys=True))
    if a.sharp_core and not rep.get("sharp"):
        return 2
    return 0 if rep.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
