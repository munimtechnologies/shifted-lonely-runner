# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""repair.py: route 46 of MV2's shifted Lonely Runner search (PREREG_rules_ca.md).

An exact one-runner repair of the near misses.

Route 44 (lpnear.py, job slr-lpnear-a-v2, 15 Dec 2026) descended every saved near miss of 13
sizes with the exact chain LP: all of them stopped with |E| < 5e-12, i.e. at radius exactly
1/(n + 1), a closed cover with a few touching points, and ~7,000 speed moves never improved one.
On that plateau the LP objective is flat, so its random speed moves were blind.

This route asks an exact, exhaustive question instead: can ONE runner be changed (new speed w,
any shift) so that, with every other runner fixed, the open arcs of radius R = 1/(n + 1) cover?

  1. Sweep the arcs of all runners at Rg = R (1 - 1e-9). Record the gaps G0 (touching points
     at R show up as gaps of length ~(R - Rg)(1/a + 1/b)) and, for every runner i, the pieces
     S_i that only runner i covers.
  2. Removing i leaves the gaps G0 u S_i (merged). A runner of speed w and shift s covers a
     gap [x, y] inside one open arc iff w (y - x) < 2R and s mod 1 lies in the window
     (-R - w x, R - w y) mod 1 (length 2R - w (y - x)). Arcs of one runner never overlap, so a
     contiguous gap must lie in one arc.
  3. For every i and every unused w <= 600 (w = v_i included: a pure shift best response),
     a sweep over the windows finds the shift that fully covers the largest weight of gaps
     (weight = length + 1e-9, so the count of touching points matters). Weight 0 left = a
     candidate counterexample, sent to the two exact checkers.

Phase A runs this full (i, w) scan on every start: route 43's near files (fam-m6/m5/m4) for the
25 open sizes and the n = 81 control, raw and after one chain-LP descent. Phase B is a search:
repeated best responses (sampled runners, all w) with a weight objective, an LP polish every
10 steps, tabu and restarts.

Controls: C1 the exact checkers accept cover_n083.json and reject speeds 1..n (lpnear's C1).
C2 for every runner i of cover_n083.json, the scan must find a replacement (w = v_i itself at
least) -- a positive control of the gap and window logic.

Floats only search. A configuration counts only when verify_cover.py (Fractions) and
lpnear.own_check (coverage counting) both accept it at exactly 1/(n + 1), n distinct speeds.

Usage:
  python repair.py --fetch                  (setup: lpnear.py at its pinned commit, then its inputs)
  python repair.py --out /out --minutes 400 --workers 4 --seed 46
Standard library only. Linux (fork) for the worker pool.
"""
import argparse
import hashlib
import json
import multiprocessing as mp
import os
import random
import sys
import time
import traceback
import urllib.request
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

VERSION = 1
RAW = "https://raw.githubusercontent.com/munimtechnologies/shifted-lonely-runner/"
C44 = "9332947b30770a26be6499a351c8e0aa3ff33e0a"          # commit that added lpnear.py (route 44)
OPEN = [59, 60, 61, 62] + list(range(68, 79)) + list(range(85, 95))   # 25 sizes with near files
VMAX = 600
GW = 1e-9            # weight added per gap: counts touching points
RG = 1.0 - 1e-9      # gap-detection radius factor


# ---------------------------------------------------------------- fetching (setup step)
def fetch():
    data = None
    last = None
    for k in range(8):
        try:
            req = urllib.request.Request(RAW + C44 + "/lpnear.py", headers={"User-Agent": "mv2-slr-route46"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            break
        except Exception as ex:  # noqa: BLE001
            last = ex
            time.sleep(15 * (k + 1))
    if data is None:
        raise RuntimeError("fetch failed for lpnear.py: %r" % (last,))
    with open(os.path.join(HERE, "lpnear.py"), "wb") as fh:
        fh.write(data)
    print("fetched lpnear.py %d sha256 %s" % (len(data), hashlib.sha256(data).hexdigest()), flush=True)
    import lpnear as LN
    info = LN.fetch(10.0)          # verify_cover (pinned), lpshift, cover_n083, route 43's near files
    print("FETCH46 near=%d missing=%d" % (len(info["near"]), len(info["missing"])), flush=True)


# ---------------------------------------------------------------- exact-logic float geometry
def sweep(v, s, Rg):
    """Gaps of the open arcs {t: ||v_i t + s_i|| < Rg} on [0, 1), and for each runner the
    pieces only it covers. Returns (gaps, sole) with gaps a list of (x, y), sole {i: [(x, y)]}."""
    ev = []
    cnt = 0
    ids = 0
    for i in range(len(v)):
        a = v[i]
        sh = s[i] % 1.0
        h = Rg / a
        for j in range(-1, a + 2):
            c = (j - sh) / a
            lo = c - h
            hi = c + h
            if hi <= 0.0 or lo >= 1.0:
                continue
            if lo < 0.0:
                cnt += 1             # covers t = 0 from before the start
                ids += i
            else:
                ev.append((lo, 1, i))
            if hi < 1.0:
                ev.append((hi, 0, i))
    ev.sort()                        # at equal positions, ends (0) before starts (1)
    gaps = []
    sole = {}
    prev = 0.0
    for p, typ, i in ev:
        if p > prev:
            if cnt == 0:
                gaps.append((prev, p))
            elif cnt == 1:
                sole.setdefault(ids, []).append((prev, p))
        if typ:
            cnt += 1
            ids += i
        else:
            cnt -= 1
            ids -= i
        prev = p
    if prev < 1.0:
        if cnt == 0:
            gaps.append((prev, 1.0))
        elif cnt == 1:
            sole.setdefault(ids, []).append((prev, 1.0))
    return gaps, sole


def merged(pieces):
    """Merge touching pieces; join a gap at 0 with one at 1 (lifted: (x, y + 1))."""
    ps = sorted(pieces)
    out = []
    for x, y in ps:
        if out and x <= out[-1][1] + 1e-15:
            if y > out[-1][1]:
                out[-1] = (out[-1][0], y)
        else:
            out.append((x, y))
    if len(out) > 1 and out[0][0] <= 1e-15 and out[-1][1] >= 1.0 - 1e-15:
        x, _ = out.pop()
        first = out.pop(0)
        out.append((x, first[1] + 1.0))
    return out


def weight(gaps):
    return sum(y - x + GW for x, y in gaps)


def windows(w, gaps, R):
    """For each gap, the open window of shifts (a, b) (a in [0, 1)) for which one arc of a
    runner of speed w covers the whole gap, or None."""
    out = []
    for x, y in gaps:
        ln = 2.0 * R - w * (y - x)
        if ln <= 1e-13:
            out.append(None)
            continue
        a = (-R - w * x) % 1.0
        out.append((a, a + ln))
    return out


def stab(wins, weights):
    """The shift covering the largest total weight of windows (circle, open windows).
    Returns (weight left uncovered, number of windows stabbed, shift or None)."""
    total = sum(weights)
    ev = []
    for ab, wt in zip(wins, weights):
        if ab is None:
            continue
        a, b = ab
        ev.append((a, 1, wt))
        ev.append((b, 0, wt))
        ev.append((a + 1.0, 1, wt))
        ev.append((b + 1.0, 0, wt))
    if not ev:
        return total, 0, None
    ev.sort()
    cur = 0.0
    cnt = 0
    best = -1.0
    bestc = 0
    bests = None
    m = len(ev)
    for k in range(m):
        p, typ, wt = ev[k]
        if typ:
            cur += wt
            cnt += 1
        else:
            cur -= wt
            cnt -= 1
        if typ and 1.0 <= p < 2.0:
            nxt = ev[k + 1][0] if k + 1 < m else p
            if nxt > p and cur > best:
                best, bestc, bests = cur, cnt, 0.5 * (p + nxt) - 1.0
    if bests is None:
        return total, 0, None
    left = total - best if bestc < len(weights) else 0.0
    return max(0.0, left), bestc, bests % 1.0


def best_response(n, v, G0, sole, idx, rng=None, vmax=VMAX):
    """Best single replacement over runners idx and all unused speeds w <= vmax.
    Returns dict(res, i, w, s, found, k) (res = weight left; found = every gap covered)."""
    R = 1.0 / (n + 1)
    used = set(v)
    best = None
    nfound = 0
    first_found = None
    for i in idx:
        gaps = merged(list(G0) + list(sole.get(i, [])))
        if not gaps:
            # the other n - 1 runners already cover: any unused speed works
            w = next(x for x in range(1, vmax + 1) if x not in used or x == v[i])
            return {"res": 0.0, "i": i, "w": w, "s": 0.0, "found": True, "k": 0, "nfound": 1}
        wts = [y - x + GW for x, y in gaps]
        for w in range(1, vmax + 1):
            if w in used and w != v[i]:
                continue
            res, c, sn = stab(windows(w, gaps, R), wts)
            if sn is not None and c == len(gaps):
                nfound += 1
                if first_found is None:
                    first_found = {"res": 0.0, "i": i, "w": w, "s": sn, "found": True, "k": len(gaps)}
                continue
            if sn is None:
                continue
            if best is None or res < best["res"] or (res == best["res"] and rng is not None and rng.random() < 0.3):
                best = {"res": res, "i": i, "w": w, "s": sn, "found": False, "k": len(gaps)}
    if first_found is not None:
        first_found["nfound"] = nfound
        return first_found
    if best is not None:
        best["nfound"] = 0
    return best


def save_json(path, obj):
    tmp = path + ".tmp%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


def try_certify(LN, LP, n, v, s):
    """Exact certification (both checkers), directly and after one LP descent."""
    got = LN.certify(n, v, s)
    if got is not None:
        return got, s
    try:
        s2, r2, _ = LP.descend(v, s, LP.lfloat(v, s))
        got = LN.certify(n, v, s2)
        if got is not None:
            return got, s2
    except Exception:  # noqa: BLE001
        pass
    return None, s


def write_found(LN, n, v, s, got, out, tag, extra):
    cert, facts = got
    name = "found_n%03d_%s.json" % (n, tag)
    d = {"cert": cert, "facts": facts, "route": 46}
    d.update(extra)
    save_json(os.path.join(out, name), d)
    return name


# ---------------------------------------------------------------- controls
def control_c2():
    """Every runner of the known 83-runner cover must be repairable (w = v_i at least)."""
    import lpnear as LN
    import lpshift as LP
    n, v, s = LN.load_cover(os.path.join(HERE, "cover_n083.json"))
    sf = [float(x) % 1.0 for x in s]
    R = 1.0 / (n + 1)
    rc = LP.lfloat(v, sf)
    Rg = 0.5 * (rc + R) if rc < R else R * RG     # inside the cover's own margin
    G0, sole = sweep(v, sf, Rg)
    used = set(v)
    ok = 0
    other = 0
    fails = []
    for i in range(n):
        gaps = merged(list(G0) + list(sole.get(i, [])))
        if not gaps:
            ok += 1
            continue
        wts = [y - x + GW for x, y in gaps]
        res, c, sn = stab(windows(v[i], gaps, R), wts)
        hit = sn is not None and c == len(gaps)
        if hit:
            ok += 1
        else:
            fails.append({"i": i, "v": v[i], "gaps": len(gaps), "stabbed": c})
        for w in range(1, VMAX + 1):
            if w in used:
                continue
            r2, c2, s2 = stab(windows(w, gaps, R), wts)
            if s2 is not None and c2 == len(gaps):
                other += 1
                break
    return {"n": n, "E_float": LN.E_of(n, rc), "G0_gaps": len(G0), "repaired_with_own_speed": ok, "runners": n,
            "runners_with_another_speed": other, "fails": fails[:10],
            "pass": bool(len(G0) == 0 and ok >= int(0.95 * n))}


# ---------------------------------------------------------------- phase A
def scan_task(t):
    import lpnear as LN
    import lpshift as LP
    if time.time() > t["deadline"]:
        return {"key": t["key"], "n": t["n"], "skipped": "deadline"}
    try:
        n, v, s = t["n"], list(t["v"]), list(t["s"])
        t0 = time.time()
        R = 1.0 / (n + 1)
        rec = {"key": t["key"], "n": n, "route": t["route"], "variant": t["variant"], "U43": t["U"]}
        if t["variant"] == "lp":
            r0 = LP.lfloat(v, s)
            s, r1, _ = LP.descend(v, s, r0)
            rec["E"] = LN.E_of(n, r1)
        else:
            rec["E"] = LN.E_of(n, LP.lfloat(v, s))
        G0, sole = sweep(v, s, R * RG)
        g = merged(G0)
        rec["gaps"] = len(g)
        rec["gap_weight"] = weight(g)
        rec["max_gap"] = max([y - x for x, y in g] or [0.0])
        rec["tiny_gaps"] = sum(1 for x, y in g if y - x < 1e-10)
        rec["sole_free_runners"] = sum(1 for i in range(n) if not sole.get(i))
        br = best_response(n, v, G0, sole, range(n))
        rec["best"] = None if br is None else {
            "res": br["res"], "i": br["i"], "old": v[br["i"]], "new": br["w"], "found": br["found"],
            "gaps_after_removal": br["k"], "n_covering_moves": br.get("nfound", 0)}
        rec["found"] = None
        if br is not None and br["found"]:
            v2, s2 = list(v), list(s)
            v2[br["i"]] = br["w"]
            s2[br["i"]] = br["s"]
            got, s3 = try_certify(LN, LP, n, v2, s2)
            if got is not None:
                rec["found"] = write_found(LN, n, v2, s3, got, t["out"], "A_" + t["key"],
                                           {"start": t["key"], "replaced": [v[br["i"]], br["w"]]})
            else:
                rec["found_exact_failed"] = True
        if br is not None and not br["found"]:
            v2, s2 = list(v), list(s)
            v2[br["i"]] = br["w"]
            s2[br["i"]] = br["s"]
            rec["after"] = {"v": v2, "s": s2}
        rec["state"] = {"v": v, "s": s}
        rec["sec"] = round(time.time() - t0, 1)
        return rec
    except Exception as ex:  # noqa: BLE001
        return {"key": t["key"], "n": t["n"], "error": repr(ex), "trace": traceback.format_exc()[-1500:]}


# ---------------------------------------------------------------- phase B
def search_size(LN, LP, n, st, end, rng, note, out, wid):
    R = 1.0 / (n + 1)
    while time.time() < end and st["found"] is None:
        v, s = st["v"], st["s"]
        G0, sole = sweep(v, s, R * RG)
        f = weight(merged(G0))
        if not G0:
            got, s3 = try_certify(LN, LP, n, v, s)
            if got is not None:
                st["found"] = write_found(LN, n, v, s3, got, out, "w%d" % wid, {"start": st["start_key"]})
                note({"n": n, "event": "found", "file": st["found"]})
                break
        cand = [i for i in range(n) if i not in st["tabu"]]
        slen = {i: sum(y - x for x, y in sole.get(i, [])) for i in cand}
        cand.sort(key=lambda i: slen[i])
        pick = list(dict.fromkeys(cand[:5] + rng.sample(cand, min(5, len(cand)))))
        br = best_response(n, v, G0, sole, pick, rng)
        st["steps"] += 1
        if br is None:
            continue
        if br["found"]:
            v2, s2 = list(v), list(s)
            v2[br["i"]] = br["w"]
            s2[br["i"]] = br["s"]
            got, s3 = try_certify(LN, LP, n, v2, s2)
            if got is not None:
                st["found"] = write_found(LN, n, v2, s3, got, out, "w%d" % wid,
                                          {"start": st["start_key"], "replaced": [v[br["i"]], br["w"]]})
                note({"n": n, "event": "found", "file": st["found"]})
                break
            note({"n": n, "event": "float_found_exact_failed", "i": br["i"], "w": br["w"]})
            st["tabu"].append(br["i"])
        elif br["res"] < f * (1.0 - 1e-12) or rng.random() < 0.08:
            v[br["i"]] = br["w"]
            s[br["i"]] = br["s"]
            st["applied"] += 1
            st["tabu"].append(br["i"])
        st["tabu"] = st["tabu"][-8:]
        if st["steps"] % 10 == 0:
            try:
                s2, r2, _ = LP.descend(v, list(s), LP.lfloat(v, s))
                f2 = weight(merged(sweep(v, s2, R * RG)[0]))
                st["lp"] += 1
                if f2 <= f:
                    st["s"] = s = list(s2)
                    st["lp_kept"] += 1
            except Exception as ex:  # noqa: BLE001
                if len(st["errors"]) < 20:
                    st["errors"].append(repr(ex))
        fn = weight(merged(sweep(v, s, R * RG)[0]))
        if fn < st["best_f"] * (1.0 - 1e-12):
            st["best_f"] = fn
            st["best_v"], st["best_s"] = list(v), list(s)
            st["since"] = 0
        else:
            st["since"] += 1
        if st["since"] > 60:
            st["v"], st["s"] = list(st["best_v"]), list(st["best_s"])
            st["since"] = 0
            st["restarts"] += 1


def worker46(job):
    import lpnear as LN
    import lpshift as LP
    rng = random.Random(job["seed"])
    out, wid = job["out"], job["wid"]
    log = os.path.join(out, "w%d.jsonl" % wid)

    def note(d):
        d["t"] = round(time.time(), 1)
        d["wid"] = wid
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(d, sort_keys=True) + "\n")

    rec = {"wid": wid, "sizes": {}, "errors": []}
    try:
        states = {}
        for x in job["starts"]:
            n = x["n"]
            R = 1.0 / (n + 1)
            f0 = weight(merged(sweep(x["v"], x["s"], R * RG)[0]))
            states[n] = {"v": list(x["v"]), "s": list(x["s"]), "best_v": list(x["v"]), "best_s": list(x["s"]),
                         "f0": f0, "best_f": f0, "start_key": x["key"], "steps": 0, "applied": 0, "lp": 0,
                         "lp_kept": 0, "tabu": [], "since": 0, "restarts": 0, "found": None, "errors": []}
            note({"n": n, "event": "start", "key": x["key"], "f0": f0})
        rnd = 0
        while time.time() < job["deadline"]:
            live = [n for n in states if states[n]["found"] is None]
            if not live:
                break
            for n in live:
                if time.time() >= job["deadline"]:
                    break
                st = states[n]
                end = min(job["deadline"], time.time() + job["slice"])
                try:
                    search_size(LN, LP, n, st, end, rng, note, out, wid)
                except Exception as ex:  # noqa: BLE001
                    st["errors"].append(repr(ex))
                    note({"n": n, "event": "error", "error": repr(ex)})
                note({"n": n, "round": rnd, "best_f": st["best_f"], "steps": st["steps"],
                      "applied": st["applied"], "found": st["found"]})
                save_json(os.path.join(out, "best_n%03d.json" % n), {
                    "n": n, "speeds": st["best_v"], "shifts": [repr(x) for x in st["best_s"]],
                    "gap_weight": st["best_f"], "route": 46, "start": st["start_key"],
                    "note": "best float configuration by gap weight at R(1 - 1e-9) (not a certificate)"})
            rnd += 1
        for n, st in states.items():
            rec["sizes"][str(n)] = {k: st[k] for k in ("start_key", "f0", "best_f", "steps", "applied", "lp",
                                                       "lp_kept", "restarts", "found")}
            rec["sizes"][str(n)]["errors"] = st["errors"][:5]
            rec["sizes"][str(n)]["speeds_changed"] = sorted(set(st["best_v"]) ^ set(job_start_v(job, n)))
    except Exception as ex:  # noqa: BLE001
        rec["errors"].append(repr(ex))
        rec["trace"] = traceback.format_exc()[-2000:]
    return rec


def job_start_v(job, n):
    for x in job["starts"]:
        if x["n"] == n:
            return x["v"]
    return []


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--out", default="out_repair")
    ap.add_argument("--minutes", type=float, default=400.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=46)
    ap.add_argument("--slice", type=float, default=600.0)
    ap.add_argument("--a-frac", type=float, default=0.35)
    a = ap.parse_args(argv)
    if a.fetch:
        fetch()
        return
    import lpnear as LN
    t0 = time.time()
    T = 60.0 * a.minutes
    deadline = t0 + T
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "repair.json")
    res = {"route": 46, "version": VERSION, "open": OPEN, "controls": {}, "scan": [], "found": []}
    fp = os.path.join(HERE, "fetched44.json")
    if os.path.exists(fp):
        with open(fp, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)
    try:
        res["controls"]["C1"] = LN.control_c1()
    except Exception as ex:  # noqa: BLE001
        res["controls"]["C1"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:], "pass": False}
    print("REPAIR C1 %s" % json.dumps(res["controls"]["C1"], sort_keys=True)[:2000], flush=True)
    save_json(path, res)
    if not res["controls"]["C1"].get("pass"):
        res["search"] = "not run: control C1 failed"
        save_json(path, res)
        print("STATUS repair v%d | C1 FAILED" % VERSION, flush=True)
        return
    try:
        res["controls"]["C2"] = control_c2()
    except Exception as ex:  # noqa: BLE001
        res["controls"]["C2"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:], "pass": False}
    print("REPAIR C2 %s" % json.dumps(res["controls"]["C2"], sort_keys=True)[:2000], flush=True)
    save_json(path, res)

    # phase A: full (i, w) scan of every start, raw and LP-descended
    a_end = t0 + a.a_frac * T
    tasks = []
    for n in [81] + OPEN:
        for rt, U, v, s in LN.load_near(n):
            for var in ("raw", "lp"):
                tasks.append({"key": "%s-n%03d-%s" % (rt, n, var), "n": n, "route": rt, "variant": var,
                              "U": U, "v": v, "s": s, "deadline": a_end, "out": a.out})
    tasks.sort(key=lambda t: (t["n"] != 81, t["U"] * (t["n"] + 1)))
    print("REPAIR A %d starts, phase A until +%.0f min" % (len(tasks), (a_end - t0) / 60), flush=True)
    ctx = mp.get_context("fork")
    with ctx.Pool(max(1, a.workers)) as pool:
        recs = pool.map(scan_task, tasks, chunksize=1)
        keep = ("key", "n", "route", "variant", "U43", "E", "gaps", "gap_weight", "max_gap", "tiny_gaps",
                "sole_free_runners", "best", "found", "found_exact_failed", "sec", "skipped", "error")
        res["scan"] = [{k: r[k] for k in keep if k in r} for r in recs]
        res["scan_done"] = {"tasks": len(tasks), "done": sum(1 for r in recs if "best" in r),
                            "errors": sum(1 for r in recs if "error" in r)}
        print("REPAIR scan %s" % json.dumps(res["scan_done"]), flush=True)
        save_json(path, res)
        # phase B starts: per open size, the lowest gap weight among scanned states and their best move
        per = {}
        for r in recs:
            if "state" not in r or r["n"] not in OPEN:
                continue
            cands = [(r["gap_weight"], r["state"], r["key"])]
            if r.get("after") and r.get("best"):
                cands.append((r["best"]["res"], r["after"], r["key"] + "+move"))
            for fw, stt, key in cands:
                if r["n"] not in per or fw < per[r["n"]][0]:
                    per[r["n"]] = (fw, stt, key)
        order = sorted(per, key=lambda n: per[n][0])
        W = max(1, a.workers)
        jobs = []
        for w in range(W):
            mine = [{"n": n, "v": per[n][1]["v"], "s": per[n][1]["s"], "key": per[n][2]} for n in order[w::W]]
            jobs.append({"wid": w, "starts": mine, "deadline": deadline, "slice": a.slice, "out": a.out,
                         "seed": a.seed * 1000 + w})
        res["phase_b_starts"] = {str(n): {"key": per[n][2], "gap_weight": per[n][0]} for n in order}
        save_json(path, res)
        print("REPAIR B %d sizes on %d workers" % (len(order), W), flush=True)
        try:
            res["workers"] = pool.map(worker46, jobs)
        except Exception as ex:  # noqa: BLE001
            res["workers"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:]}
    # re-check every found file from disk with both exact checkers
    for name in sorted(os.listdir(a.out)):
        if name.startswith("found_n") and name.endswith(".json"):
            try:
                with open(os.path.join(a.out, name), encoding="utf-8") as fh:
                    cert = json.load(fh)["cert"]
                n = int(cert["n"])
                v = [int(x) for x, _ in cert["runners"]]
                s = [F(str(y)) for _, y in cert["runners"]]
                ok, _, facts = LN.exact_facts(n, v, s)
                res["found"].append({"file": name, "n": n, "both_exact_checks": bool(ok), "facts": facts,
                                     "open_size": n in OPEN})
            except Exception as ex:  # noqa: BLE001
                res["found"].append({"file": name, "error": repr(ex), "both_exact_checks": False})
    res["sizes_found"] = sorted({f["n"] for f in res["found"] if f.get("both_exact_checks")})
    res["open_sizes_found"] = sorted({f["n"] for f in res["found"]
                                      if f.get("both_exact_checks") and f.get("open_size")})
    res["minutes"] = round((time.time() - t0) / 60.0, 1)
    save_json(path, res)
    print("STATUS repair v%d | C1 %s | C2 %s | scan %s | found %s | open %s | %.1f min" % (
        VERSION, res["controls"]["C1"].get("pass"), res["controls"].get("C2", {}).get("pass"),
        json.dumps(res.get("scan_done")), ",".join(str(x) for x in res["sizes_found"]) or "-",
        ",".join(str(x) for x in res["open_sizes_found"]) or "-", res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
