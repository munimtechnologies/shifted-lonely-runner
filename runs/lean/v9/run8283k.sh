#!/bin/bash
# MV2 route 24: kernel-only Lean checks of the 82- and 83-runner certificates cover_n082.json and
# cover_n083.json, one after the other (each ~8 GB), with the same generator and proof files as the
# 79 and 80: gen_lean_cover.py v5, SLRCover.lean v3, SLRSharp.lean v2.
# Made with AI agents working in MV2's name (MV2, Munim, Inc.). Apache-2.0.
# Runs on Inspiron from ~/mv2-lean/v9.
export PATH="$HOME/.elan/bin:$PATH"
V=$HOME/mv2-lean/v9
O=$HOME/mv2-lean/out9
P=$HOME/mv2-lean/slrproof
mkdir -p "$O"
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/start.txt"
for N in 082 083; do
  K=SLR${N}K
  cd "$V"
  python3 gen_lean_cover.py cover_n$N.json --name $K --out "$P/$K.lean" --core "$V/SLRCover.lean" --sharp-core "$V/SLRSharp.lean" --kernel > "$O/gen${N}k.json" 2>&1
  echo gen_exit=$? >> "$O/gen${N}k.json"
  cd "$P"
  if [ -f $K.lean ]; then
    ( /usr/bin/time -v timeout 8h systemd-run --user --scope -p CPUWeight=1 -p MemoryMax=11G "$HOME/.elan/bin/lake" env lean $K.lean ) > "$O/$K.log" 2>&1
    echo lean_exit=$? >> "$O/$K.log"
    cp $K.lean "$O/"
  else
    echo "missing $K.lean (generator did not write it)" > "$O/$K.log"
  fi
  date -u +%Y-%m-%dT%H:%M:%SZ > "$O/done_$N.txt"
done
sha256sum "$P"/SLR082K.lean "$P"/SLR083K.lean "$V"/* > "$O/sha256.txt" 2>&1
( "$HOME/.elan/bin/lake" env lean --version; cat lean-toolchain ) > "$O/versions.txt" 2>&1
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/DONE9.txt"
