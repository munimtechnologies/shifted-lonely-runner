# Pre-registration, route 19x step 3: the 79-runner counterexample checked by Lean's kernel alone

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-11-30 (~22:40 UTC), before any
run of the files below. To be graded in RESULTS_rules_ak.md (or the first free RESULTS letter
after RESULTS_rules_aj.md, which grades the second try of PREREG/RESULTS_rules_ai.md).

## Why, and a correction

Our Lean proof of the 79-runner counterexample ([LEAN.md](LEAN.md)) proves its finite checks with
`native_decide`, which trusts Lean's compiler as well as its kernel. Two other bodies of work
avoid that:

- the Lean proofs of the shifted counterexamples for 18..57 runners
  ([solved-conjectures PR #755](https://github.com/1337isnot1337/solved-conjectures/pull/755));
- **Xavier Callens's n = 63 record** ([Zenodo 24051700](https://zenodo.org/records/24051700),
  8 Nov 2026), whose covering statement was checked under Lean 4.34.1 with only propext,
  Classical.choice and Quot.sound, in about 3,328 s (as its record describes; we have not
  re-run it).

**Correction.** Some of our earlier run notes and progress-page summaries called a Lean check of
n = 79 "the first machine-checked counterexample anywhere in 58..94". That was wrong: Callens's
n = 63 record already had a kernel-checked Lean covering statement before ours. No file in this
repository made the claim, and no article did. The right statement: n = 63 and n = 79 are the
only two known cases in 58..94, and both now have Lean checks; ours is the one that still relies
on `native_decide`. This step aims to remove that.

## What changes

- [gen_lean_cover.py](gen_lean_cover.py) version 5 adds `--kernel`: each finite-check theorem
  (chain_ok, runners_nodup, runners_pos, sharp_ok) is put under
  `set_option maxHeartbeats 0 in` and `set_option maxRecDepth 1000000 in` and proved by
  `decide +kernel` instead of `native_decide`; runners_length loses its `native_decide` fallback.
  Nothing else in the text changes. The tests undo exactly these edits and compare the result
  with the version-4 text byte for byte, and without `--kernel` the output is the version-4
  output.
- The generic proofs are unchanged: [lean/SLRCover.lean](lean/SLRCover.lean) version 3 (accepted
  by Lean on 30 Nov) and [lean/SLRSharp.lean](lean/SLRSharp.lean) tail version 2 (its Lean run is
  the pending second try).
- One Lean run on Inspiron, after the second try has finished, same toolchain (Lean 4.37.0-rc1,
  Mathlib 22acaf03), 8 GB cap, 5 h timeout, script [runs/lean/v6/run6k.sh](runs/lean/v6/run6k.sh):
  **SLR79K.lean** = [cover_n079.json](cover_n079.json), the published certificate, with the
  cover part and the sharpness part, all finite checks by the kernel.

## Predictions

- **K-S0** (85%) the version-5 test_gen_lean_cover passes in the publish gate on the first try.
- **K-G1** (must) on Inspiron the generator reports ok, an exact gap with
  82/6561 <= gap < 1/80, sharp true, native_decide_uses 0, kernel_decide_uses 4, gen_exit 0;
  and gap, t_star and the segment count equal those in the second try's gen79p.json.
- **K-1** (45%) Lean checks SLR79K.lean with **no error** (lean_exit 0).
- **K-2** (50%) `#print axioms SLR79K.not_shifted_lonely` lists exactly propext,
  Classical.choice and Quot.sound. Then the published 79-runner configuration is a
  counterexample by a proof checked by Lean's kernel alone, the standard of PR #755 and of
  Callens's n = 63.
- **K-3** (40%) the same three axioms, and nothing else, for `SLR79K.exact_gap` (this also needs
  the sharpness tail version 2 to be accepted). Then the exact loneliest moment is kernel-checked
  too.
- **K-4** (55%) the Lean run finishes within 3 h of wall time; (65%) its peak resident memory is
  under 8 GB (it is not stopped by the cap).

A failure is classified, before any fix, as one of: (a) the syntax `decide +kernel` is not
accepted; (b) a `decide` that "failed to reduce" (some instance does not compute in the kernel),
naming the theorem; (c) deep recursion, timeout or memory cap in chain_ok. The planned answers:
(a) the older config syntax; (b) and (c) a version-6 encoding with integer endpoints over one
common denominator and the 3,000-odd segments split into chunks, each its own kernel check.

## Limits

These are statements about one explicit 79-runner configuration. A kernel check still trusts
Lean's kernel and the Mathlib definitions used in the statement; it says nothing about other
sizes in 58..94.
