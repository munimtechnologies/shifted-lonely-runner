# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Fetch lrule.py v3 exactly as committed (f79a515) next to this file, so that route 32
(lrule_u.py) runs the published solver code unchanged. Writes fetched.json with the sha256.
Standard library only."""
import hashlib
import json
import os
import sys
import urllib.request

COMMIT = "f79a515e6a3731ca1ae016accde07c66202dedbf"
REPO = "munimtechnologies/shifted-lonely-runner"
FILES = ("lrule.py",)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    rec = {"commit": COMMIT, "files": {}}
    for name in FILES:
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (REPO, COMMIT, name)
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        with open(os.path.join(here, name), "wb") as fh:
            fh.write(data)
        rec["files"][name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    with open(os.path.join(here, "lrule.py"), "r", encoding="utf-8") as fh:
        src = fh.read()
    rec["version3"] = "VERSION = 3" in src
    for name in ("lrule_u.py", "test_lrule_u.py"):
        path = os.path.join(here, name)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                rec["files"][name] = {"sha256": hashlib.sha256(fh.read()).hexdigest()}
    with open(os.path.join(here, "fetched.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1, sort_keys=True)
    print(json.dumps(rec, sort_keys=True))
    if not rec["version3"]:
        sys.exit("lrule.py at %s is not version 3" % COMMIT)


if __name__ == "__main__":
    main()
