# LEAN_65: kernel-only Lean check of the n = 65 shifted Lonely Runner counterexample

Run 2026-12-11 00:12-00:19 UTC on MV2's own Linux machine (Inspiron), with the same pipeline as
the 79, 80, 82 and 83 ([LEAN.md](LEAN.md), [LEAN_80.md](LEAN_80.md), [LEAN_8283.md](LEAN_8283.md)):
`gen_lean_cover.py` v5 (`--kernel`), `SLRCover.lean` v3 and `SLRSharp.lean` v2 in [lean/](lean/), the
certificate [cover_n065.json](cover_n065.json) and [run65k.sh](run65k.sh). Made with AI agents
working in MV2's name; no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0 (text).

## What was proved

For the 65 speeds and exact rational shifts in `cover_n065.json`, every real time t has some runner i
with distance from v_i t + s_i to the nearest integer below 1/66: the theorem
`SLR065K.not_shifted_lonely` (the 65 runners are not "lonely" at any time at the bound 1/66), and
`SLR065K.exact_gap` (the exact loneliest gap, 101012741/6700000000 = 0.015077 < 1/66 = 0.015152,
with the sharpness check). The proof is `decide +kernel` over 2,337 segments: 4 kernel decisions, no
`native_decide`.

## Result

| item | value |
|---|---|
| Lean | 4.37.0-rc1 (commit 0b77e129), x86_64 Linux |
| generator | exit 0 in 94 s; `ok`, `sharp`, `chain_check`, `distinct`, `gap_exact` all true; 2,820 Lean lines; 257,585 characters in the main part |
| `lean_exit` | 0, no line containing "error" |
| axioms | `SLR065K.not_shifted_lonely` and `SLR065K.exact_gap` depend only on propext, Classical.choice, Quot.sound |
| time and memory | wall clock 5:23.45, user 270.7 s, peak resident 7,356,480 KB (cap 11 GB) |
| files | [runs/lean/v10/](runs/lean/v10/): SLR065K.lean, SLR065K.log, gen065k.json, sha256.txt, versions.txt |

sha256 of the generated `SLR065K.lean`: de458457c9c29000c2a5c852e62501278a6ece69a1915e703f017a7dbc21c69f;
of `cover_n065.json` as fed to the generator: c6f0f240458ba0506c1e0c420504f57e068ca51dee217b67558ab112f5987ca6.

## Limits

Lean checks the statement the generator writes, and the generator is MV2's own (the same generator
and the same two core files that were kernel-checked on 79, 80, 82 and 83; the statement and the
cover are also checked by two separate exact programs, see [RESULTS_rules_bs.md](RESULTS_rules_bs.md)).
A result about one size of the shifted variant only.
