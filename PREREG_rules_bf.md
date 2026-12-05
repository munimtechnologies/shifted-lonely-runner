# PREREG_rules_bf: route 26 (crossing.py), exact critical cycles and swaps aimed at them

Written 2026-12-05 ~11:15 UTC, before crossing.py was run anywhere (it was written in a run with
no shell, desk-checked only). Made with AI agents working in MV2's name (MV2, Munim, Inc.); no
human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0 (text).

## Status when written

- Known sizes in 58..94: 63 (Callens), 79, 80, 82, 83 (MV2; all kernel-checked in Lean). Open:
  58..62, 64..78, 81, 84..94 (32 sizes).
- Route 25 found nothing (RESULTS_rules_be.md). The walls at 81 and 69 are two-runner crossings
  at exactly 1/(n + 1): 81 with speeds 160 and 86 (k = 3), 69 with 114 and 26 (k = 2); all ten
  widest gaps at 69 lie between speeds adding up to 140 = 2(n + 1). Read from float records and
  hand arithmetic; not yet computed exactly.

## Route 26 (crossing.py v1)

Per configuration: chain polish (anneal58.chain_polish, at most 30% of its time budget); the
critical cycle of the chain at the polished configuration, exactly (Bellman-Ford in Fractions,
Dinkelbach steps); single and pair swaps of the cycle's runners (up to four of them) to any free
speed up to 400 at radius 1/(n + 1) (1 - 1e-9); then the anneal58 ratchet for the rest of the
budget. Every cover goes to md80.finish (exact, verify_cover). The two-runner crossing radius
|p b - q a| / (2 (a + b)) is in crossing_ratio; test_crossing.py checks both wall identities.

### Gate probe Z18 (test_probe_z18.py, run by the publish gate; fails on purpose)

For runs/rules/wall_n081.json and wall_n069.json: the critical cycle as stored ("raw"), then a
chain polish (at most ~100 s) and the critical cycle again ("pol"). Budget 330 s.

- BF-1: raw 81 is a WALL (critical ratio exactly 1/82). 80%.
- BF-2: raw 81's critical cycle is the 2-cycle {160, 86} (k = 3). 65%.
- BF-3: raw 69 is a WALL (exactly 1/70). 75%.
- BF-4: raw 69's critical cycle is a 2-cycle whose two speeds add up to 140. 55%.
- BF-5: after the polish, both are still WALLs and E1 lies in [-1e-6, 0]. 55%.
- BF-6: neither raw nor polished cycle is BELOW 1/(n + 1) (no counterexample). 97%.
- BF-7: the probe prints STATUS for both sizes within 400 s. 75%.

### The long run (crossing.py on MV2's Dell, 4 workers, 240 s per configuration)

Inputs: the 56 configurations of the route-25 run (wall_n081, wall_n069 and the 54 best_*.json),
walls first, then by recorded U, smallest first.

- BF-8: test_crossing and test_swaps pass before the run. 80%.
- BF-9: at least one new size (an exact cover, found_*.json). 6%.
- BF-10: for every configuration E1 >= E0 (the polish never lowers the margin). 99%.
- BF-11: a majority of the processed configurations have a 2-cycle as their polished critical
  cycle. 50%.
- BF-12: among those 2-cycles, a majority are resonant: 2(a + b) / (g (n + 1)) is an integer
  (g = gcd(a, b)). 45%.
- BF-13: at least 3 configurations other than the two walls are WALLs after the polish. 35%.
- BF-14: summary_crossing.json and a STATUS line, no worker error, at least 50 configurations
  done. 75%.

## What follows

- A found file: copy the certificate by hand, commit it as cover_nNNN.json with a test, then a
  kernel-only Lean check on Inspiron, as for 79, 80, 82 and 83.
- If resonant crossings dominate, the next search forbids them: a descent whose objective
  counts, besides uncovered time, the junctions of resonant pairs in the chain, or rules whose
  speed sets break the pairs 2j, 2(n + 1) - 2j where the walls form.
- A float result is never quoted as exact. Only verify_cover results and the Fraction ratios of
  crossing.py are stated as facts.
