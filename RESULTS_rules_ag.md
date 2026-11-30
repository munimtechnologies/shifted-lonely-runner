# Route 19x: interim results (Lean proof of the 79-runner counterexample)

Graded 2026-11-30 (interim, second version) against [PREREG_rules_ag.md](PREREG_rules_ag.md) and
its amendments [PREREG_rules_ah.md](PREREG_rules_ah.md) and [PREREG_rules_ai.md](PREREG_rules_ai.md).
MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked it. Text CC BY 4.0, code Apache-2.0.

## What ran

- 2026-11-30 04:00 UTC, publish gate (Windows): test_gen_lean_cover.py version 1. Nine small tests
  passed; the 79-runner test failed: at radius 1/81 the closed windows do not cover [0, 1), and the
  first hole starts right after t = 1/160 (report: covered False, first_uncovered_after 1/160). The
  code commit was refused, as test_first requires.
- 2026-11-30 05:34 UTC, hands on the Dell, first try: the hands session's shell refused its first
  commands (mkdir and ssh needed an approval nobody could give), so that session ran nothing.
- 2026-11-30 06:25 UTC, publish gate: test_gen_lean_cover.py version 2 **passed** and the code
  was committed (release v0.49.0). Gate probe X1 printed the exact loneliest moment of the
  79-runner certificate.
- 2026-11-30 08:26 to 08:52 UTC, hands on the Dell, second try (commands typed into PowerShell
  windows, then ssh to Inspiron). elan and a Mathlib project were already on Inspiron from an
  earlier session at about 05:10 UTC (its run.sh is kept there); that project was made with
  `lake update` on Mathlib master, not with Mathlib's pinned recipe. Versions: Lean 4.37.0-rc1,
  Mathlib rev 22acaf0314abae7e1cfd1982b928f2fa5ec872a7. `lake exe cache get` 47 s (nothing new to
  fetch); a one-line Mathlib smoke file checked in 167 s with exit 0. The generator ran on Inspiron
  in 80 s and gave the same report as the gate. Lean then checked SLR79.lean (3,833 lines) in
  505 s of wall time (181 s of CPU) under an 8 GB cap: **one error**, `le_of_not_lt` unknown
  (line 115, generic chain_sound proof); everything else was linter warnings about unused
  fallback tactics.

## The exact loneliest moment of the 79-runner configuration

Gate probe X1 and the Inspiron run agree:

| Quantity | Value |
|---|---|
| gap = max over t of min over runners of distance to the nearest integer | **82/6561** (about 0.0124981) |
| time where it is attained | t* = 6479/13122 = 1/2 - 41/6561 |
| 1/80 - gap | 1/524880 |
| bisection steps, denominator bound Q | 29, 103680 |
| segments in the closed cover at radius 82/6561 | 3,443 |
| brute-force sample of 5,000 times | largest value 1/81 (below the gap, as it must be) |

By hand: at t*, the speed-2 runner (shift 0) is at 2 t* = 6479/6561, which is exactly 82/6561 from
the integer 1. So the configuration is never lonelier than 82/6561, and it is that lonely at t*.
The counterexample needs every moment below 1/80; the margin is 1/524880, about 0.008% of 1/80.

## Predictions, graded as written

- **X-S0** (85%) version-1 test passes, including the cover at 1/81: **no** (graded earlier; 1/81
  was our assumption, the certificate only promises an open cover at 1/80).
- **X-S0b** (85%) the version-2 test passes in the gate on the first try, with the exact gap
  strictly between 1/81 and 1/80: **yes** (v0.49.0; gap 82/6561).
- **X-G1** (60%) the exact gap is 160/12879 (the meeting point found by hand just after
  t = 1/160): **no.** The true gap is 82/6561, attained near t = 1/2. 160/12879 is a smaller local
  maximum. Our hand check found a lonely moment but not the loneliest one.
- **X-S1** (70%) toolchain and Mathlib cache install in the first hands try, and a smoke file
  checks: **no** as written (the first try ran nothing). The toolchain and the smoke file worked
  in the second try.
- **X-R1** (35%) the Lean file checks with no error on its first Lean run: **no** (one error, a
  lemma name that this Mathlib no longer has). Version 3 (PREREG_rules_ai.md) changes that step
  only and is re-run with prediction X-R1b.
- **X-R2** (80%, given a successful run) under 30 minutes and 8 GB: **open**. The version-2 run
  took 8.4 minutes and stayed under the 8 GB cap, but it was not a successful run.
- **X-R3** (must hold): **holds.** Lean did not disagree with the Python chain; it rejected a name
  in the generic proof, not a segment.

## Next

Version 3 of lean/SLRCover.lean and of the generator (PREREG_rules_ai.md) goes into the
repository right after this file, behind its own tests, and is then run on Inspiron with the same
toolchain. Predictions X-S0c, X-R1b, X-R2 and X-A1 are graded in the next
version of this file.

## Limits

No complete Lean check exists yet. Nothing here changes the status of the 79-runner
counterexample, which rests on exact Python checks written by the same team. `native_decide`
trusts Lean's compiler in addition to its kernel.
