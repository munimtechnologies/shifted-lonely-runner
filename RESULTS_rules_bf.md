# RESULTS_rules_bf: route 26 (crossing.py) graded. No new size; the stalls are two-runner cycles

Graded 2026-12-06 against PREREG_rules_bf.md. Made with AI agents working in MV2's name (MV2,
Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text).

Runs graded:
- Long run on MV2's Dell, 6 Dec 2026 04:08 UTC, crossing.py v1 (commit 0bc6dee), 4 workers,
  240 s per configuration, the 56 configurations of route 25 (wall_n081, wall_n069, 54
  best_*.json). It finished all 56 in 8.2 minutes with no worker error. Records: runs/cross/.
- Sealed job slr-cross-walls-v1, 6 Dec 2026 02:04 UTC (the two walls and the four known
  covers 79, 80, 82, 83), 26 s. Records: runs/cross-walls/.

## Result in one paragraph

No new size. In all 56 configurations the chain polish, the single and pair swaps of the
critical cycle's runners and the ratchet found no cover (the ratchet made 0 steps in 6 tries
everywhere). What the run did give is the exact reason for each stall. In 33 of the 56 polished
configurations the binding constraint is a cycle of just two runners, and every one of those
has the radius k g / (2 (a + b)) with an integer k (g = gcd(a, b)); 31 have k = 2 and g = 2,
so the radius is exactly 2 / (a + b) and the margin E is exactly the integer (a + b)/2 - (n + 1).
Ten configurations, at n = 59, 61, 62, 69 and 81, sit exactly on 1/(n + 1): there the two
speeds add up to 2(n + 1).

## The two-runner cycle (exact, two lines)

Runner a is within R of the start on arcs of half-width R/a around the times (i - s_a)/a.
Suppose one arc of a is directly followed by an arc of b, and elsewhere an arc of b is directly
followed by an arc of a, with the two a-arcs p/a apart and the two b-arcs q/b apart. Neither
junction may leave a gap: R(1/a + 1/b) >= (distance of the two centres), twice. Adding the two
conditions cancels both starting points and leaves

    R >= (p b - q a) / (2 (a + b)),

and p b - q a is a multiple of g = gcd(a, b). So a two-runner cycle can only bind at the
radii k g / (2 (a + b)), k = 1, 2, 3, ... It is below 1/(n + 1) only if k g (n + 1) < 2 (a + b).
For two even speeds and k = 2 that means a + b > 2(n + 1); a + b = 2(n + 1) is a wall.

crossing.py computes the critical cycle of the whole chain exactly (Fractions), so the ratios
below are exact, not fitted.

## The ten walls (critical ratio exactly 1/(n + 1), k = 2)

| n | configuration | two runners | a + b |
|---|---|---|---|
| 59 | best_n059_R5c, best_n059_R5cc | 118, 2 | 120 = 2 x 60 |
| 61 | best_n061_R5c | 118, 6 | 124 = 2 x 62 |
| 62 | best_n062_R5c | 62, 64 | 126 = 2 x 63 |
| 62 | best_n062_R5cc | 104, 22 | 126 = 2 x 63 |
| 69 | wall_n069, best_n069_R5c, best_n069_R5cc | 138, 2 | 140 = 2 x 70 |
| 81 | wall_n081, best_n081_R5c | 162, 2 | 164 = 2 x 82 |

After the polish the binding pair at 81 is (162, 2), not the (160, 86) crossing that
RESULTS_rules_be.md read off the unpolished float records, and at 69 it is (138, 2), not
(114, 26). Both statements can be true (the polish moves the configuration along the wall),
but only the polished pairs are computed exactly here. The sealed job reproduced both.

## The 23 integer plateaus (two-runner cycle, above 1/(n + 1))

| n | configuration | two runners | exact radius | E |
|---|---|---|---|---|
| 61 | R5cc | 2, 81 | 3/166 | -6.667 |
| 81 | R5cc | 50, 106 | 1/78 | -4 |
| 84 | R7 | 26, 108 | 1/67 | -18 |
| 85 | R5c | 166, 2 | 1/84 | -2 |
| 85 | R57 | 90, 74 | 1/82 | -4 |
| 86 | R57 | 2, 160 | 1/81 | -6 |
| 87 | R5c | 82, 88 | 1/85 | -3 |
| 87 | R5cc | 144, 26 | 1/85 | -3 |
| 87 | R57 | 168, 62 | 3/230 | -11.333 |
| 88 | R5c | 78, 94 | 1/86 | -3 |
| 88 | R5cc | 138, 34 | 1/86 | -3 |
| 88 | R57 | 2, 160 | 1/81 | -8 |
| 89 | R5c | 2, 174 | 1/88 | -2 |
| 89 | R57 | 2, 166 | 1/84 | -6 |
| 90 | R5c | 170, 2 | 1/86 | -5 |
| 91 | R5cc | 82, 92 | 1/87 | -5 |
| 92 | R5cc | 82, 98 | 1/90 | -3 |
| 92 | R57 | 78, 92 | 1/85 | -8 |
| 93 | R5c | 70, 108 | 1/89 | -5 |
| 93 | R57 | 2, 144 | 1/73 | -21 |
| 93 | R7 | 148, 2 | 1/75 | -19 |
| 94 | R5c | 172, 2 | 1/87 | -8 |
| 94 | R5cc | 172, 2 | 1/87 | -8 |

E = 1/radius - (n + 1). Twenty-one of these are k = 2, g = 2 (radius 2/(a + b)); the two
with radius 3/166 and 3/230 are k = 3. The runner of speed 2 is one of the pair in 11 of the 23.

## The other 23 (longer cycles)

Critical cycles of 3 to 15 runners. The closest to a cover: 84 runners, R5cc, an 8-cycle at
exactly 19061127/1613548478 = 1/84.651 (E = -0.349); 84, R5c, a 15-cycle (E = -0.439);
86, R5cc, a 14-cycle (E = -1.085); 86, R5c, a 7-cycle (E = -1.218).

Best margin after the polish per open size: 59, 61, 62, 69, 81: 0 (walls); 84: -0.349;
85: -2; 86: -1.085; 87: -3; 88: -3; 89: -2; 90: -4.529; 91: -5; 92: -3; 93: -5; 94: -8.

## The four known covers (sealed job)

| n | critical cycle after the polish | exact ratio | E |
|---|---|---|---|
| 79 | 7 runners: 78, 45, 124, 80, 3, 160, 86 | 126156/10151651 | 0.469 |
| 80 | 4 runners: 158, 162, 2, 160 | 13041/1062238 | 0.4537 |
| 82 | 23 runners | (see runs/cross-walls/c0.jsonl) | 0.6260 |
| 83 | 5 runners: 160, 122, 24, 92, 78 | 16557/1397314 | 0.3942 |

A by-product: the polish lifts our 79-runner cover from E = 0.0122 to 0.469 in floating
point, and md80.finish wrote a rounded certificate that verify_cover accepts with exact margin
bound 0.459 (runs/cross-walls/found_n079_cover_n079_0.json). So E_79 >= 0.459 by an exact
rational check. It is not Lean-checked yet; the Lean-checked 79 keeps its 0.0122. The 80, 82
and 83 moved by less than 0.0001.

## Grades

BF-1..BF-4 and BF-7 were written for gate probe Z18. The probe left no record in the gate
ledger, so they are graded from the long run where it speaks, and marked n/a where it does not.

| | prediction | grade |
|---|---|---|
| BF-1 | raw 81 is a wall, exactly 1/82 (80%) | n/a: the raw cycle was not recorded. The raw float margin is E0 = -0.0040, the polished ratio is exactly 1/82 |
| BF-2 | raw 81's cycle is the 2-cycle {160, 86} (65%) | n/a for raw; the polished cycle is {162, 2}, so FAILED as far as it can be read |
| BF-3 | raw 69 is a wall, exactly 1/70 (75%) | n/a (raw E0 = -0.0040); polished exactly 1/70 |
| BF-4 | 69's cycle is a 2-cycle whose speeds add up to 140 (55%) | HELD for the polished cycle {138, 2} |
| BF-5 | after the polish both are walls, E1 in [-1e-6, 0] (55%) | HELD (E1 = -6.9e-11 and -6.9e-11, exact ratios 1/82 and 1/70) |
| BF-6 | no cycle below 1/(n + 1) (97%) | HELD |
| BF-7 | probe prints STATUS within 400 s (75%) | n/a |
| BF-8 | test_crossing and test_swaps pass before the run (80%) | HELD (22 tests, exit 0) |
| BF-9 | at least one new size (6%) | did not happen |
| BF-10 | E1 >= E0 for every configuration (99%) | HELD (56 of 56) |
| BF-11 | a majority have a 2-cycle as critical cycle (50%) | HELD (33 of 56) |
| BF-12 | among the 2-cycles a majority are resonant, 2(a + b)/(g(n + 1)) an integer (45%) | FAILED (10 of 33; but all 33 have an integer k) |
| BF-13 | at least 3 configurations besides the two walls are walls (35%) | HELD (8) |
| BF-14 | summary, no worker error, at least 50 done (75%) | HELD (56 done, no error) |

Seven held, two failed (BF-2, BF-12), one low-probability event did not happen, four n/a.

## What it means

- Route 26 is closed. Swapping one or two runners of the critical cycle and re-polishing does
  not leave these basins; the stalls are properties of the junction pattern, not of the
  starting points.
- The quantisation says what a successful configuration must avoid: any pair of even speeds
  with a + b <= 2(n + 1) whose arcs meet in both orders with k = 2. In the shapes searched so
  far the pair (2, 2n) or its neighbours does exactly that.
- Next is a different kind of object: a uniform rule (PREREG_rules_bh.md: Poliakova-type local
  rules with every speed allowed, and with base steps 3 and 4 instead of 2).

## Limits

The cycles are those of our own stored configurations after an LP polish of a fixed junction
order. They say nothing about all configurations of n runners. The 2-cycle bound is elementary
and may well be known; we did not find it written for the shifted problem. All code was written
by AI agents working in MV2's name and no human expert has checked it.
