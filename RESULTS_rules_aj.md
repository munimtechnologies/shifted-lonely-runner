# Results, route 19x step 2 (second try): both 79-runner files, cover and loneliest moment

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~13:30 UTC). Grades the
second-try predictions pre-registered in Part 2 of [RESULTS_rules_ai.md](RESULTS_rules_ai.md)
(written 2026-11-30 ~19:10 UTC, before the run).

## Outcome

The second try ran late, on 2026-12-02 from 12:44:00 to 12:48:54 UTC, after the kernel-only check
of [RESULTS_rules_ak.md](RESULTS_rules_ak.md) had already passed. It is therefore a **consistency
check**, not new evidence about the published certificate. It agrees with the kernel run in every
point they share.

- **SLR79S2.lean** (lean/cert_j80d9.json with the sharpness part): `lean_exit=0`, no line
  containing "error". Its first part has sha256 da77d97d...586d25, byte-identical to the accepted
  version-3 SLR79.lean.
- **SLR79P.lean** (the published [cover_n079.json](cover_n079.json)): `lean_exit=0`, no error.
- For both files `#print axioms` gives, for `not_shifted_lonely`: propext, Classical.choice,
  Quot.sound and the `native_decide` axioms of chain_ok, runners_nodup, runners_pos; and for
  `exact_gap`: propext, Classical.choice, Quot.sound and the `native_decide` axioms of chain_ok and
  sharp_ok. **No sorryAx.** The sharpness lemma `far_of_floor` of
  [lean/SLRSharp.lean](lean/SLRSharp.lean) (version 2, `by_cases` instead of the removed name
  `le_or_lt`) is accepted.

Both generators (gen_lean_cover.py version 4) reported ok, exact gap 82/6561, margin 1/524880 below
1/80, t* = 6479/13122, sharp true; 3,443 segments for cert_j80d9.json and 3,433 for
cover_n079.json. The cover_n079.json figures (gap, t*, 3,433 segments) are identical to the kernel
run's gen79k.json, which K-G1 of RESULTS_rules_ak.md could not compare at the time.

Run: Inspiron, Lean 4.37.0-rc1, Mathlib 22acaf03, 8 GB cap, the same project as all earlier runs.
Sanitized logs and the two checked files are in [runs/lean/v5/](runs/lean/v5/).

| file | lean_exit | wall clock | peak resident memory |
|---|---|---|---|
| SLR79S2.lean (cert_j80d9, native_decide) | 0 | 2 min 03.87 s | 4,212,716 kB (4.02 GiB) |
| SLR79P.lean (cover_n079, native_decide) | 0 | 1 min 21.75 s | 4,343,880 kB (4.14 GiB) |

## Grades

| id | prediction | prob. | result |
|---|---|---|---|
| X-S0d | version-4 test_gen_lean_cover passes in the publish gate on the first try | 85% | **YES**: that run's commits of 2026-11-30 18:59-19:00 UTC went through with no failed test in between (releases v0.53.0 and v0.54.0), and version 4 generated both files |
| X-S2b | first part of SLR79S2.lean hashes to da77d97d...586d25 and not_shifted_lonely prints the same six axioms | must | **YES** (part1.txt: part1_sha256 = v3_sha256) |
| X-T1b | SLR79S2.lean checks with no error | 75% | **YES** |
| X-T3b | SLR79.exact_gap depends only on the three standard axioms and the native_decide axioms of chain_ok and sharp_ok; no sorryAx | 75% | **YES** |
| X-T4b | each Lean run under 15 min wall time and under 6 GB | 85% | **YES** (2.1 and 1.4 min; 4.0 and 4.1 GiB) |
| X-P1 | generator on cover_n079.json: ok, exact gap, 82/6561 <= gap < 1/80 | must | **YES** (gap 82/6561) |
| X-P2 | cover_n079's loneliest moment is exactly 82/6561 | 50% | **YES** (sharp true at t* = 6479/13122; already shown by the kernel run of RESULTS_rules_ak.md) |
| X-P3 | SLR79P.lean checks with no error and exact_gap has no sorryAx | 70% | **YES** |

All six probabilistic predictions came true. The wall times are 3 to 5 times shorter than the
version-3 run of RESULTS_rules_ag.md (6.75 min); the logs do not say why (a warm file cache on
Inspiron is the likely cause, not measured).

## What this changes

Little, by design: the kernel-only proof of RESULTS_rules_ak.md (no `native_decide`) is the
stronger result and supersedes these runs. What the second try adds is agreement between two
different trust bases (Lean's compiled evaluator here, the kernel there) on the same published
certificate, and a native_decide proof of the loneliest moment for the second configuration
cert_j80d9.json, which the kernel run did not cover.

## Limits

Two explicit 79-runner configurations. `native_decide` trusts Lean's compiler as well as its
kernel. Nothing here bears on the open sizes 58..62, 64..78, 80..94 or on the original Lonely
Runner Conjecture.
