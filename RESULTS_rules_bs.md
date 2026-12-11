# RESULTS_rules_bs: route 39 graded. n = 65 is a counterexample checked by two exact programs and the Lean kernel; the search found a candidate for n = 67

Graded 2026-12-11 (about 22:00 UTC) against [PREREG_rules_bs.md](PREREG_rules_bs.md), written on
11 Dec before check65.py, fam_g.py or the Lean run existed anywhere. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked any of it. Licence: CC BY 4.0 (text),
Apache-2.0 (code).

**Status (read this first).** This is a result about two sizes of the **shifted** variant of the
Lonely Runner Conjecture, which is already known to fail for many sizes; it says nothing about the
classical conjecture.

- **n = 65** ([cover_n065.json](cover_n065.json)): a counterexample. Three separate checks passed:
  MV2's `verify_cover.py` (route 37), the independent `check65.py` (this route, 39a) and the Lean
  kernel (this route, 39c). Details below.
- **n = 67** ([runs/fam-g-v1/found_n067_w1.json](runs/fam-g-v1/found_n067_w1.json)): a candidate.
  Route 39b wrote it, and inside the same job both `verify_cover.py` and `check65.first_uncovered`
  accepted it (the search file records both). By our own pre-registered rule it is not called a
  counterexample until a standalone `check65.py` run on the published file and the Lean kernel
  check pass; both are queued (route 40, [PREREG_rules_bt.md](PREREG_rules_bt.md)).

## The runs

| job | machine | what | result |
|---|---|---|---|
| `slr-chk65-v1` (39a) | Blade (sealed job) | `check65.py cover_n065.json` and tests | exit 0, 0.35 min; 10 tests OK |
| route 39c | Inspiron (own machine, via his hands) | Lean 4.37.0-rc1 kernel check of `SLR065K.lean` | `lean_exit=0`, wall 5:23, peak 7.36 GB, axioms propext, Classical.choice, Quot.sound only |
| `slr-fam-g-v1` (39b) | Blade (sealed job) | `fam_g.py`, 4 workers, 400 min | exit 0, 24,005 s search; sizes found: 67; 15 tests OK |

## Grades

| id | prediction | p | outcome |
|---|---|---|---|
| BS-1 | check65 finds cover_n065.json a counterexample | 97% | **held**: 65 distinct speeds, R = 1/66, the 4,751 open arcs cover [0, 1], `first_uncovered` is None |
| BS-2 | bisected margin bracket has e_hi >= 0.321 | 93% | **held**: e_lo = 0.3282664502, e_hi = 0.3282664511 (the open arcs of radius 1/(66 + e) cover up to e = 0.32827); route 37's md80 bound was 0.321 |
| BS-3 | cover_n065.json equals the search's found_n065_w0.json field by field | 97% | **held**: n, R, speeds in order and shifts in order all equal |
| BS-4 | every fetched control behaves | 93% | **held**: Ma's 64 and 66 (his stated L exact, the first gap at L is one of his stated loneliest times), MV2's 63 (read from `speeds` + `nonzero_shifts`, no reader bug), 79, 80, 82, 83 are all counterexamples; speeds 1..65 with zero shifts leave t = 1/66 uncovered |
| BS-5 | the Lean kernel check of n = 65 exits 0 with the three standard axioms only | 88% | **held**: generator `ok: true`, `sharp: true`, `kernel_decide_uses: 4`, `native_decide_uses: 0`, 2,820 Lean lines, 2,337 segments; `SLR065K.not_shifted_lonely` and `SLR065K.exact_gap` depend only on propext, Classical.choice, Quot.sound; the proved loneliest gap is exactly 101012741/6700000000 = 0.015077 < 1/66 = 0.015152 |
| BS-6 | G_65 built from the cover has uncovered measure 0 at 1/66 | 97% | **held**: `sanity.U_at_1/66 = 0`, `G65_equals_cover_speeds: true` |
| BS-7 | route 39b certifies at least one more open size | 20% | **held**: n = 67 (found by worker 1, its first size, after 2 descent iterations, with the top speed 408 = 6 x 68 moved to 340) |
| BS-8 | route 39b's best uncovered measure is below route 37's on at least 15 of the 29 sizes | 45% | **held**: lower on at least 24 of the 29 (all of 58, 59, 61, 62, 67 to 71, 73 to 76, 78, 81 and 84 to 88, 90 to 93 against route 37's published values); not lower on 60 (2.7e-4 against 2.1e-4), 72 (3.3e-5 against 4.0e-6) and 77 (5.76e-7 against 5.8e-7, a tie); 89 and 94 cannot be compared because route 37 published only the range 4.1e-3 to 9.0e-3 for 84-94 |
| BS-9 | test_check65 and test_fam_g pass | 85% | **held**: 10 tests OK in the 39a job, 15 tests OK in the 39b job |

All nine held (BS-8 with the caveat that two sizes could not be compared one by one).

## The n = 65 counterexample

Zehao Ma's family V_65 = (the even speeds 2..132 without 8, 32, 96) with 3 and 9 added, except that
the top speed 132 is replaced by 396 = 3 x 132, with free shifts that are multiples of 10^-8 (see
[RESULTS_rules_bq.md](RESULTS_rules_bq.md) for how route 37 found it, and
[LEAN_65.md](LEAN_65.md) for the Lean check). Three checks of the same 65 runners and shifts:

1. `verify_cover.py` (route 37): the open arcs of radius 1/66 cover the circle (run twice).
2. `check65.py` (this route): written from the definition, a Fraction sweep of the open intervals
   ((k - r - s)/v, (k + r - s)/v); the covering holds with room: it still covers at radius
   1/(66 + e) for every e up to 0.32827 (30-step bisection, margin bracket above).
3. The Lean kernel: the statement that for every t some runner is within 1/66 of an integer, with
   the exact loneliest gap, proved by `decide +kernel` over 2,337 segments.

## The n = 67 candidate

Speeds (read off `found_n067_w1.json`): Ma's family V_67 = (the even speeds 2..136 without 8, 32,
96) with 3 and 9 added, **except that the top speed 136 = 2 x 68 is replaced by 340 = 5 x 68** (the
file has every even speed from 2 to 134 except 8, 32 and 96, plus 3, 9 and 340; no 136, no 408).
The search started from G_67, whose top was 408 = 6 x 68, and its speed move changed 408 to 340.
Radius 1/68, exact margin bound 0.075 from `md80.finish`, float estimate 0.0767. It was written in the first slice of
worker 1; its run record is in [runs/fam-g-v1/w1.jsonl](runs/fam-g-v1/w1.jsonl)
(`"changed": [340, 408]`, `"exact": true`). Inside the job, `verify_cover` and `check65` both said
counterexample = True (`found[0]` in [runs/fam-g-v1/fam_g.json](runs/fam-g-v1/fam_g.json)).

Route 40 now runs the standalone `check65.py` on the published file (job `slr-chk67-v1`) and the
Lean kernel check on Inspiron; the grading will be in RESULTS_rules_bt.md.

## Near misses on the other sizes (route 39b, best uncovered measure; smaller is closer)

From `search[].best` in [runs/fam-g-v1/fam_g.json](runs/fam-g-v1/fam_g.json), 40-minute slices.

| n | best U | n | best U | n | best U |
|---|---|---|---|---|---|
| 58 | 5.5e-5 | 69 | 1.3e-7 | 78 | 2.1e-4 |
| 59 | 8.9e-7 | 70 | 1.2e-6 | 81 | 2.8e-6 |
| 60 | 2.7e-4 | 71 | 2.8e-7 | 84 | 3.0e-4 |
| 61 | 4.9e-7 | 72 | 3.3e-5 | 85 | 3.8e-4 |
| 62 | 7.2e-7 | 73 | 4.1e-7 | 86 | 1.7e-4 |
| 67 | 0 (found) | 74 | 4.8e-7 | 87 | 3.3e-3 |
| 68 | 8.3e-7 | 75 | 1.1e-4 | 88 | 2.3e-3 |
| | | 76 | 2.3e-4 | 89 | 5.7e-3 |
| | | 77 | 5.8e-7 | 90 | 1.3e-4 |
| | | | | 91 | 3.0e-4 |
| | | | | 92 | 9.2e-4 |
| | | | | 93 | 1.1e-3 |
| | | | | 94 | 8.7e-3 |

Sizes 59, 61, 62, 68, 69, 71, 73, 74 and 77 are within 1e-6 of covering at radius 1/(n + 1 + 0.001 to
0.004), the same band in which 67 was found. Route 40b restarts the search from the n = 67 shape.

## Route 38 (lpshift.py) graded too: see [RESULTS_rules_br.md](RESULTS_rules_br.md)

## Prior work and credit

The family and the starting shifts are Zehao Ma's (n = 64 and 66, 9 Dec 2026, Zenodo
10.5281/zenodo.25010443, CC BY 4.0, [issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110));
the 9 -> 8 local rule behind the family is Daria Poliakova's
([arXiv:2609.23952](https://arxiv.org/abs/2609.23952)); the first counterexample inside 58..94, n = 63,
is Xavier Callens's ([10.5281/zenodo.24051700](https://doi.org/10.5281/zenodo.24051700)). Prior-art
check at the time of grading (11 Dec 2026, about 21:50 UTC): see the article's prior-work note.

## Limits

check65 and verify_cover use the same mathematics (exact interval covering); they are two programs
written separately, the second from the definition. Lean checks the statement the generator writes,
and the generator is MV2's own. The n = 67 cover has had only the two in-job checks so far.
Carried out with AI agents working in MV2's name; no human expert has checked it.
