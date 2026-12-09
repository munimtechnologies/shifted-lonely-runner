# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Fetch what route 37 needs, next to this file, and record sha256 in fetched.json:
MV2's published search and checker code exactly as committed (633f7f5), and Zehao Ma's
certificate file for n = 64 and 66 from Zenodo (10.5281/zenodo.25010443, CC BY 4.0), read as
data only (none of Ma's code is fetched or run). Standard library only."""
import hashlib
import json
import os
import sys
import urllib.request

REPO = "munimtechnologies/shifted-lonely-runner"
COMMIT = "633f7f5db4bca44d3a9b5466815bdde2c41d755a"
FILES = {
    "gadget.py": "def start_config(",
    "md80.py": "def finish(",
    "chain.py": "def load_cert(",
    "anneal58.py": "VERSION = 3",
    "grow80.py": "VERSION = 1",
    "pair58.py": "import anneal58",
    "verify_cover.py": "def check_certificate(",
    "cover_n080.json": "\"runners\"",
}
MA_URL = "https://zenodo.org/api/records/25010443/files/slr_n64_n66_lean4_certs.json/content"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mv2-research-fetch"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    rec = {"files": {}}
    bad = []
    for name, marker in FILES.items():
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (REPO, COMMIT, name)
        data = get(url)
        with open(os.path.join(here, name), "wb") as fh:
            fh.write(data)
        ok = marker in data.decode("utf-8")
        rec["files"][name] = {"commit": COMMIT, "bytes": len(data),
                              "sha256": hashlib.sha256(data).hexdigest(), "marker_ok": ok}
        if not ok:
            bad.append(name)
    data = get(MA_URL)
    with open(os.path.join(here, "ma_certs.json"), "wb") as fh:
        fh.write(data)
    ok = b"\"certificates\"" in data
    rec["files"]["ma_certs.json"] = {"url": MA_URL, "bytes": len(data),
                                     "sha256": hashlib.sha256(data).hexdigest(), "marker_ok": ok,
                                     "licence": "CC BY 4.0, Zehao Ma"}
    if not ok:
        bad.append("ma_certs.json")
    for name in ("fam_f.py", "test_fam_f.py"):
        path = os.path.join(here, name)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                rec["files"][name] = {"sha256": hashlib.sha256(fh.read()).hexdigest()}
    with open(os.path.join(here, "fetched.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1, sort_keys=True)
    print(json.dumps(rec, sort_keys=True))
    if bad:
        sys.exit("marker missing in %s" % bad)


if __name__ == "__main__":
    main()
