#!/bin/bash
# MV2 route 19x step 3: kernel-only Lean check (PREREG_rules_ak.md). Made with AI agents working in
# MV2's name (MV2, Munim, Inc.). Apache-2.0. Runs on Inspiron from ~/mv2-lean/v6.
export PATH="$HOME/.elan/bin:$PATH"
V=$HOME/mv2-lean/v6
O=$HOME/mv2-lean/out6
P=$HOME/mv2-lean/slrproof
mkdir -p "$O"
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/start.txt"
cd "$V"
# cover_n079.json (the published certificate), sharpness part, every finite check by decide +kernel
python3 gen_lean_cover.py cover_n079.json --name SLR79K --out "$P/SLR79K.lean" --core "$V/SLRCover.lean" --sharp-core "$V/SLRSharp.lean" --kernel > "$O/gen79k.json" 2>&1
echo gen_exit=$? >> "$O/gen79k.json"
cd "$P"
if [ -f SLR79K.lean ]; then
  ( /usr/bin/time -v timeout 5h systemd-run --user --scope -p CPUWeight=1 -p MemoryMax=8G "$HOME/.elan/bin/lake" env lean SLR79K.lean ) > "$O/SLR79K.log" 2>&1
  echo lean_exit=$? >> "$O/SLR79K.log"
  cp SLR79K.lean "$O/"
else
  echo "missing SLR79K.lean (generator did not write it)" > "$O/SLR79K.log"
fi
sha256sum "$P"/SLR79K.lean "$V"/* > "$O/sha256.txt" 2>&1
( "$HOME/.elan/bin/lake" env lean --version; cat lean-toolchain ) > "$O/versions.txt" 2>&1
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/DONE6.txt"
