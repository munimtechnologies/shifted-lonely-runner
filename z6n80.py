# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Long run Z6 (pre-registered in PREREG_rules_at.md): CP-SAT neighbourhood search toward n = 80.

Start: the 79-runner certificate (probe_y4_lib.cert79, shifts j/K with K = 25920) plus ONE added
runner, at radius 1/81. The added runner's speed and shift are chosen by a scan: for each speed in
START_SPEEDS (the speeds that cover the most isolated points in gate probe Z5, plus 240, the only
speed that can cover the 60 interval components alone, gate probe Z4) and each shift j/324, the
float cost of lns19z/probe_y4_lib (uncovered components and measure) is computed; the best few
starts are searched in turn with lns19z.lns_w, unchanged (free sets of 10-20 runners, wildcard speed
moves with probability 0.3, point CEGAR, exact rational check). Gate probes Z2, Z4 and Z5 showed
that no move of at most two runners works from this start, so only these larger finite moves remain.
A FOUND configuration is re-checked by an independent exact sweep before it is written.
"""
import argparse
import os
import time
from fractions import Fraction as F

import lns19z as z
import probe_y4_lib as y

START_SPEEDS = (240, 162, 324, 108, 54, 270, 243)


def best_start(c79, r, lam, speeds, step):
    """For each speed not used by c79: the shift j (a multiple of step) of lowest float cost.
    Returns (cost, speed, j, components, measure) sorted by cost."""
    used = set(int(v) for v, _ in c79)
    out = []
    for v in speeds:
        if v in used:
            continue
        best = None
        for j in range(0, y.K, step):
            rs = list(c79) + [(v, j)]
            a, b = y.gap_list(rs, r)
            c = y.cost_of(a, b, lam)
            if best is None or c < best[0]:
                best = (c, j, len(a), float((b - a).sum()))
        out.append((best[0], v, best[1], best[2], best[3]))
    out.sort()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--minutes", type=float, default=240.0)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--seed", type=int, default=80)
    ap.add_argument("--starts", type=int, default=3)
    args = ap.parse_args(argv)
    z.OUT = args.out_dir
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()
    end = t0 + 60.0 * args.minutes
    y.set_K(25920)
    c79 = y.cert79()
    n, r, R = 80, 1.0 / 81, F(1, 81)
    lam = 50.0 * (n + 1)
    z.log("REPORT Z6 n=80 LNS from cert79 plus one runner; K=%d workers=%d minutes=%.1f seed=%d"
          % (y.K, args.workers, args.minutes, args.seed))
    z.log("CERT79 exact_cover_1/80=%s exact_cover_1/81=%s"
          % (z.verify_exact(c79, F(1, 80)), z.verify_exact(c79, R)))
    ts = time.time()
    starts = best_start(c79, r, lam, START_SPEEDS, y.K // 324)
    z.log("STARTS sec=%.0f %s" % (time.time() - ts, " ".join(
        "%d@%d/%d:%d/%.3g" % (v, j, y.K, nc, me) for _, v, j, nc, me in starts)))
    summary = {"starts": [[v, j, nc, me] for _, v, j, nc, me in starts]}
    overall = None
    picks = starts[:max(1, args.starts)]
    for idx, (_, v, j, _, _) in enumerate(picks):
        per = (end - 30 - time.time()) / (len(picks) - idx)
        if per < 60:
            break
        start = list(c79) + [(v, j)]
        try:
            st = z.lns_w(start, r, R, per, args.seed + idx, args.workers, vmax=330,
                         save_name="best80_add%d.json" % v)
        except Exception:
            z.log(z.tb_line("ERRA%d" % idx))
            continue
        z.log(z.lns_line("A%d" % idx, "add=%d" % v, st))
        if st["found"] is not None:
            z.found_out(80, R, st["found"], "long run Z6, cert79 plus speed %d" % v, summary)
            overall = st
            break
        if overall is None or st["best"][0] < overall["best"][0]:
            overall = st
    if overall is not None:
        bb = overall["best"]
        z.log("BEST80 comps=%d meas=%.3g K=%d %s" % (bb[2], bb[3], y.K, y.fmt_runners(bb[1])))
        summary["best80"] = "%d/%.3g" % (bb[2], bb[3])
        summary["proven80"] = overall["proven"]
        summary.setdefault("found80", overall["found"] is not None)
    z.save("summary_z6.json", summary)
    z.log("STATUS Z6 " + " ".join("%s=%s" % (k, v) for k, v in summary.items() if k != "starts")
          + " elapsed=%.0f" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
