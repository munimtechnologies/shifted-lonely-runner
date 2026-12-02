# PREREG_rules_aw: the ratchet and gate probe Z10 (route 20, toward n = 58)

Written 2026-12-02 ~23:50 UTC, before any code in this file was run. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0
(text).

## Question (unchanged)

n = 58 is the smallest number of runners for which the shifted Lonely Runner Conjecture is still
open (re-checked 2026-12-02 23:30 UTC: the newest comment on github.com/1337isnot1337/solved-conjectures
issue 110 is F1Justin's of 26 Nov, which says 58..94 remain open; the newest arXiv "lonely runner"
paper, 2611.38398 of 28 Nov, is about unshifted spectra). tomdif's notes for n = 55..57 say growth
needs a strong base at n - 1 (margin E = 1/gamma - (n+1) of about 0.5); the published 57 has
E = 0.1112, and F1Justin shows that any 58-runner cover at 1/59 keeps at most 50 of its 57
speed-and-phase pairs. So the 57 must be made much stronger, or changed in many runners, first.

## What is new in anneal58 v3: the ratchet

RESULTS_rules_av.md shows that the grid misses gaps narrower than a grid step, and that the two
polishes (centring and the chain LP) only move shifts. The ratchet works on the real circle and may
change speeds:

1. g = gamma (floats). For eps in 3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5 (largest first, starting one
   above the last eps that worked): at R = g (1 - eps) the arcs leave a few tiny gaps. try_repair
   finds, exactly in floats, the single-runner change (any runner; its own speed or any unused speed
   up to vmax = 4n; the centre of the widest feasible shift piece) that covers every gap at R while
   the other runners stay put.
2. If it exists and the result covers at R, chain-polish it (3 rounds). Keep it only if gamma
   strictly falls. Repeat until no eps works (stall) or time runs out.

It never raises gamma, and speeds stay distinct and within 1..vmax. exact_margin then rounds the
shifts to denominator 10^8 and checks with verify_cover that the arcs of radius 1/(n + 1 + m) cover,
for m = 98%, 90%, 50% or 0% of the float margin (floored to 3 decimals), and reports the first that
passes.

## Gate probe Z10 (standard library, budget 370 s; the gate has network)

The report is short and its last line (STATUS) repeats every number below.

- AW-1: S1 PASS. On 3 random 12-runner configurations (speeds up to 36) the ratchet never raises
  gamma, keeps 12 distinct speeds in 1..36 and covers at its own gamma.
- AW-2: S2 PASS. Exactly, MV2's 79-runner certificate covers at radius 1/80.012 and not at
  1/80.0123 (its gamma is 82/6561 = 1/80.01219...).
- AW-3: P79 PASS (an exact margin bound exists after chain-polishing the 79). Its float margin
  rises strictly above 0.0122: 60%. It reaches 0.1: 20%.
- AW-4: N1 PASS (chain polish does not lower the 57's margin). Its polished float margin is above
  0.1125: 85%; at least 0.3: 25%.
- AW-5: R1, the ratchet on the polished 57 with the time left (about 200 to 250 s):
  - at least one accepted step: 75%;
  - at least one accepted step changes a speed: 40%;
  - the final float margin exceeds the polished N1 margin by 0.05 or more: 40%;
  - the final float margin is at least 0.3: 15%; at least 0.5 (a strong base): 5%;
  - it stalls (no eps works) before the time runs out: 50%.
- AW-6: R1 PASS: an exact margin bound exists for the ratcheted 57 (95%), and when the margin rose,
  the base is printed as a BASE57 line that the next run can load.
- AW-7: the probe ends within 400 s.

## What follows

- If R1 reaches a margin of 0.3 or more, the ratchet goes into stage A of the Z8 runs (a v4 compete
  job), and the printed base becomes our own exact-checked 57 (committed as base57_ratchet.json
  after a separate exact check).
- If it stalls early, single-runner moves are exhausted near the 57. The next move is pairs: remove
  two runners and ask whether two (speed, shift) choices cover the gaps, which is the
  delete-two-add-two neighbourhood that F1Justin's bound says is needed.
- A float margin is never claimed as exact. Only the exact_margin bound (verify_cover, Fractions)
  is quoted as a fact.
