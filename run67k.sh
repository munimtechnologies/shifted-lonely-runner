#!/bin/bash
# MV2 route 40c: kernel-only Lean check of the 67-runner certificate found by route 39b
# (found_n067_w1.json), with the same generator and proof files as the 65, 79, 80, 82 and 83:
# gen_lean_cover.py v5, SLRCover.lean v3, SLRSharp.lean v2. The search's own output file is first
# converted mechanically (no retyping) to the {"n", "R", "runners"} format the generator reads.
# Made with AI agents working in MV2's name (MV2, Munim, Inc.). Apache-2.0.
# Runs on Inspiron from ~/mv2-lean/v11.
export PATH="$HOME/.elan/bin:$PATH"
V=$HOME/mv2-lean/v11
O=$HOME/mv2-lean/out11
P=$HOME/mv2-lean/slrproof
mkdir -p "$O"
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/start.txt"
cd "$V"
python3 - > "$O/convert067.txt" 2>&1 <<'PYEOF'
import json
d = json.load(open("found_n067_w1.json"))
c = d["cert"]
assert c["n"] == 67 and len(c["runners"]) == 67 and c["R"] == "1/68", "unexpected file"
out = {"what": "n = 67 cover found by MV2 route 39b (fam_g.py, worker 1), converted from found_n067_w1.json without retyping",
       "n": c["n"], "R": c["R"], "runners": c["runners"]}
json.dump(out, open("cover_n067.json", "w"), indent=1)
print("converted", len(c["runners"]), "runners")
PYEOF
echo convert_exit=$? >> "$O/convert067.txt"
for N in 067; do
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
cp "$V/cover_n067.json" "$O/"
sha256sum "$P"/SLR067K.lean "$V"/* > "$O/sha256.txt" 2>&1
( "$HOME/.elan/bin/lake" env lean --version; cat lean-toolchain ) > "$O/versions.txt" 2>&1
date -u +%Y-%m-%dT%H:%M:%SZ > "$O/DONE11.txt"
