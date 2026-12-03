# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Download the modules md80.py builds on from MV2's public repository at a pinned commit
(0990fc3, long80 v1, which holds anneal58 v3, pair58 v1, grow80 v1, verify_cover and the 79-runner
certificate; PREREG_rules_ba.md) into the folder of this script, check that each is the expected
file, and print their sha256 sums (also written to fetch_md80.txt)."""
import hashlib
import json
import os
import urllib.request

SHA = "0990fc38caf999944b976ada73a8f57cf2f2f429"
BASE = "https://raw.githubusercontent.com/munimtechnologies/shifted-lonely-runner/%s/" % SHA
FILES = {
    "anneal58.py": ("VERSION = 3", "def chain_polish", "def exact_margin", "def float_gaps"),
    "pair58.py": ("VERSION = 1", "def ratchet2"),
    "grow80.py": ("VERSION = 1", "def best_shift", "def add_scores", "def exact_cover"),
    "verify_cover.py": ("def first_gap", "def check_certificate"),
    "cover_n079.json": ("runners",),
}
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    lines = ["commit %s" % SHA]
    for name, musts in FILES.items():
        req = urllib.request.Request(BASE + name, headers={"User-Agent": "shifted-lonely-runner-md80"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        text = data.decode("utf-8")
        for must in musts:
            if must not in text:
                raise SystemExit("%s is not the expected file: missing %r" % (name, must))
        if name.endswith(".json"):
            c = json.loads(text)
            if int(c["n"]) != 79 or len(c["runners"]) != 79:
                raise SystemExit("cover_n079.json is not the 79-runner certificate")
        with open(os.path.join(HERE, name), "wb") as fh:
            fh.write(data)
        lines.append("%s bytes=%d sha256=%s" % (name, len(data), hashlib.sha256(data).hexdigest()))
    with open(os.path.join(HERE, "fetch_md80.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
