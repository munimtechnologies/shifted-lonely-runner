#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
# Long runs Z1i and Z6 (PREREG_rules_at.md) on a Linux machine with a Python venv that has
# ortools and numpy. Files in $J: lns19z.py, test_lns19z.py, fetch_deps_z1.py, z6n80.py.
set -u
J="$HOME/mv2-slr/zat"
O="$HOME/mv2-slr/out-zat"
PY="$HOME/mv2-slr/venv/bin/python"
mkdir -p "$O/z1i" "$O/z6" "$O/smoke"
cd "$J" || exit 2
date -u +"START %Y-%m-%dT%H:%M:%SZ" > "$O/start.txt"
"$PY" fetch_deps_z1.py > "$O/fetch.txt" 2>&1; echo "fetch_exit=$?" >> "$O/fetch.txt"
"$PY" -m py_compile z6n80.py > "$O/compile.txt" 2>&1; echo "compile_exit=$?" >> "$O/compile.txt"
"$PY" -m unittest -v test_lns19z > "$O/tests.txt" 2>&1; echo "tests_exit=$?" >> "$O/tests.txt"
# smoke test of the Z6 driver (about 4 minutes)
timeout 15m "$PY" z6n80.py --out-dir "$O/smoke" --minutes 4 --workers 2 --starts 1 > "$O/smoke.txt" 2>&1
echo "smoke_exit=$?" >> "$O/smoke.txt"
date -u +"SMOKE_DONE %Y-%m-%dT%H:%M:%SZ" >> "$O/start.txt"
if grep -q "tests_exit=0" "$O/tests.txt"; then
  ( time timeout 11h systemd-run --user --scope -p MemoryMax=4G nice -n 19 \
      "$PY" lns19z.py --out-dir "$O/z1i" --minutes 600 --workers 3 --seed 61 ) > "$O/z1i.log" 2>&1
  echo "z1i_exit=$?" >> "$O/z1i.log"
  date -u +"Z1I_DONE %Y-%m-%dT%H:%M:%SZ" >> "$O/start.txt"
  if grep -q "smoke_exit=0" "$O/smoke.txt"; then
    ( time timeout 5h systemd-run --user --scope -p MemoryMax=4G nice -n 19 \
        "$PY" z6n80.py --out-dir "$O/z6" --minutes 240 --workers 3 --seed 80 --starts 3 ) > "$O/z6.log" 2>&1
    echo "z6_exit=$?" >> "$O/z6.log"
  fi
fi
date -u +"DONE %Y-%m-%dT%H:%M:%SZ" > "$O/DONE.txt"
