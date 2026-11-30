# The 79-runner counterexample in Lean 4

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked it. Text CC BY 4.0, code Apache-2.0.

## What is proved

Lean 4 (4.37.0-rc1) with Mathlib (rev 22acaf0314abae7e1cfd1982b928f2fa5ec872a7) accepts this
theorem with no error, for the 79 runners (speed, starting point) of
[lean/cert_j80d9.json](lean/cert_j80d9.json):

```lean
theorem not_shifted_lonely :
    runners.length = 79 ∧ (runners.map Prod.fst).Nodup ∧ (∀ p ∈ runners, 0 < p.1) ∧
    ∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,
      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| < 1 / ((79 : ℝ) + 1)
```

That is: 79 distinct positive integer speeds, and at every real time some runner is strictly
closer than 1/80 to an integer, so the shifted Lonely Runner Conjecture fails for this
configuration. The proof shows the stronger bound 82/6561 (which is 1/524880 below 1/80) through
3,443 rational segments.

Trust base, printed by `#print axioms` in [runs/lean/v3/lean79.log](runs/lean/v3/lean79.log):
propext, Classical.choice, Quot.sound, plus three `native_decide` axioms (the segment chain, the
distinct speeds, the positive speeds). `native_decide` trusts Lean's compiler as well as its
kernel. No `sorry`.

## How it works

- [lean/SLRCover.lean](lean/SLRCover.lean) is the generic part: a segment (a, b, v, s, k) says
  runner (v, s) stays within δ of k for t in [a, b]; positions are monotone in t, so the two
  endpoints suffice; a chain of segments that starts at 0 and never leaves a gap reaches 1; integer
  speeds make the covering periodic, so every real t is covered.
- [gen_lean_cover.py](gen_lean_cover.py) (Python standard library only) builds the segments from
  the certificate with exact fractions, finds the exact loneliest moment by bisection, and writes
  the Lean file. It printed: gap 82/6561 at t = 6479/13122, 3,443 segments.
- Version 4 of the generator can append a second part
  ([lean/SLRSharp.lean](lean/SLRSharp.lean) plus three instance theorems) that proves the
  loneliest moment is attained: at t* no runner is closer than the gap to any integer.
- Version 5 adds `--kernel`: every finite check is proved by `decide +kernel` instead of
  `native_decide`, so only Lean's kernel is trusted. The proof text is otherwise the same.

## Reproduce

```
python3 gen_lean_cover.py lean/cert_j80d9.json --name SLR79 --out SLR79.lean --core lean/SLRCover.lean
lake env lean SLR79.lean     # inside a Mathlib project; about 3 min of CPU, 4.5 GiB peak memory
```

The exact file we checked is [runs/lean/v3/SLR79.lean](runs/lean/v3/SLR79.lean); hashes in
[runs/lean/v3/sha256.txt](runs/lean/v3/sha256.txt), versions in
[runs/lean/v3/versions.txt](runs/lean/v3/versions.txt), graded results in
[RESULTS_rules_ag.md](RESULTS_rules_ag.md).

## Which configuration

cert_j80d9.json has the same 79 speeds as [cover_n079.json](cover_n079.json), the first n = 79
certificate. After shifting time by 1/2 (which adds 1/2 to the starting point of each odd speed
and changes nothing for even speeds), the two agree in every starting point except speed 32
(-1/81 here, -3/162 in cover_n079.json). cover_n079.json itself rests on four exact Python
checkers and has not been through Lean yet (pre-registered, see below).

## In progress

- **Sharpness (the loneliest moment is exactly 82/6561).** The first try (tail version 1,
  2026-11-30) failed on one lemma name (`le_or_lt`) in the general lemma far_of_floor. Lean's
  evaluator did confirm the finite check (`sharp_ok`: at t* = 6479/13122 all 79 runners are at
  least 82/6561 from every integer). Graded in [RESULTS_rules_ai.md](RESULTS_rules_ai.md), which
  also pre-registers the second try (tail version 2) and the Lean check of cover_n079.json.
- **Kernel only, no `native_decide`** ([PREREG_rules_ak.md](PREREG_rules_ak.md)): the published
  cover_n079.json, cover and sharpness, every finite check by `decide +kernel`
  ([runs/lean/v6/run6k.sh](runs/lean/v6/run6k.sh)).

## Related work, and a correction

- The shifted counterexamples for 18 to 57 runners are Lean-checked, with exact maxima, in
  [1337isnot1337/solved-conjectures PR #755](https://github.com/1337isnot1337/solved-conjectures/pull/755).
- Xavier Callens's n = 63 counterexample ([Zenodo 24051700](https://zenodo.org/records/24051700),
  8 Nov 2026) comes with a Lean check of its covering statement under Lean 4.34.1 that uses only
  the standard axioms, as its record describes. So n = 63 had a kernel-checked Lean proof
  before our n = 79 had any. Some of our earlier run notes and progress summaries called ours
  "the first machine-checked case in 58..94"; that was wrong, and is corrected in
  [PREREG_rules_ak.md](PREREG_rules_ak.md).

We have not used or copied code from either.
