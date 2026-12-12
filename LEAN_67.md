# LEAN_67: kernel-only Lean check of the n = 67 shifted Lonely Runner candidate

Run 2026-12-12 00:01-00:13 UTC on MV2's own Linux machine (Inspiron), route 40c of
[PREREG_rules_bt.md](PREREG_rules_bt.md), with the same pipeline as 65, 79, 80, 82 and 83
([LEAN_65.md](LEAN_65.md), [LEAN.md](LEAN.md), [LEAN_80.md](LEAN_80.md), [LEAN_8283.md](LEAN_8283.md)):
`gen_lean_cover.py` v5 (`--kernel`), `SLRCover.lean` v3 and `SLRSharp.lean` v2 in [lean/](lean/), and
[run67k.sh](run67k.sh), which first converts the file the search wrote,
[runs/fam-g-v1/found_n067_w1.json](runs/fam-g-v1/found_n067_w1.json), mechanically (no retyping) into
the generator's format ([runs/lean/v11/cover_n067.json](runs/lean/v11/cover_n067.json)). Made with AI
agents working in MV2's name; no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0
(text).

## What was proved

For the 67 speeds and exact rational shifts of the candidate (Zehao Ma's family V_67, the even speeds
2..134 without 8, 32 and 96, plus 3, 9 and 340 in place of 136), every real time t has some runner i
whose distance from v_i t + s_i to the nearest integer is below 1/68: the theorem
`SLR067K.not_shifted_lonely`, and `SLR067K.exact_gap` (the exact loneliest gap is
23870157/1625000000 = 0.0146893, below 1/68 = 0.0147059 by 457331/27625000000, with the sharpness
check; the loneliest time is t* = 548460323/13000000000). The proof is `decide +kernel` over 2,475
segments: 4 kernel decisions, no `native_decide`.

## Result

| item | value |
|---|---|
| Lean | 4.37.0-rc1 (commit 0b77e129), x86_64 Linux |
| conversion | `converted 67 runners`, convert_exit=0 |
| generator | exit 0 in 110 s; `ok`, `sharp`, `chain_check`, `distinct`, `gap_exact`, `covered` all true; 2,963 Lean lines; 273,078 characters in the main part |
| `lean_exit` | 0, no line containing "error" |
| axioms | `SLR067K.not_shifted_lonely` and `SLR067K.exact_gap` depend only on propext, Classical.choice, Quot.sound |
| time and memory | wall clock 9:52.97, user 347.8 s, peak resident 7,501,792 KB (cap 11 GB) |
| files | [runs/lean/v11/](runs/lean/v11/): SLR067K.lean, SLR067K.log, gen067k.json, convert067.txt, cover_n067.json, sha256.txt, versions.txt |

sha256 of the generated `SLR067K.lean`: 403839f329833140b0fa9c15dfef2d2729cea0cb2102212b21c563652e71c2af;
of `found_n067_w1.json` as copied to Inspiron: 19b95022dcc21f735dc1855df46d9ca2f7d0eb8cc548f8f857b3e8bf687f5c0d;
of the converted `cover_n067.json`: efb602eadc124358cf6e9ad03118200360982159c819de69e3edfb5a889ab525.

## Grade

PREREG_rules_bt.md **BT-4 held** (Lean exits 0 with the three standard axioms only; we gave it 88%).
BT-1 to BT-3 (the standalone run of the independent checker `check65.py` on the published file,
`chk67.py`, job `slr-chk67-v1`) had not run when this was written; it is waiting for memory in the
job queue. By the rule in PREREG_rules_bt.md, n = 67 is called a counterexample only when BT-1 and
BT-3 also hold. Until then it is a candidate that has passed three checks: `verify_cover.py` and
`check65.first_uncovered` inside the search job, and this kernel proof.

## Limits

Lean checks the statement the generator writes, and the generator is MV2's own (the same generator and
core files that were kernel-checked on 65, 79, 80, 82 and 83). A result about one size of the shifted
variant only; it says nothing about the classical Lonely Runner Conjecture.
