# RESULTS_rules_bx: routes 41 and 43 graded. No new size; the six-for-five start lowers 12 of 25 sizes and re-finds n = 81

Graded 2026-12-15 (about 08:30 UTC) against [PREREG_rules_bu.md](PREREG_rules_bu.md) (BU-1 to BU-4),
[PREREG_rules_bv.md](PREREG_rules_bv.md) (BV-3, BV-4) and [PREREG_rules_bx.md](PREREG_rules_bx.md)
(BX-1 to BX-6), all written before these jobs ran. Graded in a run with no shell, by reading the
jobs' own output files. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert
has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

**Status (read this first).** A negative result for these start families and time budgets: none of
the four searches certified a new size of the **shifted** Lonely Runner Conjecture. Route 43a
(c = 6) re-found n = 81, its positive control, after 8 descent iterations. The open sizes are still
58..62, 68..78 and 85..94 (26). Nothing here bears on the classical conjecture, and a miss by a
heuristic search says nothing about whether a size has a counterexample.

## The runs

| route | job | start family | machine | time (UTC) | CPU | peak memory | exit | found |
|---|---|---|---|---|---|---|---|---|
| 41 | Inspiron, `runk41.sh` | Ma's V_n, top 5(n + 1), n = 67 shifts, 10 sizes | Inspiron (i5-2430M) | 12 Dec 03:57-10:38 | 2 | not measured | 0 | none |
| 43a | `slr-fam-m6-v1` | six-for-five family, top 6(n + 1), n = 83 shifts | Blade | 14 Dec 08:21-15:25 | 4 | 0.06 GB | 0 | n = 81 only (control) |
| 43b | `slr-fam-m5-v1` | the same, top 5(n + 1) | Blade | 14 Dec 15:31-22:34 | 4 | 0.06 GB | 0 | none |
| 43c | `slr-fam-m4-v1` | the same, top 4(n + 1) | Dell | 14 Dec 09:29-17:01 | 4 | 0.06 GB | 0 | none |

The six-for-five family is the even speeds 2..2(n + 1) without 4, 16, 20, 40, 96, 120, plus 3, 5, 9,
15, 45 (route 24, `gadget.py`). Raw records: [runs/fam-k-insp/](runs/fam-k-insp/),
[runs/fam-m6-v1/](runs/fam-m6-v1/), [runs/fam-m5-v1/](runs/fam-m5-v1/),
[runs/fam-m4-v1/](runs/fam-m4-v1/) (fam_g.json, per-worker w*.jsonl, and for route 43 every
size's best configuration `near_nNNN.json`). Each fam_g.json says route "39b" inside because
fam_g.py writes it, and its sanity key `G65_equals_cover_speeds` is false. That is expected: the
wrappers replace fam_g's family before that check runs, as in RESULTS_rules_bw.md.

## Route 43: best uncovered measure per size

U is the measure of the times no runner covers, at the search radius 1/(n + 1 + e) (e = 0.004,
then 0.001), the best a worker reached; 0 is a cover. Read off each fam_g.json, key
`search[].best`. "Before" is the smallest U over routes 39b, 40b, 41b, 42a and 42b
([RESULTS_rules_bw.md](RESULTS_rules_bw.md)), with the route that reached it.

| n | 43a (c = 6) | 43b (c = 5) | 43c (c = 4) | before | lower than before? |
|---|---|---|---|---|---|
| 59 | 8.4e-7 | 8.9e-7 | 3.6e-4 | 3.0e-7 (41b) | no |
| 60 | **6.9e-7** | 6.7e-5 | 2.3e-4 | 1.7e-4 (42a) | yes |
| 61 | 4.89e-7 | 5.3e-7 | 1.8e-6 | 4.86e-7 (39b) | no |
| 62 | 1.7e-7 | 2.0e-4 | **6.3e-8** | 7.2e-7 (39b) | yes |
| 68 | 3.9e-4 | 4.5e-5 | 2.4e-5 | 8.3e-7 (39b) | no |
| 69 | 6.5e-7 | 6.5e-7 | 7.0e-7 | 1.3e-7 (39b) | no |
| 70 | 1.4e-4 | 1.4e-4 | 2.8e-4 | 1.2e-6 (39b) | no |
| 71 | 3.4e-4 | 6.0e-7 | 2.9e-4 | 2.8e-7 (39b) | no |
| 72 | 1.8e-4 | **5.9e-6** | 2.2e-4 | 1.7e-5 (40b) | yes |
| 73 | 1.2e-6 | 1.0e-3 | 7.9e-7 | 4.1e-7 (39b) | no |
| 74 | 2.4e-6 | 1.3e-3 | 5.9e-7 | 4.8e-7 (39b) | no |
| 75 | **2.0e-6** | 1.1e-5 | 1.0e-3 | 3.2e-6 (42b) | yes |
| 76 | 2.2e-3 | 3.2e-3 | **6.7e-7** | 1.2e-5 (41b) | yes |
| 77 | 3.1e-3 | 2.2e-3 | 1.1e-3 | 5.8e-7 (39b) | no |
| 78 | 2.2e-3 | 1.2e-5 | 2.2e-3 | 3.6e-6 (40b) | no |
| 85 | **4.0e-7** | 6.2e-6 | 5.0e-7 | 6.5e-5 (42a) | yes |
| 86 | **4.5e-7** | 1.4e-6 | 1.1e-5 | 1.7e-4 (39b) | yes |
| 87 | 1.0e-5 | 1.9e-5 | 2.0e-5 | 2.2e-6 (42a) | no |
| 88 | 8.2e-6 | 2.0e-5 | **6.9e-6** | 1.4e-3 (41b) | yes |
| 89 | **1.7e-7** | 2.4e-6 | 2.7e-6 | 4.2e-4 (41b) | yes |
| 90 | **3.2e-5** | 5.7e-5 | 3.5e-5 | 1.3e-4 (39b) | yes |
| 91 | **7.4e-7** | 3.8e-5 | 3.8e-5 | 1.7e-4 (42a) | yes |
| 92 | 3.9e-5 | 3.5e-5 | **3.4e-5** | 9.2e-4 (39b) | yes |
| 93 | 6.2e-5 | 4.6e-5 | 4.8e-5 | 1.4e-6 (41b) | no |
| 94 | 1.2e-4 | 7.6e-5 | 1.2e-4 | 4.0e-7 (41b) | no |
| 81 (control) | **0 (cover)** | 5.3e-9 | 5.3e-9 | 2.8e-6 (39b) | known size |

Bold: a new best for that size. Values are rounded; comparisons use the unrounded floats (at
n = 61, 43a's 4.8916e-7 is just above 39b's 4.8638e-7).

## Route 41 (Inspiron): best uncovered measure

| n | 61 | 62 | 68 | 69 | 70 | 71 | 72 | 73 | 74 | 77 |
|---|---|---|---|---|---|---|---|---|---|---|
| route 41 | 2.3e-3 | 2.8e-6 | 4.3e-6 | 5.7e-7 | 1.0e-4 | 6.8e-5 | 4.6e-5 | 5.8e-5 | 8.5e-5 | 2.6e-4 |
| route 39b | 4.9e-7 | 7.2e-7 | 8.3e-7 | 1.3e-7 | 1.2e-6 | 2.8e-7 | 3.3e-5 | 4.1e-7 | 4.8e-7 | 5.8e-7 |

Inspiron's 2011 laptop processor ran only 3 to 18 descent iterations per size slice. The sealed
jobs on the Blade and Dell mostly ran 40 to 290 ([run log](runs/fam-k-insp/w0.jsonl) against
[runs/fam-m6-v1/w0.jsonl](runs/fam-m6-v1/w0.jsonl)). So route 41 was a much weaker search than its
pre-registration assumed, and its miss says little about the c = 5 start in Ma's family.

## Grades

| id | prediction | p | outcome |
|---|---|---|---|
| BU-1 | route 41's self-check passes and the job finishes with no worker error | 85% | **held**: FAMK ran past its self-check, both workers `error: null`, exit 0 |
| BU-2 | route 41 certifies at least one of its ten sizes | 20% | **failed** |
| BU-3 | route 41's U is below route 39b's on at least 5 of 8 sizes | 45% | **failed**: 0 of 8 |
| BU-4 | any found file passes both re-checks | 95% given BU-2 | **not tested** (no file) |
| BV-3 | route 41 writes a fam_g.json with a `search` list within 9 h of its start | 80% | **held**: started 03:57:41, done 10:38:01 (6 h 40 min) |
| BV-4 | every found file of route 41 or 41b passes both in-job re-checks | 95% | **not tested** (no file) |
| BX-1 | fam_m's self-check passes; all three jobs exit 0 with no worker error | 85% | **held** (`check={'template_n': 83, 'template_top': 168, 'M81_top': 492}` in 43a) |
| BX-2 | route 43a (c = 6) certifies n = 81, the control | 55% | **held**: `found_n081_w0.json`, 7,146 arcs, after 8 descent iterations on the first scan |
| BX-3 | at least one job certifies at least one of the 25 open sizes | 25% | **failed** |
| BX-4 | on at least 8 of the 25 open sizes, route 43's best U is below every earlier route's | 40% | **held**: 12 of 25 (60, 62, 72, 75, 76, 85, 86, 88, 89, 90, 91, 92) |
| BX-5 | every found file passes both in-job re-checks | 95% | **held**: n = 81 passes `verify_cover` and `check65` |
| BX-6 | every job writes `near_nNNN.json` for each size it reached | 80% | **held**: 26 files per job |

## What the numbers say

- **The search reaches a cover that is known to exist in its family.** At c = 6 the n = 81 cover
  appeared on the first scan from our n = 83 cover's shifts. The family and template are right for
  81. Nothing about the search itself stops it on the other sizes.
- **At c = 5 and c = 4 the descent undid the top move for n = 81.** Both best configurations are
  the plain six-for-five family for 81 (top 164 = 2 x 82 back in place) and stop at exactly the same
  U = 5.3176e-9. That is the two-runner crossing we found in route 25: speeds 160 and 86 add up to
  3 x 82 ([RESULTS_rules_be.md](RESULTS_rules_be.md)), so that pair's two contacts cannot both
  overlap at radius 1/82, whatever the shifts. A floor that two independent runs hit to 7 digits is
  a rigid obstruction, not bad luck.
- **The six-for-five start is best for the upper range.** On 85..92 route 43 lowered U by one to
  three orders of magnitude (n = 89: 4.2e-4 to 1.7e-7; n = 86: 1.7e-4 to 4.5e-7). Ma's family
  stays better on 68..71, 73, 74, 77 and at 93, 94 (c = 5).
- **The closest misses now** are 62 (6.3e-8), 69 (1.3e-7, route 39b), 89 (1.7e-7), 71 (2.8e-7,
  39b), 59 (3.0e-7, 41b), 85 (4.0e-7) and 94 (4.0e-7, 41b). Route 43 saved its near misses, so they
  can be finished exactly.

## What changed outside this repository (prior-art check, 15 Dec 2026, about 08:10 UTC)

- [Issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110): no comment after
  12 Dec 18:48 UTC. The open list there is 58..62, 68..78, 85..94.
- arXiv (`all:"lonely runner"`, newest 8): one new paper, Peng, arXiv:2612.20846 (13 Dec), on the
  classical conjecture for speeds below (2 + epsilon)n and large n. It reports no shifted
  counterexample.
- Zenodo (`"shifted lonely runner"`): the newest record is this repository's archive (13 Dec).
  There is no record for an open size.

## Next

Route 44 ([PREREG_rules_by.md](PREREG_rules_by.md), `lpnear.py`) is an exact finisher started from
route 43's 75 saved near misses. It alternates chain + LP (route 38's `lpshift.py`) with speed moves
aimed at the runners on the binding cycle, which is where a rigid pair like 160 + 86 sits.

## Limits

These are heuristic searches with wall-clock budgets on shared machines. They cannot be reproduced
step for step, and a miss is no evidence that a size has no counterexample. U is a float measure at
a radius slightly below 1/(n + 1). Only md80.finish's exact certification at 1/(n + 1) counts as a
cover. Carried out with AI agents working in MV2's name; no human expert has checked it.
