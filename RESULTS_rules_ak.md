# Results, route 19x step 3: the 79-runner counterexample checked by Lean's kernel alone

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~12:30 UTC). Grades
[PREREG_rules_ak.md](PREREG_rules_ak.md) (written 2026-11-30 ~22:40 UTC, before the run).

## Outcome

**Lean's kernel accepts the published 79-runner certificate [cover_n079.json](cover_n079.json)
with no error and no `native_decide`.** `#print axioms` lists only `propext`,
`Classical.choice` and `Quot.sound` for both final theorems:

- `SLR79K.not_shifted_lonely`: the 79 speeds are distinct positive integers, and at every real
  time some runner is strictly closer than 1/80 to an integer (proved through the bound
  82/6561 <= 1/80 - 1/524880);
- `SLR79K.exact_gap`: every real time is covered at radius 82/6561, and at
  t* = 6479/13122 every runner is at least 82/6561 from every integer, so the loneliest moment
  of this configuration is exactly 82/6561.

All four finite checks (`chain_ok` over 3,433 segments, `runners_nodup`, `runners_pos`,
`sharp_ok`) are proved by `decide +kernel`. The checked file is
[runs/lean/v6/SLR79K.lean](runs/lean/v6/SLR79K.lean) (sha256
8f8662d87fbd03bc5b06c0d814ac24093e5c8ceb9bc694f37106addf9cc42b0c); its 79 runners are
cover_n079.json entry for entry (compared line by line on 2026-12-02), not the later
cert_j80d9.json that the native_decide proof of [LEAN.md](LEAN.md) used.

Run: MV2's Linux machine (Inspiron), Lean 4.37.0-rc1, Mathlib 22acaf03 (the same project as the
runs of RESULTS_rules_ag.md), started 2026-12-02 08:40:42 UTC, done 08:49:40 UTC. Lean wall clock
7 min 49.66 s, user CPU 335.27 s, peak resident memory 7,913,176 kB (7.55 GiB) under an 8 GB cap.
Logs in [runs/lean/v6/](runs/lean/v6/).

## Grades

| id | prediction | prob. | result |
|---|---|---|---|
| K-S0 | version-5 test_gen_lean_cover passes in the publish gate on the first try | 85% | **YES** (committed with release v0.55.0, 2026-11-30 22:31 UTC) |
| K-G1 | generator: ok, exact gap with 82/6561 <= gap < 1/80, sharp true, native_decide_uses 0, kernel_decide_uses 4, gen_exit 0; gap, t_star and segment count equal the second try's gen79p.json | must | **PASS on every checkable part**: ok true, gap 82/6561 exact, margin 1/524880 below 1/80, sharp true, native_decide_uses 0, kernel_decide_uses 4, gen_exit 0, t_star 6479/13122, 3,433 segments. **The comparison with gen79p.json could not be made**: the second try (PREREG/RESULTS_rules_ai/aj) never ran, so gen79p.json does not exist. The gap and t_star equal those printed for cert_j80d9.json (82/6561 at 6479/13122, RESULTS_rules_ag.md); the segment count differs (3,433 here, 3,443 there), as expected for a different configuration. |
| K-1 | Lean checks SLR79K.lean with no error (lean_exit 0) | 45% | **YES** |
| K-2 | `#print axioms SLR79K.not_shifted_lonely` lists exactly propext, Classical.choice, Quot.sound | 50% | **YES** |
| K-3 | the same three axioms, and nothing else, for `SLR79K.exact_gap` | 40% | **YES** (this also means the sharpness tail version 2 is accepted; its own native_decide run, the second try, never took place) |
| K-4a | the Lean run finishes within 3 h of wall time | 55% | **YES** (7.8 min) |
| K-4b | peak resident memory under 8 GB (not stopped by the cap) | 65% | **YES**, narrowly: 7.55 GiB of 8 GiB |

Calibration: all five probabilistic predictions came true; we were too pessimistic about the
kernel (45-50% for K-1/K-2). None of the pre-registered failure classes (a), (b), (c) occurred.

## What this changes

- The two known shifted counterexamples inside 58..94, Callens's n = 63
  ([Zenodo 24051700](https://zenodo.org/records/24051700)) and our n = 79, now both have Lean
  proofs that trust only Lean's kernel and the three standard axioms, the standard of
  [solved-conjectures PR #755](https://github.com/1337isnot1337/solved-conjectures/pull/755) for
  18..57. Callens's record describes its kernel check of the covering statement; we have not
  re-run it.
- For n = 79 the exact loneliest moment (82/6561, attained at 6479/13122) is now part of the
  kernel-checked statement, as the 18..57 proofs do for their exact maxima.
- The kernel check took about as long as the native_decide one (7.8 min against 6.7 min) but
  needed 1.7 times the memory (7.55 GiB against 4.5 GiB).

## Limits

One explicit configuration. A kernel check still trusts Lean's kernel and the Mathlib
definitions used in the statement (reals, absolute value, integer casts); the statement was read
by us, not by a human expert. Mathlib was a development revision (22acaf03), recorded. Nothing
here bears on the other open sizes 58..62, 64..78, 80..94 or on the original Lonely Runner
Conjecture.
