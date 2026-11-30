# Route 19x: results (Lean proof of the 79-runner counterexample)

Graded 2026-11-30 (final) against [PREREG_rules_ag.md](PREREG_rules_ag.md) and its amendments
[PREREG_rules_ah.md](PREREG_rules_ah.md) and [PREREG_rules_ai.md](PREREG_rules_ai.md).
MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked it. Text CC BY 4.0, code Apache-2.0.

## Headline

**Lean 4 with Mathlib accepted the version-3 file with no error.** The theorem
`SLR79.not_shifted_lonely` states that the 79 runners of
[lean/cert_j80d9.json](lean/cert_j80d9.json) have 79 distinct positive integer speeds and that at
every real time t some runner is strictly closer than 1/(79+1) to an integer.

Which configuration: cert_j80d9.json is the 79-runner certificate re-found by route 19n (copy
menu j, base 80, ladder 9). It has the same 79 speeds as [cover_n079.json](cover_n079.json), the
configuration of the first n = 79 report. Shifting time by 1/2 changes nothing for the even
speeds and adds 1/2 to the starting point of every odd speed; after that shift the two
configurations agree in every starting point except one: speed 32 starts at -1/81 in
cert_j80d9.json and at -3/162 in cover_n079.json. So Lean has checked a 79-runner counterexample
that differs from the first one in a single starting point; cover_n079.json itself has not been
put through Lean (it rests on the four exact Python checkers). The axioms it depends on are the three standard ones (propext, Classical.choice,
Quot.sound) plus three auxiliary axioms created by `native_decide` (for chain_ok, runners_nodup
and runners_pos). No `sorryAx`. So the proof trusts Lean's kernel and, for those three finite
checks, Lean's compiler.

## What ran

- 2026-11-30 04:00 UTC, publish gate (Windows): test_gen_lean_cover.py version 1. Nine small tests
  passed; the 79-runner test failed: at radius 1/81 the closed windows do not cover [0, 1), and the
  first hole starts right after t = 1/160. The code commit was refused, as test_first requires.
- 2026-11-30 05:34 UTC, hands, first try: the hands session's shell refused its first commands, so
  that session ran nothing.
- 2026-11-30 06:25 UTC, publish gate: test_gen_lean_cover.py version 2 passed (release v0.49.0).
  Gate probe X1 printed the exact loneliest moment of the 79-runner certificate.
- 2026-11-30 08:26 to 08:52 UTC, hands, second try, on MV2's Linux machine (Inspiron): Lean
  4.37.0-rc1, Mathlib rev 22acaf0314abae7e1cfd1982b928f2fa5ec872a7 (project made with `lake update`
  on Mathlib master, not Mathlib's pinned recipe). Lean checked the version-2 file (3,833 lines) in
  505 s and reported **one error**: the lemma name `le_of_not_lt` is unknown to this Mathlib.
  Logs in [runs/lean/v2/](runs/lean/v2/).
- 2026-11-30 10:45 UTC, publish gate: test_gen_lean_cover.py version 3 passed on the first try and
  the version-3 code was committed (release v0.51.0).
- 2026-11-30 11:16 to 11:44 UTC, hands, third try, same machine and same toolchain, nothing
  installed or updated. The generator rebuilt SLR79.lean (3,846 lines, 3,443 segments, radius
  82/6561) in 82 s with "ok": true. Lean then checked it twice:

| Run | Exit | Wall time | CPU (user + sys) | Peak memory |
|---|---|---|---|---|
| D (`time`) | 0 | 7 min 39.8 s | 168.1 s + 17.2 s | not measured (8 GB cap) |
| E (`/usr/bin/time -v`) | 0 | 6 min 44.8 s | 167.8 s + 15.0 s | 4,751,660 kB (about 4.5 GiB) |

The machine was shared with a long SAT job at the time (load about 11 on 4 threads), and the
Lean process ran at the lowest CPU weight, so wall time is about twice the CPU time.

Logs: [runs/lean/v3/lean79.log](runs/lean/v3/lean79.log) (complete, 12 lines),
[runs/lean/v3/lean79_mem.log](runs/lean/v3/lean79_mem.log),
[runs/lean/v3/versions.txt](runs/lean/v3/versions.txt),
[runs/lean/v3/gen79.json](runs/lean/v3/gen79.json),
[runs/lean/v3/sha256.txt](runs/lean/v3/sha256.txt). The exact file Lean checked is
[runs/lean/v3/SLR79.lean](runs/lean/v3/SLR79.lean) (sha256 da77d97d...586d25); it can be rebuilt
with `python3 gen_lean_cover.py lean/cert_j80d9.json --name SLR79 --out SLR79.lean --core lean/SLRCover.lean`.

## The exact loneliest moment (unchanged from the interim version)

| Quantity | Value |
|---|---|
| gap = max over t of min over runners of distance to the nearest integer | **82/6561** (about 0.0124981) |
| time where it is attained | t* = 6479/13122 = 1/2 - 41/6561 |
| 1/80 - gap | 1/524880 |
| segments in the closed cover at radius 82/6561 | 3,443 |

By hand: at t*, the speed-2 runner (shift 0) is at 2 t* = 6479/6561, exactly 82/6561 from 1.
Lean checks the upper bound (every moment is covered at radius 82/6561, and 82/6561 < 1/80); that
82/6561 is attained is checked in Python only (gate probe X1 and the generator), not yet in Lean.

## Predictions, graded as written

- **X-S0** (85%) version-1 test passes, including the cover at 1/81: **no** (graded earlier).
- **X-S0b** (85%) version-2 test passes on the first try, exact gap strictly between 1/81 and 1/80:
  **yes** (v0.49.0; gap 82/6561).
- **X-S0c** (85%) the version-3 test passes in the publish gate on the first try: **yes**
  (2026-11-30 10:45 UTC, release v0.51.0).
- **X-G1** (60%) the exact gap is 160/12879: **no.** The true gap is 82/6561, attained near
  t = 1/2; 160/12879 is a smaller local maximum.
- **X-S1** (70%) toolchain and Mathlib cache install in the first hands try, and a smoke file
  checks: **no** as written (the first try ran nothing; the second try worked).
- **X-R1** (35%) the version-2 file checks with no error on its first Lean run: **no** (one error,
  a lemma name).
- **X-R1b** (75%) the version-3 file checks with no error on its first Lean run: **yes**
  (lean_exit = 0, and the log holds nothing but the axioms printout).
- **X-R2** (80%, given a successful run) under 30 minutes and under 8 GB: **yes** (7.7 and
  6.7 minutes; peak 4.5 GiB).
- **X-A1** (80%) the axioms are exactly propext, Classical.choice, Quot.sound plus what
  `native_decide` adds, and no `sorryAx`: **yes** (three per-theorem `native_decide` axioms).
- **X-R3** (must hold) Lean and the Python chain do not disagree: **holds.** Lean accepted every one
  of the 3,443 segments the Python generator produced.

Score: of the ten predictions, six yes, four no; every "no" is from the earlier versions.

## Next

1. Sharpness in Lean: a theorem that at t* = 6479/13122 every runner is at least 82/6561 from every
   integer, so that Lean also proves the gap is attained (the standard the 18..57 Lean proofs in
   solved-conjectures PR #755 meet).
2. Replace `native_decide` by kernel evaluation (`decide` or a reflection proof) if it fits in
   memory, so the compiler leaves the trust base.
3. The same generator on cover_n079.json itself, and on the 63-runner certificate.

## Limits

`native_decide` trusts Lean's compiler in addition to its kernel. The Mathlib project was made from
Mathlib master with `lake update`, not from a pinned release; the versions are recorded. The
theorem is about one explicit configuration and says nothing about other sizes in 58 to 94. All
code, the Lean core included, was written by AI agents working in MV2's name; no human expert has
checked it.
