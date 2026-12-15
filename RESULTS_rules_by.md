# RESULTS_rules_by: route 44, the exact finisher from near misses (job a, partial)

Graded 2026-12-15 (~19:30 UTC) against [PREREG_rules_by.md](PREREG_rules_by.md). Made with AI
agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0.

**Status: partial.** Job `slr-lpnear-a-v2` (seed 44, groups 81,61,76,73 / 62,74,60,59 / 89,71,91 /
85,86,69) ran on the Dell from 15:53 to 17:55 UTC and was then stopped by its host (run step exit
143, about 2 h of the planned 7 h). Its per-slice logs and best files survived; `lpnear.json` has
no `workers` or `best_E` section because those are written at the end. Job `slr-lpnear-b-v1` (the
other 12 sizes and control C2) is still queued. Raw files: [runs/lpnear-a-v2/](runs/lpnear-a-v2/).

## What job a shows

- Setup fetched all 78 near files (`missing: []`); **C1 passed** (both exact checkers accept
  `cover_n083.json` and reject speeds 1..83 at zero shifts, gap 1/84).
- Every start was first descended by the exact chain LP. From the best route-43 starts the descent
  ended at |E| < 5e-12 on all 13 sizes. From worse starts it ended on round-number floors
  (E = -18.0, -16.0, -14.2, -11.0, -8.0, -6.0, -5.0, -3.0, -2.0, ...): radii 1/(n + 1 + E) set by
  rigid cycles.
- Then 28,089 moves in 15-minute slices (30 for n = 81), 8,450 of them speed moves (80% on a
  runner of the binding cycle). **No speed move ever improved a best state** (speed_improved = 0
  on all 13 sizes) and no size was certified. n = 73 has no slice record (the job stopped in it).

| n | best E after first descent | best E at stop | moves | speed moves |
|---|---|---|---|---|
| 59 | 2.6e-12 | 2.6e-12 | 3002 | 916 |
| 60 | 1.7e-12 | 1.8e-12 | 2801 | 812 |
| 61 | 2.3e-13 | 4.1e-13 | 2580 | 773 |
| 62 | 5.7e-14 | 5.7e-14 | 3187 | 946 |
| 69 | 1.7e-12 | 1.7e-12 | 1677 | 482 |
| 71 | -4.0e-12 | -8.4e-13 | 1669 | 515 |
| 73 | 3.1e-13 | (no slice) | - | - |
| 74 | -2.1e-12 | -2.1e-12 | 1799 | 561 |
| 76 | 4.7e-13 | 4.7e-13 | 1703 | 531 |
| 81 (control) | -3.7e-13 | -1.8e-13 | 3038 | 924 |
| 85 | -1.3e-12 | -1.3e-12 | 2593 | 726 |
| 86 | -1.6e-13 | -1.6e-13 | 1158 | 352 |
| 89 | -2.1e-13 | -2.1e-13 | 2058 | 685 |
| 91 | 0.0 | 0.0 | 824 | 227 |

Values within about 5e-12 of 0 are float noise around E = 0 exactly: lpnear certifies only below
R (1 - 1e-12), and none of these went there.

## What the plateau is

E = 0 means radius exactly 1/(n + 1): a closed cover whose open arcs leave a few touching points.
Speeds 1..n at shift 0 are already at E = 0, so in E alone these near misses are no better than
the trivial example. What route 43 really lowered is the number of touching points. At n = 81 the
route-43 c = 5 and c = 4 starts both have U = 5.3175755e-9 at radius 1/(n + 1.001), and

  2 (1/160 + 1/86) (1/82 - 1/82.001) = 5.31758e-9,

so U is exactly two touching points of the rigid pair 160 + 86 (82 * gcd = 164 divides
2 (160 + 86) = 492), nothing else. Each touching point between speeds a and b contributes
(1/a + 1/b)(R - R') to U. On this plateau the chain LP's objective is flat, so route 44's speed moves
(judged by the radius only) could not see progress. This motivates route 46
([PREREG_rules_ca.md](PREREG_rules_ca.md)): an exact scan of all one-runner replacements, with the
number of touching points as the objective.

## Grades (job a; job b pending)

- **BY-1** (80%): **failed.** C1 passed, but job a did not exit 0 (stopped by the host at ~2 h).
- **BY-2** (60%): pending (job b).
- **BY-3** (30%): **failed.** n = 81 stayed at E = -1.8e-13 after its 30-minute slice and 924
  speed moves; the stalled starts were not turned back into the known cover.
- **BY-4** (12%): no open size in job a's 12; job b pending.
- **BY-5** (70%): **failed** (cannot be met). Only 3 of job a's 12 open sizes end above their
  first-descent E, all inside float noise; job b has only 12 sizes, so 20 of 25 is out of reach.
- **BY-6** (50%): 0 of 12 so far; pending, needs 10 of job b's 12.
- **BY-7** (95%): no found files; pending.

Job a is not re-run: its 2 hours already show the plateau on all 13 sizes, and route 46 starts
from the same near files with a move that can act on it.

## Limits

A heuristic search on a wall-clock budget, cut short by its host. A miss says nothing about
whether a size has a counterexample. Float radii only guide; only the two exact checks count.
