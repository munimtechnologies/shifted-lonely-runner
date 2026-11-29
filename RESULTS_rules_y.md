# Route 19j results: the odd-scaled copy menu (final: all 108 target menus decided)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_y.md](PREREG_rules_y.md)
(committed before any route-19j output was seen). Code: top_j.py, test_top_j.py (release v0.30.0).
Long-run files: [runs/j1/](runs/j1/).

**Scope.** Every INFEASIBLE below says only that the finite menu j(D) holds no rule of gain >= 1 at
that base, checked by an exact CP-SAT model over exact class clauses. It is never a statement
about the shifted Lonely Runner Conjecture.

## 1. Gate probe J1 (Dell publish gate, 2026-11-29 02:40 UTC, 426 s, 8 workers)

Seeds came from route 19i's gate cache (82 tiers). Report as printed by top_j.report:

- Sanity j97d9 (N = 97, menu j(9)): **FOUND** in 1 iteration (2 s) and certified by the four
  exact global checks at R = 1/97 for n = 96 (sweep, endpoints, distinct speeds, stand-alone). n = 96
  is covered by Poliakova (arXiv:2609.23952), so this only tests the pipeline. The rule found removes
  4, 8, 32, 192, rephases 12, 16, 24, 48, 64, 96 and the top speed 194, and adds 1, 3, 9. It
  contains her published 9 -> 8 rule (rules_m.POLIAKOVA_9_8: removes 8, 32, 192, rephases 12, 16,
  24, 48, 64, 96, adds 3, 9) and in addition removes 4, adds 1 and rephases the top speed.
- Sanity j80d9 (N = 80, menu j(9) = menu g(45)): **FOUND** in 4 iterations (16 s) and certified at
  R = 1/80 for n = 79 (our known rule's family: removes 4, 16, 20, 40, 96, 120; adds 3, 5, 9, 15, 45).
- Targets with D = 81 at 20 of the 27 bases (N = 95, 94, 93, 92, 91, 89, 88, 87, 86, 85, 83, 82,
  79, 78, 77, 76, 74, 73, 71, 69): **INFEASIBLE**, each in 1 or 2 CEGAR iterations (3 to 164 s,
  most under 25 s).
- By implication (the D = 81 added set contains the D = 27 and D = 9 added sets at the same base,
  and the touchable set does not depend on D): D = 27 and D = 9 **INFEASIBLE** at the same 20 bases.
- No BUG lines. `SPEED iterations=39 solve_s=375 per_it=9.6`;
  `STATUS new_n=- -=48 FOUND=2 INFEASIBLE=60 elapsed=426`.

So after J1: 60 of 108 target tiers decided, all INFEASIBLE; 48 pending.

## 2. Gate probe J2 (Dell publish gate, 2026-11-29 03:38 UTC, 456 s, 8 workers)

- Targets with D = 81 at the seven remaining bases N = 68, 67, 66, 65, 62, 61, 59: **INFEASIBLE**
  (1 or 2 iterations each; 8 to 101 s). By implication D = 27 and D = 9 **INFEASIBLE** there too.
  So ladders 81, 27 and 9 are INFEASIBLE at **all 27 bases** (81 of 81 tiers).
- Targets with D = 45: **INFEASIBLE** at N = 95, 94, 93, 92, 91, 89 (1 or 2 iterations, 3 to 31 s).
  j88d45 came back **UNKNOWN** after one 177-s turn (cap 180 s).
- No BUG lines; both sanity tiers still FOUND and certified. `SPEED iterations=60 solve_s=802
  per_it=13.4`; `STATUS new_n=- -=20 FOUND=2 INFEASIBLE=87 UNKNOWN=1 elapsed=456`.

## 3. Gate probe J3 (Dell publish gate, 2026-11-29 04:41 UTC, 450 s, 8 workers)

- Targets with D = 45 at the 13 bases N = 87, 86, 85, 83, 82, 79, 78, 77, 76, 74, 73, 71, 69:
  **INFEASIBLE** (1 or 2 iterations each; 3 to 140 s; the slowest was j76d45 at 140 s).
- `SPEED iterations=75 solve_s=1196 per_it=16.0`; `STATUS new_n=- -=7 FOUND=2 INFEASIBLE=100
  UNKNOWN=1 elapsed=450`.

## 4. Gate probe J4 and the Dell long run (finished 2026-11-29 07:05 UTC)

- Gate probe J4 (Dell publish gate, reported 2026-11-29 06:03 UTC, budget 225 s) ran in one gate call together with route 19k's probe
  K3. The gate keeps only the tail of a long report, so J4's printed lines were cut off. Its work is
  in the cache the long run started from (`from=j1=105`): j68d45 **INFEASIBLE** (1 iteration,
  173 s) and a first 31-s turn on j67d45 (UNKNOWN).
- Long run (top_j.py on the Dell, 4 workers at idle priority, cap 900 s per turn; started
  06:48:50 UTC, ended 07:05:19 UTC with `all decided`; [runs/j1/progress.log](runs/j1/progress.log)):
  j66d45, j65d45, j62d45, j61d45, j59d45 **INFEASIBLE** in their first turn (6 to 286 s); j88d45
  **INFEASIBLE** in its second turn (498 s of solving; 677 s over both turns, the hardest tier of the
  route); j67d45 **INFEASIBLE** in its second turn (102 s).
- Final report ([runs/j1/report.txt](runs/j1/report.txt)): `SPEED iterations=84 solve_s=2360
  per_it=28.1`; `STATUS new_n=- FOUND=2 INFEASIBLE=108 all decided`. No BUG lines.

## 5. Final table

| Ladder D | Bases decided | Result |
|---|---|---|
| 81 | 27 of 27 | INFEASIBLE at every base (solved directly) |
| 27 | 27 of 27 | INFEASIBLE at every base (implied by D = 81) |
| 9 | 27 of 27 | INFEASIBLE at every base (implied by D = 81) |
| 45 | 27 of 27 | INFEASIBLE at every base (solved directly) |
| sanity | 2 of 2 | FOUND and certified (n = 96 at N = 97, n = 79 at N = 80) |

The 27 bases are N = 59, 61, 62, 65..69, 71, 73, 74, 76..79, 82, 83, 85..89, 91..95: every N in
59..95 with N - 1 open whose top speed 2N is not 7-smooth.

## 6. Predictions graded (as written in PREREG_rules_y.md)

- **J-S1** (85%) both sanity tiers FOUND and certified: **yes**.
- **J-R1** (40%) at least 27 of 108 targets decided by the end of J1: **yes** (60).
- **J-R2** (55%) all 108 decided by the end of the long run: **yes** (108 of 108, all INFEASIBLE).
- **J-R3** (4%) a certified rule for a new n: **no**.
- **J-R4** (70%, given a hit) the hit touches 2N: **void** (no hit).

## 7. What this says

At every one of the 27 bases N in 59..95 whose top speed 2N is not 7-smooth (and N - 1 is open),
adding the m-copy of the pattern (the speeds m 2^a 3^b with a >= 2 up to 2N, the top speed 2N, and
the added speeds m, 3m, 9m, 27m, 81m, or m times the divisors of 45, where they fit) does not
create a gain-1 rule with ladder 81, 45, 27 or 9. The two sanity rules show that the pipeline does
find top-trick rules when they exist: its rule at N = 97 rephases the top speed 194, and the n = 79
rule touches its top speed 160. Together with route 19i (the same bases without the copy), the
n = 79 rule's two-copy shape with halves of delta as offsets has no gain-1 rule at any of these 27
bases. Route 19m (PREREG_rules_ab.md) widens exactly these menus by speeds in thirds.
