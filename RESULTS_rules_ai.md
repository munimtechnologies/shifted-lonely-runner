# Results, route 19x step 2 (first try), and the pre-registered second try

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-11-30 (~19:10 UTC), before any
Lean run of the files in the second half. Grades the predictions of
[PREREG_rules_aj.md](PREREG_rules_aj.md).

## Part 1: what happened to tail version 1

On 2026-11-30, 14:11:59 to 14:17:51 UTC, Lean 4.37.0-rc1 with Mathlib (rev 22acaf03) checked
SLR79S.lean = the accepted version-3 SLR79.lean (sha256 da77d97d...586d25, unchanged) followed by
[lean/SLR79SharpTail.lean](lean/SLR79SharpTail.lean) version 1 (sha256 3106f79f...cf26c), on
Inspiron under an 8 GB cap. Wall time 5 min 56.5 s (user 2 min 52.6 s). `lean_exit=1`.

The log has 20 lines. The only errors are two lines on the same tactic:

```
SLR79S.lean:3872:9: error(lean.unknownIdentifier): Unknown identifier `le_or_lt`
SLR79S.lean:3872:29: error: Tactic `rcases` failed: `x✝ : ?m.37` is not an inductive datatype
```

This is the first line of the proof of `far_of_floor`: this Mathlib no longer has the name
`le_or_lt`. Because a tactic proof stops at its first error, the rest of `far_of_floor` was not
checked, and Lean replaced it with `sorry`. Everything else elaborated with no error, including
`sharp_sound` and `sharp_ok`. The axiom lists:

```
'SLR79.not_shifted_lonely' depends on axioms: [propext, Classical.choice, Quot.sound,
 SLR79.chain_ok._native.native_decide.ax_1_1, SLR79.runners_nodup._native.native_decide.ax_1_1,
 SLR79.runners_pos._native.native_decide.ax_1_1]
'SLR79.exact_gap' depends on axioms: [propext, sorryAx, Classical.choice, Quot.sound,
 SLR79.chain_ok._native.native_decide.ax_1_1, SLR79.sharp_ok._native.native_decide.ax_1_1]
```

## Grades (PREREG_rules_aj.md)

| Prediction | Stated | Outcome |
|---|---|---|
| X-S2 (must) first part still checks with no error | must | **YES**: not_shifted_lonely has the same six axioms as in the version-3 run, no sorryAx |
| X-T1 (55%) the tail checks with no error on its first run | 55% | **NO**: one unknown lemma name (`le_or_lt`) |
| X-T2 (90%) `sharp_ok` evaluates to true | 90% | **YES**: `native_decide` raises an error when the Boolean is false; it raised none, and its axiom appears in exact_gap's list. Lean's compiled exact arithmetic agrees that at t* = 6479/13122 every one of the 79 runners is at least 82/6561 from every integer |
| X-T3 (85%) exact_gap has no sorryAx | 85% | **NO**: sorryAx, through far_of_floor |
| X-T4 (80%) under 15 min and under 6 GB | 80% | **time YES** (5.9 min); memory **not measured** (the /usr/bin/time re-run only runs after lean_exit=0) |

A correction to the prediction text: X-T3 listed four `native_decide` axioms for exact_gap
(chain_ok, runners_nodup, runners_pos, sharp_ok). That was a miscount: exact_gap does not use the
length, distinctness or positivity facts, so the right list is chain_ok and sharp_ok only, which
is what Lean printed.

What this first try does establish: the sharpness claim itself (X-T2) is confirmed by Lean's
evaluator. What it does not: the general lemma that turns it into "no integer is closer"; that
part is still unchecked.

## Part 2: pre-registered second try (tail version 2, and the published certificate)

### What changes

- [lean/SLRSharp.lean](lean/SLRSharp.lean): the generic sharpness part (sharpOk, far_of_floor,
  sharp_sound) in its own namespace. `far_of_floor` now splits cases with `by_cases` (no
  lemma name) and every library step has fallbacks, in the style that worked for the version-3
  cover proof. `sharpOk` and `sharp_sound` are unchanged from version 1, where Lean accepted
  them.
- [gen_lean_cover.py](gen_lean_cover.py) version 4: with `--sharp-core lean/SLRSharp.lean` it
  appends, after the version-3 text (written first, unchanged), SLRSharp.lean and the instance
  theorems sharp_ok, attained and exact_gap with the computed t* and gap. It also reads the
  `"runners"` form of [cover_n079.json](cover_n079.json).
- Two Lean runs on Inspiron (same toolchain, 8 GB cap, nothing installed or updated):
  1. **SLR79S2.lean**: lean/cert_j80d9.json with the sharpness part (route 19x step 2 again).
     Its first bytes must hash to the accepted version-3 file.
  2. **SLR79P.lean**: cover_n079.json, the first and published 79-runner certificate (which
     differs from cert_j80d9.json in the speed-32 starting point after a half-lap time shift),
     cover and sharpness. Until now it rested on four exact Python checkers only.

By hand (also in the tests): at t = 6520/6561 = 6479/13122 + 1/2, cover_n079's runners sit where
cert_j80d9's sit at t*, except speed 32, which is 2867/13122 from the nearest integer. So
cover_n079's loneliest moment is at least 82/6561; the generator decides whether it is exactly
that.

### Predictions (to be graded in RESULTS_rules_aj.md)

- **X-S0d** (85%) the version-4 test_gen_lean_cover passes in the publish gate on the first try.
- **X-S2b** (must) the first part of SLR79S2.lean has sha256 da77d97d...586d25 (the accepted
  file), and not_shifted_lonely prints the same six axioms again.
- **X-T1b** (75%) SLR79S2.lean checks with **no error**.
- **X-T3b** (75%) SLR79.exact_gap depends on propext, Classical.choice, Quot.sound and the
  `native_decide` axioms of chain_ok and sharp_ok only; no sorryAx. Then Lean has proved that the
  loneliest moment of these 79 runners is exactly 82/6561.
- **X-T4b** (85%) each Lean run takes under 15 minutes of wall time and under 6 GB peak memory.
- **X-P1** (must) on cover_n079.json the generator reports ok, an exact gap, and
  82/6561 <= gap < 1/80.
- **X-P2** (50%) cover_n079's loneliest moment is exactly 82/6561 (not larger).
- **X-P3** (70%) SLR79P.lean checks with no error and SLR79P.exact_gap has no sorryAx, so the
  published configuration itself is machine-checked, with its exact loneliest moment.

If the tail still fails: version 3 of SLRSharp.lean only, same predictions renamed (X-T1c ...);
the version-3 cover part is never edited.

## Limits

`native_decide` trusts Lean's compiler as well as its kernel. These are statements about two
explicit 79-runner configurations, not about other sizes in 58 to 94. The Lean proofs for 18 to
57 runners in [solved-conjectures PR #755](https://github.com/1337isnot1337/solved-conjectures/pull/755)
avoid `native_decide`; ours do not yet.
