# Routes 19v and 19w: interim results (gate probes V3 to V6, W1 to W4, long run)

Graded 2026-11-30 (interim, fourth version) against [PREREG_rules_af.md](PREREG_rules_af.md). MV2,
Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has
checked it. Text CC BY 4.0, code Apache-2.0. Predictions that depend on later core probes or on
phase 2 of the long run stay open and are graded in a later version of this file.

## What ran

Gate probes on the Dell publish gate (Windows) on 2026-11-30, with verify_v.py (unchanged since
route 19v) and core_w.py exactly as committed in v0.46.0:

- **V3**, finished 01:54:22 UTC, 392 s, continuing the route-19v cache: route 19h's remaining
  direct INFEASIBLE tiers, then route 19j's copy-menu tiers (110 tiers in runs/j1/state.json; the
  two long copy-shape tiers h75d2025 and h90d405 left to the long run).
- **W1**, finished 02:01:32 UTC, 428 s: route-19w sanity, then the unsat core of j75d45.
- **V4** (04:07:29 UTC, 415 s), **V5** (06:38:20 UTC, 364 s) and **V6** (10:58:08 UTC, 379 s):
  the same code with new labels, continuing the cache.
- **W2** (04:14:40 UTC, 427 s), **W3** (06:32:14 UTC, 388 s) and **W4** (10:51:46 UTC, 390 s):
  continuing the core of j75d45.

The long run (long_v.py) started on Inspiron at 06:11:22 UTC under systemd-run at CPU weight 1 and
a 3 GB memory cap (python-sat 1.9.dev25, solvers CaDiCaL 1.9.5, Lingeling and Glucose). Phase 1
(the sanity tier, then a 4-h SAT cap per tier) ended at 08:53:54 UTC. Phase 2 computes cores of
h75d2025, h90d405 and h60d405; its first entry is below. Its log is
[runs/v1/progress.log](runs/v1/progress.log).

## Route 19v: the long run

| Tier | Base N, gain | Classes | Re-check | SAT time | Solver | Clause cross-check |
|---|---|---|---|---|---|---|
| h80d405 (sanity) | 80, 1 | 112 | **SANE** (the known rule satisfies it at gain 1, not at gain 2) | - | - | 112/112 same |
| h75d2025 | 75, 1 | 113 | **UNSAT** | 7,461.4 s | CaDiCaL 1.9.5 | 113/113 same |
| h90d405 | 90, 1 | 132 | **UNSAT** | 1,139.9 s | CaDiCaL 1.9.5 | 132/132 same |
| h64g2d405 | 64, 2 | 114 | **UNSAT** | 820.2 s | CaDiCaL 1.9.5 | 114/114 same |

Phase 2, first entry (12:54:51 UTC): the core search for h75d2025 made one solver call, which hit
its 14,400-s cap without an answer, so its core is UNKNOWN (all 113 classes kept, none tested).
The run continues with h90d405 and h60d405 and stops by itself by about 1 Dec 12:11 UTC.

## Route 19v: what V3 to V6 found

| Tier | Base N, gain | Classes | Re-check | SAT time | Clause cross-check | Probe |
|---|---|---|---|---|---|---|
| h72d225 | 72, 1 | - | **UNSAT** | - | same | V3 |
| h75d225 | 75, 1 | 113 | **UNSAT** | 18.7 s | 113/113 same | V3 |
| h80g2d225 | 80, 2 | 136 | **UNSAT** | 22.4 s | 136/136 same | V3 |
| h81d225 | 81, 1 | 116 | **UNSAT** | 16.5 s | 116/116 same | V3 |
| h90d225 | 90, 1 | 132 | **UNSAT** | 5.5 s | 132/132 same | V3 |
| h96g2d225 | 96, 2 | 130 | **UNSAT** | 9.5 s | 130/130 same | V3 |
| j59d45 | 59, 1 | 81 | **UNSAT** | 6.2 s | 81/81 same | V3 |
| j59d81 | 59, 1 | 87 | **UNSAT** | 3.2 s | 87/87 same | V3 |
| j61d81 | 61, 1 | 82 | **UNSAT** | 14.2 s | 82/82 same | V3 |
| j62d45 | 62, 1 | 78 | **UNSAT** | 37.5 s | 78/78 same | V4 |
| j62d81 | 62, 1 | 86 | **UNSAT** | 14.0 s | 86/86 same | V4 |
| j65d45 | 65, 1 | 86 | **UNSAT** | 34.7 s | 86/86 same | V4 |
| j65d81 | 65, 1 | 93 | **UNSAT** | 11.6 s | 93/93 same | V4 |
| j68d81 | 68, 1 | 110 | **UNSAT** | 26.5 s | 110/110 same | V5 |
| j69d45 | 69, 1 | 107 | **UNSAT** | 44.2 s | 107/107 same | V5 |
| j69d81 | 69, 1 | 116 | **UNSAT** | 19.7 s | 116/116 same | V5 |
| j71d45 | 71, 1 | 101 | **UNSAT** | 11.4 s | 101/101 same | V5 |
| j71d81 | 71, 1 | 101 | **UNSAT** | 6.2 s | 101/101 same | V5 |
| j73d45 | 73, 1 | 110 | **UNSAT** | 7.5 s | 110/110 same | V5 |
| j73d81 | 73, 1 | 126 | **UNSAT** | 8.0 s | 126/126 same | V5 |
| j74d45 | 74, 1 | 98 | **UNSAT** | 19.2 s | 98/98 same | V5 |
| j74d81 | 74, 1 | 117 | **UNSAT** | 15.5 s | 117/117 same | V5 |
| j76d81 | 76, 1 | 103 | **UNSAT** | 25.9 s | 103/103 same | V6 |
| j77d45 | 77, 1 | 120 | **UNSAT** | 10.0 s | 120/120 same | V6 |
| j77d81 | 77, 1 | 100 | **UNSAT** | 10.7 s | 100/100 same | V6 |
| j79d45 | 79, 1 | 87 | **UNSAT** | 10.2 s | 87/87 same | V6 |
| h75d405 | 75, 1 | 113 | UNKNOWN (60.5 s cap) | - | 113/113 same | V3 |
| j61d45 | 61, 1 | 77 | UNKNOWN (60.1 s cap) | - | 77/77 same | V3 |
| j66d45 | 66, 1 | 92 | UNKNOWN (60.2 s cap) | - | 92/92 same | V4 |
| j66d81 | 66, 1 | 92 | UNKNOWN (60.2 s cap) | - | 92/92 same | V4 |
| j67d45 | 67, 1 | 97 | UNKNOWN (60.3 s cap) | - | 97/97 same | V4 |
| j67d81 | 67, 1 | 105 | UNKNOWN (budget end) | - | 105/105 same | V4 |
| j68d45 | 68, 1 | 102 | UNKNOWN (60.3 s cap) | - | 102/102 same | V5 |
| j76d45 | 76, 1 | 94 | UNKNOWN (60.1 s cap) | - | 94/94 same | V6 |
| j78d45 | 78, 1 | 100 | UNKNOWN (60.2 s cap) | - | 100/100 same | V6 |
| j78d81 | 78, 1 | 126 | UNKNOWN (60.1 s cap) | - | 126/126 same | V6 |

(The h72d225 line and the starts of the V5 and V6 reports were cut off in the gate's 4.5 KB
report; statuses come from the probes' own TIERS lines.) Gate cache after V6: 30 tiers UNSAT
(V6's STATUS line; 4 more than after V5), 11 UNKNOWN (h64g2d405 and h75d2025 among them, both
re-confirmed by the long run), 25 copy-menu tiers of route 19j not yet tried, none SAT, none
DISAGREE. With the long run's tiers, **33 INFEASIBLE tiers of the map are now re-confirmed by the
second chain**, and **none came back SAT.** Still undecided by the second chain: h75d405, j61d45,
j66d45, j66d81, j67d45, j67d81, j68d45, j76d45, j78d45, j78d81. The implied tiers (jNd27 and jNd9,
whose added runners are a subset of jNd81's) were checked as menu containments and all print ok.

## Route 19w: the core of j75d45

| After | Core size (of 113 classes) | Classes tested necessary | Recheck of the core |
|---|---|---|---|
| W1 | 86 (PARTIAL) | 10 | UNKNOWN |
| W2 | 66 (PARTIAL) | 14 | UNKNOWN (11 s left) |
| W3 | 61 (PARTIAL) | 19 | UNKNOWN (11.2 s) |
| W4 | **58** (PARTIAL) | **19** | UNKNOWN (8.3 s) |

W4 used 10 solver calls (360.9 s of solver time) and removed three more classes. Touched speeds in
the 58-class core (q:count): 4:2, 8:1, 12:2, 16:1, 20:2, 24:1, 32:1, 36:2, 40:1, 48:1, 60:2, 64:4,
72:1, 80:3, 96:2, 100:6, 108:7, 120:2, 128:5, 144:4, 150:8. Deletions now cost about 36 s each,
so the 39 untested classes need about four more probes. h60d225, h64g2d225, h60d405: not reached.

## Predictions, graded as written

- **W-S0** (80%) the tests pass in the publish gate on the first try: **yes** (v0.46.0).
- **W-S1** (85%) the route-19w sanity check is SANE in W1: **yes** (and again in every later probe
  and in the long run).
- **W-R1** (50%) the core of j75d45 is MINIMAL by the end of W1: **no** (PARTIAL, 86 classes).
- **W-R2**, **W-R3** (conditional on a MINIMAL core of j75d45 in W1): **not applicable**.
- **W-R4** (must hold) no recheck of a core comes back SAT: **holds so far** (four rechecks, all
  UNKNOWN).
- **V-R6** (60%) V3 re-confirms at least 20 more tiers: **no** (9).
- **V-R7** (must hold) no tier comes back SAT in V3 or the long run: **holds** (and for V4 to V6).
- **V-R8** (55%) the long run re-confirms h75d2025 within its 4-h cap: **yes** (7,461 s).
- **V-R9** (35%) the long run re-confirms h90d405: **yes** (1,140 s).

## What it means

Every INFEASIBLE tier that closes the n = 79 rule's copy shape at its neighbours (N = 60, 75 and
90, that is n = 59, 74 and 89) is confirmed by two independently written chains: CP-SAT on the
original encoding, and CDCL SAT solvers on our own re-encoding. The minimal core of j75d45 is
shrinking slowly (58 classes), and the core of h75d2025 is out of reach at a 4-h cap.

## Limits

A re-confirmed tier means only that a finite menu holds no rule of the stated gain at the stated
base; a core means only that the listed classes already forbid every such rule. Neither says
anything about the shifted Lonely Runner Conjecture outside these menus. Both chains were written
by the same team (AI agents working in MV2's name). No human expert has checked this.
