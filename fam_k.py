# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""fam_k.py: route 41 of MV2's shifted Lonely Runner search (PREREG_rules_bu.md).

The n = 65 cover has its top speed at 6(n + 1) = 396 and the n = 67 cover at 5(n + 1) = 340: in both,
Zehao Ma's family V_n kept every speed except its top 2(n + 1), which the measure descent moved to
a multiple c(n + 1). Route 39b/40b (fam_g.py) starts every open size at c = 6. Route 41 starts it at
c = 5 (the n = 67 shape) by default, i.e. the family

    K_n = V_n with its top speed 2(n + 1) replaced by c(n + 1),

with the shifts of the n = 67 cover as the template (the new top takes the shift of 340), and runs
fam_g.py exactly as committed (709c30d) otherwise: same search (gadget.worker, md80 descent with
shift and speed moves, vmax 600), same exact certification and the same two re-checks
(verify_cover.check_certificate and check65.check) on every file it writes. Only the start family,
the template and the size groups change; fam_g.py is not edited, its module globals are replaced
before its main() runs (forked workers inherit them). Standard library only.

Usage: python fam_k.py --c 5 --groups 69,73,61,77,62/71,74,68,70,72 [fam_g.py options]
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import fam_g as FG  # noqa: E402  (route 39b, as committed in 709c30d)

VERSION = 1
C = 5


def family_k(n):
    """K_n sorted: V_n with its top 2(n + 1) replaced by C(n + 1); None if not n distinct speeds."""
    v = FG.FF.family_speeds(n)
    if v is None:
        return None
    top = 2 * (n + 1)
    g = sorted([w for w in v if w != top] + [C * (n + 1)])
    if len(g) != n or len(set(g)) != n:
        return None
    return g


def start_config_k(n, tmpl, R, D=None, add=None):
    """K_n with shifts from the template: a speed the template has keeps its shift, the new top
    C(n + 1) takes the shift of the template's top speed, every other speed starts at 0."""
    v = family_k(n)
    t_top = max(tmpl)
    s = []
    for w in v:
        if w == C * (n + 1):
            x = tmpl[t_top]
        elif w in tmpl and w != t_top:
            x = tmpl[w]
        else:
            x = 0.0
        s.append(float(x) % 1.0)
    return v, s, []


def main(argv=None):
    global C
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--c", type=int, default=5)
    ap.add_argument("--groups", default="69,73,61,77,62/71,74,68,70,72")
    a, rest = ap.parse_known_args(argv)
    C = a.c
    groups = [[int(x) for x in g.split(",") if x.strip()] for g in a.groups.split("/")]
    groups = [g for g in groups if g]
    # self-check before anything runs: the n = 67 cover's speeds are K_67 at c = 5
    k67 = family_k(67)
    assert k67 is not None and len(k67) == 67 and max(k67) == C * 68, k67
    for g in groups:
        for n in g:
            assert family_k(n) is not None, "K_%d undefined" % n
            assert C * (n + 1) <= FG.VMAX_G, "top %d above vmax %d" % (C * (n + 1), FG.VMAX_G)
    FG.family_g = family_k
    FG.start_config_g = start_config_k
    FG.GROUPS = groups
    if "--workers" not in rest:
        rest += ["--workers", str(len(groups))]
    print("FAMK v%d c=%d groups=%s rest=%s" % (VERSION, C, groups, rest), flush=True)
    FG.main(rest)


if __name__ == "__main__":
    main()
