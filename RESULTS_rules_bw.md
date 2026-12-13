# RESULTS_rules_bw: routes 40b, 41b, 42a and 42b graded. No new size; the c = 5 start nearly closes 93 and 94

Graded 2026-12-14 (about 00:30 UTC) against [PREREG_rules_bt.md](PREREG_rules_bt.md) (BT-5, BT-6),
[PREREG_rules_bv.md](PREREG_rules_bv.md) (BV-1, BV-2, BV-4) and [PREREG_rules_bw.md](PREREG_rules_bw.md)
(BW-1 to BW-5), all written before these jobs ran. Route 41 (the same search on Inspiron; BU-1 to
BU-4, BV-3) has finished but its files are not back yet; it is graded separately. Graded in a run
with no shell, by reading the jobs' own output files. Made with AI agents working in MV2's name
(MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

**Status (read this first).** A negative result for these four start families and time budgets:
none of the four searches certified a new size of the **shifted** Lonely Runner Conjecture. Route
40b re-found the known n = 67 cover (a positive control). It says nothing about the classical
conjecture, and a miss by a heuristic search says nothing about whether a size has a
counterexample.

## The runs

All four ran as sealed jobs (python:3.12, standard library only) with the code committed in
99313fd (fam_k.py, boot_k.py) and 709c30d (fam_g.py), unchanged.

| route | job | start family | machine | time (UTC) | CPU | peak memory | exit | found |
|---|---|---|---|---|---|---|---|---|
| 40b | `slr-fam-h-v2` | V_n, top 6(n + 1), shifts of the n = 67 cover | Blade | 13 Dec 01:56-09:15 | 4 | 0.06 GB | 0 | n = 67 only (known) |
| 41b | `slr-fam-k-v3` | V_n, top 5(n + 1), n = 67 shifts, 18 sizes | Dell | 13 Dec 08:44-15:57 | 2 | 0.04 GB | 0 | none |
| 42a | `slr-fam-c4-v1` | V_n, top 4(n + 1), n = 67 shifts, 28 sizes | Blade | 13 Dec 12:02-19:10 | 2 | 0.04 GB | 0 | none |
| 42b | `slr-fam-c7-v1` | V_n, top 7(n + 1), n = 67 shifts, 18 sizes | Blade | 13 Dec 12:02-19:10 | 2 | 0.04 GB | 0 | none |

V_n is Zehao Ma's family (the even speeds 2..2(n + 1) without 8, 32 and 96, plus 3 and 9). Raw
records: [runs/fam-h-v2/](runs/fam-h-v2/), [runs/fam-k-v3/](runs/fam-k-v3/),
[runs/fam-c4-v1/](runs/fam-c4-v1/), [runs/fam-c7-v1/](runs/fam-c7-v1/) (fam_g.json and the
per-worker w*.jsonl; each fam_g.json says route "39b" inside because fam_g.py writes it).

Route 40b's n = 67 cover started at top 408 = 6 x 68 and its speed move went to 340 = 5 x 68 again
(`"changed": [340, 408]`, [runs/fam-h-v2/w1.jsonl](runs/fam-h-v2/w1.jsonl)), the same move route 39b
made; both in-job exact re-checks accepted it (4,965 arcs). Its file is
[runs/fam-h-v2/found_n067_w1.json](runs/fam-h-v2/found_n067_w1.json); 67 was already a checked
counterexample ([RESULTS_rules_bt.md](RESULTS_rules_bt.md)), so it adds no size.

## Best uncovered measure per size

U is the measure of the times no runner covers, at the search radius 1/(n + 1 + e) (e = 0.004, then
0.001 for sizes left open), the best a worker reached; 0 would be a cover. Read off each job's
fam_g.json, key `search[].best`. "-" means the route did not run that size. Route 39b is
`runs/fam-g-v1/fam_g.json`.

| n | 39b (c = 6, 65 shifts) | 40b (c = 6, 67 shifts) | 41b (c = 5) | 42a (c = 4) | 42b (c = 7) |
|---|---|---|---|---|---|
| 58 | 5.5e-5 | 2.8e-3 | **3.8e-5** | 6.9e-4 | 4.0e-4 |
| 59 | 8.9e-7 | 1.2e-6 | **3.0e-7** | 2.1e-4 | 1.2e-5 |
| 60 | 2.7e-4 | 1.8e-4 | 1.4e-3 | **1.7e-4** | 8.9e-4 |
| 61 | **4.9e-7** | 3.0e-4 | - | 2.1e-6 | 4.4e-3 |
| 62 | **7.2e-7** | 7.4e-7 | - | 8.4e-4 | 1.6e-6 |
| 68 | **8.3e-7** | 8.4e-7 | - | 3.0e-6 | 2.9e-6 |
| 69 | **1.3e-7** | 2.5e-7 | - | 2.1e-6 | 5.7e-7 |
| 70 | **1.2e-6** | 1.7e-6 | - | 5.1e-6 | 3.7e-5 |
| 71 | **2.8e-7** | 1.0e-5 | - | 2.9e-6 | 2.5e-6 |
| 72 | 3.3e-5 | **1.7e-5** | - | 4.6e-5 | 5.3e-5 |
| 73 | **4.1e-7** | 1.1e-6 | - | 2.6e-6 | 2.8e-6 |
| 74 | **4.8e-7** | 5.7e-7 | - | 7.3e-5 | 5.1e-7 |
| 75 | 1.1e-4 | 5.3e-5 | 1.1e-4 | 1.1e-4 | **3.2e-6** |
| 76 | 2.3e-4 | 1.6e-4 | **1.2e-5** | 1.7e-4 | 2.0e-5 |
| 77 | **5.8e-7** | 5.8e-7 | - | 2.3e-6 | 1.5e-6 |
| 78 | 2.1e-4 | **3.6e-6** | 1.1e-5 | 3.0e-4 | 5.3e-6 |
| 81 | **2.8e-6** | 4.8e-5 | 3.2e-4 | 5.2e-6 | 1.3e-4 |
| 84 | 3.0e-4 | 1.9e-2 | 2.0e-3 | **3.3e-6** | 3.6e-6 |
| 85 | 3.8e-4 | 4.4e-4 | 4.7e-4 | **6.5e-5** | - |
| 86 | **1.7e-4** | 3.7e-3 | 5.2e-3 | 2.9e-4 | - |
| 87 | 3.3e-3 | 4.3e-3 | 2.7e-6 | **2.2e-6** | - |
| 88 | 2.3e-3 | 5.6e-3 | **1.4e-3** | 2.8e-3 | - |
| 89 | 5.7e-3 | 2.4e-3 | **4.2e-4** | 2.2e-3 | - |
| 90 | **1.3e-4** | 1.9e-3 | 5.7e-4 | 2.9e-3 | - |
| 91 | 3.0e-4 | 3.5e-4 | 1.1e-3 | **1.7e-4** | - |
| 92 | **9.2e-4** | 4.1e-3 | 2.0e-3 | 2.2e-3 | - |
| 93 | 1.1e-3 | 7.1e-3 | **1.4e-6** | 1.6e-3 | - |
| 94 | 8.7e-3 | 1.7e-2 | **4.0e-7** | 3.8e-3 | - |

Bold: the smallest in the row. Values are rounded to two figures; the exact floats are in the
files. The comparisons below use the unrounded values (for example at n = 75, 41b's
1.0806e-4 is above 39b's 1.0589e-4).

## Grades

| id | prediction | p | outcome |
|---|---|---|---|
| BT-5 | route 40b certifies at least one more open size | 25% | **failed**: only n = 67, already known |
| BT-6 | route 40b's best U is below route 39b's on at least 10 of the 28 other open sizes | 45% | **failed**: 6 of 28 (60, 72, 75, 76, 78, 89) |
| BV-1 | route 41b certifies at least one open size | 15% | **failed** |
| BV-2 | route 41b's best U is below route 39b's on at least 9 of its 18 sizes | 40% | **held**: exactly 9 (58, 59, 76, 78, 87, 88, 89, 93, 94) |
| BV-4 | every found file of route 41 or 41b passes both in-job re-checks | 95% | **not tested** for 41b (no file); route 41 pending |
| BW-1 | route 42a (c = 4) certifies at least one open size | 10% | **failed** |
| BW-2 | route 42b (c = 7) certifies at least one open size | 10% | **failed** |
| BW-3 | on at least half of its sizes, each of 42a and 42b is below route 39b | 35% | **failed**: 42a 8 of 28 (60, 76, 84, 85, 87, 89, 91, 94), 42b 4 of 18 (75, 76, 78, 84) |
| BW-4 | every found file of route 42 passes both in-job re-checks | 95% | **not tested** (no file) |
| BW-5 | every job named in PREREG_rules_bw.md reports peak memory <= 0.25 GB, none fails for memory | 90% | **held**: 0.04 to 0.06 GB, all exit 0 |

All four "certifies a new size" predictions (10-25%) failed. That fits the low probabilities we gave
them; four misses in a row are a reason to change the start family, not to run the same one longer.

## What the numbers say

- **The multiplier matters per size, and no single c wins.** The best start differs from size to
  size: c = 6 from the n = 65 shifts (route 39b) is still best on 13 of the 28 sizes, most of
  them in 61..77; c = 6 from the n = 67 shifts (40b) on 2; c = 5 on 7, including the two
  largest; c = 4 on 5; c = 7 on 1.
- **c = 5 nearly closes the top of the range.** At n = 93 and 94 route 41b's best U is 1.4e-6 and
  4.0e-7, against 1.1e-3 and 8.7e-3 for route 39b, three to four orders of magnitude lower; at
  n = 87 it is 2.7e-6 against 3.3e-3. For n = 94 the descent also moved speeds 1, 4, 27, 36 and 96
  ([runs/fam-k-v3/w1.jsonl](runs/fam-k-v3/w1.jsonl)).
- **The closest misses are at 69, 71, 59, 94, 73, 74 and 61** (1.3e-7 to 4.9e-7). These
  searches only log U, not the shifts, so a near miss cannot be finished exactly afterwards; route
  43's wrapper (fam_m.py) now saves each size's best configuration.
- **n = 84 and n = 81 were closed by another team on 12 Dec** (below). Our c = 4 and c = 7 starts
  had brought 84 to 3.3e-6 and 3.6e-6, against 3.0e-4 for c = 6. The other team's 84 cover has a
  speed 588 = 7 x 84, so a multiplier near 7 there is consistent with what our numbers show.

## What changed outside this repository (prior-art check, 13 Dec 2026, about 23:55 UTC)

- [Issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110) of the
  solved-conjectures tracker, about 50 comments, the last on 12 Dec at 18:48 UTC. On 12 Dec (14:49-15:03 UTC) the tracker's worker
  "c5-02" reported exact covers for **n = 81** and **n = 84**, built from MV2's 79-runner shape: for
  81 the evens through 162 of MV2's six-for-five family with 492 = 6 x 82 in place of 164 ("modeled
  on MV2's 65-runner top trick"); for 84 the base through 170 with 588 in place of 168. They report
  Fraction sweeps and integer endpoint checks, and no Lean or independent review. The claim was
  released at 18:48 UTC with the open list **58..62, 68..78 and 85..94 (26 sizes)**. We have not
  re-checked their certificates (the tracker has no licence, so we do not copy its files).
- arXiv (`all:"lonely runner"`, newest 8): nothing new since 2611.38398 (28 Nov); no shifted
  counterexample for any open size.
- Zenodo (`"shifted lonely runner"`): the newest record is this repository's archive (12 Dec); no
  record for an open size.

## Next

Route 43 ([PREREG_rules_bx.md](PREREG_rules_bx.md)): the six-for-five family with its top moved to
c(n + 1), c = 6, 5, 4, on the 25 open sizes 59..94, with n = 81 as a positive control. That is the
combination behind the other team's n = 81 cover, which none of our routes tried.

## Limits

These are heuristic searches with wall-clock budgets on shared machines; they are not reproducible
step for step, and a miss is no evidence that a size has no counterexample. U is a float measure at
a radius slightly below 1/(n + 1); only md80.finish's exact certification at 1/(n + 1) counts as a
cover. Carried out with AI agents working in MV2's name; no human expert has checked it.
