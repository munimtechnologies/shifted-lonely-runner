# LEAN_80: the 80-runner certificate checked by Lean's kernel alone

Checked 2026-12-03 on MV2's Linux machine. Made with AI agents working in MV2's name (MV2,
Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text). This is the same pipeline
as the 79-runner check in LEAN.md (run v6); only the certificate differs.

## What was checked

`SLR80K.lean` was generated from the committed certificate `cover_n080.json` (sha256
a1a46a4a...beabda5bb, the file in this repository) by `gen_lean_cover.py` version 5, with the
general files `lean/SLRCover.lean` and `lean/SLRSharp.lean` (the same sha256 as for the 79). Its two
final theorems:

```lean
theorem not_shifted_lonely :
    runners.length = 80 ∧ (runners.map Prod.fst).Nodup ∧ (∀ p ∈ runners, 0 < p.1) ∧
    ∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,
      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| < 1 / ((80 : ℝ) + 1)

theorem exact_gap :
    (∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,
      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| ≤ ((100670697/8200000000 : ℚ) : ℝ)) ∧
    (∃ t : ℝ, ∀ p ∈ runners, ∀ k : ℤ,
      ((100670697/8200000000 : ℚ) : ℝ) ≤ |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)|)
```

The first says that the 80 runners of `cover_n080.json` (distinct positive integer speeds) always
include one closer than 1/81 to an integer: a counterexample to the shifted Lonely Runner
Conjecture for n = 80. The second says that the loneliest moment of this configuration is exactly
100670697/8200000000 = 1/81.4537 (attained at t* = 6101723241/16400000000). In the notation of
arXiv 2609.23952 (the infimum of the loneliness over n runners is 1/(n + 1 + E_n)) this gives
E_80 >= 8200000000/100670697 - 81 = 45673543/100670697 = 0.45369.

## The run

| item | value |
|---|---|
| generator | gen_lean_cover.py v5, 156 s, gen_exit = 0, 3,396 segments, 3,924 Lean lines |
| finite checks | 4 uses of `decide +kernel`, 0 uses of `native_decide` |
| Lean | 4.37.0-rc1 with Mathlib (the same project as run v6) |
| result | lean_exit = 0, no error lines |
| axioms, both theorems | propext, Classical.choice, Quot.sound |
| wall time | 17 min 24 s (58% of one CPU; the machine was busy and the run had CPUWeight = 1) |
| peak memory | 7,803,468 kB (7.44 GiB) under an 11 GiB cap |

Files: `runs/lean/v8/` (SLR80K.lean, SLR80K.log with the home directory replaced by ~,
gen80k.json, sha256.txt, versions.txt, run80k.sh). To re-run: in a Lean project with Mathlib,
`python3 gen_lean_cover.py cover_n080.json --name SLR80K --out SLR80K.lean --core
lean/SLRCover.lean --sharp-core lean/SLRSharp.lean --kernel`, then `lake env lean SLR80K.lean`
(the generated file ends with the `#print axioms` lines seen in the log); run80k.sh is the exact
script that was used.

## What it adds

`cover_n080.json` was already checked exactly by two independent rational-arithmetic methods
(`test_cover_n080.py`). With this run the 80 meets the same standard as the 79 (run v6) and the
cases 18..57 of the solved-conjectures tracker (PR #755): only Lean's kernel and three standard
axioms are trusted. It is one more size of a conjecture already known to be false for many n; it
says nothing about the other open sizes or about the original (unshifted) conjecture.
