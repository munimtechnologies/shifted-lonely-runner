# Route 19v results: an independent SAT re-check of the new INFEASIBLE results (gate probes V1, V2)

Graded 2026-11-30 against [PREREG_rules_ae.md](PREREG_rules_ae.md). MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has checked it.
Text CC BY 4.0, code Apache-2.0.

## What ran

Two gate probes on the Dell publish gate (Windows, 8 CPUs) on 2026-11-29, with verify_v.py exactly
as written for this route (the file is committed unchanged with this release; see "the failed
test" below). python-sat was taken from the gate cache; the portfolio was CaDiCaL 1.9.5, Glucose 4,
MapleChrono and Lingeling, first answer wins. Class ids came from route 19h/19h2's saved states
(runs/h1, runs/h2 as of 22:16 UTC, before h90d405 was decided) and route 19n's gate cache.

- V1, finished 22:16:28 UTC, 425 s.
- V2, finished 22:22:58 UTC, 387 s, continuing V1's cache.

## What it found (report lines as printed)

| Tier | Base N, gain | Original result | Classes | CNF vars / clauses | Re-check | SAT time | Winner | Clause cross-check with the original builder |
|---|---|---|---|---|---|---|---|---|
| h80d405 (sanity) | 80, 1 | FOUND (the n = 79 family) | 112 | 709 / 11621 | **SANE**: rule meets every rebuilt clause; SAT with the rule fixed at gain 1, UNSAT at gain 2 | - | - | 112/112 same |
| j75d45 | 75, 1 | INFEASIBLE | 113 | 709 / 11018 | **UNSAT** | 13.6 s | CaDiCaL | 113/113 same |
| h60d405 | 60, 1 | INFEASIBLE | 101 | 610 / 9310 | **UNSAT** | 108.9 s | CaDiCaL | 101/101 same |
| h75d2025 | 75, 1 | INFEASIBLE | 113 | 757 / 11978 | UNKNOWN (V1 150 s, V2 374 s) | - | - | 113/113 same |
| h60d225 | 60, 1 | INFEASIBLE | 101 | 610 / 9264 | **UNSAT** | 15.3 s | CaDiCaL | 101/101 same |
| h64g2d225 | 64, 2 | INFEASIBLE | 114 | 634 / 9806 | **UNSAT** | 16.2 s | CaDiCaL | 114/114 same |
| h64g2d405 | 64, 2 | INFEASIBLE | 114 | 634 / 9855 | UNKNOWN (41 s) | - | - | 114/114 same |

No tier came back SAT. In every compared class the inclusion-minimal clause set built by
verify_v.py equals the one built by the original code (top_g.class_clauses_g), and the rebuilt
menus equal the originals (no MENU_DIFF): 768 of 768 classes agree.

## Predictions, graded as written

- **V-S0** (85%) test_verify_v passes in the publish gate on the first try: **no.** One of its 20
  tests failed (see below), so the code commit was skipped; the probes ran from the same file.
- **V-S1** (85%) the sanity tier is SANE: **yes.**
- **V-X** (85%) rebuilt menus equal the originals and every compared class has the same minimal
  clause set: **yes** (768/768).
- **V-R1** (80%) j75d45 re-confirmed in V1: **yes** (13.6 s).
- **V-R2** (50%) h60d405 re-confirmed by the end of V2: **yes** (108.9 s, in V1).
- **V-R3** (30%) h75d2025 re-confirmed by the end of V2: **no** (UNKNOWN after 524 s in all).
- **V-R4** (35%) at least three of route 19h's other direct INFEASIBLE tiers re-confirmed by the
  end of V2: **no** (two: h60d225, h64g2d225; h64g2d405 UNKNOWN; the rest not reached).
- **V-R5** (must hold) no tier comes back SAT: **holds.**

## The failed test

test_untouched_own_speed expected the z-window of an untouched runner of speed 8 at class (8, 1),
N = 80, to be [-rho, rho]. But rho = 128 * 81 / 10241 is slightly above 1 there, and z only runs
over [-1, 1], so the exact window is [-1, 1], which is what verify_v.intervals_v returned. The
expected value was wrong, not the code. The corrected test (with a second case at rho = 1/2, where
the window is [-1/2, 1/2]) is in this release; verify_v.py itself is unchanged, so the probe
results above stand as run.

## What it means

The two results that closed the n = 79 copy shape at N = 60 and at N = 75's new runner 125
(h60d405, j75d45) are now confirmed by a second, separately written chain: own menus, own clause
builder (which agrees class by class with the original), own CNF with a totalizer, and CDCL SAT
solvers instead of CP-SAT. Two more route-19h tiers are confirmed the same way. On the fixed clause
sets CaDiCaL was faster than CP-SAT for h60d405 (109 s against 606 s) and about as fast for j75d45
(13.6 s against 12.3 s). Still undecided by the second chain: h75d2025, h64g2d405 and the new h90d405 (CP-SAT
needed 1467 s and 12680 s for the two copy-shape tiers); they go to a long run
([PREREG_rules_af.md](PREREG_rules_af.md)), and gate probe V3 continues with the remaining tiers
of route 19h and the 108 tiers of route 19j.

## Limits

A re-confirmed tier means only that a finite menu holds no rule of the stated gain at the stated
base. Both chains rely on the same saved class ids and the same definition of the menus and of
the exact fixed-base test; the second chain re-derives everything from those definitions but
was written by the same team (AI agents working in MV2's name). No human expert has checked it.
