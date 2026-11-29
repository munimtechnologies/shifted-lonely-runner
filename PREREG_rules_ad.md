# Pre-registration, route 19n: the last copy menu at N = 75, j(45) (n = 74)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0. Committed 2026-11-29 before any route-19n output exists.
Code: focus_j.py, test_focus_j.py (this release); the search itself is top_j.py unchanged.

## Why this tier

Route 19j's copy menu j(D) at base N adds to route 19g's menu the m-copy of the n = 79 pattern
(m = N with the factors 2 and 3 removed). At N = 75 (n = 74) the factor is m = 25. After route
19h2 (RESULTS_rules_ac.md):

| Copy menu at N = 75 | lies in | status |
|---|---|---|
| j(9) | h(225) | INFEASIBLE (route 19h) |
| j(27), j(81) | h(2025) | INFEASIBLE (route 19h2, 2026-11-29 19:37 UTC) |
| j(45) | none: adds 125 | not run |

j(45) at N = 75 has added speeds 1, 3, 5, 9, 15, 25, 45, 75, 125 and the same touchable and fixed
speeds as routes 19g and 19h at N = 75 (the copy speeds 100 and 150 are already touchable). Its
added speeds other than 125 are exactly the added speeds of h(225) at N = 75 (1, 3, 5, 9, 15, 25,
45, 75), INFEASIBLE in route 19h. So any rule in j(45) at N = 75 must add the runner 125.
test_focus_j.py checks these menu facts without a solver.

## What runs

focus_j.py adds the tier j75d45 = (N 75, gain 1, 5-smooth, D 45) to top_j.py's tier table and runs
top_j's step (same CEGAR loop, exact fixed-N test, four exact global checks of any FOUND rule) on
two tiers only: the sanity tier j80d9 (menu g(45) at N = 80, which holds our n = 79 rule) and
j75d45. The first turn of j75d45 is seeded with the class ids route 19h collected at N = 75
(tiers h75d2025, h75d405, h75d225 of runs/h2/state.json); seeds change only speed, never answers.
Gate probes N1, N2, ... (470 s each, cache %TEMP%/mv2-slr-n1) and, when Inspiron is free after
route 19h2, a long run (cap 14400 s per turn, 4 workers).

## Predictions (graded in RESULTS_rules_ad.md)

- **N-S0** (85%) test_focus_j passes in the publish gate on the first try.
- **N-S1** (80%) the sanity tier j80d9 is FOUND and certified in gate probe N1.
- **N-R1** (25%) j75d45 is decided within gate probe N1.
- **N-R2** (75%) j75d45 is decided by the end of the long run (or by gate probe N4 if no long run
  starts).
- **N-R3** (3%) a certified rule for n = 74.
- **N-R4** (consistency, must hold) a FOUND j75d45 rule adds the runner 125; one that does not is
  reported as BUG and voids route 19h's h75d225 result until explained.

A FOUND rule counts only after the four exact global checks (sweep, endpoints, distinct speeds,
stand-alone) pass and a scoop check is done, and it is described as one new case of a
counterexample to the shifted conjecture, never as more. INFEASIBLE says only that the finite menu
j(45) holds no gain-1 rule at N = 75.
