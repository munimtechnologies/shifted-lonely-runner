# Pre-registration, route 19h2: the n = 79 copy shape at N = 60, 90 and 75 (long turns)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0. Committed 2026-11-29 before any route-19h2 output exists.
Code: focus_h.py, test_focus_h.py (this commit); everything exact is top_h.py unchanged.

## Why these three tiers

The known n = 79 rule (base N = 80) is two copies of one pattern, the second scaled by m = 5, the
part of N left after removing the factors 2 and 3 (RESULTS_rules_x.md section 5). Route 19j
(RESULTS_rules_y.md) searched that copy shape at gain 1 at the 27 first bases N = n + 1 whose top
speed is not 7-smooth: all 108 menus hold no rule. It did not run the 8 first bases with a 7-smooth
top speed. Three of those, N = 60, 90 (m = 5) and N = 75 (m = 25), are not multiples of 7, so route
19l does not cover them either; at N = 72 and 81 (m = 1) the copy menu is route 19g's menu.

At N = 60 and 90 every copy speed (20, 40, 60, 80, 120 and, at 90, also 160, 180) is already a
touchable speed of route 19g's menu, and the copy menus' added speeds are exactly the divisors of
45, 135, 225 and 405 up to 2N + 1 (test_focus_h.py checks both, and checks top_j.py agrees). So:

| Copy menu | equals | status before this route |
|---|---|---|
| j(9) at 60, 90 | g(45) | INFEASIBLE (route 19g) |
| j(27) at 60, 90 | g(135) | INFEASIBLE (route 19g) |
| j(45) at 60, 90 | h(225) | INFEASIBLE (route 19h) |
| j(81) at 60, 90 | h(405) | UNKNOWN, two 900-s turns each (route 19h, last mirrored 2026-11-29 01:49 UTC) |
| j(27), j(81) at 75 | inside h(2025) | UNKNOWN, one 900-s turn (route 19h) |
| j(9) at 75 | inside h(225) | INFEASIBLE (route 19h) |
| j(45) at 75 | holds 125, in no tested menu | not run |

So the n = 79 rule's own copy shape at gain 1 is undecided at exactly n = 59 (N = 60) and n = 89
(N = 90), both in menu h(405), and partly at n = 74 (N = 75) in h(2025). These are the most
natural places in the open range for an n = 79-type rule to reappear, and they are the hardest
tiers route 19h met: a single CP-SAT feasibility solve did not finish in 900 s.

## What runs

focus_h.py runs top_h.run_long over the three tiers h60d405, h90d405, h75d2025 only, resuming
from route 19h's final state (their own cached classes), with long turns: cap 14400 s per turn,
4 workers, 44 h, at nice 19 under a 4 GB memory cap, on Inspiron once route 19h's own run has
ended (or on another machine with enough free memory). Turn order is top_h's: fewest turns first.

## Predictions (graded in RESULTS_rules_ac.md)

- **H2-S0** (85%) test_focus_h passes in the publish gate on the first try.
- **H2-R1** (45%) h60d405 is decided (INFEASIBLE or FOUND) by the end of the run.
- **H2-R2** (45%) h90d405 is decided by the end of the run.
- **H2-R3** (30%) h75d2025 is decided by the end of the run.
- **H2-R4** (3%) a certified rule for a new n (59, 74 or 89).
- **H2-R5** (60%, given that R1 or R2 is decided INFEASIBLE) the decided tier needed more than one
  CEGAR iteration in its long turn.

A FOUND rule counts only after the four exact global checks (sweep, endpoints, distinct speeds,
stand-alone) pass, a scoop check is done, and the result is described as a single new case of a
counterexample to the shifted conjecture, never as more. INFEASIBLE says only that the finite
menu holds no rule at that base.
