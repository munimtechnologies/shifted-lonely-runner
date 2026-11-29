# Route 19m results: fixed-base rules at modulus 6 (interim, after gate probe M3; long run started)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_ab.md](PREREG_rules_ab.md)
(committed before any route-19m output was seen). Code: top_m.py, test_top_m.py (release v0.36.0;
v2 with wider seeding in release v0.38.0, see section 2).

**Scope.** Every INFEASIBLE this route reports says only that the finite menu m(45) holds no
fixed-base rule of gain >= 1 at that base. It is never a statement about the shifted Lonely Runner
Conjecture.

## 1. Gate probe M1 (Dell publish gate, reported 2026-11-29 07:36 UTC, 457 s, 8 workers)

Started a fresh cache; seeds from route 19j's gate cache (105 entries). Report as printed by
top_m.report:

- Sanity m80 (N = 80, 3 x the n = 79 rule lies in the menu): **UNKNOWN** after one 179-s turn
  (3 iterations, 271 classes). It ran **unseeded** (`seeded=0`): route 19j never ran N = 80 with
  ladder 45 (its sanity tier there was j80d9), so top_m.j_seeds found nothing.
- m63 (N = 63, n = 62): **UNKNOWN** after one turn (4 iterations, 183 s), also unseeded (route 19j
  did not run N = 63, whose top speed 126 is 7-smooth).
- m79 (N = 79, n = 78): **UNKNOWN** after one turn (1 iteration, 93 s; 225 seeded classes; the
  turn was cut by the probe budget).
- No BUG lines, no RULE lines. `SPEED iterations=8 solve_s=412 per_it=51.5`;
  `STATUS new_n=- -=33 UNKNOWN=3 elapsed=457`.

The modulus-6 models are the slowest of all routes so far: 51.5 s per iteration, against 16 to
28 s in routes 19j-19l. The menu has 3 x menu j(45) plus 8 to 14 thirds-type speeds, each with
8 starting phases instead of 2.

## 1b. Gate probe M2 (Dell publish gate, reported 2026-11-29 11:42 UTC, 458 s, 8 workers)

First probe with top_m.py v2 (seeds from every cached tier at the same base in the gate caches of
routes 19g, 19k and 19j; 276 cached entries read). Report as printed by top_m.report:

- Sanity m80, second turn (cap 300 s), now **seeded with 451 classes** (lifted from route 19g's
  g80d45 and the other cached tiers at N = 80): still **UNKNOWN**. The turn spent 280 s of solving
  in a single CEGAR iteration, so CP-SAT neither found a candidate nor proved the model
  infeasible within the cap. Totals for m80 after two turns: 4 iterations, 479 s.
- m95 (N = 95, n = 94), first turn: **UNKNOWN** (1 iteration, 140 s of solving, 258 seeded classes).
- m63 and m79 unchanged (UNKNOWN from M1); the other 31 targets not yet run.
- No BUG lines, no RULE lines. `SPEED iterations=10 solve_s=832 per_it=83.3`;
  `STATUS new_n=- -=32 UNKNOWN=4 elapsed=458`.

What this shows: the seeds did what they are for (the m80 model now starts from 451 exact class
clauses instead of none), but a single feasibility solve of the seeded modulus-6 model at N = 80
takes longer than 280 s with 8 workers. Seeds make the master model larger and tighter; they do not
help CP-SAT find the known feasible point faster. The modulus-6 route is therefore a long-run
route, not a gate-probe route: one gate probe gives at most one or two iterations of one tier.

## 1c. Gate probe M3 (Dell publish gate, reported 2026-11-29 17:55 UTC, 455 s, 8 workers)

The sanity tier m80 alone, third turn with a 450-s cap, seeded with 451 classes: **UNKNOWN** again
(1 iteration, 435 s of solving, 22 added speeds). Totals for m80 after three turns: 5 iterations,
930 s. No BUG lines. `SPEED iterations=11 solve_s=1267 per_it=115.3`;
`STATUS new_n=- -=32 UNKNOWN=4 elapsed=455`.

So a single CP-SAT feasibility solve of the seeded modulus-6 model at N = 80 does not finish in
435 s with 8 workers, even though the model is known to be feasible (3 x the n = 79 rule lies in
it). Until m80 is FOUND, no route-19m INFEASIBLE can be reported as final.

## 1d. Long run on the Dell (started 2026-11-29 18:56 UTC)

Scheduled task MV2-slr-m1: `top_m.py --hours 18 --cap 900 --workers 4`, idle priority, starting
from the gate cache (4 entries) and 303 seed entries. test_top_m passed before the start (20 tests).
The run gives every target one turn before the sanity tier's fourth (top_m picks the tier with the
fewest turns first). By 20:11 UTC, m94, m93, m92, m91 and m90 had each had one 900-s turn: all
**UNKNOWN** (1 to 2 iterations each, 854 to 890 s of solving per turn).

## 2. Change after M1 (top_m.py v2, committed with test_first)

Seeds only change how fast a tier is decided, never its answer (every INFEASIBLE is an exact
CP-SAT result over exact class clauses, and every FOUND is re-checked by the exact fixed-N test
and the four global checks). v2 therefore only widens the seeds:

- if route 19j has no entry j<N>d45 at a base, the seeds come from every cached entry at the same
  base in the gate caches of routes 19g, 19k and 19j (for N = 80: g80d45, the n = 79 rule's own
  tier, g80g2d*, j80d9, k80g1d9), lifted to modulus 6 as before;
- a tier's own classes and the lifted seeds are merged on every turn;
- gate probe M2 gives the sanity tier m80 its second turn first (cap 300 s).

The code commit passed test_top_m in the publish gate (2026-11-29 11:35 UTC, release v0.38.0).

## 3. Predictions graded so far (as written in PREREG_rules_ab.md)

- **M-S0** (75%) test_top_m passes in the publish gate on the first try: **yes** (code commit of
  2026-11-29 07:28 UTC, release v0.36.0).
- **M-S1** (80%) sanity m80 FOUND and certified: pending (UNKNOWN after three turns, 930 s). Until
  it is FOUND, no route-19m INFEASIBLE is reported as final.
- **M-R1** (35%) at least 3 of the 35 targets decided by the end of gate probe M1: **no** (0).
- **M-R2** (40%) all 35 decided by the end of a long run: pending (long run in progress).
- **M-R3** (3%) a certified rule for a new n: pending (none so far).
- **M-R4** (90%, given a hit at one of the 27 route-19j bases) the hit adds a thirds-type speed:
  pending.

## 4. What this route has taught so far

At modulus 6 the master model is too large for 900-s turns at these bases: in 11 turns (6 in gate
probes, 5 in the long run) no tier has been decided either way, the known-feasible sanity tier included. A route-19m
answer will need either much longer turns or a smaller modulus-6 menu.
