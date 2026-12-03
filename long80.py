# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""long80: the long run of route 21 (PREREG_rules_az.md): strengthen MV2's 79-runner shifted
Lonely Runner cover, then try to grow it to an 80-runner cover (n = 80 is open). Standard library
only; builds on grow80.py v1, anneal58.py v3, pair58.py v1 and verify_cover.py, all fetched from
MV2's public repository at a pinned commit by fetch_long80.py.

Phases.
  B  (main process) chain-polish cover_n079.json with its own speeds (B1), then the single-runner
     ratchet (B2) and ratchet2 with pair moves (B3), speeds up to 316. Every stage with a positive
     margin gets an exact bound: shifts rounded to denominator 10^8 and checked with verify_cover at
     radius 1/(80 + e). B1's result (same speeds as the published cover) is written to
     base79_polished.json, a stronger result to base79_best.json.
  G  at R = 1/81 the base leaves gaps; every unused speed up to 320 is scored by grow80.add_scores
     (the exact maximum gap measure it can cover). The best k are shared out among the workers;
     each adds its speeds one at a time (grow80.grow_one: chain polish and ratchet).
  H  each worker runs pair58.ratchet2 on its best two candidates.
  I  iterated local search until the deadline: perturb 1-3 runners (often critical ones; new shift,
     sometimes a new speed), chain polish, ratchet2; accept improvements and, with probability 1/4,
     small losses; go back to the best after 10 tries without a new best.
None of B, G and H raise gamma, so the best 80-runner margin E80 = 1/gamma - 81 is never below the
base margin minus 1. Any positive float margin is checked exactly (grow80.exact_cover, which uses
verify_cover) and only then written as found80_*.json.
"""
import argparse
import json
import multiprocessing as mp
import os
import random
import sys
import time
import traceback
from fractions import Fraction as F

VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import anneal58 as A  # noqa: E402  (v3)
import pair58 as P  # noqa: E402  (v1)
import grow80 as G  # noqa: E402  (v1)
import verify_cover  # noqa: E402

VMAX79 = 316
VMAX80 = 320


def lower_priority():
    """Lowest CPU priority for this process (children inherit it)."""
    try:
        if os.name == "nt":
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000)  # BELOW_NORMAL_PRIORITY_CLASS
        else:
            os.nice(19)
    except Exception:  # priority is a courtesy, never a reason to stop
        pass


def log(path, rec):
    rec = dict(rec)
    rec["t"] = round(time.time(), 1)
    line = json.dumps(rec, sort_keys=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line, flush=True)


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def m_of(g, n):
    """Margin of an n-runner configuration with gamma g: 1/g - (n + 1)."""
    return 1.0 / g - (n + 1)


def strong_cert(v, s, m_float, label):
    """Exact bound for a cover: shifts rounded to denominator 10^8 (anneal58.exact_margin), then the
    arcs of radius 1/(n + 1 + e) re-checked with verify_cover.check_certificate. Returns the
    certificate dict, or None when m_float <= 0 or no candidate bound holds exactly."""
    n = len(v)
    if m_float <= 0 or len(set(v)) != n:
        return None
    e, sf = A.exact_margin(v, s, m_float)
    if e is None:
        return None
    ee = F(int(round(e * 10 ** 6)), 10 ** 6)
    R = 1 / (n + 1 + ee)
    cert = {"n": n, "R": str(R), "R_plain": "1/%d" % (n + 1), "exact_margin": "%.3f" % e,
            "runners": [[int(a), str(b)] for a, b in zip(v, sf)],
            "pairs_den_1e8": G.pairs_line(v, sf),
            "found_by": "long80 v%d %s" % (VERSION, label), "float_margin": m_float}
    facts = verify_cover.check_certificate(cert)
    if not facts["counterexample"]:
        return None
    if verify_cover.first_gap(list(v), sf, F(1, n + 1)) is not None:
        return None
    cert["facts"] = facts
    return cert


def perturb(v, s, idx, rng, vmax, p_speed=0.5):
    """Move the runners idx: each gets, with probability p_speed, an unused speed in 1..vmax and a
    random shift; otherwise its shift moves by up to half of 1/speed. Speeds stay distinct."""
    v = list(v)
    s = list(s)
    used = set(v)
    for i in idx:
        if rng.random() < p_speed:
            free = [w for w in range(1, vmax + 1) if w not in used]
            if free:
                w = rng.choice(free)
                used.discard(v[i])
                used.add(w)
                v[i] = w
                s[i] = rng.random()
                continue
        s[i] = (s[i] + rng.uniform(-0.5, 0.5) / v[i]) % 1.0
    return v, s


# ----------------------------------------------------------------------------- phase B

def base_phase(out, path, seed, base_end):
    """Returns (speeds, shifts, gamma) of the strongest 79 found (never weaker than the input)."""
    v, sf = G.load79()
    s = [float(x) for x in sf]
    g0 = A.gamma_float(v, s)
    log(path, {"phase": "B0", "m": m_of(g0, 79)})
    total = max(60.0, base_end - time.time())
    t = time.time()
    v1, s1, g1, inf1 = A.chain_polish(v, s, rounds=40, deadline=t + min(150.0, 0.1 * total))
    m1 = m_of(g1, 79)
    c1 = strong_cert(v1, s1, m1, "B1 chain polish of cover_n079.json, same speeds")
    if c1 is not None and sorted(v1) == sorted(v):
        c1["same_speeds_as"] = "cover_n079.json"
        write_json(os.path.join(out, "base79_polished.json"), c1)
    log(path, {"phase": "B1", "m": m1, "exact": c1["exact_margin"] if c1 else None,
               "rounds": inf1.get("rounds"), "stop": inf1.get("stop"),
               "sec": round(time.time() - t)})
    rest = max(30.0, base_end - time.time())
    t = time.time()
    v2, s2, g2, inf2 = A.ratchet(v1, s1, VMAX79, t + 0.35 * rest)
    log(path, {"phase": "B2", "m": m_of(g2, 79), "steps": inf2["steps"], "tries": inf2["tries"],
               "stall": inf2["stall"], "spd": inf2["speed_changes"],
               "sec": round(time.time() - t)})
    t = time.time()
    v3, s3, g3, inf3 = P.ratchet2(v2, s2, VMAX79, max(t + 20.0, base_end), pair_seconds=90.0,
                                  max_pairs=80, seed=seed)
    m3 = m_of(g3, 79)
    log(path, {"phase": "B3", "m": m3, "single": inf3["single_steps"],
               "pair": inf3["pair_steps"], "pair_calls": inf3["pair_calls"],
               "stall": inf3["stall"], "spd": inf3["speed_changes"],
               "sec": round(time.time() - t)})
    best = min(((g1, v1, s1), (g2, v2, s2), (g3, v3, s3)), key=lambda z: z[0])
    gb, vb, sb = best
    if gb < g1 * (1.0 - 1e-12):
        cb = strong_cert(vb, sb, m_of(gb, 79), "B2/B3 ratchet of the polished 79")
        if cb is not None:
            cb["speeds_changed"] = sorted(set(vb) ^ set(v))
            write_json(os.path.join(out, "base79_best.json"), cb)
        log(path, {"phase": "Bbest", "m": m_of(gb, 79),
                   "exact": cb["exact_margin"] if cb else None})
    return list(vb), list(sb), gb


# ----------------------------------------------------------------------------- workers

def check_found(v, s, g, label, job, path):
    """Exact check of a configuration with a positive float margin; writes found80 files."""
    n = len(v)
    m = m_of(g, n)
    if m <= 0:
        return None
    cert = G.exact_cover(v, s, m)
    log(path, {"phase": "X", "label": label, "m": m, "exact_cover": cert is not None})
    if cert is None:
        write_json(os.path.join(job["out"], "cand%d_w%d_%d.json" % (n, job["wid"], int(time.time()))),
                   {"n": n, "float_margin": m, "speeds": list(v), "shifts": [x % 1.0 for x in s]})
        return None
    strong = strong_cert(v, s, m, label)
    name = "found%d_w%d_%d.json" % (n, job["wid"], int(time.time()))
    write_json(os.path.join(job["out"], name), {"cert": cert, "strong": strong})
    return cert


def worker(job):
    """One worker: phases G, H and I on its share of added speeds. Never raises; errors are logged
    and returned."""
    res = {"wid": job["wid"], "error": None, "g": [], "h": [], "ils_iters": 0, "ils_accepts": 0,
           "found": False, "best_m": None}
    path = os.path.join(job["out"], "w%d.jsonl" % job["wid"])
    try:
        if job.get("nice"):
            lower_priority()
        rng = random.Random(job["seed"])
        bv, bs = list(job["v"]), list(job["s"])
        vmax = job["vmax"]
        deadline = job["deadline"]
        guard = job.get("guard", 20.0)
        n = len(bv) + 1
        g_base = A.gamma_float(bv, bs)
        res["m_base"] = m_of(g_base, n - 1)
        cands = []
        for c, w, x in job["share"]:
            if cands and time.time() > deadline - 3 * guard:
                break
            info, (v4, s4, g4) = G.grow_one(bv, bs, w, x, vmax,
                                            min(deadline, time.time() + job["add_seconds"] + 60.0),
                                            polish_rounds=6, ratchet_seconds=job["add_seconds"])
            ok = len(set(v4)) == n and max(v4) <= vmax and info["m_rat"] >= res["m_base"] - 1.0 - 1e-9
            cov = c / job["tot"] if job["tot"] > 0 else 0.0
            log(path, {"phase": "G", "wid": job["wid"], "w": w, "cov": cov, "m_add": info["m_add"],
                       "m_pol": info["m_pol"], "m_rat": info["m_rat"], "steps": info["steps"],
                       "spd": info["spd"], "ok": ok})
            res["g"].append([int(w), info["m_rat"], ok])
            cands.append((g4, int(w), v4, s4))
            if check_found(v4, s4, g4, "G w=%d" % w, job, path):
                res["found"] = True
        if not cands:
            res["error"] = "no candidates"
            return res
        cands.sort(key=lambda z: z[0])
        best_g, _, best_v, best_s = cands[0]
        for g4, w, v4, s4 in cands[:job.get("h_count", 2)]:
            if time.time() > deadline - guard:
                break
            t = time.time()
            hv, hs, hg, hinf = P.ratchet2(v4, s4, vmax, min(deadline, t + job["h_seconds"]),
                                          pair_seconds=60.0, max_pairs=60,
                                          seed=rng.randrange(10 ** 9))
            log(path, {"phase": "H", "wid": job["wid"], "w": w, "m_in": m_of(g4, n),
                       "m": m_of(hg, n), "single": hinf["single_steps"],
                       "pair": hinf["pair_steps"], "stall": hinf["stall"],
                       "sec": round(time.time() - t)})
            res["h"].append([w, m_of(hg, n)])
            if hg < best_g:
                best_g, best_v, best_s = hg, hv, hs
            if check_found(hv, hs, hg, "H w=%d" % w, job, path):
                res["found"] = True
        cur_g, cur_v, cur_s = best_g, best_v, best_s
        since = 0
        while time.time() < deadline - guard:
            res["ils_iters"] += 1
            try:
                crit, _ = P.critical_runners(cur_v, cur_s, cur_g * (1.0 - 1e-4))
            except Exception:
                crit = []
            k = rng.choice((1, 1, 2, 2, 3))
            pool = crit if (len(crit) >= k and rng.random() < 0.7) else list(range(n))
            idx = rng.sample(pool, k)
            kv, ks = perturb(cur_v, cur_s, idx, rng, vmax)
            m_kick = m_of(A.gamma_float(kv, ks), n)
            pv, ps, pg, _ = A.chain_polish(kv, ks, rounds=4,
                                           deadline=min(deadline, time.time() + 30.0))
            rv, rs, rg, rinf = P.ratchet2(pv, ps, vmax, min(deadline, time.time() + job["ils_seconds"]),
                                          pair_seconds=30.0, max_pairs=40,
                                          seed=rng.randrange(10 ** 9))
            ok = len(set(rv)) == n and max(rv) <= vmax
            m_new = m_of(rg, n)
            cur_m = m_of(cur_g, n)
            acc = ok and (rg < cur_g * (1.0 - 1e-12) or
                          (m_new > cur_m - 0.01 and rng.random() < 0.25))
            new_best = ok and rg < best_g * (1.0 - 1e-12)
            log(path, {"phase": "I", "wid": job["wid"], "it": res["ils_iters"], "k": k,
                       "crit": len(crit), "m_kick": m_kick, "m": m_new, "cur": cur_m,
                       "best": m_of(min(best_g, rg) if new_best else best_g, n),
                       "single": rinf["single_steps"], "pair": rinf["pair_steps"], "acc": acc})
            if acc:
                cur_g, cur_v, cur_s = rg, rv, rs
                res["ils_accepts"] += 1
            if new_best:
                best_g, best_v, best_s = rg, rv, rs
                since = 0
                write_json(os.path.join(job["out"], "best%d_w%d.json" % (n, job["wid"])),
                           {"n": n, "float_margin": m_of(best_g, n), "speeds": list(best_v),
                            "shifts": [x % 1.0 for x in best_s]})
                if check_found(rv, rs, rg, "I it=%d" % res["ils_iters"], job, path):
                    res["found"] = True
            else:
                since += 1
                if since >= 10:
                    cur_g, cur_v, cur_s = best_g, best_v, best_s
                    since = 0
        res["best_m"] = m_of(best_g, n)
        res["best_v"] = list(best_v)
        res["best_s"] = [x % 1.0 for x in best_s]
        write_json(os.path.join(job["out"], "best%d_w%d.json" % (n, job["wid"])),
                   {"n": n, "float_margin": res["best_m"], "speeds": res["best_v"],
                    "shifts": res["best_s"]})
    except Exception:
        res["error"] = traceback.format_exc()[-1500:]
        try:
            log(path, {"phase": "ERROR", "wid": job["wid"], "error": res["error"]})
        except Exception:
            pass
    return res


# ----------------------------------------------------------------------------- driver

def run(a):
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    if a.nice:
        lower_priority()
    path = os.path.join(a.out, "long80.jsonl")
    log(path, {"phase": "start", "version": VERSION, "anneal58": A.VERSION, "pair58": P.VERSION,
               "grow80": G.VERSION, "args": vars(a), "python": sys.version.split()[0]})
    end = t0 + a.minutes * 60.0
    bv, bs, bg = base_phase(a.out, path, a.seed, t0 + a.base_minutes * 60.0)
    m79 = m_of(bg, 79)
    R81 = 1.0 / 81
    gaps = A.float_gaps(bv, bs, R81)
    tot = G.gap_measure(gaps)
    scores = G.add_scores(bv, bs, R81, VMAX80, gaps)
    top = scores[:a.k]
    log(path, {"phase": "G0", "m79": m79, "gaps": len(gaps), "tot": tot,
               "max": max([g1 - g0 for g0, g1 in gaps] or [0.0]), "scored": len(scores),
               "top": [[w, (c / tot) if tot > 0 else 0.0] for c, w, _ in top[:16]]})
    W = max(1, min(a.workers, len(top)))
    jobs = [{"wid": i, "v": list(bv), "s": list(bs), "share": [list(z) for z in top[i::W]],
             "seed": a.seed * 1000 + i, "deadline": end, "out": a.out, "tot": tot,
             "vmax": VMAX80, "add_seconds": a.add_seconds, "h_count": 2,
             "h_seconds": a.h_seconds, "ils_seconds": a.ils_seconds, "nice": a.nice}
            for i in range(W)]
    if W == 1:
        res = [worker(jobs[0])]
    else:
        with mp.get_context().Pool(W) as pool:
            res = pool.map(worker, jobs)
    bests = [r for r in res if r.get("best_m") is not None]
    top_r = max(bests, key=lambda r: r["best_m"]) if bests else None
    summary = {"version": VERSION, "m79_base": m79, "gaps81": len(gaps), "tot81": tot,
               "workers": [{k: r.get(k) for k in ("wid", "error", "g", "h", "ils_iters",
                                                   "ils_accepts", "found", "best_m", "m_base")}
                           for r in res],
               "best_m80": top_r["best_m"] if top_r else None,
               "found80": any(r.get("found") for r in res),
               "minutes": round((time.time() - t0) / 60.0, 1)}
    write_json(os.path.join(a.out, "summary_long80.json"), summary)
    print("STATUS long80 v%d | m79 base %.6f | gaps81 %d tot %.3e | best E80 %s | FOUND80=%s | "
          "errors %d | %.1f min" % (VERSION, m79, len(gaps), tot,
                                    ("%.4f" % summary["best_m80"]) if top_r else "-",
                                    "YES" if summary["found80"] else "NO",
                                    sum(1 for r in res if r.get("error")), summary["minutes"]),
          flush=True)
    return summary


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="out")
    ap.add_argument("--minutes", type=float, default=205.0)
    ap.add_argument("--base-minutes", type=float, default=40.0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--k", type=int, default=32)
    ap.add_argument("--seed", type=int, default=80)
    ap.add_argument("--add-seconds", type=float, default=40.0)
    ap.add_argument("--h-seconds", type=float, default=600.0)
    ap.add_argument("--ils-seconds", type=float, default=120.0)
    ap.add_argument("--nice", action="store_true")
    run(ap.parse_args(argv[1:]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
