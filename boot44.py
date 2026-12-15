# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
"""boot44.py: setup step of route 44 job a-v2. Fetches lpnear.py (committed to main right after
the run that wrote this file, so it retries up to --wait minutes), then runs its own fetch step
(lpshift.py, verify_cover.py, cover_n083.json and the 78 near_nNNN.json files, also with retry).
Standard library only."""
import os
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://raw.githubusercontent.com/munimtechnologies/shifted-lonely-runner/main/lpnear.py"


def main():
    wait = float(sys.argv[1]) if len(sys.argv) > 1 else 90.0
    end = time.time() + 60.0 * wait
    rounds = 0
    while True:
        rounds += 1
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "mv2-slr-route44"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if b"route 44" in data and b"def fetch(" in data:
                with open(os.path.join(HERE, "lpnear.py"), "wb") as fh:
                    fh.write(data)
                print("boot44: lpnear.py fetched, %d bytes, round %d" % (len(data), rounds), flush=True)
                break
        except Exception as ex:  # noqa: BLE001
            print("boot44 round %d: %r" % (rounds, ex), flush=True)
        if time.time() > end:
            print("boot44: lpnear.py not on main after the wait", flush=True)
            sys.exit(2)
        time.sleep(120)
    rc = subprocess.call([sys.executable, os.path.join(HERE, "lpnear.py"), "--fetch", "--wait", "90"])
    print("boot44: lpnear --fetch exit=%d" % rc, flush=True)
    sys.exit(rc)


if __name__ == "__main__":
    main()
