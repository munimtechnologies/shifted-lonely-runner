# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Download the modules gadget.py builds on from MV2's public repository at a pinned commit
(aa43f10, chain v1, which holds anneal58 v3, pair58 v1, grow80 v1, md80 v1, chain v1,
verify_cover and the 79- and 80-runner certificates; PREREG_rules_bc.md) into the folder of this
script, check that each is the expected file, and print their sha256 sums (also written to
fetch_gadget.txt)."""
import hashlib
import json
import os
import urllib.request

SHA = "aa43f10875cff1037577298ac2877fa6e8f35485"
BASE = "https://raw.githubusercontent.com/munimtechnologies/shifted-lonely-runner/%s/" % SHA
FILES = {
    "anneal58.py": ("VERSION = 3", "def chain_polish", "def exact_margin", "def float_gaps"),
    "pair58.py": ("VERSION = 1",),
    "grow80.py": ("VERSION = 1", "def best_shift", "def add_scores", "def exact_cover"),
    "md80.py": ("VERSION = 1", "def descend", "def search", "def finish"),
    "chain.py": ("VERSION = 1", "def load_cert", "def remove_scores", "def polish"),
    "verify_cover.py": ("def check_certificate",),
    "cover_n079.json": ("runners",),
    "cover_n080.json": ("runners",),
}
SIZES = {"cover_n079.json": 79, "cover_n080.json": 80}
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    lines = ["commit %s" % SHA]
    for name, musts in FILES.items():
        req = urllib.request.Request(BASE + name, headers={"User-Agent": "shifted-lonely-runner-gadget"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        text = data.decode("utf-8")
        for must in musts:
            if must not in text:
                raise SystemExit("%s is not the expected file: missing %r" % (name, must))
        if name in SIZES:
            c = json.loads(text)
            if int(c["n"]) != SIZES[name] or len(c["runners"]) != SIZES[name]:
                raise SystemExit("%s is not the expected certificate" % name)
        with open(os.path.join(HERE, name), "wb") as fh:
            fh.write(data)
        lines.append("%s bytes=%d sha256=%s" % (name, len(data), hashlib.sha256(data).hexdigest()))
    with open(os.path.join(HERE, "fetch_gadget.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
