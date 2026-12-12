#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.
# Route 41 on Inspiron (PREREG_rules_bu.md, moved by PREREG_rules_bv.md). Start with:
#   systemd-run --user -p CPUWeight=1 --unit mv2-slr-k41 /bin/bash $HOME/mv2-slr/k41/code/runk41.sh
# Writes everything under $HOME/mv2-slr/k41; ends by itself (search 400 min).
set -u
B="$HOME/mv2-slr/k41"
mkdir -p "$B/out"
cd "$B/code" || exit 1
date -u +%Y-%m-%dT%H:%M:%SZ > "$B/start.txt"
python3 --version >> "$B/start.txt" 2>&1
python3 boot_k.py > "$B/boot.log" 2>&1
echo "boot_exit=$?" >> "$B/boot.log"
python3 fetch_h.py > "$B/fetch.log" 2>&1
echo "fetch_exit=$?" >> "$B/fetch.log"
python3 fam_k.py --c 5 --groups 69,73,61,77,62/71,74,68,70,72 --out "$B/out" --minutes 400 \
  --seed 41 --per-size 50 --template cover_n067_tmpl.json > "$B/run.log" 2>&1
echo "fam_k_exit=$? at $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$B/DONE.txt"
