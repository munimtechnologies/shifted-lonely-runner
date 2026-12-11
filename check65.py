# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""check65.py: route 39a of MV2's shifted Lonely Runner work (PREREG_rules_bs.md).

A second exact checker, written from the definition on 10 Dec 2026 and sharing no code with
verify_cover.py, grow80.py or md80.py (the programs that found and first certified n = 65).

Definition. n runners with distinct positive integer speeds v_i and real shifts s_i are a
counterexample to the shifted Lonely Runner Conjecture when for EVERY time t some runner has
||v_i t + s_i|| < 1/(n + 1) (||x|| = distance from x to the nearest integer). Runner i is that
close exactly on the open intervals

    ((k - r - s_i) / v_i, (k + r - s_i) / v_i),   k an integer,   r = 1/(n + 1),

and because every v_i is an integer the picture repeats with period 1, so the condition is that
these open intervals cover the closed interval [0, 1]. first_uncovered() sweeps them in exact
rational arithmetic (fractions.Fraction) and returns the smallest uncovered time in [0, 1], or
None when there is none.

Also: a margin by bisection (the largest e, to 2^-30, for which the arcs of radius 1/(n + 1 + e)
still cover; covering only gets easier as the radius grows, so bisection is valid), controls
(Ma's n = 64 and 66 with his stated exact loneliness L; MV2's 63, 79, 80, 82, 83; a guaranteed
non-cover), and a field-by-field comparison of cover_n065.json with the search's own output file.
Standard library only. Writes <out>/check65.json and prints one STATUS line.
"""
import argparse
import json
import math
import os
import sys
import time
from fractions import Fraction as F

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))


def load_runners(d):
    """(n, R or None, speeds, exact shifts) from MV2's format ({"n", "R", "runners": [[v, "p/q"],
    ...]}, at the top level or under "cert") or from one of Ma's certificates ("speeds",
    "shift_num", "shift_den")."""
    if "runners" not in d and "cert" in d:
        d = d["cert"]
    if "runners" in d:
        v = [int(a) for a, _ in d["runners"]]
        s = [F(str(b)) for _, b in d["runners"]]
    elif "nonzero_shifts" in d:
        # cover_n063_simple.json: "speeds", and "nonzero_shifts" as {speed: shift} or [[speed, shift]];
        # every other speed has shift 0
        nz = d["nonzero_shifts"]
        pairs = nz.items() if isinstance(nz, dict) else nz
        m = {int(a): F(str(b)) for a, b in pairs}
        v = [int(a) for a in d["speeds"]]
        s = [m.get(w, F(0)) for w in v]
    else:
        den = int(d["shift_den"])
        v = [int(a) for a in d["speeds"]]
        s = [F(int(k), den) for k in d["shift_num"]]
    if len(v) != len(s):
        raise ValueError("speeds and shifts differ in length")
    n = int(d.get("n", len(v)))
    R = F(str(d["R"])) if "R" in d else None
    return n, R, v, s


def arcs(v, s, r):
    """Every open interval (a, b) of times at which some runner is closer than r to an integer and
    which can meet [0, 1]. Needs 0 < r < 1/2 and positive integer speeds."""
    r = F(r)
    out = []
    for w, x in zip(v, s):
        if w <= 0:
            raise ValueError("speeds must be positive")
        x = F(x)
        # the interval for k meets [0, 1] only if k + r - x > 0 and k - r - x < w
        for k in range(math.floor(x - r), math.ceil(w + x + r) + 1):
            out.append((F(k) - r - x) / w)
            out.append((F(k) + r - x) / w)
    return [(out[i], out[i + 1]) for i in range(0, len(out), 2)]


def first_uncovered(v, s, r):
    """The smallest t in [0, 1] lying in none of the open intervals of arcs(v, s, r), or None when
    they cover all of [0, 1]. Invariant: every t in [0, cur) is covered."""
    iv = sorted(arcs(v, s, r))
    cur = F(0)
    best = None   # the largest right end among the intervals whose left end is < cur
    i = 0
    while True:
        while i < len(iv) and iv[i][0] < cur:
            if best is None or iv[i][1] > best:
                best = iv[i][1]
            i += 1
        if best is None or best <= cur:
            return cur          # no open interval contains cur
        cur = best              # (left < old cur < best): all of [old cur, best) is covered
        if cur > 1:
            return None


def margin(v, s, n, steps=30):
    """Bisection for the largest e in [0, 1] (to 2^-steps) with a cover at radius 1/(n + 1 + e).
    Assumes a cover at e = 0. Returns e_lo (covers) and e_hi (does not cover, with its first
    uncovered time), or e_lo = 1 when even e = 1 covers."""
    lo, hi = F(0), F(1)
    if first_uncovered(v, s, 1 / (n + 1 + hi)) is None:
        return {"e_lo": "1", "e_hi": None}
    gap = None
    for _ in range(steps):
        mid = (lo + hi) / 2
        g = first_uncovered(v, s, 1 / (n + 1 + mid))
        if g is None:
            lo = mid
        else:
            hi, gap = mid, g
    if gap is None:
        gap = first_uncovered(v, s, 1 / (n + 1 + hi))
    return {"e_lo": str(lo), "e_hi": str(hi), "e_lo_float": float(lo), "e_hi_float": float(hi),
            "gap_at_e_hi": str(gap)}


def check(label, n, R, v, s, with_margin=True):
    """Every fact needed for "counterexample for n runners", each recorded separately."""
    rec = {"label": label, "n": n, "runners": len(v)}
    rec["count_ok"] = len(v) == n
    rec["distinct_ok"] = len(set(v)) == len(v)
    rec["positive_ok"] = all(isinstance(w, int) and w > 0 for w in v)
    rec["R_ok"] = R is None or R == F(1, n + 1)
    t0 = time.time()
    gap = first_uncovered(v, s, F(1, n + 1))
    rec["seconds"] = round(time.time() - t0, 2)
    rec["arcs"] = len(arcs(v, s, F(1, n + 1)))
    rec["covers"] = gap is None
    rec["first_uncovered"] = None if gap is None else str(gap)
    rec["counterexample"] = all(rec[k] for k in ("count_ok", "distinct_ok", "positive_ok", "R_ok",
                                                  "covers"))
    if with_margin and rec["covers"]:
        rec["margin"] = margin(v, s, n)
    return rec


def compare(a, b):
    """Field-by-field comparison of two certificates in MV2's format (order and exact values)."""
    na, Ra, va, sa = load_runners(a)
    nb, Rb, vb, sb = load_runners(b)
    return {"n_equal": na == nb, "R_equal": Ra == Rb, "speeds_equal_in_order": va == vb,
            "shifts_equal_in_order": sa == sb, "same": na == nb and Ra == Rb and va == vb and sa == sb}


def check_ma(c):
    n, R, v, s = load_runners(c)
    rec = check("Ma n=%d" % n, n, F(1, n + 1), v, s, with_margin=False)
    if "exact_loneliness" in c:
        L = F(str(c["exact_loneliness"]))
        rec["L"] = str(L)
        gL = first_uncovered(v, s, L)
        rec["uncovered_at_L"] = None if gL is None else str(gL)
        rec["covers_at_L_plus_1e-15"] = first_uncovered(v, s, L + F(1, 10 ** 15)) is None
        rec["L_ok"] = gL is not None and rec["covers_at_L_plus_1e-15"]
        stated = [F(str(x)) for x in c.get("all_loneliest_times", [])]
        rec["uncovered_at_L_is_a_stated_time"] = gL is not None and gL in stated
    return rec


def read(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cert", nargs="?", default=os.path.join(HERE, "cover_n065.json"))
    ap.add_argument("--ctl", default=os.path.join(HERE, "ctl"))
    ap.add_argument("--out", default="out_check65")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    res = {"route": "39a", "version": VERSION, "main": None, "found_file": None, "controls": [],
           "negative_control": None, "errors": []}
    path = os.path.join(a.out, "check65.json")

    def dump():
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)

    d = read(a.cert)
    n, R, v, s = load_runners(d)
    res["main"] = check(os.path.basename(a.cert), n, R, v, s)
    res["main"]["speeds_sorted"] = sorted(v)
    dump()
    print("CHECK65 main n=%d counterexample=%s margin=%s" % (
        n, res["main"]["counterexample"], res["main"].get("margin")), flush=True)

    found = os.path.join(a.ctl, "found_n065_w0.json")
    if os.path.exists(found):
        try:
            fd = read(found)
            res["found_file"] = compare(d, fd)
            res["found_file"]["check"] = check("found_n065_w0.json", *load_runners(fd), with_margin=False)
        except Exception as ex:  # noqa: BLE001
            res["errors"].append("found file: %r" % ex)
    else:
        res["found_file"] = "not fetched"
    dump()

    ma = os.path.join(a.ctl, "ma_certs.json")
    if os.path.exists(ma):
        try:
            for c in read(ma)["certificates"]:
                res["controls"].append(check_ma(c))
                dump()
        except Exception as ex:  # noqa: BLE001
            res["errors"].append("Ma: %r" % ex)
    for name in ("cover_n063_simple.json", "cover_n079.json", "cover_n080.json", "cover_n082.json",
                 "cover_n083.json"):
        p = os.path.join(a.ctl, name)
        if not os.path.exists(p):
            res["controls"].append({"label": name, "error": "not fetched"})
            continue
        try:
            res["controls"].append(check(name, *load_runners(read(p))))
        except Exception as ex:  # noqa: BLE001
            res["controls"].append({"label": name, "error": repr(ex)})
        dump()

    # guaranteed non-cover: speeds 1..65 with zero shifts leave t = 1/66 uncovered
    neg = check("speeds 1..65, shifts 0", 65, None, list(range(1, 66)), [F(0)] * 65,
                with_margin=False)
    neg["expected_first_uncovered"] = "1/66"
    neg["ok"] = neg["first_uncovered"] == "1/66"
    res["negative_control"] = neg
    res["minutes"] = round((time.time() - t0) / 60.0, 2)
    dump()
    ctl_ok = [c.get("counterexample") for c in res["controls"]]
    print("STATUS check65 v%d | n=%d counterexample=%s | e in [%s, %s] | found_file %s | controls %s"
          " | negative %s | %.2f min" % (
              VERSION, n, res["main"]["counterexample"],
              (res["main"].get("margin") or {}).get("e_lo_float"),
              (res["main"].get("margin") or {}).get("e_hi_float"),
              res["found_file"] if isinstance(res["found_file"], str) else res["found_file"].get("same"),
              ctl_ok, neg["ok"], res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
