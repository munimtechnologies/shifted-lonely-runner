# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""grow80: grow MV2's 79-runner shifted Lonely Runner cover to 80 runners (route 21,
PREREG_rules_ay.md, gate probe Z12). Standard library only; builds on anneal58.py v3 (chain LP,
ratchet, exact margins), pair58.py v1 (pair moves) and verify_cover.py (exact checks).

Why. Gate probe Z10 (RESULTS_rules_aw.md) showed that chain-polishing MV2's 79-runner cover
(cover_n079.json, gamma = 82/6561, margin E = 1/gamma - 80 = 0.0122) raises its margin to 0.469,
with an exact bound of 0.459. tomdif's notes for n = 55..57 (github.com/1337isnot1337/
solved-conjectures, issue 110) say that a cover grows by one runner only from a base whose margin
is about 0.5. n = 80 is open (known sizes: 5..57, 63, 79, >= 95), so we try to grow the polished 79.

The add step. At R = 1/81 the 79 leaves closed gaps G. For an added runner (w, x) the measure of G
it covers is, as a function of the shift x, a sum of trapezoids (one per gap): for a gap
[g0, g1] put a = w g0, L = w (g1 - g0); the runner is within R of an integer on the part of
[x + a, x + a + L] that meets the open arcs (m - R, m + R). When L + 2R <= 1 this is one trapezoid
per period with breakpoints where an arc end meets a gap end. best_shift finds the exact maximum of
the sum by a sweep over all breakpoints (the maximum of a piecewise linear function is at a
breakpoint), then re-evaluates it directly. Every unused speed up to vmax is scored this way.

Then grow_one adds the runner, chain-polishes all 80 shifts (anneal58.chain_polish) and runs the
single-runner ratchet (anneal58.ratchet). None of these steps can raise gamma, so the 80-runner
margin is never below the 79's margin minus 1. The probe then runs pair58.ratchet2 on the best
candidate. Any configuration whose float margin is positive is checked exactly (exact_margin, then
chain_exact_cert, then verify_cover.check_certificate) before anything is said about it.
"""
import argparse
import json
import math
import os
import random
import sys
import time
from fractions import Fraction as F

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import anneal58 as A  # noqa: E402  (v3)
import pair58 as P  # noqa: E402  (v1)
import verify_cover  # noqa: E402


def load79(path=None):
    """MV2's 79-runner certificate: (speeds, exact shifts as Fractions)."""
    p = path or os.path.join(HERE, "cover_n079.json")
    with open(p, encoding="utf-8") as f:
        c = json.load(f)
    return [int(a) for a, _ in c["runners"]], [F(b) for _, b in c["runners"]]


# ----------------------------------------------------------------------------- coverage of gaps

def trap(x, a, L, R):
    """Length of [x + a, x + a + L] inside the union of the open arcs (m - R, m + R), m integer,
    for L + 2R <= 1 (one trapezoid per period in x). Returns (value, slope just right of x)."""
    lo = min(L, 2.0 * R)
    hi = max(L, 2.0 * R)
    d = (x + a + R + L) % 1.0  # distance (mod 1) from the start of the trapezoid, u1 = -R - L
    if d < lo:
        return d, 1
    if d < hi:
        return lo, 0
    if d < L + 2.0 * R:
        return L + 2.0 * R - d, -1
    return 0.0, 0


def overlap_direct(u, L, R):
    """Independent formula for tests: sum over integers m of |[u, u + L] meet (m - R, m + R)|."""
    tot = 0.0
    for m in range(math.floor(u) - 1, math.floor(u + L) + 3):
        tot += max(0.0, min(u + L, m + R) - max(u, m - R))
    return tot


def gap_measure(gaps):
    return sum(g1 - g0 for g0, g1 in gaps)


def coverage_at(w, x, gaps, R):
    """Measure (in time) of the gaps that runner (w, x) covers at radius R. Needs
    w (g1 - g0) + 2R <= 1 for every gap."""
    return sum(trap(x, w * g0, w * (g1 - g0), R)[0] for g0, g1 in gaps) / w


def breakpoints(w, gaps, R):
    """Every shift at which an arc end of runner (w, x) meets a gap end (for tests)."""
    out = []
    for g0, g1 in gaps:
        for e in (-R, R):
            for g in (g0, g1):
                out.append((e - w * g) % 1.0)
    return out


def best_shift(w, gaps, R):
    """The shift x that maximises coverage_at(w, x, gaps, R), by an exact sweep over the
    breakpoints. Returns (measure, x), or None when there are no gaps or a gap is too long for one
    period (w (g1 - g0) + 2R > 1)."""
    if not gaps:
        return None
    tr = []
    ev = []
    for g0, g1 in gaps:
        a = w * g0
        L = w * (g1 - g0)
        if L + 2.0 * R > 1.0:
            return None
        tr.append((a, L))
        lo = min(L, 2.0 * R)
        hi = max(L, 2.0 * R)
        base = -R - L - a
        for off, dl in ((0.0, 1), (lo, -1), (hi, -1), (L + 2.0 * R, 1)):
            ev.append(((base + off) % 1.0, dl))
    ev.sort()
    m = len(ev)
    # start in the middle of the widest stretch with no event, far from every breakpoint
    k0 = 0
    width = -1.0
    for k in range(m):
        nxt = ev[k + 1][0] if k + 1 < m else ev[0][0] + 1.0
        if nxt - ev[k][0] > width:
            width = nxt - ev[k][0]
            k0 = k
    x0 = ev[k0][0] + width / 2.0
    val = 0.0
    slope = 0
    for a, L in tr:
        f, sl = trap(x0, a, L, R)
        val += f
        slope += sl
    best_v = val
    best_x = x0 % 1.0
    cur = x0
    for step in range(1, m + 1):
        k = k0 + step
        p = ev[k % m][0] + (1.0 if k >= m else 0.0)
        val += slope * (p - cur)
        cur = p
        if val > best_v:
            best_v = val
            best_x = p % 1.0
        slope += ev[k % m][1]
    return coverage_at(w, best_x, gaps, R), best_x


def add_scores(v, s, R, vmax, gaps=None):
    """For every unused speed w <= vmax: (measure of the gaps at R it can cover, w, best shift),
    best first."""
    if gaps is None:
        gaps = A.float_gaps(v, s, R)
    used = set(v)
    out = []
    for w in range(1, vmax + 1):
        if w in used:
            continue
        r = best_shift(w, gaps, R)
        if r is None:
            continue
        out.append((r[0], w, r[1]))
    out.sort(key=lambda z: (-z[0], z[1]))
    return out


# ----------------------------------------------------------------------------- growing

def grow_one(v, s, w, x, vmax, deadline, polish_rounds=6, ratchet_seconds=15.0):
    """Add runner (w, x), chain-polish every shift, then run the single-runner ratchet.
    Never raises gamma. Returns (info, (speeds, shifts, gamma))."""
    v2 = list(v) + [int(w)]
    s2 = [y % 1.0 for y in s] + [x % 1.0]
    n = len(v2)
    g_add = A.gamma_float(v2, s2)
    v3, s3, g3, pinf = A.chain_polish(v2, s2, rounds=polish_rounds, deadline=deadline)
    m_pol = 1.0 / g3 - (n + 1)
    v4, s4, g4, rinf = A.ratchet(v3, s3, vmax, min(deadline, time.time() + ratchet_seconds))
    info = {"w": int(w), "m_add": 1.0 / g_add - (n + 1), "m_pol": m_pol,
            "m_rat": 1.0 / g4 - (n + 1), "steps": rinf["steps"],
            "spd": rinf["speed_changes"], "polish_rounds": pinf.get("rounds")}
    return info, (v4, s4, g4)


def exact_cover(v, s, m_float):
    """Exact check of a float cover (m_float > 0) at radius 1/(n+1). Returns a certificate dict
    (checked by verify_cover.check_certificate) or None."""
    n = len(v)
    if len(set(v)) != n:
        return None
    e, sf = A.exact_margin(v, s, m_float)
    cert = None
    if e is not None:
        cert = {"n": n, "R": "1/%d" % (n + 1), "runners": [[int(a), str(b)] for a, b in zip(v, sf)],
                "exact_margin": e}
    else:
        try:
            cert = A.chain_exact_cert(v, s, "grow80")
        except Exception:  # a failure of the chain route is only a missed certificate
            cert = None
    if cert is not None and verify_cover.check_certificate(cert)["counterexample"]:
        return cert
    return None


def pairs_line(v, sf):
    """speed:numerator pairs for shifts whose denominators divide 10^8."""
    return ";".join("%d:%d" % (w, x.numerator * (10 ** 8 // x.denominator)) for w, x in zip(v, sf))


# ----------------------------------------------------------------------------- probe Z12

def probe_z12(label="Z12", budget=370):
    """Gate probe Z12 (PREREG_rules_ay.md). Short report; the STATUS line comes last and repeats
    every number the predictions use."""
    t0 = time.time()
    out = ["REPORT %s grow80 v%d (anneal58 v%d, pair58 v%d), stdlib" % (
        label, VERSION, A.VERSION, P.VERSION)]
    st = dict.fromkeys(("S1", "S2", "P79", "Q79", "G", "H"), "SKIP")
    key = dict.fromkeys(("m79", "e79", "q79", "qst", "eb", "ng", "tot", "mx", "top", "cov",
                         "madd", "mpol", "mrat", "m80", "ps", "ss", "f80"), "-")
    tail = []
    # S1: the sweep finds the full gap measure when the gaps are those of a removed runner
    rng = random.Random(12)
    bad = 0
    done = 0
    for _ in range(3):
        v = rng.sample(range(1, 37), 12)
        s = [rng.random() for _ in v]
        R = A.gamma_float(v, s) * (1.0 + 1e-6)
        if 4.0 * R > 1.0:
            continue
        for k in range(12):
            gaps = A.float_gaps(v[:k] + v[k + 1:], s[:k] + s[k + 1:], R)
            if not gaps:
                continue
            done += 1
            tot = gap_measure(gaps)
            r = best_shift(v[k], gaps, R)
            if r is None or abs(r[0] - tot) > 1e-10:
                bad += 1
                continue
            for _ in range(50):
                if coverage_at(v[k], rng.random(), gaps, R) > r[0] + 1e-10:
                    bad += 1
                    break
    st["S1"] = "PASS" if (bad == 0 and done > 0) else "FAIL"
    out.append("S1 sweep removed-runner cases=%d bad=%d -> %s" % (done, bad, st["S1"]))
    # S2: the 79 certificate covers exactly at 1/80
    v79, sf79 = load79()
    ok = len(set(v79)) == 79 and verify_cover.first_gap(v79, sf79, F(1, 80)) is None
    st["S2"] = "PASS" if ok else "FAIL"
    out.append("S2 cert79 exact cover at 1/80 -> %s" % st["S2"])
    # P79: chain polish (as in Z10) with an exact margin bound
    ta = time.time()
    _, p79, g79, inf = A.chain_polish(v79, [float(x) for x in sf79], rounds=10, deadline=ta + 45)
    m79 = 1.0 / g79 - 80
    e79, sfp = A.exact_margin(v79, p79, m79)
    st["P79"] = "PASS" if e79 is not None else "FAIL"
    key["m79"] = "%.6f" % m79
    key["e79"] = str(e79)
    out.append("P79 margin 0.012195 -> %.6f exact>=%s rounds=%s sec=%.0f -> %s" % (
        m79, e79, inf.get("rounds"), time.time() - ta, st["P79"]))
    # Q79: the single-runner ratchet on the polished 79
    ta = time.time()
    qv, qs, qg, qinf = A.ratchet(v79, p79, 316, min(t0 + 120, ta + 50))
    m79q = 1.0 / qg - 80
    ok = qg <= g79 * (1 + 1e-12) and len(set(qv)) == 79 and max(qv) <= 316
    st["Q79"] = "PASS" if ok else "FAIL"
    key["q79"] = "%.6f" % m79q
    key["qst"] = "%d/%d%s" % (qinf["steps"], qinf["tries"], "stall" if qinf["stall"] else "")
    bv, bs, mb, eb, sfb = v79, p79, m79, e79, sfp
    if ok and m79q > m79 + 1e-9:
        eq, sfq = A.exact_margin(qv, qs, m79q)
        if eq is not None:
            bv, bs, mb, eb, sfb = qv, qs, m79q, eq, sfq
    key["eb"] = str(eb)
    out.append("Q79 ratchet steps=%d tries=%d stall=%s speed_changes=%d margin=%.6f base_exact>=%s "
               "sec=%.0f -> %s" % (qinf["steps"], qinf["tries"], qinf["stall"],
                                   qinf["speed_changes"], m79q, eb, time.time() - ta, st["Q79"]))
    if eb is not None:
        tail.append("BASE79 den=10^8 exact_margin>=%s %s" % (eb, pairs_line(bv, sfb)))
    # G: add one runner at R = 1/81, polish, ratchet
    R81 = 1.0 / 81
    gaps = A.float_gaps(bv, bs, R81)
    tot = gap_measure(gaps)
    mx = max([g1 - g0 for g0, g1 in gaps] or [0.0])
    key.update({"ng": str(len(gaps)), "tot": "%.3e" % tot, "mx": "%.3e" % mx})
    scores = add_scores(bv, bs, R81, 320, gaps)
    top = scores[:6]
    key["top"] = ",".join("%d" % w for _, w, _ in top)
    if top and tot > 0:
        key["cov"] = "%.3f" % (top[0][0] / tot)
    out.append("G gaps81=%d total=%.3e max=%.3e scored=%d top=%s" % (
        len(gaps), tot, mx, len(scores),
        ",".join("%d:%.3f" % (w, (c / tot) if tot > 0 else 0.0) for c, w, _ in top)))
    best = None
    gbad = 0
    for c, w, x in top:
        if time.time() > t0 + 230:
            break
        info, (v4, s4, g4) = grow_one(bv, bs, w, x, 320, t0 + 240, ratchet_seconds=12.0)
        if info["m_rat"] < mb - 1.0 - 1e-9 or len(set(v4)) != 80 or max(v4) > 320:
            gbad += 1
        out.append("C w=%d cov=%.3f add=%.4f pol=%.4f rat=%.4f steps=%d spd=%d" % (
            w, (c / tot) if tot > 0 else 0.0, info["m_add"], info["m_pol"], info["m_rat"],
            info["steps"], info["spd"]))
        if best is None or info["m_rat"] > best[0]["m_rat"]:
            best = (info, v4, s4, g4)
    st["G"] = "PASS" if (best is not None and gbad == 0) else "FAIL"
    found = None
    if best is not None:
        info, v4, s4, g4 = best
        key.update({"madd": "%.4f" % info["m_add"], "mpol": "%.4f" % info["m_pol"],
                    "mrat": "%.4f" % info["m_rat"]})
        # H: pair moves on the best candidate with the time left
        ta = time.time()
        hv, hs, hg, hinf = P.ratchet2(v4, s4, 320, t0 + budget - 50, pair_seconds=30.0,
                                      max_pairs=40, seed=80)
        m80 = 1.0 / hg - 81
        ok = hg <= g4 * (1 + 1e-12) and len(set(hv)) == 80 and max(hv) <= 320
        st["H"] = "PASS" if ok else "FAIL"
        key.update({"m80": "%.4f" % m80, "ps": str(hinf["pair_steps"]),
                    "ss": str(hinf["single_steps"])})
        out.append("H w=%d ratchet2 pair_steps=%d single_steps=%d pair_calls=%d stall=%s "
                   "margin80=%.6f sec=%.0f -> %s" % (info["w"], hinf["pair_steps"],
                                                     hinf["single_steps"], hinf["pair_calls"],
                                                     hinf["stall"], m80, time.time() - ta, st["H"]))
        if ok and m80 > 0:
            found = exact_cover(hv, hs, m80)
            if found is None:
                tail.append("CAND80 float margin %.6f %s" % (m80, ";".join(
                    "%d:%.12f" % (a, b % 1.0) for a, b in zip(hv, hs))))
            else:
                tail.append("FOUND80 n=80 R=1/81 exact_margin>=%s %s" % (
                    found.get("exact_margin", "chain"),
                    ";".join("%d:%s" % (a, b) for a, b in found["runners"])))
    key["f80"] = "YES" if found else "NO"
    out.extend(tail)
    out.append("elapsed=%.0f" % (time.time() - t0))
    out.append("STATUS S1=%s S2=%s P79=%s Q79=%s G=%s H=%s | m79 %s exact>=%s ratchet->%s (%s) "
               "base exact>=%s | gaps81 n=%s tot=%s max=%s | top %s cov=%s | m80 add=%s pol=%s "
               "rat=%s pair=%s pair_steps=%s single_steps=%s | FOUND80=%s" % (
                   st["S1"], st["S2"], st["P79"], st["Q79"], st["G"], st["H"], key["m79"],
                   key["e79"], key["q79"], key["qst"], key["eb"], key["ng"], key["tot"],
                   key["mx"], key["top"], key["cov"], key["madd"], key["mpol"], key["mrat"],
                   key["m80"], key["ps"], key["ss"], key["f80"]))
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    pr = sub.add_parser("probe")
    pr.add_argument("--budget", type=int, default=370)
    a = ap.parse_args(argv[1:])
    if a.cmd == "probe":
        print(probe_z12(budget=a.budget))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
