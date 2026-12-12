# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""boot_k.py: route 41 set-up (PREREG_rules_bu.md). Fetches the committed route-39 code (check65.py,
fam_g.py, fetch_h.py, cover_n065.json at commit 709c30d) next to this file, then the n = 67
certificate (runs/fam-g-v1/found_n067_w1.json, committed in 12bd3fc) and converts it, without
retyping, to the {"n", "R", "runners"} template format gadget.template reads (cover_n067_tmpl.json).
Records sha256 of everything in boot_k.json. Standard library only."""
import hashlib
import json
import os
import sys
import time
import urllib.request

REPO = "munimtechnologies/shifted-lonely-runner"
C39 = "709c30df3b1bf205d0f5161d883e034e75c04fa8"
C40 = "12bd3fcc449418728450cf93f7daee58d59f92f2"
FILES = ["check65.py", "fam_g.py", "fetch_h.py", "cover_n065.json"]
HERE = os.path.dirname(os.path.abspath(__file__))


def fetch(url, tries, wait):
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mv2-research-fetch"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except Exception as ex:  # noqa: BLE001
            last = ex
            time.sleep(wait)
    sys.exit("could not fetch %s: %r" % (url, last))


def main():
    rec = {}
    for name in FILES:
        data = fetch("https://raw.githubusercontent.com/%s/%s/%s" % (REPO, C39, name), 10, 30)
        with open(os.path.join(HERE, name), "wb") as fh:
            fh.write(data)
        rec[name] = {"commit": C39, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        print("fetched", name, len(data), flush=True)
    url = "https://raw.githubusercontent.com/%s/%s/runs/fam-g-v1/found_n067_w1.json" % (REPO, C40)
    raw = fetch(url, 10, 60)
    rec["found_n067_w1.json"] = {"commit": C40, "bytes": len(raw),
                                 "sha256": hashlib.sha256(raw).hexdigest()}
    c = json.loads(raw.decode("utf-8"))["cert"]
    assert c["n"] == 67 and len(c["runners"]) == 67 and c["R"] == "1/68"
    assert max(int(w) for w, _ in c["runners"]) == 340
    with open(os.path.join(HERE, "cover_n067_tmpl.json"), "w", encoding="utf-8") as fh:
        json.dump({"n": c["n"], "R": c["R"], "runners": c["runners"]}, fh, indent=1)
    with open(os.path.join(HERE, "boot_k.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1, sort_keys=True)
    print("template written from found_n067_w1.json; sha256 %s" % rec["found_n067_w1.json"]["sha256"],
          flush=True)


if __name__ == "__main__":
    main()
