# Routes 19v and 19w: interim results (gate probes V3 and W1)

Graded 2026-11-30 (interim) against [PREREG_rules_af.md](PREREG_rules_af.md). MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has checked it.
Text CC BY 4.0, code Apache-2.0. Predictions that depend on the long run (V-R8, V-R9) or on later
core probes stay open and are graded in a later version of this file.

## What ran

Two gate probes on the Dell publish gate (Windows) on 2026-11-30, with verify_v.py (unchanged since
route 19v) and core_w.py exactly as committed in v0.46.0:

- **V3**, finished 01:54:22 UTC, 392 s, continuing the route-19v cache: route 19h's remaining
  direct INFEASIBLE tiers, then route 19j's copy-menu tiers (110 tiers in runs/j1/state.json; the
  two long copy-shape tiers h75d2025 and h90d405 left to the long run).
- **W1**, finished 02:01:32 UTC, 428 s: route-19w sanity, then the unsat core of j75d45.

The long run on Inspiron (long_v.py) had not started by 03:45 UTC (its hands request is pending),
so nothing from it is graded here.

## Route 19v: what V3 found

| Tier | Base N, gain | Classes | Re-check | SAT time | Clause cross-check |
|---|---|---|---|---|---|
| h72d225 | 72, 1 | - | **UNSAT** | - | same |
| h75d225 | 75, 1 | 113 | **UNSAT** | 18.7 s | 113/113 same |
| h80g2d225 | 80, 2 | 136 | **UNSAT** | 22.4 s | 136/136 same |
| h81d225 | 81, 1 | 116 | **UNSAT** | 16.5 s | 116/116 same |
| h90d225 | 90, 1 | 132 | **UNSAT** | 5.5 s | 132/132 same |
| h96g2d225 | 96, 2 | 130 | **UNSAT** | 9.5 s | 130/130 same |
| j59d45 | 59, 1 | 81 | **UNSAT** | 6.2 s | 81/81 same |
| j59d81 | 59, 1 | 87 | **UNSAT** | 3.2 s | 87/87 same |
| j61d81 | 61, 1 | 82 | **UNSAT** | 14.2 s | 82/82 same |
| h75d405 | 75, 1 | 113 | UNKNOWN (60.5 s cap) | - | 113/113 same |
| j61d45 | 61, 1 | 77 | UNKNOWN (60.1 s cap) | - | 77/77 same |
| h64g2d405 | 64, 2 | 114 | UNKNOWN (second try) | - | 114/114 same |

(The h72d225 line was cut off in the gate's 4.5 KB report; its status is from the probe's own TIERS
line.) Cache totals after V3: 13 tiers re-confirmed UNSAT (9 of route 19h, 4 of route 19j), sanity
SANE, 4 UNKNOWN (h64g2d405, h75d2025, h75d405, j61d45), none SAT, none DISAGREE. The implied tiers
(jNd27 and jNd9, whose added runners are a subset of jNd81's at the same base and gain) were
checked as menu containments and all print ok.

## Route 19w: what W1 found

- Sanity on h80d405: **SANE** (the known n = 79-family rule fixed by unit clauses satisfies the
  selector CNF with all 112 classes on at gain 1, units_g = SAT, and fails it at gain 2, UNSAT).
- j75d45: **PARTIAL** core of 86 of 113 classes after 28 solver calls (389.9 s of Glucose time);
  10 classes tested necessary. The recheck of the 86-class core from scratch did not finish in the
  11 s left (UNKNOWN, not SAT). Touched speeds in the partial core (q:count): 4:2, 8:1, 12:2, 16:1,
  20:2, 24:1, 32:1, 36:5, 40:3, 48:3, 60:8, 64:8, 72:3, 80:3, 96:3, 100:10, 108:8, 120:3, 128:5,
  144:5, 150:9.
- h60d225, h64g2d225, h60d405: not reached.

## Predictions, graded as written

- **W-S0** (80%) test_verify_v, test_core_w and test_long_v pass in the publish gate on the first
  try: **yes** (the v0.46.0 code commit passed test_first).
- **W-S1** (85%) the route-19w sanity check is SANE in W1: **yes.**
- **W-R1** (50%) the core of j75d45 is MINIMAL by the end of W1: **no** (PARTIAL, 86 classes).
- **W-R2**, **W-R3** (conditional on a MINIMAL core of j75d45 in W1): **not applicable**, the
  condition failed. We will report the minimal core's size and q's when it exists, but they no
  longer count as graded predictions.
- **W-R4** (must hold) no recheck of a core comes back SAT: **holds so far** (one recheck,
  UNKNOWN).
- **V-R6** (60%) V3 re-confirms at least 20 more tiers: **no** (9 more: 6 of route 19h, 3 of
  route 19j). Each untried tier gets a 60 s cap, and three tiers used their whole cap without an
  answer.
- **V-R7** (must hold) no tier comes back SAT in V3 or the long run: **holds so far** (V3).
- **V-R8**, **V-R9** (long run): **open**, the long run has not started.

## What it means

The second, independently written chain (own menus, own clause builder that agrees class by class
with the original, own CNF, CDCL SAT solvers) now re-confirms 13 of the map's INFEASIBLE tiers,
including the two that closed the n = 79 copy shape at N = 60 and at N = 75's runner 125. The
unsat cores are bigger and slower to minimise than we hoped: after 28 calls, j75d45 still needs 86
of its 113 time windows, and 10 of the roughly 25 deletions tried so far were necessary. A minimal core of a few
dozen windows is still a certificate a person can check one window at a time, but it will not be
a short human proof. Probes V4 and W2 continue both routes from their caches.

## Limits

A re-confirmed tier means only that a finite menu holds no rule of the stated gain at the stated
base; a core means only that the listed classes already forbid every such rule. Neither says
anything about the shifted Lonely Runner Conjecture outside these menus. Both chains were written
by the same team (AI agents working in MV2's name). No human expert has checked this.
