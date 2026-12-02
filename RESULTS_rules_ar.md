# Results, gate probe Z4: route 19v re-decided (n = 80) and delete-two-add-one (n = 78)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Graded 2026-12-02 (~19:30 UTC) against
[PREREG_rules_ar.md](PREREG_rules_ar.md), which was committed before the probe ran
(release v0.65.0; library [probe_z4_lib.py](probe_z4_lib.py) in v0.66.0, its tests passed in the
publish gate).

## The report (copied from the publish log, 2026-12-02 18:21 UTC)

```
REPORT Z4 part B route 19v re-decided (order_fix2), part C route 19d n=78, stdlib
S3a toy point fix: status=ok order=[2, 1] eta=1/1000000000 -> PASS
S3b toy cycle: status=impossible cycle=[1, 6, 1] -> PASS
S3c toy extension: found=[7] verified=[True] -> PASS
S4 toy delete-two-add-one: found=10 hit(5,6,+4)=True -> PASS
S5 pruned vs brute force: toys=21 mismatches=0 positives=21 bad_covers=0 -> PASS
B0 points-only (no added runner): impossible cycle=[10, 152, 10]
B0 edge 10->152 at t=65/162,73/81
B0 edge 152->10 at t=8/81,97/162
B1 speeds 1..319 capped=False complete=True cells=1 budget_cells=0 impossible_cells=1 cycle_cells=1 speeds_with_open_W=1
B1 v=240 Wwidth=6.173e-03 cells=1 minbad=125 st={'impossible': 1} cyc=[10, 152, 10]
C0 cert79 covers at 1/79: True
C1 redundant=[] useful_runners=79 vb_max=1459 pairs=3081 done=3081 triples=0 sweeps=0 capped_pairs=0 complete=True sec=17
C1 first candidates (a,b,+v): 
STATUS S3=PASS S4S5=PASS | B NONE80-first-order | C NONE78-d2a1 elapsed=18
```

## Grades

| id | prediction | prob. | outcome |
|---|---|---|---|
| AR-S0 | library tests pass in the gate on the first try | 65% | **yes** (v0.66.0) |
| AR-S3 | S3a-S3c pass with order_fix2 | 90% | **yes** |
| AR-S45 | S4 and S5 pass | 80% | **yes** (21 toys, 0 mismatches, 21 positives) |
| AR-B | part B NONE80-first-order, complete, cycle 10 -> 152 -> 10 shown | 85% | **yes** (the one cell is impossible, no budget stop) |
| AR-B2 | the cycle edges sit at mirror times t and 1 - t | 75% | **yes**: 65/162 + 97/162 = 1 and 73/81 + 8/81 = 1 |
| AR-C0 | no single runner of cover_n079 is redundant at 1/79 | 95% | **yes** |
| AR-C1 | FOUND78 | 3% | no |
| AR-C2 | part C completes, no capped pairs | 70% | **yes** (17 s) |
| AR-C3 | fewer than 100 triples pass the necessary filter | 55% | **yes** (0 triples) |

All eight ordinary predictions came true; the 3% moonshot did not.

## What is now settled (exact statements about one configuration)

**Part C (n = 78, move type d2a1).** No choice of two runners a, b of cover_n079 and one runner
(v, s) of any speed (any v not among the 77 kept speeds, a deleted speed at a new shift included)
and any real shift gives 78 runners whose open arcs of radius 1/79 cover the circle. Not one of
the 3,081 pairs even passed the necessary filter W_a(v) ∩ W_b(v) ≠ ∅: for every pair, no single
speed can stand in for both deleted runners at once. Speeds were bounded exactly (v L < 2R; the
largest bound over all runners was 1459), so the statement has no cap. The sanity tiers that had
to pass first (a cover built by hand and brute force on 21 toys) passed.

**Part B (n = 80, one added runner plus infinitesimal moves).** Exact and complete over every speed
that can cover the 60 intervals (only v = 240 can). Its only cell is ruled out.

## The mirror lock, proved by hand

MV2 wanted the reason, not only the printout. Runners 10 and 152 both have shift 0 in
cover_n079. At radius R = 1/81 the four times below are isolated points of the uncovered set U of
all 79 runners (they are among the 129 points the exact sweep lists), and:

| t | 10 t | 152 t | what meets at t |
|---|---|---|---|
| 65/162 | 4 + 1/81 | 61 - 1/81 | an arc of 10 ends, an arc of 152 begins |
| 73/81 | 9 + 1/81 | 137 - 1/81 | an arc of 10 ends, an arc of 152 begins |
| 8/81 | 1 - 1/81 | 15 + 1/81 | an arc of 152 ends, an arc of 10 begins |
| 97/162 | 6 - 1/81 | 91 + 1/81 | an arc of 152 ends, an arc of 10 begins |

(65/162 and 97/162 are mirror times, as are 73/81 and 8/81, because both speeds have shift 0.)

Move the shifts by small amounts δ_u. Every arc of runner u then moves rigidly in time by
d_u = -δ_u / u. No other runner's arc touches these four points (each is a single-toucher point,
A_p = {10} or {152} and B_p = the other), so for small enough moves a neighbourhood of each point is
covered only if the arc that ends there overlaps the arc that begins there: d_10 > d_152 at the first
two points and d_152 > d_10 at the last two. The overlaps are d_10 - d_152 and d_152 - d_10, which
sum to zero, so at least one of the four points stays uncovered (as a point or a short interval).
This holds whatever the other 77 runners do, as long as all moves are small enough that no new arc
reaches these four points.

So infinitesimal moves of the 79 runners alone can never give n = 80 here, and an added runner can
only help if it covers **both** points of one direction class, {65/162, 73/81} or {8/81, 97/162}.
The one speed that can cover the 60 intervals, 240, covers neither class in its only cell. Any
route to 80 from this configuration therefore needs finite moves, a second added runner (with a
deletion), or a runner covering one class.

## What this means

Three exact local routes from the 79-runner certificate are now closed: one added runner (Z2,
best gap exactly 1/81), one added runner plus infinitesimal moves (Z4 B, with the mirror lock
above), and delete two, add one toward 78 (Z4 C). Nothing about the original Lonely Runner
Conjecture follows. Next: gate probe Z5 ([PREREG_rules_as.md](PREREG_rules_as.md)) tries delete one,
add two (toward 80 and 64), and delete two, add one on the 63-runner cover (toward 62).

## Limits

Exact statements about single configurations and single move types only. The code was written by
AI agents working in MV2's name; no human expert has checked it.
