# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""boot_h.py: route 40b set-up (PREREG_rules_bt.md). Fetches the already committed route-39 code
(check65.py, fam_g.py, fetch_h.py, cover_n065.json at commit 709c30d) next to this file, then the
n = 67 certificate the search wrote (runs/fam-g-v1/found_n067_w1.json on main, polled for up to 90
minutes because it is committed right after the run that files this job) and converts it to the
{"n", "R", "runners"} template format (cover_n067_tmpl.json), the format gadget.template read for
cover_n065.json. Standard library only."""
import json
import os
import sys
import time
import urllib.request

REPO = "munimtechnologies/shifted-lonely-runner"
C39 = "709c30df3b1bf205d0f5161d883e034e75c04fa8"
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
    for name in FILES:
        data = fetch("https://raw.githubusercontent.com/%s/%s/%s" % (REPO, C39, name), 10, 30)
        with open(os.path.join(HERE, name), "wb") as fh:
            fh.write(data)
        print("fetched", name, len(data), flush=True)
    raw = fetch("https://raw.githubusercontent.com/%s/main/runs/fam-g-v1/found_n067_w1.json" % REPO,
                45, 120)
    c = json.loads(raw.decode("utf-8"))["cert"]
    assert c["n"] == 67 and len(c["runners"]) == 67 and c["R"] == "1/68"
    with open(os.path.join(HERE, "cover_n067_tmpl.json"), "w", encoding="utf-8") as fh:
        json.dump({"n": c["n"], "R": c["R"], "runners": c["runners"]}, fh, indent=1)
    print("template written from found_n067_w1.json", flush=True)


if __name__ == "__main__":
    main()
