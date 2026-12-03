# PREREG_rules_az: route 21 long run, a stronger 79 and a serious try at 80 runners (long80)

Written 2026-12-03 ~03:40 UTC, before long80.py was run anywhere. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0
(text).

## Status when written

- Known sizes for the shifted Lonely Runner Conjecture: counterexamples for n = 5..57
  (Blanco-Criado-Santos arXiv 2603.24784 and the solved-conjectures tracker, issue 110), 63
  (Callens), 79 (MV2, 28 Nov 2026, kernel-checked in Lean) and every n >= 95 (arXiv 2609.23952).
  Open: 58..62, 64..78 and 80..94.
- Z10 (RESULTS_rules_aw.md): chain-polishing MV2's 79-runner cover with its own speeds raises its
  margin E = 1/gamma - 80 from 0.0122 to 0.469 (exact bound 0.459). Growth notes for n = 55..57
  ask for a base margin of about 0.5 before a runner can be added.
- Gate probe Z12 (PREREG_rules_ay.md, grow80 v1, a 370 s budget) was filed on 2026-12-03. Its
  report was NOT read before this file was written: the run that wrote it had no access to the
  publish ledger. So the predictions below do not use Z12's numbers. Z12 and this run will be
  graded separately.

## Why a long run

Z12 has a 370 s budget: 50 s of ratchet on the 79, six added speeds with 12 s of ratchet each, and
a short pair-move phase. The question it cannot answer is whether minutes to hours of the same
moves change the picture. long80.py v1 asks it, with the same building blocks (grow80 v1,
anneal58 v3, pair58 v1, verify_cover, all fetched at commit 3f22e8d by fetch_long80.py).

## The method (long80.py v1)

- B1: chain polish (up to 40 rounds) of cover_n079.json with its own speeds; exact bound; written
  to base79_polished.json (same speeds as the published cover).
- B2, B3: the single-runner ratchet, then ratchet2 (single and pair moves), speeds up to 316, for
  the rest of the 40-minute base phase; a stronger 79 goes to base79_best.json with its own exact
  bound. The strongest 79 is the base.
- G: at R = 1/81 every unused speed up to 320 is scored by the exact maximum gap measure it can
  cover (grow80.add_scores); the best 32 are shared between two workers; each is added with
  grow80.grow_one (chain polish, 40 s ratchet).
- H: ratchet2 for up to 10 minutes on each worker's best two candidates.
- I: iterated local search until the deadline (205 minutes in all): perturb 1 to 3 runners (70%
  of the time chosen among the critical runners; half get a new speed and a random shift, half a
  shift move of up to half of 1/speed), chain polish, then 120 s of ratchet2. Improvements are
  accepted, losses of less than 0.01 with probability 1/4; back to the best after 10 tries
  without a new best.
- Exact checks: every exact bound comes from shifts rounded to denominator 10^8 and
  verify_cover.check_certificate at radius 1/(n + 1 + e) in exact rationals. An 80-runner cover is
  only reported (found80_*.json) after grow80.exact_cover, which re-checks with verify_cover.

The zero point: B, G and H never raise gamma, so the best E80 = 1/gamma - 81 is never below the
base margin minus 1 (about -0.531 for the polished 79).

## Where it runs

1. Compete job slr-long80-v1 (2 CPUs, 1 GB, 240 min timeout, seed 80).
2. The same code on MV2's Dell desktop at below-normal priority (2 workers, seed 81), started by
   his hands so that it does not wait in the shared queue. Both runs are graded; the predictions
   are for each run on its own.

## Predictions (each run graded on its own)

- AZ-1: the unit tests (test_grow80, test_long80) pass. 90%.
- AZ-2: B1 reaches a float margin of at least 0.469 (Z10's value) and an exact bound of at least
  0.45; base79_polished.json is written. 85%.
- AZ-3: B2 + B3 raise the 79's float margin above B1's: 55%; to at least 0.50: 30%; to at least
  0.60: 8%.
- AZ-4: at R = 1/81 the base leaves at least 10 gaps: 75%; the best added speed covers at least
  25% of their measure: 40%.
- AZ-5: every G candidate keeps 80 distinct speeds up to 320 and E80 >= base - 1 (the "ok" field
  is true in every G line). 95%.
- AZ-6: best E80 after G (any worker): at least -0.45: 60%; at least -0.30: 25%.
- AZ-7: best E80 at the end (after H and I): at least 0.05 above the best after G: 50%; at least
  -0.20: 25%; at least -0.05: 8%; a positive float margin: 4%.
- AZ-8: an exactly checked 80-runner cover (a found80 file): 3%.
- AZ-9: the run ends with summary_long80.json and a STATUS line, with no worker error. 85%.
- AZ-10: peak memory below 1 GB (compete run). 90%.

## What follows

- A found80 file: a separate gate test re-checks it with verify_cover, a fresh scoop check, the Lean
  kernel check on Inspiron (gen_lean_cover.py v5), and only then an article. A single new size is a
  partial result about the shifted conjecture, which already fails for other n.
- base79_polished.json with an exact bound of at least 0.45: commit it with a test that re-checks
  the bound exactly, and add it to the update of the 79-runner article together with the Lean
  kernel check (the same 79 speeds cover at a smaller radius).
- Best E80 stuck below -0.30: one added runner cannot use the 79's slack with these moves. Next
  is to add two runners and remove one, or to apply the same chain polish to Callens's 63 toward 64.
- A float margin is never claimed as exact. Only verify_cover results are quoted as facts.
