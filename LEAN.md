# The 79-runner counterexample in Lean 4

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked it. Text CC BY 4.0, code Apache-2.0.

## What is proved (kernel only, 2026-12-02)

Lean 4 (4.37.0-rc1) with Mathlib (rev 22acaf0314abae7e1cfd1982b928f2fa5ec872a7) accepts, with no
error, these two theorems for the 79 runners (speed, starting point) of the published certificate
[cover_n079.json](cover_n079.json):

```lean
theorem not_shifted_lonely :
    runners.length = 79 ∧ (runners.map Prod.fst).Nodup ∧ (∀ p ∈ runners, 0 < p.1) ∧
    ∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,
      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| < 1 / ((79 : ℝ) + 1)

theorem exact_gap :
    (∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,
      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| ≤ (((82/6561 : ℚ) : ℚ) : ℝ)) ∧
    (∃ t : ℝ, ∀ p ∈ runners, ∀ k : ℤ,
      (((82/6561 : ℚ) : ℚ) : ℝ) ≤ |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)|)
```

That is: 79 distinct positive integer speeds, at every real time some runner is strictly closer
than 1/80 to an integer (so the shifted Lonely Runner Conjecture fails for this configuration),
and the loneliest moment of the configuration is exactly 82/6561 (1/524880 below 1/80), attained
at t* = 6479/13122.

**Trust base**, printed by `#print axioms` in [runs/lean/v6/SLR79K.log](runs/lean/v6/SLR79K.log):
propext, Classical.choice, Quot.sound, for both theorems. Every finite check (the chain of 3,433
rational segments, distinct speeds, positive speeds, the sharpness check at t*) is proved by
`decide +kernel`; there is no `native_decide` and no `sorry`. The checked file is
[runs/lean/v6/SLR79K.lean](runs/lean/v6/SLR79K.lean); hashes in
[runs/lean/v6/sha256.txt](runs/lean/v6/sha256.txt); graded in
[RESULTS_rules_ak.md](RESULTS_rules_ak.md) against [PREREG_rules_ak.md](PREREG_rules_ak.md).
The check took 7.8 minutes of wall time and 7.55 GiB of peak memory on MV2's Linux machine.

## Earlier: native_decide (2026-11-30)

The first Lean proof ([runs/lean/v3/](runs/lean/v3/), [RESULTS_rules_ag.md](RESULTS_rules_ag.md))
proved `not_shifted_lonely` for [lean/cert_j80d9.json](lean/cert_j80d9.json), a later certificate
with the same 79 speeds (after shifting time by 1/2 it differs from cover_n079.json only in the
starting point of speed 32), using three `native_decide` steps, which trust Lean's compiler as
well as its kernel. The kernel-only proof above supersedes it and is about the published
certificate itself. Runs compared in [runs/lean/lean_runs.csv](runs/lean/lean_runs.csv).

## How it works

- [lean/SLRCover.lean](lean/SLRCover.lean) is the generic part: a segment (a, b, v, s, k) says
  runner (v, s) stays within δ of k for t in [a, b]; positions are monotone in t, so the two
  endpoints suffice; a chain of segments that starts at 0 and never leaves a gap reaches 1; integer
  speeds make the covering periodic, so every real t is covered.
- [lean/SLRSharp.lean](lean/SLRSharp.lean) (tail version 2) proves that if at t* each runner is at
  least d above the floor and d below the ceiling of its position, no runner is closer than d to
  any integer.
- [gen_lean_cover.py](gen_lean_cover.py) (Python standard library only) builds the segments from
  the certificate with exact fractions, finds the exact loneliest moment by bisection, and writes
  the Lean file. Version 5 with `--kernel` proves every finite check by `decide +kernel`.

## Reproduce

```
python3 gen_lean_cover.py cover_n079.json --name SLR79K --out SLR79K.lean \
    --core lean/SLRCover.lean --sharp-core lean/SLRSharp.lean --kernel
lake env lean SLR79K.lean     # inside a Mathlib project; about 6 min of CPU, 7.6 GiB peak memory
```

The script we ran is [runs/lean/v6/run6k.sh](runs/lean/v6/run6k.sh).

## Related work

- The shifted counterexamples for 18 to 57 runners are Lean-checked, with exact maxima, in
  [1337isnot1337/solved-conjectures PR #755](https://github.com/1337isnot1337/solved-conjectures/pull/755).
- Xavier Callens's n = 63 counterexample ([Zenodo 24051700](https://zenodo.org/records/24051700),
  8 Nov 2026) comes with a Lean check of its covering statement under Lean 4.34.1 that uses only
  the standard axioms, as its record describes (we have not re-run it). So n = 63 had a
  kernel-checked Lean proof before our n = 79 had any. Some of our earlier run notes and progress
  summaries called ours "the first machine-checked case in 58..94"; that was wrong, and is
  corrected in [PREREG_rules_ak.md](PREREG_rules_ak.md). With this run, both known cases inside
  58..94 (63 and 79) have kernel-checked Lean proofs.

We have not used or copied code from either.
