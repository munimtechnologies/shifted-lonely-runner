# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Long run of routes 19v and 19w (PREREG_rules_ae.md, PREREG_rules_af.md) on one machine.

Phase 1 (route 19v): verify_v.check_tier on each tag of --tags with a long solver cap (the gate
probes stop after about 440 s, too short for h75d2025 and h90d405). Phase 2 (route 19w): unsat
cores with core_w.core_tier for each tag of --cores that phase 1 or an earlier run re-confirmed
(or that is given anyway). Resumes from OUT/state.json; writes OUT/progress.log (one line per
decision), OUT/state.json and, when it stops, OUT/done.txt.

python long_v.py --out ~/mv2-slr/out-v1 --h1 ~/mv2-slr/out-h1/state.json \
    --h2 ~/mv2-slr/out-h2/state.json --tags h80d405,h75d2025,h90d405,h64g2d405 \
    --cores h75d2025,h90d405,h60d405 --cap 14400 --hours 30
"""
import argparse
import json
import os
import time

import verify_v as vv


def log(out, line):
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(out, "progress.log"), "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (stamp, line))


def split_tags(s):
    return [t.strip() for t in (s or "").split(",") if t.strip()]


def plan(tags, cores, src, state):
    """(verify_todo, core_todo): tags still to re-check / to core, in the given order. The
    sanity tier is always re-checked first when it is in the sources."""
    vt = [t for t in tags if t in src]
    if vv.SANITY in src and vv.SANITY not in vt:
        vt = [vv.SANITY] + vt
    vt.sort(key=lambda t: 0 if t == vv.SANITY else 1)
    vt = [t for t in vt if state.get("v", {}).get(t, {}).get("status") not in vv.DONE]
    ct = [t for t in cores if t in src
          and state.get("w", {}).get(t, {}).get("status") not in ("MINIMAL", "SAT", "BUG")]
    return vt, ct


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--h1")
    ap.add_argument("--h2")
    ap.add_argument("--n1")
    ap.add_argument("--tags", default="")
    ap.add_argument("--cores", default="")
    ap.add_argument("--cap", type=float, default=14400)
    ap.add_argument("--core-call", type=float, default=900)
    ap.add_argument("--hours", type=float, default=30)
    a = ap.parse_args(argv)
    import sat_f
    os.makedirs(a.out, exist_ok=True)
    t_end = time.time() + a.hours * 3600
    state_path = os.path.join(a.out, "state.json")
    state = vv._load(state_path) or {}
    state.setdefault("v", {})
    state.setdefault("w", {})
    src = vv.sources(a.h1, a.h2, a.n1)
    ok, note, lib = sat_f.ensure_pysat(timeout=900)
    tags, cores = split_tags(a.tags), split_tags(a.cores)
    log(a.out, "START pysat=%s %s src=%d tags=%s cores=%s cap=%d hours=%.1f" % (
        ok, note[:60], len(src), ",".join(tags), ",".join(cores), a.cap, a.hours))
    for t in tags + cores:
        if t not in src:
            log(a.out, "SKIP %s not in the saved states" % t)
    if not ok:
        log(a.out, "END pysat missing")
        with open(os.path.join(a.out, "done.txt"), "w", encoding="utf-8") as f:
            f.write("pysat missing\n")
        return 2
    vt, ct = plan(tags, cores, src, state)
    work = os.path.join(a.out, "work")
    for tag in vt:
        left = t_end - time.time()
        if left < 300:
            break
        try:
            info = vv.check_tier(tag, src, t_end - 60, min(a.cap, left - 120), work, lib)
        except Exception as e:
            info = {"tag": tag, "status": "ERROR", "note": repr(e)[:300]}
        info["tries"] = state["v"].get(tag, {}).get("tries", 0) + 1
        state["v"][tag] = info
        vv._save(state_path, state)
        log(a.out, "V %s %s orig=%s cls=%s cnf=%s/%s solve=%ss win=%s %s | %s" % (
            tag, info.get("status"), info.get("orig"), info.get("n_classes"), info.get("vars"),
            info.get("clauses"), info.get("solve_s", "-"), info.get("solver", "-"),
            info.get("xcheck", ""), info.get("note", "")))
        if tag == vv.SANITY and info.get("status") != "SANE":
            log(a.out, "END sanity tier not SANE: stop")
            with open(os.path.join(a.out, "done.txt"), "w", encoding="utf-8") as f:
                f.write("sanity failed\n")
            return 3
    import core_w
    for tag in ct:
        left = t_end - time.time()
        if left < 300:
            break
        try:
            info = core_w.core_tier(tag, src, t_end - 60, a.core_call, min(a.cap, left - 120),
                                    state["w"].get(tag), work, lib)
        except Exception as e:
            info = dict(state["w"].get(tag) or {}, tag=tag, error=repr(e)[:300])
        state["w"][tag] = info
        vv._save(state_path, state)
        log(a.out, "W %s %s core=%d/%s nec=%d calls=%s solve=%ss recheck=%s qs=%s core=%s%s" % (
            tag, info.get("status"), len(info.get("core") or []), info.get("n_classes"),
            len(info.get("necessary") or []), info.get("calls"), info.get("solve_s"),
            info.get("recheck", "-"), info.get("qs", "-"),
            json.dumps(info.get("core"), separators=(",", ":")),
            (" error=" + info["error"]) if info.get("error") else ""))
    vt2, ct2 = plan(tags, cores, src, state)
    log(a.out, "END verify_left=%s cores_left=%s" % (",".join(vt2) or "-", ",".join(ct2) or "-"))
    with open(os.path.join(a.out, "done.txt"), "w", encoding="utf-8") as f:
        f.write("done; verify_left=%s cores_left=%s\n" % (",".join(vt2) or "-",
                                                         ",".join(ct2) or "-"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
