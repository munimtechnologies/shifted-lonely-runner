# PREREG_rules_bb: route 23, walking the covers up from 80 and down from 79 (chain.py, gate probe Z14)

Written 2026-12-03 ~16:40 UTC, before chain.py was run anywhere. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code),
CC BY 4.0 (text).

## Status when written

- Gate probe Z13 (RESULTS_rules_ba.md) found an 80-runner cover: MV2's chain-polished 79 (float
  margin 0.469) plus a runner of speed 162, one measure descent at radius 1/81.02, then an exact
  check by verify_cover at 1/81 with exact margin bound 0.444. It is cover_n080.json, re-checked
  by two independent exact methods in test_cover_n080.py.
- Known sizes: 5..57, 63 (Callens), 79 and 80 (MV2), every n >= 95 (arXiv 2609.23952). Open:
  58..62, 64..78, 81..94. Scoop check 2026-12-03 ~16:10 UTC: issue 110 of the solved-conjectures
  tracker still says 58..94 are open; no newer arXiv work on specific sizes.
- Why a walk may work: adding the runner kept the margin almost unchanged (0.469 -> 0.444). Taking a
  runner out is the same move backwards: n - 1 runners must cover at the larger radius 1/(n + e),
  and every remaining arc grows.

## The method (chain.py v1, on md80.py v1)

- polish: chain polish of all shifts (anneal58 v3).
- up (n -> n + 1): R = 1/(n + 2 + e), e = 0.02; add the unused speed (<= 320 in the probe, 400 in
  the long run) and shift that cover the most of the gaps; md80.descend, then md80.search while
  U > 0; the top 2 (probe) or 3 (long run) candidate speeds are tried in turn.
- down (n -> n - 1): R = 1/(n + e); take out the runner whose removal leaves the least uncovered
  measure (then the next), then the same descent.
- U = 0 goes to md80.finish: exact cover at 1/(n' + 1) by verify_cover and an exact margin bound.
  Only such certificates count, and only they become the next base.
- Long run: workers alternate up (from cover_n080.json, stop at 94) and down (from cover_n079.json,
  stop at 58); per size 25 minutes, then a retry with e halved; a walk stops after 3 failures in a
  row at one size.

## Gate probe Z14 (standard library, budget 370 s; STATUS is the last line)

- BB-1: S1 PASS (the short certificate format round-trips cover_n080.json exactly). 97%.
- BB-2: C80 PASS (verify_cover accepts cover_n080.json). 97%.
- BB-3: P80 PASS (polished 80 has an exact margin bound): 90%. Float margin m80 >= 0.444: 85%;
  m80 >= 0.46: 40%.
- BB-4: UP finds an exactly checked 81-runner cover: 55%. Its exact margin bound >= 0.4, given it
  is found: 60%.
- BB-5: DN finds an exactly checked 78-runner cover: 50%. Its exact margin bound >= 0.4, given
  found: 55%.
- BB-6: the probe ends within 400 s. 85%.

## The long run (chain v1, 240 minutes, 2 workers, e = 0.02)

Filed twice, graded separately: on Inspiron through MV2's hands (seed 23) and as compete job
slr-chain-v1 (seed 24).

- BB-7: test_chain and test_cover_n080 pass before the run. 85%.
- BB-8 (up walk): reaches 82 or more: 45%; 86 or more: 20%; 94: 7%.
- BB-9 (down walk): reaches 77 or less: 40%; 70 or less: 15%; 58: 3%.
- BB-10: summary_chain.json and a STATUS line, no worker error. 85%.
- BB-11: every found_*.json passes verify_cover when re-checked by the next run. 97%.

## What follows

- Every new size: commit its certificate with a test that re-checks it with verify_cover and the
  independent pointwise method of test_cover_n080.py (test_first), a fresh scoop check, then the
  Lean kernel check on Inspiron (gen_lean_cover.py v5).
- An article only after the Lean check of the 80 (or with two exact checks if Lean cannot run
  within a day), worded as a partial result: one or more new sizes of a conjecture already known
  to be false for many n.
- A walk that gets stuck: record where and with what uncovered measure. Next ideas: retries with
  other seeds, larger vmax, or starting the down walk from the polished 80 (two removals).
- A float result is never quoted as exact. Only verify_cover results are stated as facts.
