# Pre-registration amendment, route 19x: version 3 of the Lean file (one lemma name)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Committed 2026-11-30 before the version-3 Lean
run. Amends [PREREG_rules_ag.md](PREREG_rules_ag.md) and [PREREG_rules_ah.md](PREREG_rules_ah.md);
their predictions are graded in [RESULTS_rules_ag.md](RESULTS_rules_ag.md).

## What happened to version 2

On 2026-11-30 (08:35 to 08:43 UTC) Lean 4.37.0-rc1 with Mathlib master
(rev 22acaf0314abae7e1cfd1982b928f2fa5ec872a7) checked the generated SLR79.lean (3,833 lines,
3,443 segments, radius 82/6561) on Inspiron in 505 s of wall time under an 8 GB memory cap. It
reported exactly **one error**: the lemma name `le_of_not_lt` (line 115, in the generic
chain_sound proof) is unknown to this Mathlib. Every other message was a linter warning about
fallback tactics that were never needed. In particular `chain_ok` (the 3,443-segment check by
`native_decide`), `delta_lt` and the final theorem raised no error.

## What changes in version 3

- lean/SLRCover.lean: that one step now reads `not_lt.mp htc`, with three fallbacks
  (`le_of_not_gt`, `push_neg`, `linarith`). The two linters that flagged unused fallbacks are
  switched off. Nothing else in the proof changes.
- gen_lean_cover.py: the generated file ends with `#print axioms SLR79.not_shifted_lonely`, so the
  Lean log itself lists the trust base.
- Same certificate (lean/cert_j80d9.json), same radius 82/6561, same Inspiron toolchain.

## Predictions (graded in RESULTS_rules_ag.md)

- **X-S0c** (85%) the version-3 test_gen_lean_cover passes in the publish gate on the first try.
- **X-R1b** (75%) SLR79.lean version 3 checks with **no error** on its first Lean run.
- **X-R2** (unchanged, 80% given a successful run) the check takes under 30 minutes and under 8 GB.
- **X-A1** (80%) the axioms printed are exactly the three standard ones (propext,
  Classical.choice, Quot.sound) plus what `native_decide` adds (Lean.ofReduceBool, or the
  per-theorem auxiliary axiom newer Lean versions create instead). No `sorryAx`.
- **X-R3** (must hold, unchanged) if Lean and the Python chain disagree, the Python certificate is
  not trusted until the cause is found.

## Limits

Unchanged: `native_decide` trusts Lean's compiler in addition to its kernel; the theorem is about
one explicit configuration and says nothing about other sizes in 58 to 94. The Mathlib project on
Inspiron was made with `lake update` on Mathlib master, not by Mathlib's pinned new-project
recipe; the exact Lean and Mathlib versions are recorded with every run.
