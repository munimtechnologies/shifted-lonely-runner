# Pre-registration, route 19v: an independent re-check of the new INFEASIBLE results

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Committed 2026-11-29 before any route-19v
output exists. Code: verify_v.py, test_verify_v.py (this release).

## Why

Every INFEASIBLE in the negative map ([MAP_negative.md](MAP_negative.md)) rests on one chain:
the class-clause builder (top_g.class_clauses_g over top_o.z_intervals), the CP-SAT model
(top_p.solve_feas) and CP-SAT's own proof. Before the map is written up, the newest and most
important results (the n = 79 rule's copy shape closed at N = 60 and N = 75) should be re-checked
by code that shares none of that chain.

## What runs

verify_v.py rebuilds, for each re-checked tier, the menu from its definition, the z-intervals from
the runner positions, one clause per elementary z-segment with a counting sweep, and a CNF with
pairwise exactly-one / at-most-one groups and a totalizer for removed - added >= g. A portfolio of
CDCL SAT solvers (CaDiCaL 1.9.5, Glucose 4, MapleChrono, Lingeling; python-sat, run through
sat_f.solve_portfolio) solves it. It uses only the saved class ids (q, k) of the original run.

Order: the sanity tier h80d405 (holds a known n = 79-family rule; h1 state), then j75d45 (gate
cache of route 19n), h60d405 and h75d2025 (runs/h2/state.json), then route 19h's other directly
decided INFEASIBLE tiers. Gate probes V1 (440 s) and V2 (400 s), cache %TEMP%/mv2-slr-v1. First
caps: j75d45 100 s, h60d405 150 s, h75d2025 150 s, others 60 s; an undecided main tier gets the
whole of a later probe. Where top_g/top_j import, the menus and the inclusion-minimal clause sets of
each class are also compared with the original builder (cross-check only).

## Predictions (graded in RESULTS_rules_ae.md)

- **V-S0** (85%) test_verify_v passes in the publish gate on the first try.
- **V-S1** (85%) the sanity tier is SANE: the known rule meets every rebuilt clause, the CNF with
  the rule's literals as units is SAT at gain 1 and UNSAT at gain 2.
- **V-X** (85%) the rebuilt menus equal the originals and every compared class has the same
  minimal clause set.
- **V-R1** (80%) j75d45 re-confirmed (UNSAT) in V1.
- **V-R2** (50%) h60d405 re-confirmed by the end of V2.
- **V-R3** (30%) h75d2025 re-confirmed by the end of V2.
- **V-R4** (35%) at least three of route 19h's other direct INFEASIBLE tiers re-confirmed by the
  end of V2.
- **V-R5** (must hold) no tier comes back SAT (DISAGREE). A DISAGREE voids that tier's INFEASIBLE,
  and every result implied by it, in the map until the cause is found.

UNKNOWN (time ran out) re-confirms nothing and refutes nothing; it is reported as such. A
re-confirmed tier still means only that a finite menu holds no rule of the stated gain at the stated
base, never a statement about the shifted Lonely Runner Conjecture.
