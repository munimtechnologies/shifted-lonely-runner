# Results, route 19v (gate probe Z3): one added runner plus infinitesimal shift moves, n = 80

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Graded 2026-12-02 (~18:30 UTC) against
[PREREG_rules_aq.md](PREREG_rules_aq.md), written before the run.

## Run

Gate probe Z3 (a one-line test that calls `probe_z3(budget=420)` in [probe_z3_lib.py](probe_z3_lib.py)
and fails on purpose so the report stays in the publish ledger; standard library only, exact
rational arithmetic), run in the publish gate on 2026-12-02 at 14:30 UTC, under 1 second.
The library and its tests were committed first with tests passed (release v0.64.0).
The report, verbatim from the publish ledger:

```
REPORT Z3 route 19v (one added runner + infinitesimal shift moves), stdlib
S3a toy point fix: status=ok order=[2, 1] eta=1/1000000000 -> PASS
S3b toy cycle: status=impossible cycle=[1, 6, 1] -> PASS
S3c toy extension: found=[7] verified=[True] -> PASS
M0 U@1/81 points=129 intervals=60 toucher sizes (|A|x|B|:count) 1x1:113 1x2:16
M0 points-only fix (no added runner): budget cycle=[10, 152, 10]
M1 speeds 1..319 capped=False complete=True touch_runners=52 multi=16 cells=1 budget_cells=1 speeds_with_open_W=1
M1 v=240 Wwidth=6.173e-03 cells=1 minbad=125 st={'budget': 1} cyc=[10, 152, 10]
STATUS S3=PASS | UNDECIDED elapsed=1
```

## Grades

| id | prediction | prob. | outcome |
|---|---|---|---|
| AQ-S0 | test_probe_z3_lib.py passes in the gate on the first try | 70% | **true** (v0.64.0 committed with tests passed) |
| AQ-S3 | all three sanity toys pass in the probe | 85% | **true** |
| AQ-1 | at least one new speed has a non-empty open W at 1/81 | 80% | **true** (exactly one: speed 240, W of width 6.17e-3) |
| AQ-2 | M0: the 129 points alone have no first-order fix (a cycle exists) | 85% | **true** for the cycle (10 -> 152 -> 10 printed); the search itself stopped on its budget |
| AQ-3 | FOUND80 | 12% | **false** (nothing found) |
| AQ-4 | some touching point has more than one left or right toucher | 60% | **true** (16 points of shape 1x2) |
| AQ-5 | every cell decided, none stopped by the node budget | 85% | **false** (the only cell stopped at 2,000 nodes) |

By the pre-registered rule the verdict is **UNDECIDED**: the scan is complete and the toys passed,
but the one cell (speed 240) was stopped by the node budget, so "no first-order fix" may not be
reported from this run.

## What the report already shows

The same report printed, for that cell and for M0, a two-cycle 10 -> 152 -> 10 among
single-toucher constraints. Such a constraint ({a}, {b}) says that runner a must move earlier than
runner b; two of them in opposite directions cannot both hold. So the cell is in fact ruled out,
and the weak part was the search (it placed runners one at a time with no check for forced cycles),
not the question. We do not count this as the pre-registered verdict. Gate probe Z4
([PREREG_rules_ar.md](PREREG_rules_ar.md)) re-decides it with an exact search that chooses one edge
per touching point and never closes a cycle, with the same sanity toys.

Two observations that shape the next step:

1. Runners 10 and 152 both have shift 0 and 10 + 152 = 162. At any time t with 162 t an integer
   the two are at the same distance from an integer, and the map t -> -t keeps both runners and
   swaps which arc ends and which starts. A likely reason for the cycle (not yet checked; Z4 prints
   the two touching times) is a pair of mirror touching points, as in toy S3b.
2. Arcs move rigidly with their shifts, so the overlap of the two arcs at each of those points is
   a linear function of the moves, for moves of any size: as long as the same two arcs are the ones
   meeting there, their overlaps add to zero. Breaking the obstruction needs a different arc at one
   of the two points, either from the added runner or from a larger rearrangement. That is outside
   route 19v and is what the queued compute search Z1 and later routes do.

## Limits

One fixed 79-runner configuration, one added runner, infinitesimal moves of the old shifts; the
verdict is UNDECIDED by the rule set in advance. Nothing about other 80-runner shapes, and nothing
about the original (unshifted) Lonely Runner Conjecture, follows. Carried out with AI agents; no
human expert has checked it.
