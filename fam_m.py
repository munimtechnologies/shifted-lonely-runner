# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""fam_m.py: route 43 of MV2's shifted Lonely Runner search (PREREG_rules_bx.md).

Two things worked on the open sizes 58..94 so far:
  * MV2's six-for-five family (route 24, gadget.py): the even speeds 2, 4, ..., 2(n + 1) without
    D = {4, 16, 20, 40, 96, 120}, plus A = {3, 5, 9, 15, 45}. It gave n = 79, 80, 82 and 83 and
    stalled at 81.
  * Moving the top speed to a multiple of n + 1 (routes 37, 39b): n = 65 (top 396 = 6 x 66) and
    n = 67 (top 340 = 5 x 68), both in Zehao Ma's family.
On 12 Dec 2026 another team reported on the solved-conjectures tracker (issue 110) a cover for
n = 81 whose speeds are exactly the six-for-five family with its top 164 replaced by 492 = 6 x 82.
Our searches never combined the two. Route 43 does:

    M_n = the six-for-five family for n with its largest speed replaced by C(n + 1)

(for n >= 60 the largest speed is 2(n + 1); for n = 59 it is 118, because D removes 120), with the
shifts of MV2's n = 83 cover as the template (a speed the template has keeps its shift; the new top
and every even speed above 168 take the shift of the template's top speed 168, as gadget.py did when
it found 83 from the 80 cover). Everything else is fam_g.py exactly as committed in 709c30d: the
route-24/37 search (gadget.worker: md80 descent with shift and speed moves, chain polish, kicks,
vmax 600, R = 1/(n + 1 + e), e = 0.004 then 0.001), exact certification by md80.finish and the two
re-checks (verify_cover.check_certificate and check65.check) on every file it writes. fam_g.py and
gadget.py are not edited; their module globals are replaced before fam_g.main() runs (forked workers
inherit them), as fam_k.py (route 41) did.

New in this wrapper: for every size, the best configuration a worker reaches (speeds and float
shifts) is written to near_nNNN.json, so a later exact finisher can start from the near misses.

Usage: python fam_m.py --c 6 --groups 81,86/78,76 --template ctl/cover_n083.json [fam_g.py options]
Standard library only.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import fam_g as FG  # noqa: E402  (route 39b, as committed in 709c30d)

Gd = FG.Gd
ORIG_GADGET_SPEEDS = Gd.gadget_speeds   # captured before fam_g.install() replaces it
ORIG_SCAN_SIZE = Gd.scan_size

VERSION = 1
C = 6
NEAR_OUT = "out_fam_g"
BEST = {}


def base_family(n):
    """The six-for-five family for n (gadget.gadget_speeds as committed), or None."""
    return ORIG_GADGET_SPEEDS(n, Gd.D80, Gd.A80)


def family_m(n):
    """M_n sorted: the six-for-five family with its largest speed replaced by C(n + 1); None if it
    is not n distinct positive speeds."""
    v = base_family(n)
    if v is None:
        return None
    top = max(v)
    g = sorted([w for w in v if w != top] + [C * (n + 1)])
    if len(g) != n or len(set(g)) != n:
        return None
    return g


def start_config_m(n, tmpl, R, D=None, add=None):
    """M_n with shifts from the template (see the module text). Returns (speeds, shifts, [])."""
    v = family_m(n)
    if v is None:
        raise ValueError("M_%d undefined at c = %d" % (n, C))
    xt = tmpl[max(tmpl)]
    s = []
    for w in v:
        x = xt if w == C * (n + 1) else tmpl.get(w, xt)
        s.append(float(x) % 1.0)
    return v, s, []


def scan_size_m(n, *args, **kw):
    """gadget.scan_size unchanged, then the best configuration so far for n is saved."""
    v, s, U, rec = ORIG_SCAN_SIZE(n, *args, **kw)
    try:
        b = BEST.get(n)
        if b is None or U < b:
            BEST[n] = U
            d = {"n": int(n), "U": float(U), "e": rec.get("e"), "c": C,
                 "note": "best configuration of this worker for n (float shifts; not a certificate)",
                 "speeds": [int(w) for w in v], "shifts": [repr(float(x)) for x in s]}
            with open(os.path.join(NEAR_OUT, "near_n%03d.json" % int(n)), "w", encoding="utf-8") as fh:
                json.dump(d, fh)
    except Exception:  # noqa: BLE001  (saving is a courtesy, never a reason to stop)
        pass
    return v, s, U, rec


def self_check(groups, template_path):
    """Checks before anything runs; raises AssertionError on a mismatch."""
    for n in range(59, 95):
        b = base_family(n)
        assert b is not None and len(b) == n, ("base family", n)
    # the template is itself a member of the six-for-five family (cover_n083.json: n = 83)
    tm = Gd.template(template_path)
    assert sorted(tm) == base_family(len(tm)), ("template not in the family", len(tm))
    # n = 81: evens 2..162 without D, plus A, plus C x 82 (at c = 6 the tracker's speed set)
    m81 = family_m(81)
    assert m81 is not None and max(m81) == C * 82 and 164 not in m81 and 162 in m81, m81
    for g in groups:
        for n in g:
            v = family_m(n)
            assert v is not None, "M_%d undefined" % n
            assert C * (n + 1) <= FG.VMAX_G, "top %d above vmax %d" % (C * (n + 1), FG.VMAX_G)
            assert min(v) > 0
    return {"template_n": len(tm), "template_top": max(tm), "M81_top": max(m81)}


def main(argv=None):
    global C, NEAR_OUT
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--c", type=int, default=6)
    ap.add_argument("--groups", default="81,86,88,90,92,94,60/78,76,74,72,70,68,59")
    a, rest = ap.parse_known_args(argv)
    ap2 = argparse.ArgumentParser(add_help=False)
    ap2.add_argument("--out", default="out_fam_g")
    ap2.add_argument("--template", default=os.path.join(HERE, "ctl", "cover_n083.json"))
    b, _ = ap2.parse_known_args(rest)
    C = a.c
    NEAR_OUT = b.out
    groups = [[int(x) for x in g.split(",") if x.strip()] for g in a.groups.split("/")]
    groups = [g for g in groups if g]
    info = self_check(groups, b.template)
    if "--template" not in rest:
        rest += ["--template", b.template]
    FG.family_g = family_m
    FG.start_config_g = start_config_m
    FG.GROUPS = groups
    Gd.scan_size = scan_size_m
    if "--workers" not in rest:
        rest += ["--workers", str(len(groups))]
    print("FAMM v%d c=%d groups=%s check=%s rest=%s" % (VERSION, C, groups, info, rest), flush=True)
    FG.main(rest)


if __name__ == "__main__":
    main()
