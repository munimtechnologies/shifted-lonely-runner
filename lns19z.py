# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Route 19z, long run Z1 (pre-registered in PREREG_rules_ao.md).

Same exact CP-SAT neighbourhood search as probe_y4_lib.py (PREREG_rules_an.md), run as a long
compete job instead of a 440 s gate probe, with one new move: a WILDCARD slot. In a wildcard
neighbourhood one of the free runners may also change its SPEED to any speed in a candidate list
(its own speed plus unused speeds); CP-SAT chooses the speed and the shift together (Booleans
y_s, exactly one true; a coverage literal for speed s implies y_s). That is a real "delete one
runner, add another" move, which the fixed-speed search cannot make.

Phases (each in try/except, every line flushed, state saved to the output folder as it goes):
  S1  oracle sanity at radius 1/80 (cover by construction, fixed speeds)
  S3  wildcard oracle sanity at radius 1/80 (speed 9 replaced by 7 with a random shift; the
      wildcard slot may pick 9 again, so a cover exists by construction)
  S2  blind LNS sanity from the perturbed 79-runner configuration of probes Y1/Y2/Y4
  N78 LNS toward n = 78 at radius 1/79 from the best single deletions of the 79-runner certificate
  N62 LNS toward n = 62 at radius 1/63 from Callens's n = 63 certificate (Zenodo 24051700)
A FOUND configuration is re-checked by an independent exact sweep before it is written.
"""
import argparse
import json
import os
import random
import sys
import time
import traceback
from fractions import Fraction as F

import probe_y4_lib as y

OUT = None


def log(line):
    print(line, flush=True)
    if OUT:
        with open(os.path.join(OUT, "log.txt"), "a") as fh:
            fh.write(line + "\n")


def save(name, obj):
    if not OUT:
        return
    p = os.path.join(OUT, name)
    with open(p + ".tmp", "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(p + ".tmp", p)


def tb_line(tag):
    tb = traceback.format_exc().strip().splitlines()
    return tag + " " + " | ".join(tb[-5:])


# ---------------------------------------------------------------- exact helpers

def as_fracs(rs):
    return [(int(v), F(int(j) % y.K, y.K)) for v, j in rs]


def verify_exact(rs, R):
    """Independent check: distinct positive speeds and the open arcs cover the circle exactly."""
    vs = [int(v) for v, _ in rs]
    if len(set(vs)) != len(vs) or min(vs) <= 0:
        return False
    return y.exact_gap_fr(as_fracs(rs), F(R)) is None


def cover_json(rs, R, how):
    fr = sorted(as_fracs(rs))
    return {"n": len(fr), "R": str(F(R)), "K": y.K, "how_found": how,
            "runners": [[v, str(s)] for v, s in fr],
            "check": "python verify_cover.py <this file> (standard library only)",
            "by": "MV2, Munim, Inc., mv2@munimtech.com. Made with AI agents working in MV2's name; "
                  "no human expert has checked it yet.",
            "license": "CC BY 4.0"}


def candidates(rs, wild, vmax, rng, cap):
    """Speeds the wildcard slot may take: its own speed first, then up to cap-1 random speeds in
    1..vmax that no other runner uses."""
    used = set(int(v) for i, (v, _) in enumerate(rs) if i != wild)
    own = int(rs[wild][0])
    pool = [s for s in range(1, int(vmax) + 1) if s not in used and s != own]
    rng.shuffle(pool)
    return [own] + sorted(pool[:max(0, cap - 1)])


# ---------------------------------------------------------------- CP-SAT with a wildcard slot

def solve_wild(rs, free, wild, cands, pts, r, R, time_limit, workers, seed):
    """Like probe_y4_lib.solve_points; if wild is not None, runner `wild` (in free) may take any
    speed in cands. Returns (status name, new runners or None, objective, n_lits)."""
    from ortools.sat.python import cp_model
    Dom = getattr(cp_model, "Domain", None)
    if Dom is None:
        from ortools.util.python.sorted_interval_list import Domain as Dom
    m_ = y._m
    from_iv = m_(Dom, "from_intervals", "FromIntervals")
    md = cp_model.CpModel()
    nb = m_(md, "new_bool_var", "NewBoolVar")
    ni = m_(md, "new_int_var", "NewIntVar")
    bor = m_(md, "add_bool_or", "AddBoolOr")
    ind = m_(md, "add_linear_expression_in_domain", "AddLinearExpressionInDomain")
    hint = m_(md, "add_hint", "AddHint")
    imp = m_(md, "add_implication", "AddImplication")
    exone = m_(md, "add_exactly_one", "AddExactlyOne")
    K = y.K
    J = {}
    for q in free:
        J[q] = ni(0, K - 1, "j%d" % q)
        hint(J[q], int(rs[q][1]) % K)
    Y = {}
    if wild is not None:
        for s in cands:
            Y[s] = nb("y%d" % s)
            hint(Y[s], 1 if s == int(rs[wild][0]) else 0)
        exone(list(Y.values()))
    lit = {}
    us = []
    for p, (t, tf) in enumerate(pts):
        ors = []
        for q in free:
            speeds = cands if q == wild else [int(rs[q][0])]
            for v in speeds:
                lo, hi = y.cover_range(v, t, tf, r, R)
                iv = tuple(y.cyc(lo, hi))
                if not iv:
                    continue
                key = (q, v, iv)
                bv = lit.get(key)
                if bv is None:
                    bv = nb("c%d" % len(lit))
                    c = ind(J[q], from_iv([list(x) for x in iv]))
                    m_(c, "only_enforce_if", "OnlyEnforceIf")(bv)
                    if q == wild:
                        imp(bv, Y[v])
                    lit[key] = bv
                ors.append(bv)
        u = nb("u%d" % p)
        us.append(u)
        bor(ors + [u])
    if us:
        m_(md, "minimize", "Minimize")(sum(us))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(max(time_limit, 0.5))
    try:
        solver.parameters.num_workers = int(workers)
    except (AttributeError, ValueError):
        solver.parameters.num_search_workers = int(workers)
    try:
        solver.parameters.random_seed = int(seed) % 1000003
    except Exception:
        pass
    st = m_(solver, "solve", "Solve")(md)
    name = m_(solver, "status_name", "StatusName")(st)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return name, None, None, len(lit)
    val = m_(solver, "value", "Value")
    new = [tuple(x) for x in rs]
    for q in free:
        v = int(rs[q][0])
        if q == wild:
            on = [s for s in cands if int(val(Y[s])) == 1]
            v = on[0]
        new[q] = (v, int(val(J[q])))
    obj = int(round(m_(solver, "objective_value", "ObjectiveValue"))) if us else 0
    return name, new, obj, len(lit)


def step_w(rs, free, wild, cands, r, R, deadline, workers, seed, tl=10.0, max_pts=1500,
           max_it=8, max_exact=4):
    """One neighbourhood with point CEGAR (as probe_y4_lib.step, plus the wildcard slot)."""
    fs = set(free)
    fixed = [rs[q] for q in range(len(rs)) if q not in fs]
    speeds = [int(rs[q][0]) for q in free] + (list(cands) if wild is not None else [])
    pts, ncomp, umeas = y.sample_points(fixed, speeds, r, max_pts)
    out = {"kind": "NONE", "rs": None, "obj": None, "it": 0, "pts0": len(pts), "U": umeas,
           "exact": 0, "lits": 0}
    extra = []
    for it in range(max_it):
        left = deadline - time.time()
        if left < 1.0:
            break
        out["it"] = it + 1
        name, new, obj, nl = solve_wild(rs, free, wild, cands, pts + extra, r, R, min(tl, left),
                                        workers, seed + it)
        out["lits"] = nl
        if new is None:
            out["kind"] = "NONE:" + name
            return out
        out["rs"] = new
        out["obj"] = obj
        if obj > 0:
            out["kind"] = "PROVEN" if name == "OPTIMAL" else "BEST"
            return out
        a, b = y.gap_list(new, r)
        realm = (b - a) > y.REAL
        if realm.any():
            mids = (0.5 * (a[realm] + b[realm])).tolist()[:300]
            extra += [(t, F(t)) for t in mids]
            out["kind"] = "ZERO"
            continue
        if out["exact"] >= max_exact:
            out["kind"] = "ZERO"
            return out
        out["exact"] += 1
        g = y.exact_first_gap(new, R)
        if g is None:
            out["kind"] = "FOUND"
            return out
        if any(y.covers_exact(v, j, g, R) for v, j in fixed):
            out["kind"] = "ZERO"
            return out
        extra.append((float(g), g))
        out["kind"] = "ZERO"
    return out


def lns_w(start, r, R, budget, seed, workers, ks=(10, 13, 16, 20), tl=10.0, p_wild=0.3,
          cand_cap=40, vmax=None, max_pts=1500, save_name=None):
    rng = random.Random(seed)
    t0 = time.time()
    deadline = t0 + budget
    cur = [tuple(x) for x in start]
    n = len(cur)
    if vmax is None:
        vmax = max(int(v) for v, _ in cur) + 10
    lam = 50.0 * (n + 1)
    a, b = y.gap_list(cur, r)
    cost = y.cost_of(a, b, lam)
    st = {"start": (len(a), float((b - a).sum())), "nb": 0, "proven": 0, "proven_w": 0,
          "best_nb": 0, "zero": 0, "acc": 0, "imp": 0, "exact": 0, "found": None, "none": 0,
          "maxk": 0, "maxpts": 0, "wild": 0, "wild_acc": 0, "swaps": 0}
    best = (cost, cur, len(a), float((b - a).sum()))
    last_save = time.time()
    while time.time() < deadline - 2.0:
        priv = y.private_meas(cur, r)
        k = rng.choice(ks)
        free = y.choose_free(cur, r, a, b, k, rng, priv)
        wild = None
        cands = None
        if p_wild > 0 and rng.random() < p_wild:
            wild = rng.choice(free)
            cands = candidates(cur, wild, vmax, rng, cand_cap)
            st["wild"] += 1
        res = step_w(cur, free, wild, cands, r, R, deadline - 1.0, workers,
                     rng.randrange(1 << 20), tl=tl, max_pts=max_pts)
        st["nb"] += 1
        st["exact"] += res["exact"]
        st["maxk"] = max(st["maxk"], len(free))
        st["maxpts"] = max(st["maxpts"], res["pts0"])
        if res["kind"] == "FOUND" and verify_exact(res["rs"], R):
            st["found"] = res["rs"]
            best = (0.0, res["rs"], 0, 0.0)
            break
        if res["kind"] == "PROVEN":
            st["proven"] += 1
            if wild is not None:
                st["proven_w"] += 1
        elif res["kind"] == "BEST":
            st["best_nb"] += 1
        elif res["kind"] in ("ZERO", "FOUND"):
            st["zero"] += 1
        else:
            st["none"] += 1
        new = res["rs"]
        if new is not None:
            a2, b2 = y.gap_list(new, r)
            c2 = y.cost_of(a2, b2, lam)
            if c2 <= cost + 1e-12:
                if c2 < cost - 1e-12:
                    st["imp"] += 1
                st["acc"] += 1
                if wild is not None:
                    st["wild_acc"] += 1
                    if int(new[wild][0]) != int(cur[wild][0]):
                        st["swaps"] += 1
                cur, a, b, cost = new, a2, b2, c2
                if c2 < best[0]:
                    best = (c2, cur, len(a2), float((b2 - a2).sum()))
            if len(a) == 0 or y.real_count(a, b) == 0:
                st["exact"] += 1
                if verify_exact(cur, R):
                    st["found"] = cur
                    best = (0.0, cur, 0, 0.0)
                    break
        if save_name and time.time() - last_save > 120:
            last_save = time.time()
            save(save_name, {"n": n, "R": str(F(R)), "K": y.K, "comps": best[2], "meas": best[3],
                             "runners": [[int(v), int(j)] for v, j in sorted(best[1])],
                             "stats": {k2: v2 for k2, v2 in st.items() if k2 not in ("found",)}})
    st["best"] = best
    st["sec"] = time.time() - t0
    if save_name:
        save(save_name, {"n": n, "R": str(F(R)), "K": y.K, "comps": best[2], "meas": best[3],
                         "runners": [[int(v), int(j)] for v, j in sorted(best[1])],
                         "stats": {k2: v2 for k2, v2 in st.items() if k2 not in ("found", "best")}})
    return st


def lns_line(tag, name, st):
    b = st["best"]
    return ("%s %s start=%d/%.3g best=%d/%.3g nb=%d proven=%d provenW=%d bestnb=%d zero=%d none=%d "
            "acc=%d imp=%d wild=%d wildacc=%d swaps=%d exact=%d maxk=%d maxpts=%d sec=%.0f found=%s"
            % (tag, name, st["start"][0], st["start"][1], b[2], b[3], st["nb"], st["proven"],
               st["proven_w"], st["best_nb"], st["zero"], st["none"], st["acc"], st["imp"],
               st["wild"], st["wild_acc"], st["swaps"], st["exact"], st["maxk"], st["maxpts"],
               st["sec"], st["found"] is not None))


# ---------------------------------------------------------------- phases

def perturbed_wild():
    """The 79-runner certificate with speed 9 replaced by speed 7 at a random shift."""
    c79 = y.cert79()
    q0 = [i for i, (v, _) in enumerate(c79) if v == 9][0]
    rng = random.Random(97)
    pert = list(c79)
    pert[q0] = (7, rng.randrange(y.K))
    return pert, q0


def found_out(n, R, rs, how, summary):
    ok = verify_exact(rs, R)
    log("FOUND%d R=%s K=%d verified=%s %s" % (n, F(R), y.K, ok, y.fmt_runners(rs)))
    if ok:
        save("found_n%03d.json" % n, cover_json(rs, R, how))
    summary["found%d" % n] = ok


def main(argv=None):
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--minutes", type=float, default=170.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=61)
    args = ap.parse_args(argv)
    OUT = args.out_dir
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    end = t0 + 60.0 * args.minutes
    W = args.workers
    summary = {}
    try:
        import ortools
        ver = getattr(ortools, "__version__", "?")
    except Exception:
        ver = "missing"
    log("REPORT Z1 route 19z long run; ortools=%s numpy=%s cpu=%s workers=%d minutes=%.0f"
        % (ver, getattr(y.np, "__version__", "missing"), os.cpu_count(), W, args.minutes))
    y.set_K(25920)
    c79 = y.cert79()
    log("CERT79 exact_cover_1/80=%s" % verify_exact(c79, F(1, 80)))
    # S1: oracle sanity (fixed speeds)
    try:
        pert, moved = y.perturbed79()
        priv = y.private_meas(pert, 1.0 / 80)
        free = list(moved)
        for q in y.np.argsort(priv, kind="stable").tolist():
            if len(free) >= 8:
                break
            if q not in free:
                free.append(q)
        ts = time.time()
        res = step_w(pert, free, None, None, 1.0 / 80, F(1, 80), time.time() + 120, W, args.seed,
                     tl=30.0, max_it=12, max_exact=6)
        ok = res["kind"] == "FOUND" and verify_exact(res["rs"], F(1, 80))
        log("S1 free=%s kind=%s verified=%s it=%d pts0=%d obj=%s exact=%d lits=%d sec=%.0f" % (
            ",".join(str(pert[q][0]) for q in free), res["kind"], ok, res["it"], res["pts0"],
            res["obj"], res["exact"], res["lits"], time.time() - ts))
        summary["S1"] = ok
    except Exception:
        log(tb_line("ERRS1"))
        summary["S1"] = "ERROR"
    # S3: wildcard oracle sanity
    try:
        pertw, q0 = perturbed_wild()
        priv = y.private_meas(pertw, 1.0 / 80)
        free = [q0]
        for q in y.np.argsort(priv, kind="stable").tolist():
            if len(free) >= 6:
                break
            if q not in free:
                free.append(q)
        rng = random.Random(5)
        cands = candidates(pertw, q0, 170, rng, 30)
        if 9 not in cands:
            cands.append(9)
        ts = time.time()
        res = step_w(pertw, free, q0, cands, 1.0 / 80, F(1, 80), time.time() + 150, W, args.seed + 1,
                     tl=30.0, max_it=12, max_exact=6)
        ok = res["kind"] == "FOUND" and verify_exact(res["rs"], F(1, 80))
        sp = res["rs"][q0][0] if res["rs"] else None
        log("S3 free=%s ncand=%d kind=%s verified=%s wild_speed=%s it=%d pts0=%d obj=%s lits=%d sec=%.0f"
            % (",".join(str(pertw[q][0]) for q in free), len(cands), res["kind"], ok, sp, res["it"],
               res["pts0"], res["obj"], res["lits"], time.time() - ts))
        summary["S3"] = ok
    except Exception:
        log(tb_line("ERRS3"))
        summary["S3"] = "ERROR"
    # S2: blind sanity, same loop and settings as the main phase
    try:
        pert, moved = y.perturbed79()
        st = lns_w(pert, 1.0 / 80, F(1, 80), 600.0, args.seed + 2, W, vmax=170)
        log(lns_line("S2", "pert79", st))
        summary["S2"] = st["found"] is not None
    except Exception:
        log(tb_line("ERRS2"))
        summary["S2"] = "ERROR"
    save("summary_z1.json", summary)
    # N78
    have63 = None
    try:
        raw, nbytes, member = y.fetch_callens()
        have63 = raw
        log("NET ok tar=%d bytes=%d" % (nbytes, len(raw)))
    except Exception as e:
        log("NET fail %s: %s" % (type(e).__name__, str(e)[:160]))
    share78 = 0.62 if have63 is not None else 0.97
    try:
        y.set_K(25920)
        n, r, R = 78, 1.0 / 79, F(1, 79)
        ranks = y.deletion_ranks(c79, r, 50.0 * (n + 1))
        log("DEL " + " ".join("%d:%d/%.2g" % (x[3], x[1], x[2]) for x in ranks[:8]))
        dels = [x[3] for x in ranks[:6]]
        phase_end = time.time() + share78 * (end - time.time())
        overall = None
        for idx, d in enumerate(dels):
            per = (phase_end - time.time()) / (len(dels) - idx)
            if per < 60:
                break
            start = [x for x in c79 if x[0] != d]
            try:
                st = lns_w(start, r, R, per, args.seed + 10 + idx, W, vmax=170,
                           save_name="best78_del%d.json" % d)
            except Exception:
                log(tb_line("ERRL%d" % idx))
                continue
            log(lns_line("L%d" % idx, "del=%d" % d, st))
            if st["found"] is not None:
                found_out(78, R, st["found"], "route 19z long run Z1, deletion of speed %d" % d, summary)
                overall = st
                break
            if overall is None or st["best"][0] < overall["best"][0]:
                overall = st
        if overall is not None:
            bb = overall["best"]
            log("BEST78 comps=%d meas=%.3g K=%d %s" % (bb[2], bb[3], y.K, y.fmt_runners(bb[1])))
            summary["best78"] = "%d/%.3g" % (bb[2], bb[3])
            summary["proven78"] = overall["proven"]
            summary.setdefault("found78", overall["found"] is not None)
    except Exception:
        log(tb_line("ERRN78"))
    save("summary_z1.json", summary)
    # N62 from Callens's n = 63
    if have63 is not None:
        try:
            import hashlib
            sha_ok = hashlib.sha256(have63).hexdigest() == y.CALLENS_SHA256
            obj = json.loads(have63.decode("utf-8"))
            rs, desc = y.parse_cert(obj)
            Kc = y.grid_for([s for _, s in rs])
            y.set_K(Kc)
            c63 = [(v, int((F(s) % 1) * Kc)) for v, s in rs]
            n0 = len(c63)
            ex = verify_exact(c63, F(1, n0 + 1))
            log("CERT63 %s sha_ok=%s maxv=%d K=%d exact_cover=%s" % (desc, sha_ok, max(v for v, _ in c63), Kc, ex))
            summary["cert63"] = ex
            if ex:
                n, r, R = n0 - 1, 1.0 / n0, F(1, n0)
                ranks = y.deletion_ranks(c63, r, 50.0 * (n + 1))
                log("DEL63 " + " ".join("%d:%d/%.2g" % (x[3], x[1], x[2]) for x in ranks[:8]))
                dels = [x[3] for x in ranks[:3]]
                overall = None
                vm = max(v for v, _ in c63) + 10
                for idx, d in enumerate(dels):
                    per = (end - 30 - time.time()) / (len(dels) - idx)
                    if per < 60:
                        break
                    start = [x for x in c63 if x[0] != d]
                    try:
                        st = lns_w(start, r, R, per, args.seed + 30 + idx, W, vmax=vm,
                                   save_name="best%d_del%d.json" % (n, d))
                    except Exception:
                        log(tb_line("ERRC%d" % idx))
                        continue
                    log(lns_line("C%d" % idx, "del=%d" % d, st))
                    if st["found"] is not None:
                        found_out(n, R, st["found"], "route 19z long run Z1 from Callens n = 63, deletion of speed %d" % d, summary)
                        overall = st
                        break
                    if overall is None or st["best"][0] < overall["best"][0]:
                        overall = st
                if overall is not None:
                    bb = overall["best"]
                    log("BEST%d comps=%d meas=%.3g K=%d %s" % (n, bb[2], bb[3], y.K, y.fmt_runners(bb[1])))
                    summary["best%d" % n] = "%d/%.3g" % (bb[2], bb[3])
                    summary["proven%d" % n] = overall["proven"]
        except Exception:
            log(tb_line("ERRN62"))
    save("summary_z1.json", summary)
    log("STATUS Z1 " + " ".join("%s=%s" % (k, v) for k, v in summary.items())
        + " elapsed=%.0f" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
