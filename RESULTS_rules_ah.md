# Route 19m: final grade (modulus-6 menus, long run on the Dell)

Graded 2026-11-30. Completes the interim grade in [RESULTS_rules_ab.md](RESULTS_rules_ab.md).
MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has
checked it. Text CC BY 4.0, code Apache-2.0.

## What ran

top_m.py (as committed for route 19m) ran on the Dell from 2026-11-29 18:56 UTC at idle priority,
4 workers, 900-s CP-SAT turns, 18-h limit, over 36 tiers. It stopped on its time limit at
2026-11-30 12:55 UTC. Its final report is [runs/m1/report.txt](runs/m1/report.txt).

| Quantity | Value |
|---|---|
| tiers | 36 |
| tiers decided (FOUND or INFEASIBLE) | **0** |
| tiers UNKNOWN at the end | 36 |
| solver turns | 85 |
| solver time | 61,299 s (721 s per turn) |
| new counterexample size | none |

## Grade

Nothing was decided: every tier ended UNKNOWN, the first three in the report (m80, m63, m79)
included. So route 19m gives no information either way about the modulus-6 menus, and it
cannot be read as a negative. As decided in advance for this outcome, the route is **dropped**:
at 900-s turns these menus are too large for CP-SAT on the Dell, and none of the open sizes is
closer to a decision because of it.

## Limits

UNKNOWN means only that the solver ran out of time. Nothing here is a statement about the
shifted Lonely Runner Conjecture. No human expert has checked this.
