# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Download probe_y4_lib.py (route 19z, pre-registered in PREREG_rules_an.md, release v0.58.0) from
MV2's public repository into the working folder, and check that it is the expected file."""
import hashlib
import urllib.request

URL = "https://raw.githubusercontent.com/munimtechnologies/shifted-lonely-runner/main/probe_y4_lib.py"

req = urllib.request.Request(URL, headers={"User-Agent": "shifted-lonely-runner-z1"})
with urllib.request.urlopen(req, timeout=60) as resp:
    data = resp.read()
text = data.decode("utf-8")
for must in ("K = 25920", "def perturbed79", "def solve_points", "def fetch_callens",
             "CALLENS_SHA256 = \"9ee9c38f"):
    if must not in text:
        raise SystemExit("probe_y4_lib.py is not the expected file: missing %r" % must)
with open("probe_y4_lib.py", "wb") as fh:
    fh.write(data)
print("probe_y4_lib.py bytes=%d sha256=%s" % (len(data), hashlib.sha256(data).hexdigest()))
