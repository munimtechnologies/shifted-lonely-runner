# PREREG_rules_ax: the pair move and gate probe Z11 (route 20, toward n = 58)

Written 2026-12-03 ~00:55 UTC, before any code in this file was run. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0
(text).

## Status when written

- n = 58 is still the smallest open size. Re-checked 2026-12-03 ~00:45 UTC: the newest comment on
  github.com/1337isnot1337/solved-conjectures issue 110 is F1Justin's of 26 Nov ("58-94 remain
  open"). The newest arXiv "lonely runner" papers (2611.38398 of 28 Nov; 2610.40694v2 updated
  1 Dec) do not give shifted counterexamples.
- anneal58 v3 (the ratchet) passed its unit tests in the publish gate and is in the repo (commit
  67513b4). Gate probe Z10 (PREREG_rules_aw.md) has run, but this file was written on a machine
  that cannot read the publish ledger, so Z10 is NOT graded here; it will be graded in
  RESULTS_rules_aw.md. Nothing below depends on its outcome: Z11 repeats the single-runner ratchet
  as its own stage R1.

## Why a pair move

RESULTS_rules_ar.md and RESULTS_rules_as.md showed exactly that our covers are locked against
moves of one runner (and against adding or removing one), because several arcs touch at the tight
points. F1Justin's bound says a 58-runner cover keeps at most 50 of the published 57's speed and
phase pairs, so many runners must move. After the chain LP equalises the tight points, several tiny
gaps open together just below gamma; one runner cannot close gaps at unrelated places, but two can.

## The move (pair58.py v1)

At R = gamma (1 - eps), remove runners i and j. The rest leaves closed gaps G. Runner 1 (each of
the two old speeds and 24 random unused speeds up to 4n) is placed at sampled shifts: for each of
the 16 longest gaps, its arc starting just left of the gap, ending just right of it, or centred
on it. Every piece of G it leaves must then lie inside one arc of runner 2; for every legal speed
of runner 2 this is an exact intersection of shift arcs. Gaps may be split between the two
runners. The best move (widest shift piece for runner 2) is re-checked on the whole circle at R,
chain-polished, and kept only if gamma falls. Pairs: both runners critical (an arc of theirs ends
at a gap end at R) first, then critical with any other, at most 60 pairs per call, at most 60 s.
Ratchet2 alternates the v3 single-runner ratchet (to its stall) with one pair step (eps 3e-3,
1e-3, 1e-4, 1e-5, largest first).

This is a sampled search over runner 1's shift. A failure to find a pair move is NOT a proof that
none exists, and no negative is claimed from it.

## Gate probe Z11 (standard library, budget 370 s; the gate has network)

The report is short and its last line (STATUS) repeats every number below.

- AX-1: S1 PASS: the split case (speeds 1, 2, 3 at radius 0.32, gap [0.32, 0.68] longer than any
  free arc) is solved and covers, and the impossible case (radius 0.1) is refused. 95%.
- AX-2: S2 PASS: on 3 random 12-runner configurations ratchet2 never raises gamma, keeps 12
  distinct speeds in 1..36 and covers at its own gamma. 90%. At least one pair step among the
  three: 60%.
- AX-3: N1 PASS (chain polish does not lower the published 57's margin). 95%. Polished float
  margin above 0.1125: 85%.
- AX-4: R1 (single-runner ratchet, at most 70 s) PASS: 95%. It stalls before 70 s: 50%.
- AX-5: R2, ratchet2 from the R1 result with the time left (about 150 to 220 s):
  - at least one accepted pair step: 50%;
  - at least one pair step brings in a new speed: 30%;
  - final float margin at least 0.02 above R1's: 25%;
  - final float margin at least 0.3: 8%; at least 0.5 (a strong base): 2%;
  - it stalls (no pair step at any eps) before the time runs out: 35%.
- AX-6: R2 PASS: an exact margin bound exists for the final 57 (exact_margin, verify_cover). 90%.
  When the margin rose above N1's, the base is printed as a BASE57 line.
- AX-7: the probe ends within 400 s. 90%.

## What follows

- Pair steps accepted and the margin climbing: put ratchet2 into stage A of the Z8 runs (compete
  job slr-z8-v3, or Inspiron after Z1i/Z6 end), seeded from the printed BASE57 after a separate
  exact check, and grow to 58 from the strongest base.
- No pair step at any eps: the 57's tight set needs three or more runners to move together. The
  next tool is the many-runner CP-SAT move already running on Inspiron (Z1i, lns19z.py) pointed at
  the 57 instead of the 79.
- A float margin is never claimed as exact. Only exact_margin bounds (verify_cover, Fractions)
  are quoted as facts. Any 58-runner cover is re-checked exactly, then in the Lean kernel, before
  anything is said about it.
