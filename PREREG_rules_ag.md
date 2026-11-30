# Pre-registration, route 19x: a Lean 4 proof of the 79-runner counterexample

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Committed 2026-11-30 before any Lean run.
Code: gen_lean_cover.py, test_gen_lean_cover.py, lean/SLRCover.lean, lean/cert_j80d9.json.

## Why

The 79-runner counterexample to the shifted Lonely Runner Conjecture
([article](https://www.munimtech.com/research/shifted-lonely-runner-79)) has so far been checked
only by our own exact Python code. The community tracker for Zhang's Question 8.5
([issue #110](https://github.com/1337isnot1337/solved-conjectures/issues/110)) proves its
configurations for 18 to 57 runners in Lean
([PR #755](https://github.com/1337isnot1337/solved-conjectures/pull/755)) and lists 58 to 94 as
open. No size in 58 to 94 has a machine-checked proof that we can find (searches on 2026-11-30).
A Lean proof of n = 79 would be the first in that range, and it removes the need to trust our
Python. We write our own Lean code (the tracker's repository has no licence, so nothing is copied
from it).

## What runs

1. gen_lean_cover.py reads the certificate (79 integer speeds, rational shifts) and builds,
   exactly, a chain of closed time segments covering [0, 1), each with one runner that stays
   within 1/81 of a fixed integer on the whole segment. Python re-checks the chain the same way
   the Lean checker does, and a third check samples 3000 to 5000 rational times by brute force.
2. The Lean file: lean/SLRCover.lean proves, once and for all, that a chain accepted by the
   computable checker chainOk covers every real time (endpoint check plus monotonicity on each
   segment, induction along the chain, period 1 from integer speeds). The generated instance
   proves `chainOk runners (1/81) 0 segs = true` by `native_decide`, then the final theorem
   `not_shifted_lonely`: 79 distinct positive integer speeds, and at every real t some runner
   is within 1/81 < 1/80 of an integer.
3. On Inspiron (Ubuntu): elan and a Mathlib project (Mathlib's own new-project recipe), then
   `lake env lean SLR79.lean`; the full log comes back to the Dell.

## Predictions (graded in RESULTS_rules_ag.md)

- **X-S0** (85%) test_gen_lean_cover passes in the publish gate (including the cover at 1/81 for
  the n = 79 certificate).
- **X-S1** (70%) the Lean toolchain and the Mathlib cache install on Inspiron in the first hands
  try, and a one-line Mathlib smoke file checks.
- **X-R1** (35%) SLR79.lean checks with no error on the first try (the generic proof was written
  without a Lean installation at hand; errors are expected, fixed and re-run).
- **X-R2** (80%, given X-R1 or a later successful try) the whole file checks in under 30 minutes
  and under 8 GB of memory on Inspiron.
- **X-R3** (must hold) if Lean and the Python chain disagree, the Python certificate is not
  trusted until the cause is found.

## Limits

`native_decide` trusts Lean's compiler in addition to its kernel; we say so wherever the result is
reported, and try `decide` with kernel reduction later if the chain is small enough. The theorem
is about one explicit configuration; it says nothing about other sizes in 58 to 94.
