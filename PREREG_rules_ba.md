# PREREG_rules_ba: route 22, measure descent toward 80 runners (md80, gate probe Z13)

Written 2026-12-03 ~04:50 UTC, before md80.py was run anywhere. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code),
CC BY 4.0 (text).

## Status when written

- Known sizes for the shifted Lonely Runner Conjecture: counterexamples for n = 5..57
  (Blanco-Criado-Santos arXiv 2603.24784 and the solved-conjectures tracker, issue 110, with Lean
  proofs in PR #755), 63 (Callens), 79 (MV2, 28 Nov 2026, kernel-checked in Lean) and every
  n >= 95 (arXiv 2609.23952). Open: 58..62, 64..78 and 80..94. Re-checked 2026-12-03 ~04:40 UTC:
  the newest comment on issue 110 is still F1Justin's of 26 Nov ("58-94 remain open"); the newest
  arXiv "lonely runner" entries (2611.38398; 2610.40694v2 of 1 Dec) give no shifted
  counterexamples.
- Gate probe Z12 (RESULTS_rules_ay.md): adding any of the six best-scored runners to the
  chain-polished 79 (margin 0.469, exact >= 0.459) left the 80-runner margin E80 = 1/gamma - 81 at
  exactly 0.469 - 1 = -0.531, through chain polish, ratchet and pair moves. gamma is a maximum over
  many equalised critical times; one runner never covers them all, so every move judged by gamma
  sees a flat landscape.

## The method (md80.py v1)

The objective is U, the measure of the times in [0, 1] left uncovered by the open arcs of radius
R_t = 1/(81 + e), e = 0.02. U = 0 means the 80 runners cover at R_t, a counterexample with margin
about e (then checked exactly).

- Base: MV2's 79 (cover_n079.json), chain-polished with its own speeds (anneal58 v3), exact bound
  by verify_cover; written as base79_polished.json in the long run.
- Add: the unused speed up to 320 (and shift) that covers the most of the gaps at R_t
  (grow80.add_scores, exact sweep). In the long run worker i takes the i-th best.
- Shift move: for runner i, the gaps of the other runners at R_t; runner i goes to the middle of
  the widest plateau of shifts that cover the most of them (exact sweep, best_shift_mid). Kept only
  if the recomputed U strictly drops.
- Speed move: the same over every unused speed up to 320, for up to 12 runners whose arcs end or
  start at a gap.
- Descend: shift sweeps until none helps, then a speed sweep; repeat.
- Kick (iterated local search): take 2-6 runners out (70% among the runners next to a gap) and put
  them back one at a time at one of the three best (speed, shift) pairs for the rest, then descend.
  Kept if U drops, else with probability exp(-dU / (0.03 U)); back to the best after 15 kicks
  without a new best.
- Any U = 0 (<= 1e-13) goes to finish(): float gamma, chain polish, grow80.exact_cover
  (verify_cover in exact rationals at radius 1/81) and an exact margin bound. Only a configuration
  that passes is called a cover.

## Gate probe Z13 (standard library, budget 370 s; the report's last line repeats every number)

- BA-1: S1 PASS (gaps from the indexed arcs equal anneal58.float_gaps, with and without a runner).
  95%.
- BA-2: S2 PASS (a removed runner is put back at a plateau middle with full coverage, positive
  plateau width and U <= 1e-12 afterwards). 90%.
- BA-3: P79 reproduces Z10/Z12 (float margin 0.469030, exact bound 0.459). 95%.
- BA-4: at R_t = 1/81.02 the polished 79 leaves at least 128 gaps (Z12 found 128 at 1/81): 80%;
  U79 between 4.6e-4 and 1.0e-3: 70%.
- BA-5: the best added runner covers between 40% and 60% of U79: 70%.
- BA-6: D PASS (U never rises, 80 distinct speeds up to 320, U equals a fresh recomputation): 92%.
  After one descent, U_desc <= 0.5 U_add: 55%; <= 0.2 U_add: 25%; U_desc = 0: 3%.
- BA-7: I PASS: 90%. The kicks find a new best (news >= 1): 75%. U_ils <= 0.1 U_add: 15%.
- BA-8: FOUND80 (an exactly checked 80-runner cover) in the probe: 2%.
- BA-9: the probe ends within 400 s: 85%.

## The long run (md80 v1: 200 minutes, 2 workers, e = 0.02)

Filed twice, graded separately: compete job slr-md80-v1 (seed 80) and MV2's Dell desktop through
his hands (seed 81, below-normal priority).

- BA-10: test_md80 passes before the run. 88%.
- BA-11: base79_polished.json is written with an exact bound >= 0.45. 88%.
- BA-12: best U at the end (any worker): <= 0.2 U_add: 50%; <= 0.05 U_add: 25%; <= 0.01 U_add:
  12%; U = 0 and an exactly checked found80 file: 4%.
- BA-13: summary_md80.json and a STATUS line, no worker error. 85%.
- BA-14 (compete only): peak memory below 1 GB. 90%.

## What follows

- FOUND80: a separate gate test re-checks the certificate with verify_cover; a fresh scoop check;
  the Lean kernel check on Inspiron (gen_lean_cover.py v5 + run6k.sh); only then an article. One new
  size is a partial result about a conjecture already known to be false for other n, and is
  worded that way.
- Best U <= 0.05 U_add but not 0: a longer run on Inspiron (3 workers, more kicks), and e = 0.005.
- Best U stuck above 0.2 U_add: the measure landscape is also too rough from this base. Next:
  continuation in the radius (start at the 79's own gamma and lower R_t step by step), or the same
  engine from Callens's 63 toward 64 (downloaded at run time, never committed).
- A float result is never quoted as exact. Only verify_cover results are stated as facts.
