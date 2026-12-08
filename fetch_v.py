# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Fetch the published solver code that route 33 builds on, exactly as committed, next to this
file: lrule.py v3 (f79a515), lrule_u.py (8b2aaae), lrule_t.py and cnf_check.py (5a80dfa).
Writes fetched.json with the sha256 of every file. Standard library only."""
import hashlib
import json
import os
import sys
import urllib.request

REPO = "munimtechnologies/shifted-lonely-runner"
PINS = (
    ("lrule.py", "f79a515e6a3731ca1ae016accde07c66202dedbf"),
    ("lrule_u.py", "8b2aaaedb61dd9ebc8dd4e67443217e2e773e482"),
    ("lrule_t.py", "5a80dfa33c3b5062a5b589dc674bd77fb3696bc8"),
    ("cnf_check.py", "5a80dfa33c3b5062a5b589dc674bd77fb3696bc8"),
)
MARKERS = {"lrule.py": "VERSION = 3", "lrule_u.py": "def layer_cut(",
           "lrule_t.py": "def smooth_top(", "cnf_check.py": "def to_cnf("}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    rec = {"files": {}}
    bad = []
    for name, commit in PINS:
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (REPO, commit, name)
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        with open(os.path.join(here, name), "wb") as fh:
            fh.write(data)
        ok = MARKERS[name] in data.decode("utf-8")
        rec["files"][name] = {"commit": commit, "bytes": len(data),
                              "sha256": hashlib.sha256(data).hexdigest(), "marker_ok": ok}
        if not ok:
            bad.append(name)
    for name in ("lrule_v.py", "test_lrule_v.py", "cnf_v.py"):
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
