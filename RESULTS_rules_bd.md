# RESULTS_rules_bd: gate probe Z16 and the route-24 long run graded; walls at 81 and 69

Graded 2026-12-04 ~21:00 UTC against PREREG_rules_bd.md (Z16) and PREREG_rules_bc.md (the long
run, BC-10..BC-15), both written before the runs. Made with AI agents working in MV2's name (MV2,
Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text).

## Headline

- No new size beyond 82 and 83. The nearest-template probe Z16 found nothing, and the 240-minute
  long run on MV2's Dell found only 82 and 83 (plus a second, different 83 certificate,
  cover_n083_w0.json).
- Both 82 and 83 passed a kernel-only Lean check on 4 Dec (LEAN_8283.md): exact loneliest moments
  1/83.62599 and 1/84.39412, so E_82 >= 0.62599 and E_83 >= 0.39412.
- **Two walls.** At n = 81 and n = 69 the search ends on configurations whose uncovered measure is
  exactly proportional to the slack: two separate passes, at e = 0.004 and at e = 0.001, ended
  with U in the ratio 4.000. That is what a configuration with loneliest moment exactly 1/(n + 1) does
  (E = 0: tight, not a counterexample). Elsewhere U barely depends on e: real holes.

## Gate probe Z16 (ran 2026-12-04 02:55-02:57 UTC; report kept in the publish ledger)

Report: `T1=PASS | scanned=13/13 zero=0 found=0 | FOUND=NONE | elapsed=130`.

| n / template | U0 | U (16 s) | Z15's U (80 template, 5 s) |
|---|---|---|---|
| 84 / 83 | 1.8e-04 | 3.1e-06 | 4.0e-06 |
| 81 / 82 | 4.7e-04 | 6.5e-06 | 9.4e-06 |
| 85 / 83 | 4.5e-04 | 1.4e-05 | 2.0e-05 |
| 86 / 83 | 6.4e-04 | 1.2e-05 | 8.4e-06 |
| 69 / 80 | 3.1e-03 | 5.3e-04 | 1.4e-06 |
| 88 / 83 | 1.2e-03 | 1.6e-05 | 1.2e-05 |
| 87 / 83 | 1.1e-03 | 2.4e-05 | 7.8e-05 |
| 89 / 83 | 1.9e-03 | 4.2e-05 | 3.0e-05 |
| 90 / 83 | 2.3e-03 | 3.5e-05 | 4.5e-05 |
| 91 / 83 | 3.3e-03 | 3.9e-05 | 4.1e-05 |
| 92 / 83 | 4.3e-03 | 4.3e-05 | 4.1e-05 |
| 93 / 83 | 5.6e-03 | 8.9e-05 | 7.8e-05 |
| 94 / 83 | 6.5e-03 | 1.8e-04 | 1.3e-04 |

| id | prediction | prob. | outcome |
|---|---|---|---|
| BD-1 | T1 PASS | 90% | held |
| BD-2 | at least one new size | 50% | failed (84: 40%, 81: 10%, 69: 8%, three or more: 15%; all failed) |
| BD-3 | final U below Z15's at a majority of 84..94 | 70% | failed (5 of 11: 84, 85, 87, 90, 91) |
| BD-4 | all 13 sizes scanned | 85% | held |
| BD-5 | ends within 420 s | 85% | held (130 s) |

Three of five held. A closer template lowers the start (U0 at 84: 1.1e-03 from the 80 in Z15,
1.8e-04 from the 83) but not the end point after a short descent. The same 69 start that reached
1.4e-06 in Z15 ended at 5.3e-04 here: the 69 result depends on the descent's random order.

## The long run (gadget v1, MV2's Dell, 4 workers, seed 24, 2026-12-04 02:40-06:40 UTC)

`STATUS gadget v1 | found 82,83 | errors 0 | 240.0 min`. Two passes per size, at e = 0.004 and
then e = 0.001, each with descent, 60 s chain polish and kicks.

| id | prediction | prob. | outcome |
|---|---|---|---|
| BC-10 | tests pass before the run | 85% | held (graded in RESULTS_rules_bc.md) |
| BC-11 | at least one new size | 45% | held (82, 83); five or more (15%): failed; all 34 (2%): failed |
| BC-12 | 78 found / 81 found / 58 found | 40% / 15% / 3% | all failed (best U: 2.4e-03, 5.3e-09, 9.4e-04) |
| BC-13 | summary and STATUS line, no worker error | 85% | held |
| BC-14 | every found file passes verify_cover when re-checked | 97% | held for found_n082_w2.json (committed as cover_n082.json; test_covers.py passed on 4 Dec); found_n083_w0.json is re-checked by this commit's test_covers.py (class Extra) |
| BC-15 | lower_priority returns True, workers BelowNormal | 80% | held (nice = true for all four workers; BelowNormal seen by MV2's hands) |

Best uncovered measure per size (summary_gadget.json; the smaller of the two passes):

| n | best U | n | best U | n | best U |
|---|---|---|---|---|---|
| 81 | 5.3e-09 | 88 | 1.2e-05 | 62 | 1.7e-07 |
| 84 | 1.6e-06 | 89 | 1.3e-05 | 69 | 6.9e-07 |
| 85 | 6.2e-06 | 90 | 1.6e-05 | 61 | 6.2e-06 |
| 86 | 8.4e-06 | 91 | 3.3e-05 | 59 | 1.2e-05 |
| 87 | 4.8e-05 | 92 | 3.5e-05 | 72 | 1.3e-04 |
| | | 93 | 7.4e-05 | 60 | 1.9e-04 |
| | | 94 | 1.3e-04 | 58, 64..68, 70, 71, 73..78 | 2.3e-04 to 2.9e-03 |

## The walls at 81 and 69

U after each pass, from the workers' logs (out/w0.jsonl, out/w3.jsonl):

| n | U at e = 0.004 | U at e = 0.001 | ratio | speed changes |
|---|---|---|---|---|
| 81 | 2.1270e-08 | 5.3176e-09 | 4.000 | none |
| 69 | 2.7431e-06 | 6.8581e-07 | 4.000 | 27 in, 36 out (both passes) |
| 86 | 8.70e-06 | 8.43e-06 | 1.03 | none |
| 88 | 1.19e-05 | 1.18e-05 | 1.00 | (second pass: 27, 36, 81, 108, 156, 176, 234, 264) |
| 93 | 7.49e-05 | 7.40e-05 | 1.01 | 188, 282 / none |
| 62 | 1.87e-07 | 1.72e-07 | 1.09 | 20, 27, 36, 40, 80, 126 / 20, 40, 80, 126 |

When the target radius 1/(n + 1 + e) shrinks by about e/(n + 1)^2, a hole that exists already at
1/(n + 1) hardly changes, while a point where the runners only just touch at 1/(n + 1) opens
into an interval whose length grows in proportion to e. A ratio of exactly 4 for a fourfold
change of e, from two passes that each restarted from the same shape, says the descent at 81 and 69 converged to configurations
that are tight at exactly 1/(n + 1). That is the same wall route 23 met at 81
(RESULTS_rules_bb.md), now also at 69. Tight configurations are not counterexamples, and more
search time in the same shape will not cross the wall; a change of shape is needed there.

At 81 the constant U/e = 5.3e-06 corresponds, at radius scale 1/82^2, to a total rate of
about 0.036 in summed 1/speed over the touching points (for example a single point touched by two
runners of speed about 56). At 69 the rate is about 3.4, so many points or slow runners are
involved. These are float readings from two values of e only; PREREG_rules_be.md records the
configurations themselves and their gaps so the touching points can be read off exactly.

## What we learned

- R5 with re-timed shifts is spent near 82 and 83: 84 stays at about 1.6e-06 after 240 minutes.
- The descent's own speed moves point to a 3-chain (27 in and 36 out; 81 in and 108 out), and the
  factor structure of R5 suggests a 7-patch ({28, 56, 168} out, {7, 21, 63} in). Both are tried
  as starting shapes in route 25 (PREREG_rules_be.md).
- 62 is the closest size below 79 (1.7e-07) and is not at a wall.
