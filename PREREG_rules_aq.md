# Pre-registration, route 19v: one added runner plus infinitesimal shift moves, n = 80

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~15:00 UTC), before any
run of the code. Graded in RESULTS_rules_aq.md.

## Why this question

Gate probe Z2 ([RESULTS_rules_ap.md](RESULTS_rules_ap.md)) found that no single added runner
extends the 79-runner certificate [cover_n079.json](cover_n079.json) to an 80-runner cover at
radius 1/81, but that the best such extension has largest gap exactly 1/81: one runner suffices at
every radius above 1/81. At 1/81 the 79 runners leave 60 short intervals and 129 single points,
and the single points are times at which arcs only touch. **Can tiny moves of some of the 79 shifts
cover the touching points while one added runner covers the intervals?** A yes would be an
80-runner counterexample to the shifted Lonely Runner Conjecture, a size open today (known:
5..57, 63, 79, and n >= 95; nothing newer than Poliakova, arXiv 2609.23952, as of 2 December).

## Method ([probe_z3_lib.py](probe_z3_lib.py), standard library only, exact Fractions)

1. U = the closed uncovered set of the 79 runners at R = 1/81, split into single points p and
   intervals. For each point, A_p = runners whose arc ends exactly at p, B_p = runners whose arc
   starts exactly at p.
2. Moving runner u's shift by u x_u moves its arcs in time by -x_u. For small moves, coverage can
   change only at the end points of U's components (every other arc end lies strictly inside
   another open arc). An uncovered point p becomes covered exactly when some b in B_p has
   x_b > x_a for some a in A_p. So the moves exist iff some linear order of the runners puts, for
   every point not covered by the added runner, some a in A_p before some b in B_p. This is
   decided exactly by a search with memo (order_fix; tested against brute force over all orders).
3. For every new speed v up to the exact bound 2R / (longest interval), W = the open arc of shifts
   with which runner v covers all 60 intervals (as in Z2, intervals only). The end points of the
   129 points' shift arcs cut W into cells; within a cell the set of points the added runner covers
   is fixed. Each cell is decided by step 2.
4. Any order found is turned into an explicit 80-runner configuration: x_u = rank(u) * eta for
   eta = 10^-9, 10^-12, 10^-15, 10^-20, 10^-30 (first that works), and it counts only if an
   independent exact sweep of all 80 runners (probe_z2_lib.covers) confirms the cover at 1/81.
5. M0 (diagnostic): the same ordering question for all 129 points with no added runner.

Sanity tiers, which must pass before any negative counts:
- **S3a** (cover by construction): runners (1, 0), (2, 1/30) at R = 31/90 leave exactly one
  touching point, 59/90; the method must order runner 2 before runner 1 and the exact sweep must
  confirm the moved pair covers at 31/90.
- **S3b** (known obstruction): speeds 1..6 unshifted at 1/7 touch at j/7 in pairs a, 7 - a, which
  form two-cycles; the method must report no first-order fix and show a cycle.
- **S3c** (pipeline): the same six plus one added runner of speed 7..13: exactly speed 7 must work,
  confirmed by the exact sweep.

Run: gate probe Z3 (test_probe_z3.py, budget 420 s), reported through the publish ledger.

## Predictions

| id | prediction | prob. |
|---|---|---|
| AQ-S0 | test_probe_z3_lib.py passes in the gate on the first try | 70% |
| AQ-S3 | all three sanity toys pass in the probe | 85% |
| AQ-1 | at least one new speed has a non-empty open W at 1/81 | 80% |
| AQ-2 | M0: the 129 points alone have no first-order fix (a cycle exists) | 85% |
| AQ-3 | FOUND80: a first-order fix exists and the exact sweep confirms an 80-runner cover at 1/81 | 12% |
| AQ-4 | some touching point has more than one left or right toucher | 60% |
| AQ-5 | the decision is complete: every cell decided, none stopped by the node budget | 85% |

Grading rules. "No first-order fix" is reported only if S3a-S3c pass, the speed scan is complete
and no cell hit the node budget; it is then an exact statement about infinitesimal moves only
(finite moves of the old shifts stay open, route 19z). A FOUND80 is re-checked by verify_cover.py,
then by Lean's kernel (gen_lean_cover.py version 5), and the closest records are read in full
before any public claim. Nothing about the original Lonely Runner Conjecture follows either way.

## Limits

One fixed 79-runner configuration, one added runner, and moves of the old shifts that are small
enough not to change which arcs overlap. A negative here says nothing about larger moves or other
80-runner shapes.
