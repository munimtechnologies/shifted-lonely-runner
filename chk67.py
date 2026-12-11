# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""chk67.py: route 40a of MV2's shifted Lonely Runner work (PREREG_rules_bt.md).

Route 39b's search wrote found_n067_w1.json (n = 67, R = 1/68). Inside the search it was accepted
by verify_cover.py and by check65.first_uncovered. This job re-checks THE PUBLISHED FILE with the
route-39a checker check65.py (written from the definition, shares no code with verify_cover.py or
md80.py), fetched at the pinned commit 709c30d with its sha256 recorded:

  1. check65.check on runs/fam-g-v1/found_n067_w1.json with a 30-step margin bisection;
  2. the mechanical conversion to the {"n", "R", "runners"} format the Lean generator reads
     (cover_n067.json, written to the out folder) and a field-by-field comparison with the original;
  3. controls: the published n = 65 cover must still be a counterexample, and speeds 1..67 with
     zero shifts must leave t = 1/68 uncovered.

It polls GitHub for the file for up to 90 minutes (the file is committed right after the run that
files this job). Standard library only. Writes <out>/chk67.json and prints one STATUS line.
"""
import hashlib
import json
import os
import sys
import time
import urllib.request
from fractions import Fraction as F

VERSION = 1
REPO = "munimtechnologies/shifted-lonely-runner"
C39 = "709c30df3b1bf205d0f5161d883e034e75c04fa8"
CHECK65_SHA = "22351b1ab09aa2b803a542ce337980bbc2df57f12e8cef623bfbdf1d65ec996f"
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mv2-research-fetch"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def fetch(url, tries, wait):
    last = None
    for i in range(tries):
        try:
            return get(url)
        except Exception as ex:  # noqa: BLE001
            last = ex
            time.sleep(wait)
    raise RuntimeError("could not fetch %s after %d tries: %r" % (url, tries, last))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    out = "out_chk67"
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    res = {"route": "40a", "version": VERSION, "errors": []}
    path = os.path.join(out, "chk67.json")

    def dump():
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)

    data = fetch("https://raw.githubusercontent.com/%s/%s/check65.py" % (REPO, C39), 20, 60)
    sha = hashlib.sha256(data).hexdigest()
    res["check65"] = {"commit": C39, "sha256": sha, "sha_expected": CHECK65_SHA,
                      "sha_ok": sha == CHECK65_SHA}
    with open(os.path.join(HERE, "check65.py"), "wb") as fh:
        fh.write(data)
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import check65 as K  # noqa: E402

    url = "https://raw.githubusercontent.com/%s/main/runs/fam-g-v1/found_n067_w1.json" % REPO
    raw = fetch(url, 45, 120)
    res["found_file"] = {"url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    with open(os.path.join(out, "found_n067_w1.json"), "wb") as fh:
        fh.write(raw)
    d = json.loads(raw.decode("utf-8"))
    n, R, v, s = K.load_runners(d)
    res["main"] = K.check("found_n067_w1.json", n, R, v, s)
    res["main"]["speeds_sorted"] = sorted(v)
    dump()
    print("CHK67 main n=%d counterexample=%s margin=%s" % (
        n, res["main"]["counterexample"], res["main"].get("margin")), flush=True)

    # the exact conversion the Lean step makes (cover_n067.json from the file's own "cert")
    c = d["cert"]
    cover = {"what": "n = 67 cover found by MV2 route 39b (fam_g.py, worker 1), converted from "
                     "found_n067_w1.json without retyping",
             "n": c["n"], "R": c["R"], "runners": c["runners"]}
    with open(os.path.join(out, "cover_n067.json"), "w", encoding="utf-8") as fh:
        json.dump(cover, fh, indent=1)
    with open(os.path.join(out, "cover_n067.json"), encoding="utf-8") as fh:
        back = json.load(fh)
    res["converted"] = K.compare(d, back)
    cn, cR, cv, cs = K.load_runners(back)
    res["converted"]["check"] = K.check("cover_n067.json", cn, cR, cv, cs, with_margin=False)
    dump()

    try:
        d65 = json.loads(fetch("https://raw.githubusercontent.com/%s/main/cover_n065.json" % REPO,
                               5, 30).decode("utf-8"))
        res["control_n065"] = K.check("cover_n065.json", *K.load_runners(d65), with_margin=False)
    except Exception as ex:  # noqa: BLE001
        res["errors"].append("control 65: %r" % ex)
    neg = K.check("speeds 1..67, shifts 0", 67, None, list(range(1, 68)), [F(0)] * 67,
                  with_margin=False)
    neg["expected_first_uncovered"] = "1/68"
    neg["ok"] = neg["first_uncovered"] == "1/68"
    res["negative_control"] = neg
    res["minutes"] = round((time.time() - t0) / 60.0, 2)
    dump()
    print("STATUS chk67 v%d | n=%d counterexample=%s | e in [%s, %s] | converted same %s | "
          "control65 %s | negative %s | sha_ok %s | %.2f min" % (
              VERSION, n, res["main"]["counterexample"],
              (res["main"].get("margin") or {}).get("e_lo_float"),
              (res["main"].get("margin") or {}).get("e_hi_float"),
              res["converted"].get("same"),
              (res.get("control_n065") or {}).get("counterexample"), neg["ok"],
              res["check65"]["sha_ok"], res["minutes"]), flush=True)


if __name__ == "__main__":
    main()
