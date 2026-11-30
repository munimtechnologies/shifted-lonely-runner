# Pre-registration, route 19w: small unsat cores; route 19v extended (route 19j, long run)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Committed 2026-11-30 before any route-19w
output exists and before gate probe V3 or the long run report. Code: core_w.py, test_core_w.py,
long_v.py, test_long_v.py (this release); verify_v.py unchanged from route 19v.

## Why

Every "no" in the negative map ([MAP_negative.md](MAP_negative.md)) is a solver's proof that a
finite menu holds no rule satisfying 100 to 130 time-window clauses at once. That proof is not
something a person can read, and it does not say which windows matter. An unsat core does: the
smallest set of classes (q, k) that already forbids every rule of the stated gain. If a handful of
time windows shut out the whole n = 79 copy shape at N = 75, that is a certificate a reader can
check by hand (each class is one exact interval computation), and it shows which touched speeds q
block the construction. That is where we might learn why the shape works at n = 79 and not at its
neighbours.

## What runs

1. **Route 19w (core_w.py).** For a decided tier, the CNF of verify_v.py with one selector per
   class; Glucose 4 (python-sat, incremental) under assumptions returns a core; it is trimmed and
   then minimised by deleting one class at a time (a class whose removal makes the rest SAT is
   necessary; necessary classes stay necessary in every smaller UNSAT subset). Result MINIMAL
   (every class tested necessary) or PARTIAL (a call timed out). The final core is re-solved from
   scratch, without selectors, by the SAT portfolio (recheck). Sanity first: with the known
   n = 79-family rule of h80d405 fixed by unit clauses, the selector CNF with every class on must
   be SAT at gain 1 and UNSAT at gain 2.
   Gate probe W1 (440 s, cache %TEMP%/mv2-slr-w1): j75d45, then h60d225, h64g2d225, h60d405.
2. **Route 19v, gate probe V3** (430 s, cache %TEMP%/mv2-slr-v1, verify_v.py unchanged): route
   19h's remaining direct INFEASIBLE tiers, then route 19j's copy-menu tiers (runs/j1/state.json;
   menus top_j.menu_j(N, D, P5), compared in every tier by the cross-check), leaving h75d2025 and
   h90d405 to the long run.
3. **Long run (long_v.py)** on Inspiron at the lowest CPU weight: the sanity tier, then h75d2025,
   h90d405, h64g2d405 with a 4-h SAT cap each (phase 1), then cores of h75d2025, h90d405, h60d405
   (phase 2), 30 h in all, resuming from its state file.

## Predictions (graded in RESULTS_rules_af.md)

- **W-S0** (80%) test_verify_v (corrected), test_core_w and test_long_v pass in the publish gate
  on the first try.
- **W-S1** (85%) the route-19w sanity check is SANE in W1.
- **W-R1** (50%) the core of j75d45 is MINIMAL by the end of W1.
- **W-R2** (60%, given a MINIMAL core of j75d45) it has at most 30 of the 113 classes.
- **W-R3** (50%, given a MINIMAL core of j75d45) it contains a class whose touched speed q is a
  copy speed of factor 25 (q = 100 or q = 150).
- **W-R4** (must hold) no recheck of a core comes back SAT (a SAT would mean a bug in the selector
  encoding or the shrink logic; every core result is void until it is found).
- **V-R6** (60%) gate probe V3 re-confirms at least 20 more tiers (route 19h and 19j together).
- **V-R7** (must hold) no tier comes back SAT in V3 or the long run (DISAGREE voids that tier and
  everything implied by it in the map until explained).
- **V-R8** (55%) the long run re-confirms h75d2025 within its 4-h cap; **V-R9** (35%) h90d405.

A core says only that the listed classes forbid every rule of the stated gain in the stated finite
menu. Nothing here is a statement about the shifted Lonely Runner Conjecture.
