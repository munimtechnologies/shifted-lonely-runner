# Pre-registration, route 19x step 2: the loneliest moment of the 79 runners, in Lean

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Committed 2026-11-30, before any Lean run of
the file it describes. Follows [RESULTS_rules_ag.md](RESULTS_rules_ag.md).

## Question

The Lean theorem SLR79.not_shifted_lonely proves an upper bound: at every time some runner is
within 82/6561 of an integer. The Lean proofs for 18 to 57 runners in solved-conjectures PR 755
also prove that their bound is attained. Can Lean prove the same for 79: that at
t* = 6479/13122 every runner is at least 82/6561 from every integer, so that the loneliest moment
is exactly 82/6561?

## Method

[lean/SLR79SharpTail.lean](lean/SLR79SharpTail.lean) is appended unchanged to the version-3
SLR79.lean that Lean accepted (sha256 da77d97d...586d25): `cat SLR79.lean
lean/SLR79SharpTail.lean > SLR79S.lean`. For each runner it checks with exact rationals that
x = v t* + s satisfies x - floor(x) >= 82/6561 and floor(x) + 1 - x >= 82/6561 (`native_decide`),
and a general lemma (far_of_floor) turns that into |x - k| >= 82/6561 for every integer k. The
final theorem SLR79.exact_gap is the pair (cover at 82/6561 for all real t, and no runner closer
than 82/6561 at t*). Same machine and toolchain as the accepted run (Inspiron, Lean 4.37.0-rc1,
Mathlib rev 22acaf03), same 8 GB cap, nothing installed or updated.

By hand: the speed-2 runner (shift 0) is at 2 t* = 6479/6561, so floor 0, distance 82/6561 to 1:
equality, allowed by the non-strict check. That the other 78 runners are at least as far is what
the Python generator and gate probe X1 reported.

## Predictions

- **X-S2** (must hold) the concatenated file checks SLR79.not_shifted_lonely again with no error
  (the tail cannot change the first part).
- **X-T1** (55%) the tail checks with **no error** on its first Lean run (it was written without
  running Lean; most risk is in cast and lemma names, which have fallbacks).
- **X-T2** (90%, given that the proof part has no error) `sharp_ok` evaluates to true, i.e. Lean's
  exact arithmetic agrees with the Python claim that no runner is closer than 82/6561 at t*.
  If sharp_ok fails while the lemmas pass, the Python gap claim is wrong and must be withdrawn
  until the cause is found.
- **X-T3** (85%) the axioms of SLR79.exact_gap are the three standard ones plus `native_decide`
  axioms only (four: chain_ok, runners_nodup, runners_pos, sharp_ok); no sorryAx.
- **X-T4** (80%) the whole check takes under 15 minutes of wall time and under 6 GB.

## If it fails

Errors in far_of_floor or sharp_sound are fixed in a new version of the tail only (version 2),
with the same predictions renamed X-T1b etc.; the first part is never edited.

## Limits

`native_decide` trusts Lean's compiler as well as its kernel. This is about one explicit
configuration (lean/cert_j80d9.json), not about other sizes in 58 to 94.
