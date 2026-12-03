#!/bin/bash
# MV2 route 22/23: kernel-only Lean check of the 80-runner certificate cover_n080.json
# (PREREG_rules_bb.md, same generator and proof as the 79: gen_lean_cover.py v5, SLRCover.lean v3,
# SLRSharp.lean v2). Made with AI agents working in MV2's name (MV2, Munim, Inc.). Apache-2.0.
# Runs on Inspiron from ~/mv2-lean/v8.
export PATH="$HOME/.elan/bin:$PATH"
V=$HOME/mv2-lean/v8
O=$HOME/mv2-lean/out8
P=$HOME/mv2-lean/slrproof
mkdir -p "$O"
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/start.txt"
cd "$V"
python3 gen_lean_cover.py cover_n080.json --name SLR80K --out "$P/SLR80K.lean" --core "$V/SLRCover.lean" --sharp-core "$V/SLRSharp.lean" --kernel > "$O/gen80k.json" 2>&1
echo gen_exit=$? >> "$O/gen80k.json"
cd "$P"
if [ -f SLR80K.lean ]; then
  ( /usr/bin/time -v timeout 8h systemd-run --user --scope -p CPUWeight=1 -p MemoryMax=11G "$HOME/.elan/bin/lake" env lean SLR80K.lean ) > "$O/SLR80K.log" 2>&1
  echo lean_exit=$? >> "$O/SLR80K.log"
  cp SLR80K.lean "$O/"
else
  echo "missing SLR80K.lean (generator did not write it)" > "$O/SLR80K.log"
fi
sha256sum "$P"/SLR80K.lean "$V"/* > "$O/sha256.txt" 2>&1
( "$HOME/.elan/bin/lake" env lean --version; cat lean-toolchain ) > "$O/versions.txt" 2>&1
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/DONE8.txt"
