# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""pdown.py: route 45 of MV2's shifted Lonely Runner search (PREREG_rules_bz.md).

Downward from Poliakova's 95-runner cover.

Poliakova (arXiv:2609.23952, Section 3) applies her 9 -> 8 rule once (scale b = 1) to the base
2, 4, ..., 192 at shift 0 (N = 96, delta = 1/97): remove 8, 32, 192; rephase 12, 24, 48, 96 to
(1 + delta)/2 and 16, 64 to -delta; add 3 and 9 at 1/4. The 95 runners are a closed delta-cover,
so their loneliness is at most 1/97 = 1/(n + 2): E_95 >= 1, one whole unit of slack. Table 1 of
the paper lists a variant (48 and 96 at (1 - delta)/2, 64 at +delta); variant 1 below.

The open sizes nearest to 95 are 85..94. Every published route into them starts from a smaller
shape and goes up (Ma's family V_n, MV2's six-for-five family) or asks for a rule (aadrianvv's SAT:
no Poliakova-type rule reaches below 95). This route spends Poliakova's slack instead: delete one
runner (n = 94, radius 1/95), re-optimise every shift exactly for the chain (route 38's chain + LP,
lpshift.descend), then search with route 44's moves (lpnear.run_size: LP kicks and speed moves,
including the top speed to multiples of n + 1), then delete once more (n = 93).

MV2's route 16 (27 Nov 2026) tried one such deletion (190) with a shift-only best-response search
and stopped at a chain with margin exactly 0. Here every one of the 95 deletions in both shift
variants is finished by the exact chain LP, the best ones also get the top move, and the search
has speed moves.

Phases (all on 4 worker processes):
  C0  exact: P95 (both variants) pass verify_cover and lpnear.own_check at 1/96, own_check also at
      2/193 (between 1/97 and 1/96); speeds 1..94 at shift 0 are rejected at 1/95.
  C1  pipeline control: Poliakova's rule at N = 97 (96 runners, delta = 1/98) minus speed 194 has
      P95's speed set; it must be finished and certified at n = 95.
  A   all 2 x 95 single deletions at n = 94: lfloat, descend, record E (E > 0 means cover).
  A2  the 12 best deletions with the top speed moved to c * 95, c = 3, 4, 5, 6.
  B   lpnear.run_size from the 8 best states (2 per worker) at n = 94.
  C   each worker deletes once more from its best n = 94 state (n = 93), then searches.

E = 1/r - (n + 1), r the float loneliness; E > 0 means the open arcs of radius 1/(n + 1) cover.
Floats only search. A configuration counts only when verify_cover.py (Fractions) and
lpnear.own_check (coverage counting) both accept it at exactly 1/(n + 1), n distinct speeds.

Usage:
  python pdown.py --fetch                 (setup step: downloads lpnear.py, lpshift.py, verify_cover.py)
  python pdown.py --out /out --minutes 400 --workers 4 --seed 45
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
PIN = {"lpnear.py": C44, "lpshift.py": C44,
       "verify_cover.py": "633f7f5db4bca44d3a9b5466815bdde2c41d755a"}
OPEN = [58, 59, 60, 61, 62] + list(range(68, 79)) + list(range(85, 95))   # 26 sizes, 15 Dec 2026


# ---------------------------------------------------------------- fetching (setup step)
def _get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "mv2-slr-route45"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch(tries=8):
    info = {}
    for name, ref in PIN.items():
        last = None
        data = None
        for k in range(tries):
            try:
                data = _get(RAW + ref + "/" + name)
                break
            except Exception as ex:  # noqa: BLE001
                last = ex
                time.sleep(15 * (k + 1))
        if data is None:
            raise RuntimeError("fetch failed for %s: %r" % (name, last))
        with open(os.path.join(HERE, name), "wb") as fh:
            fh.write(data)
        info[name] = {"ref": ref, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        print("fetched %s %d" % (name, len(data)), flush=True)
    with open(os.path.join(HERE, "fetched45.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=1, sort_keys=True)
    print("FETCH45 ok %d files" % len(info), flush=True)
    return info


# ---------------------------------------------------------------- Poliakova's cover
def poliakova(N, variant=0):
    """Poliakova's 9 -> 8 rule at scale 1 on the base 2, 4, ..., 2N (N >= 96), delta = 1/(N + 1).
    Returns (speeds, exact shifts), N - 1 runners, speeds increasing."""
    if N < 96:
        raise ValueError("the rule needs 192 in the base, N >= 96")
    d = F(1, N + 1)
    sh = {q: F(0) for q in range(2, 2 * N + 1, 2)}
    for q in (8, 32, 192):
        del sh[q]
    up, down = (1 + d) / 2, (1 - d) / 2
    if variant == 0:
        for q in (12, 24, 48, 96):
            sh[q] = up
        sh[16] = 1 - d
        sh[64] = 1 - d
    else:
        for q in (12, 24):
            sh[q] = up
        for q in (48, 96):
            sh[q] = down
        sh[16] = 1 - d
        sh[64] = d
    sh[3] = F(1, 4)
    sh[9] = F(1, 4)
    v = sorted(sh)
    return v, [sh[q] for q in v]


def drop(v, s, i):
    return v[:i] + v[i + 1:], s[:i] + s[i + 1:]


def save_json(path, obj):
    tmp = path + ".tmp%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


# ---------------------------------------------------------------- controls
def control_c0():
    import lpnear as LN
    import lpshift as LP
    res = {}
    for var in (0, 1):
        v, s = poliakova(96, var)
        ok, _, facts = LN.exact_facts(95, v, s)
        gap = LN.own_check(v, s, F(2, 193))
        r = LP.lfloat(v, [float(x) for x in s])
        res["P95_v%d" % var] = {"runners": len(v), "distinct": len(set(v)) == len(v),
                                "exact_at_1_96": bool(ok), "facts": facts,
                                "own_check_gap_at_2_193": None if gap is None else str(gap),
                                "E_float": LN.E_of(95, r)}
    neg_ok, _, neg_facts = LN.exact_facts(94, list(range(1, 95)), [F(0)] * 94)
    res["speeds_1_to_94_rejected"] = not neg_ok
    res["negative_gap"] = neg_facts.get("own_check_gap")
    p0 = res["P95_v0"]
    res["checkers_sane"] = bool(not neg_ok)
    res["pass"] = bool(p0["exact_at_1_96"] and p0["own_check_gap_at_2_193"] is None and not neg_ok)
    return res


def control_c1(seconds, seed, out):
    """P96 minus 194 (= P95's speed set, shifts from delta = 1/98) finished and certified at n = 95."""
    import lpnear as LN
    import lpshift as LP
    v, s = poliakova(97, 0)
    v2, s2 = drop(v, [float(x) for x in s], v.index(194))
    n = 95
    r0 = LP.lfloat(v2, s2)
    s3, r1, lps = LP.descend(v2, s2, r0)
    got = LN.certify(n, v2, s3) if r1 < (1.0 - 1e-12) / (n + 1) else None
    moves = 0
    if got is None and seconds > 0:
        st = new_state([{"key": "P96-194", "v": v2, "s": s3, "r": r1}], n)
        tmp = os.path.join(out, "c1tmp")
        os.makedirs(tmp, exist_ok=True)
        name = LN.run_size(LP, n, st, seconds, random.Random(seed), time.time() + seconds,
                           lambda d: None, tmp, p_speed=0.0)
        moves = st["moves"]
        if name:
            got = True
    return {"speeds_equal_P95": sorted(v2) == poliakova(96, 0)[0], "E_start": LN.E_of(n, r0),
            "E_after_descent": LN.E_of(n, r1), "lps": lps, "moves": moves,
            "certified": bool(got), "pass": bool(got)}


# ---------------------------------------------------------------- search pieces
def new_state(starts, n):
    import lpnear as LN
    pop = [{"v": list(x["v"]), "s": list(x["s"]), "r": x["r"]} for x in starts]
    b = min(range(len(pop)), key=lambda i: pop[i]["r"])
    return {"pop": pop, "best_v": list(pop[b]["v"]), "best_s": list(pop[b]["s"]),
            "best_r": pop[b]["r"], "start": [{"key": x["key"], "E": LN.E_of(n, x["r"])} for x in starts],
            "start_v": list(pop[b]["v"]), "moves": 0, "lps": 0, "speed_moves": 0,
            "speed_accepted": 0, "speed_improved": 0, "errors": [], "found": None}


def finish(n, v, s, key, out):
    """lfloat + descend; certify if below 1/(n + 1). Returns a record with the state."""
    import lpnear as LN
    import lpshift as LP
    t1 = time.time()
    r0 = LP.lfloat(v, s)
    s1, r1, lps = LP.descend(v, s, r0)
    rec = {"key": key, "n": n, "E0": LN.E_of(n, r0), "E1": LN.E_of(n, r1), "lps": lps,
           "sec": round(time.time() - t1, 1), "v": list(v), "s": list(s1), "r": r1, "found": None}
    if r1 < (1.0 - 1e-12) / (n + 1):
        got = LN.certify(n, v, s1)
        if got is not None:
            cert, facts = got
            name = "found_n%03d_%s.json" % (n, key)
            save_json(os.path.join(out, name), {"cert": cert, "facts": facts, "E_float": LN.E_of(n, r1),
                                                "route": 45, "start": key})
            rec["found"] = name
    return rec


def scan_task(t):
    if time.time() > t["deadline"]:
        return {"key": t["key"], "n": t["n"], "skipped": "deadline"}
    try:
        return finish(t["n"], t["v"], t["s"], t["key"], t["out"])
    except Exception as ex:  # noqa: BLE001
        return {"key": t["key"], "n": t["n"], "error": repr(ex)}


def top_move(v, s, c, m):
    """Move the top speed T to w = c * m, keeping the centre of its arc j = 0 (as lpnear does)."""
    T = max(v)
    w = c * m
    if w in v or w == T:
        return None
    i = v.index(T)
    tc = (0.0 - s[i]) / T
    v2, s2 = list(v), list(s)
    v2[i] = w
    s2[i] = (-tc * w) % 1.0
    return v2, s2


def summary(st, n):
    import lpnear as LN
    return {"n": n, "start": st["start"], "best_E": LN.E_of(n, st["best_r"]), "moves": st["moves"],
            "lps": st["lps"], "speed_moves": st["speed_moves"], "speed_accepted": st["speed_accepted"],
            "speed_improved": st["speed_improved"],
            "speeds_changed": sorted(set(st["best_v"]) ^ set(st["start_v"])),
            "found": st["found"], "errors": st["errors"][:5]}


def search(LN, LP, n, st, end, slice_s, rng, note, out, wid):
    while time.time() < end - 5 and st["found"] is None:
        secs = min(slice_s, end - time.time())
        st["found"] = LN.run_size(LP, n, st, secs, rng, end, note, out)
        note({"n": n, "best_E": LN.E_of(n, st["best_r"]), "moves": st["moves"],
              "speed_moves": st["speed_moves"], "speed_improved": st["speed_improved"], "found": st["found"]})
        save_json(os.path.join(out, "best_n%03d_w%d.json" % (n, wid)), {
            "n": n, "speeds": st["best_v"], "shifts": [repr(x) for x in st["best_s"]],
            "E_float": LN.E_of(n, st["best_r"]), "rho_float": st["best_r"], "route": 45,
            "note": "best float configuration (not a certificate)"})
    if st["found"]:
        src = os.path.join(out, st["found"])
        dst = os.path.join(out, "found_n%03d_w%d.json" % (n, wid))
        try:
            with open(src, encoding="utf-8") as fh:
                d = json.load(fh)
            d["route"] = 45
            save_json(dst, d)
            if src != dst:
                os.remove(src)
            st["found"] = os.path.basename(dst)
        except Exception as ex:  # noqa: BLE001
            st["errors"].append("rename: %r" % ex)


def worker45(job):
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

    rec = {"wid": wid, "B": None, "C": None, "errors": []}
    try:
        st = new_state(job["starts"], 94)
        note({"n": 94, "event": "start", "start": st["start"]})
        search(LN, LP, 94, st, job["b_end"], job["slice"], rng, note, out, wid)
        rec["B"] = summary(st, 94)
        # phase C: one more deletion from the best n = 94 state
        bv, bs = list(st["best_v"]), list(st["best_s"])
        end = job["deadline"]
        scan_end = time.time() + 0.4 * max(0.0, end - time.time())
        order = list(range(len(bv)))
        rng.shuffle(order)
        cand = []
        for i in order:
            if time.time() > scan_end:
                break
            v2, s2 = drop(bv, bs, i)
            try:
                r = finish(93, v2, s2, "w%d-d%d" % (wid, bv[i]), out)
            except Exception as ex:  # noqa: BLE001
                rec["errors"].append(repr(ex))
                continue
            r["deleted"] = bv[i]
            cand.append(r)
            note({"n": 93, "event": "delete", "deleted": bv[i], "E1": r["E1"], "found": r["found"]})
        scanC = [{"deleted": c["deleted"], "E0": c["E0"], "E1": c["E1"], "found": c["found"]} for c in cand]
        cand.sort(key=lambda c: c["r"])
        if cand:
            st2 = new_state(cand[:3], 93)
            if any(c["found"] for c in cand):
                st2["found"] = [c["found"] for c in cand if c["found"]][0]
            search(LN, LP, 93, st2, end, job["slice"], rng, note, out, wid)
            rec["C"] = summary(st2, 93)
        else:
            rec["C"] = {"n": 93}
        rec["C"]["deletions_scanned"] = len(scanC)
        rec["C"]["scan"] = sorted(scanC, key=lambda c: -c["E1"])[:15]
    except Exception as ex:  # noqa: BLE001
        rec["errors"].append(repr(ex))
        rec["trace"] = traceback.format_exc()[-2000:]
    return rec


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--out", default="out_pdown")
    ap.add_argument("--minutes", type=float, default=400.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=45)
    ap.add_argument("--slice", type=float, default=900.0)
    ap.add_argument("--c1", type=float, default=300.0, help="seconds of search for control C1")
    ap.add_argument("--a-frac", type=float, default=0.30)
    ap.add_argument("--b-frac", type=float, default=0.70)
    a = ap.parse_args(argv)
    if a.fetch:
        fetch()
        return
    import lpnear as LN
    t0 = time.time()
    T = 60.0 * a.minutes
    deadline = t0 + T
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "pdown.json")
    res = {"route": 45, "version": VERSION, "open": OPEN, "controls": {}, "scan": [], "found": []}
    fp = os.path.join(HERE, "fetched45.json")
    if os.path.exists(fp):
        with open(fp, encoding="utf-8") as fh:
            res["fetched"] = json.load(fh)
    try:
        res["controls"]["C0"] = control_c0()
    except Exception as ex:  # noqa: BLE001
        res["controls"]["C0"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:], "pass": False,
                                 "checkers_sane": False}
    print("PDOWN C0 %s" % json.dumps(res["controls"]["C0"], sort_keys=True)[:3000], flush=True)
    save_json(path, res)
    if not res["controls"]["C0"].get("checkers_sane"):
        res["search"] = "not run: the exact checkers failed the negative control (or C0 crashed)"
        save_json(path, res)
        print("STATUS pdown v%d | C0 FAILED (checkers)" % VERSION, flush=True)
        return
    try:
        res["controls"]["C1"] = control_c1(a.c1, a.seed, a.out)
    except Exception as ex:  # noqa: BLE001
        res["controls"]["C1"] = {"error": repr(ex), "trace": traceback.format_exc()[-1500:], "pass": False}
    print("PDOWN C1 %s" % json.dumps(res["controls"]["C1"], sort_keys=True), flush=True)
    save_json(path, res)

    W = max(1, a.workers)
    a_end = t0 + a.a_frac * T
    tasks = []
    starts = {var: poliakova(96, var) for var in (0, 1)}
    v0 = starts[0][0]
    for q in sorted(v0, reverse=True):                 # top speeds first, the two variants interleaved
        for var in (0, 1):
            v, s = starts[var]
            i = v.index(q)
            v2, s2 = drop(v, [float(x) for x in s], i)
            tasks.append({"key": "v%d-d%d" % (var, q), "n": 94, "v": v2, "s": s2, "deadline": a_end,
                          "out": a.out})
    print("PDOWN A %d deletions, phase A until +%.0f min" % (len(tasks), (a_end - t0) / 60), flush=True)
    ctx = mp.get_context("fork")
    with ctx.Pool(W) as pool:
        recs = pool.map(scan_task, tasks, chunksize=1)
        states = [r for r in recs if "E1" in r]
        states.sort(key=lambda r: r["r"])
        # A2: top moves on the 12 best deletions
        a2_end = a_end + 0.05 * T
        tasks2 = []
        for r in states[:12]:
            for c in (3, 4, 5, 6):
                mv = top_move(r["v"], r["s"], c, 95)
                if mv is None:
                    continue
                tasks2.append({"key": "%s-top%d" % (r["key"], c * 95), "n": 94, "v": mv[0], "s": mv[1],
                               "deadline": a2_end, "out": a.out})
        recs2 = pool.map(scan_task, tasks2, chunksize=1) if tasks2 else []
        allrecs = recs + recs2
        good = [r for r in allrecs if "E1" in r]
        good.sort(key=lambda r: r["r"])
        res["scan"] = [{k: r.get(k) for k in ("key", "E0", "E1", "lps", "sec", "found", "skipped", "error")}
                       for r in allrecs]
        res["scan_done"] = {"A": sum(1 for r in recs if "E1" in r), "A_tasks": len(tasks),
                            "A2": sum(1 for r in recs2 if "E1" in r), "A2_tasks": len(tasks2)}
        save_json(os.path.join(a.out, "scan_best.json"), [
            {"key": r["key"], "n": 94, "E1": r["E1"], "speeds": r["v"], "shifts": [repr(x) for x in r["s"]]}
            for r in good[:20]])
        best = good[0] if good else None
        res["scan_best"] = None if best is None else {"key": best["key"], "E1": best["E1"]}
        print("PDOWN scan %s best %s" % (json.dumps(res["scan_done"]), json.dumps(res["scan_best"])), flush=True)
        save_json(path, res)
        if good:
            # one start per distinct speed set first, then fill with the next best
            seen, pick = set(), []
            for r in good:
                key = tuple(sorted(r["v"]))
                if key not in seen:
                    seen.add(key)
                    pick.append(r)
                if len(pick) >= 2 * W:
                    break
            for r in good:
                if len(pick) >= 2 * W:
                    break
                if r not in pick:
                    pick.append(r)
            b_end = t0 + a.b_frac * T
            jobs = []
            for w in range(W):
                mine = [{"key": r["key"], "v": r["v"], "s": r["s"], "r": r["r"]} for r in pick[w::W]]
                if not mine:
                    mine = [{"key": good[0]["key"], "v": good[0]["v"], "s": good[0]["s"], "r": good[0]["r"]}]
                jobs.append({"wid": w, "starts": mine, "b_end": b_end, "deadline": deadline,
                             "slice": a.slice, "out": a.out, "seed": a.seed * 1000 + w})
            print("PDOWN B/C %d workers, B until +%.0f min" % (W, (b_end - t0) / 60), flush=True)
            try:
                res["workers"] = pool.map(worker45, jobs)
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
    bestE = {}
    if isinstance(res.get("workers"), list):
        for w in res["workers"]:
            for ph in ("B", "C"):
                d = w.get(ph) or {}
                if "best_E" in d:
                    k = str(d["n"])
                    bestE[k] = max(bestE.get(k, -1e9), d["best_E"])
    res["best_E"] = bestE
    res["minutes"] = round((time.time() - t0) / 60.0, 1)
    save_json(path, res)
    c0 = res["controls"].get("C0", {}).get("pass")
    c1 = res["controls"].get("C1", {}).get("pass")
    print("STATUS pdown v%d | C0 %s | C1 %s | scan %s | best94 %s | best93 %s | found %s | open %s | %.1f min" % (
        VERSION, c0, c1, json.dumps(res.get("scan_done")), bestE.get("94"), bestE.get("93"),
        ",".join(str(x) for x in res["sizes_found"]) or "-",
        ",".join(str(x) for x in res["open_sizes_found"]) or "-", res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
