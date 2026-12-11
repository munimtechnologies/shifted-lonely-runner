# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""fetch_h.py: fetch what route 39 needs, next to this file, and record sha256 in fetched.json.

Required (the run stops if one is missing or lacks its marker):
  MV2's search code exactly as committed (633f7f5) and fam_f.py as committed (0874085), used only
  by fam_g.py (route 39b). check65.py (route 39a) imports none of them.
Optional controls (recorded, never fatal), saved in ctl/:
  Zehao Ma's n = 64 and 66 certificates from Zenodo (10.5281/zenodo.25010443, CC BY 4.0, read as
  data only); MV2's earlier certificates for 63 (Callens's construction), 79, 80, 82, 83 from the
  repository's main branch; and runs/fam-f-v1/found_n065_w0.json, the file the search wrote, so
  check65.py can confirm cover_n065.json is a faithful copy of it.
Standard library only."""
import hashlib
import json
import os
import sys
import urllib.request

REPO = "munimtechnologies/shifted-lonely-runner"
C24 = "633f7f5db4bca44d3a9b5466815bdde2c41d755a"
C37 = "087408587e98ac64e7fbaad6b6bc4ba745b2bad9"
REQUIRED = {
    "gadget.py": (C24, "def start_config("),
    "md80.py": (C24, "def finish("),
    "chain.py": (C24, "def load_cert("),
    "anneal58.py": (C24, "VERSION = 3"),
    "grow80.py": (C24, "VERSION = 1"),
    "pair58.py": (C24, "import anneal58"),
    "verify_cover.py": (C24, "def check_certificate("),
    "cover_n080.json": (C24, "\"runners\""),
    "fam_f.py": (C37, "def start_config_f("),
}
MA_URL = "https://zenodo.org/api/records/25010443/files/slr_n64_n66_lean4_certs.json/content"
CONTROLS = ["cover_n063_simple.json", "cover_n079.json", "cover_n080.json", "cover_n082.json",
            "cover_n083.json", "runs/fam-f-v1/found_n065_w0.json"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mv2-research-fetch"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def save(path, data):
    with open(path, "wb") as fh:
        fh.write(data)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ctl = os.path.join(here, "ctl")
    os.makedirs(ctl, exist_ok=True)
    rec = {"required": {}, "controls": {}}
    bad = []
    for name, (commit, marker) in REQUIRED.items():
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (REPO, commit, name)
        try:
            data = get(url)
        except Exception as ex:  # noqa: BLE001
            rec["required"][name] = {"url": url, "error": repr(ex)}
            bad.append(name)
            continue
        save(os.path.join(here, name), data)
        ok = marker in data.decode("utf-8")
        rec["required"][name] = {"commit": commit, "bytes": len(data), "marker_ok": ok,
                                 "sha256": hashlib.sha256(data).hexdigest()}
        if not ok:
            bad.append(name)
    try:
        data = get(MA_URL)
        save(os.path.join(ctl, "ma_certs.json"), data)
        rec["controls"]["ma_certs.json"] = {"url": MA_URL, "bytes": len(data),
                                            "sha256": hashlib.sha256(data).hexdigest(),
                                            "licence": "CC BY 4.0, Zehao Ma"}
    except Exception as ex:  # noqa: BLE001
        rec["controls"]["ma_certs.json"] = {"url": MA_URL, "error": repr(ex)}
    for path in CONTROLS:
        url = "https://raw.githubusercontent.com/%s/main/%s" % (REPO, path)
        try:
            data = get(url)
            save(os.path.join(ctl, os.path.basename(path)), data)
            rec["controls"][path] = {"url": url, "bytes": len(data),
                                     "sha256": hashlib.sha256(data).hexdigest()}
        except Exception as ex:  # noqa: BLE001
            rec["controls"][path] = {"url": url, "error": repr(ex)}
    for name in ("check65.py", "test_check65.py", "fam_g.py", "test_fam_g.py", "cover_n065.json"):
        p = os.path.join(here, name)
        if os.path.exists(p):
            with open(p, "rb") as fh:
                rec["required"][name] = {"sha256": hashlib.sha256(fh.read()).hexdigest(), "local": True}
    with open(os.path.join(here, "fetched.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1, sort_keys=True)
    print(json.dumps(rec, sort_keys=True))
    # --soft (route 39a, the checker): check65.py needs none of the required files, so a failed
    # download must not stop it
    if bad and "--soft" not in sys.argv[1:]:
        sys.exit("required file missing or marker missing: %s" % bad)


if __name__ == "__main__":
    main()
