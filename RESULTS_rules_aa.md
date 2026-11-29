# Route 19l results: the 7-copy menu at the open bases divisible by 7 (interim, after gate probe L4)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_aa.md](PREREG_rules_aa.md)
(committed before any route-19l output was seen). Code: top_l.py, test_top_l.py (release v0.34.0).

**Scope.** Every INFEASIBLE below says only that the finite menu l(D) holds no rule of the stated
gain at that base, checked by an exact CP-SAT model over exact class clauses. It is never a
statement about the shifted Lonely Runner Conjecture.

## 1. Gate probe L1 (Dell publish gate, reported 2026-11-29 05:56 UTC, 470-s budget, 8 workers)

Started a fresh cache (no seeds). Report as printed by top_l.report:

- Sanity l80d45 (N = 80, gain 1, menu l(45)): **FOUND** in 5 iterations (96 s) and certified by
  the four exact global checks at R = 1/80 for n = 79 (sweep, endpoints, distinct speeds,
  stand-alone). The rule removes 4, 16, 20, 40, 96, 120 and adds 3, 5, 9, 15, 45 (the n = 79
  rule's family); it uses no speed divisible by 7 (`SEVEN` line).
- Sanity l97d9 (N = 97, gain 1, menu l(9)): **FOUND** in 5 iterations (16 s) and certified at
  R = 1/97 for n = 96. It removes 8, 32, 192 and adds 3, 9 (the removed and added sets of
  Poliakova's 9 -> 8 rule, arXiv:2609.23952), with other shifts, and also rephases the top speed
  194; n = 96 is known, so this only tests the pipeline.
- l84d81 (N = 84, gain 1, n = 83): **INFEASIBLE** in 2 iterations (150 s). By implication l84d27
  and l84d9 **INFEASIBLE** (their added sets are contained in l84d81's at the same base and gain).
- l91d81 (N = 91, gain 1, n = 90): **UNKNOWN** after one 178-s turn (cap 180 s).
- No BUG lines. `SPEED iterations=15 solve_s=417 per_it=27.9`;
  `STATUS new_n=- -=28 FOUND=2 INFEASIBLE=3 UNKNOWN=1 elapsed=446`.

So after L1: 3 of 32 target tiers decided, all INFEASIBLE; 1 UNKNOWN; 28 pending. The 7-copy menus
are the slowest of all the copy routes so far (27.9 s per iteration, against 16 to 23 s in routes
19j and 19k), as expected from their size (up to 8 to 11 added speeds and every 7-smooth multiple
of 4 as a touchable speed).

## 1b. Gate probe L2 (Dell publish gate, 2026-11-29 about 07:40 UTC, 225-s budget): report lost

L2 ran in one gate call before route 19k's probe K4. The gate keeps only the tail of a long
failure message, and K4's full report filled it, so L2's report was not recorded. Its work is not
lost: the solver state is kept in the gate cache, and gate probe L3 continued from it and reports
every tier's state (section 1c). Nothing about route 19l is graded from L2's own lines.

## 1c. Gate probe L3 (Dell publish gate, reported 2026-11-29 11:50 UTC, 456 s, 8 workers, alone)

Report as printed by top_l.report (the per-tier totals include the work of L1 and L2):

- l77d81 (N = 77, gain 1, n = 76): **INFEASIBLE** in 2 iterations (86 s; decided in L2, visible in
  L3's tier list). By implication l77d27 and l77d9 **INFEASIBLE**.
- Turns run in L3, all **UNKNOWN** after one capped turn (3 iterations each): l63d81 (N = 63,
  n = 62; 178 s), l91g2d81 (N = 91, gain 2, n = 89; 178 s), l77g2d81 (N = 77, gain 2, n = 75; 96 s).
- Still **UNKNOWN** from earlier turns: l91d81 (3 iterations, 178 s) and l70d81 (3 iterations,
  122 s).
- Both sanity tiers still FOUND and certified (CERT ok, stand-alone 96 and 79 runners); neither
  uses a speed divisible by 7.
- No BUG lines, no RULE lines. `SPEED iterations=29 solve_s=1056 per_it=36.4`;
  `STATUS new_n=- -=21 FOUND=2 INFEASIBLE=6 UNKNOWN=5 elapsed=456`.

So after L3: **6 of 32** target tiers decided, all INFEASIBLE (2 solved directly, 4 by
implication: ladders 81, 27 and 9 at N = 84 and N = 77); 5 UNKNOWN; 21 pending. Every L3 tier ran
unseeded (`seeded=0`): no earlier route cached classes for these 7-copy menus.

## 1d. Gate probe L4 (Dell publish gate, reported 2026-11-29 17:48 UTC, 456 s, 8 workers, alone)

Turns run in L4 (each one turn, all **UNKNOWN**):

- l70g2d81 (N = 70, gain 2, n = 68): 2 iterations, 175.6 s of solving, unseeded.
- l91d45 (N = 91, gain 1, n = 90): 2 iterations, 172.5 s, seeded with 138 classes.
- l84d45 (N = 84, gain 1, n = 83): 2 iterations, 92.2 s (cut by the probe budget), 116 seeded.

Both sanity tiers still FOUND and certified (CERT ok; `SEVEN` lines empty). No BUG lines, no RULE
lines. `SPEED iterations=35 solve_s=1496 per_it=42.8`;
`STATUS new_n=- -=18 FOUND=2 INFEASIBLE=6 UNKNOWN=8 elapsed=456`.

So after L4: still **6 of 32** targets decided (all INFEASIBLE), 8 UNKNOWN, 18 not yet run. The
solve time per iteration keeps rising (27.9, 36.4, 42.8 s) as the probes reach the larger D = 45
menus and gain-2 tiers. With 180-s turns a gate probe settles nothing more here; the route needs
its long run (900-s turns).

## 2. Predictions graded so far (as written in PREREG_rules_aa.md)

- **L-S1** (85%) both sanity tiers FOUND and certified: **yes**.
- **L-R1** (45%) at least 10 of the 32 targets decided by the end of gate probe L1: **no** (3).
- **L-R2** (55%) all 32 decided by the end of gate probe L4 (or a long run): **no by L4** (6 of
  32); the long-run alternative stays open until a long run of route 19l has ended.
- **L-R3** (3%) a certified rule for a new n: pending (none so far).
- **L-R4** (70%, given a hit) the hit uses a speed divisible by 7: pending.

A long run on the Dell (scheduled task MV2-slr-l1, 4 workers, idle priority) was requested; on
2026-11-29 13:50 UTC it was not started because less than 1.5 GB of memory was free. It has been
requested again with a 1.0 GB threshold and had not started by 20:15 UTC.
