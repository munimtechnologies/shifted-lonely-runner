# PREREG_rules_be: route 25 (rules.py), new swap rules next to the known covers, and the walls at 81 and 69

Written 2026-12-04 ~21:00 UTC, before rules.py was run anywhere. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code),
CC BY 4.0 (text).

## Status when written

- Known sizes in 58..94: 63 (Callens), 79, 80, 82, 83 (MV2; all five kernel-checked in Lean, the
  82 and 83 on 4 Dec, LEAN_8283.md). Open: 58..62, 64..78, 81, 84..94 (32 sizes).
- Route 24 (gadget.py, one rule R5 = evens 2..2(n + 1) without {4, 16, 20, 40, 96, 120}, plus
  {3, 5, 9, 15, 45}) gave 82 and 83 and then stalled: gate probe Z16 found nothing, and the 240-min
  Dell long run found only 82 and 83 (RESULTS_rules_bd.md).
- Two signals from the long run (out/w*.jsonl):
  1. Its speed moves kept adding 27 and removing 36 (84, 85, 89, 64, 69), and at 88 also adding 81
     and removing 108.
  2. At 81 and 69 the final uncovered measure U was exactly proportional to the slack e
     (81: 2.127e-08 at e = 0.004 and 5.318e-09 at e = 0.001; 69: 2.743e-06 and 6.858e-07; ratio
     4.000 in both). Elsewhere it was not (for example 86: 8.70e-06 and 8.43e-06). We read this as
     a configuration whose loneliest moment is exactly 1/(n + 1): tight, E = 0, not a
     counterexample. Both 83 and 71 (= n + 2) are prime, but so are 61, 73 and 89, where no wall
     showed, so we do not read anything into that yet.

## Route 25 (rules.py v1)

R5 read as parts: {4, 16, 96} out, {3, 9} in (Poliakova's {8, 32, 192} / {3, 9} of
arXiv 2609.23952, halved) and a count-neutral patch 5 * {4, 8, 24} out, 5 * {1, 3, 9} in. New
starting shapes:

| rule | out | in | fits for |
|---|---|---|---|
| R5c | R5's six and 36 | R5's five and 27 | n >= 59 |
| R5cc | R5's six and 36, 108 | R5's five and 27, 81 | n >= 59 |
| R7 | {4, 16, 96, 28, 56, 168} (the 7-patch instead of the 5-patch) | {3, 9, 7, 21, 63} | n >= 83 |
| R57 | R5's six and 28, 56, 168 (nine out) | R5's five and 7, 21, 63 (eight in) | n >= 83 |

Shifts start from the nearest known cover (79, 80, 82, 83; ties to the larger); an even speed it
lacks takes the shift of its nearest even speed (ties: the smaller), a new odd speed starts at 1/4.

### Gate probe Z17 (test_probe_z17.py, run by the publish gate)

For n in 84, 85, 86, 88 and each of R5c, R5cc, R7, R57 (16 pairs, template: the 83): md80.descend
at R = 1/(n + 1.002) for up to 14 s (no kicks, no polish; the same method and slack as Z16, 2 s
less). U = 0 goes to md80.finish. Seed 17, budget 370 s.

- BE-1: S1 and S2 PASS (R5 equals gadget's shape for 59..94; all four rules fit at the four sizes;
  the 83 started as R5 covers at 1/84.002). 95%.
- BE-2: at a majority (3 or 4) of the four sizes, the best new rule ends with a lower U than Z16's
  R5 result (84: 3.1e-06, 85: 1.4e-05, 86: 1.2e-05, 88: 1.6e-05). 45%.
- BE-3: R57 is the best rule at a majority (3 or 4) of the sizes. 30%.
- BE-4: an exact cover for some size in the probe. 12%.
- BE-5: all 16 pairs scanned and the probe ends within 420 s. 85%.
- BE-6: the start U0 of R7 is above that of R5c at all four sizes (the shifts were tuned with the
  5-patch, so dropping it should hurt the start). 75%.

### The long run (rules.py run, MV2's Dell, 4 workers, 240 min, seed 25, e = 0.002)

Worker 0, wall job: 81, then 69, each with gadget's method (R5, the 80 as template, e = 0.004,
descent, 60 s chain polish, kicks until its half of the time ends), then on the final
configuration U at e = 0.004, 0.002, 0.001, 0.0005, 0.00025, the float E and the widest gaps at
e = 0.0005 (midpoint as a fraction, the speeds at both ends). Workers 1..3: the 54 pairs (84..94
with all four rules; 81, 69, 62, 61, 59 with R5c and R5cc) round robin, md80.search (descent and
kicks) for up to 20 min each at e = 0.002, every near miss written (best_nNNN_rule.json).

- BE-7: test_rules, test_gadget and test_covers pass before the run. 85%.
- BE-8: at least one new size. 30%. Three or more: 8%.
- BE-9: at 81 or 69 (or both), U on the final configuration halves with each halving of e, within
  10%, over all four halvings (the wall reproduced and confirmed tight). 60%.
- BE-10: at the wall sizes the float E of the final configuration is within 1e-6 of 0 (tight, not
  a counterexample, not far from it). 55%.
- BE-11: summary_rules.json and a STATUS line, no worker error. 85%.
- BE-12: every found_*.json passes verify_cover when re-checked by the next run. 97%.

## What follows

- Every certificate is copied by hand from the ledger or the found file, committed as
  cover_nNNN.json with a test (test_first), then Lean-checked on Inspiron.
- If a rule beats R5, the next long run uses it at every open size, and near misses are restarted
  from their best_*.json files.
- If the walls are confirmed tight, the next step is to read off the tight points (wall_nNNN.json)
  and look for the arithmetic reason, which would say what has to change at 81 and 69.
- A float result is never quoted as exact. Only verify_cover results are stated as facts.
