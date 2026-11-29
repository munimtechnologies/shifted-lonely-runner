# Route 19n results: the last copy menu at N = 75, j(45), holds no gain-1 rule (graded)

Graded 2026-11-29 about 22:15 UTC against [PREREG_rules_ad.md](PREREG_rules_ad.md). MV2, Munim,
Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has checked
it. Text CC BY 4.0, code Apache-2.0.

## What ran

One gate probe, N1 (Dell publish gate, Windows, 8 CPUs, 29 Nov 2026, finished 20:31:28 UTC, 33 s
in all), with focus_j.py and top_j.py exactly as committed in release v0.42.0. The first turn of
j75d45 was seeded with the 113 class ids route 19h/19h2 had collected at N = 75 (tiers h75d2025,
h75d405, h75d225 of runs/h2/state.json).

| tier | N | n | menu | seeded classes | iterations | classes at the end | solve time | result |
|---|---|---|---|---|---|---|---|---|
| j80d9 (sanity) | 80 | 79 | g(45) | 0 | 4 | 118 | 7.8 s | FOUND, all four global checks pass |
| j75d45 | 75 | 74 | j(45): added 1, 3, 5, 9, 15, 25, 45, 75, 125 | 113 | 1 | 113 | 12.3 s | INFEASIBLE |

The sanity rule (removed 4, 16, 20, 40, 96, 120; added 3, 5, 9, 15, 45 at shift 1/4) is the
n = 79 rule's family: CERT ok, sweep and endpoint checks at R = 1/80, 79 distinct speeds, stand-alone.
The COPY line shows it uses the added copy speeds 5, 15, 45, as the n = 79 rule does.

j75d45 was decided in the first CP-SAT call, on the seeded clauses alone: no rule of gain 1 in
menu j(45) at N = 75 satisfies the clauses of those 113 classes, so none passes the exact
fixed-base test.

## Predictions, graded as written

- **N-S0** (85%) test_focus_j passes in the gate on the first try: **yes** (commit eb9053f,
  release v0.42.0).
- **N-S1** (80%) j80d9 FOUND and certified in N1: **yes.**
- **N-R1** (25%) j75d45 decided within N1: **yes** (INFEASIBLE, 12.3 s).
- **N-R2** (75%) j75d45 decided by the end of the long run or N4: **yes** (in N1).
- **N-R3** (3%) a certified rule for n = 74: **no.**
- **N-R4** (consistency) a FOUND rule must add 125: **not applicable** (no rule).

## What it means

With routes 19h and 19h2, all four copy menus of the n = 79 rule's shape at N = 75 (n = 74) are
now INFEASIBLE: j(9) lies inside h(225), j(27) and j(81) inside h(2025), and j(45) is decided here.
So the n = 79 rule's copy shape (four ladders) gives no gain-1 rule at N = 60 (n = 59) or at N = 75
(n = 74). The one open base left for that shape among the 5-smooth bases is N = 90 (n = 89), where
h90d405 (= j(81)) is in a 4-hour turn on Inspiron.

The 125-runner door is shut: the only way a rule in j(45) at N = 75 could have differed from the
INFEASIBLE menu h(225) was by adding the runner 125, and the seeded clauses already exclude that.

## Limits

INFEASIBLE says only that the finite menu j(45) at N = 75 holds no fixed-base rule of gain 1. It is
not a statement about n = 74 in general, nor about the shifted Lonely Runner Conjecture. The result
rests on one CP-SAT proof over exact class clauses; it is re-checked by an independent clause
builder and SAT encoding in route 19v ([PREREG_rules_ae.md](PREREG_rules_ae.md)).

The Inspiron long run queued for this tier (run-n1.sh, waiting for route 19h2 to end) is no longer
needed for j75d45; if it starts it will re-decide both tiers in minutes and stop.
