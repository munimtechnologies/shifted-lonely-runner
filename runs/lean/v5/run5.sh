#!/bin/bash
# MV2 route 19x step 2, second try (RESULTS_rules_ai.md, part 2). Made with AI agents working in
# MV2's name (MV2, Munim, Inc.). Apache-2.0. Runs on Inspiron from ~/mv2-lean/v5.
export PATH="$HOME/.elan/bin:$PATH"
V=$HOME/mv2-lean/v5
O=$HOME/mv2-lean/out5
P=$HOME/mv2-lean/slrproof
mkdir -p "$O"
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/start.txt"
cd "$V"
# 1. cert_j80d9 with the sharpness part
python3 gen_lean_cover.py cert_j80d9.json --name SLR79 --out "$P/SLR79S2.lean" --core "$V/SLRCover.lean" --sharp-core "$V/SLRSharp.lean" > "$O/gen79s2.json" 2>&1
echo gen_exit=$? >> "$O/gen79s2.json"
# part 1 must be byte-identical to the accepted version-3 file
if [ -f "$P/SLR79S2.lean" ]; then
  N=$(stat -c %s "$P/SLR79.lean")
  echo "part1_sha256=$(head -c "$N" "$P/SLR79S2.lean" | sha256sum | cut -d' ' -f1)" > "$O/part1.txt"
  echo "v3_sha256=$(sha256sum < "$P/SLR79.lean" | cut -d' ' -f1)" >> "$O/part1.txt"
fi
# 2. cover_n079 (the published certificate) with the sharpness part
python3 gen_lean_cover.py cover_n079.json --name SLR79P --out "$P/SLR79P.lean" --core "$V/SLRCover.lean" --sharp-core "$V/SLRSharp.lean" > "$O/gen79p.json" 2>&1
echo gen_exit=$? >> "$O/gen79p.json"
cd "$P"
for F in SLR79S2 SLR79P; do
  if [ -f "$F.lean" ]; then
    ( /usr/bin/time -v timeout 3h systemd-run --user --scope -p CPUWeight=1 -p MemoryMax=8G "$HOME/.elan/bin/lake" env lean "$F.lean" ) > "$O/$F.log" 2>&1
    echo lean_exit=$? >> "$O/$F.log"
    cp "$F.lean" "$O/"
  else
    echo "missing $F.lean (generator did not write it)" > "$O/$F.log"
  fi
done
sha256sum "$P/SLR79.lean" "$P"/SLR79S2.lean "$P"/SLR79P.lean "$V"/* > "$O/sha256.txt" 2>&1
( "$HOME/.elan/bin/lake" env lean --version; cat lean-toolchain ) > "$O/versions.txt" 2>&1
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/DONE5.txt"
