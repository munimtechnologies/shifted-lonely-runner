# Route 19h results after gate probes H1 and H2: two-ladder menus

Graded 2026-11-28 about 22:50 UTC against [PREREG_rules_w.md](PREREG_rules_w.md), after probe H2
as pre-registered. Tiers still undecided get a second section after more probes or a long run.
MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked it. Text CC BY 4.0, code Apache-2.0 (top_h.py, release v0.27.0).

## What ran

Gate probes H1 and H2 (Dell publish gate, Windows, 8 CPU workers, 470 s each, cap 180 s per turn,
sanity 150 s, 28 Nov 20:33-20:48 UTC), state carried between them. Menu g(D) exactly as route 19g
(top_g.cegar_g): added speeds the divisors of D up to 2N + 1 at s0 in {1/4, 3/4}; touchable speeds
removed, untouched or rephased with s0 in {0, 1/2}; offsets in halves of delta = 1/(N+1) on
[-2, 2]. INFEASIBLE means only "no rule of gain >= g in menu g(D) at that base".

## Decisions so far (D = 405 = lcm(45, 81); added speeds 1, 3, 5, 9, 15, 27, 45, 81, 135, 405 up to 2N + 1)

| tier | base N, gain | n | status | CEGAR iterations / seconds |
|---|---|---|---|---|
| h80d405 (sanity) | 80, 1 | 79 | FOUND, certified (CERT ok, stand-alone) | 1 / 15 |
| h80g2d405 | 80, 2 | 78 | UNKNOWN at cap | 1 / 177 |
| h64g2d405 | 64, 2 | 62 | **INFEASIBLE** | 1 / 27 |
| h96g2d405 | 96, 2 | 94 | UNKNOWN at cap | 2 / 177 |
| h72d405 | 72, 1 | 71 | UNKNOWN (probe ended) | 1 / 55 |
| h60d405 | 60, 1 | 59 | UNKNOWN at cap | 1 / 177 |
| h90d405 | 90, 1 | 89 | UNKNOWN at cap | 1 / 178 |
| h75d405 | 75, 1 | 74 | **INFEASIBLE** | 1 / 36 |
| h81d405 | 81, 1 | 80 | UNKNOWN (probe ended) | 1 / 58 |

D = 225 and D = 2025 have not been run yet (16 tiers). From the HIT and D lines of probes H1 and
H2. The sanity rule found removes 4, 16, 20, 36, 40, 96, 120 and is the n = 79 cover's family (it
also touches 36), so the sanity check passed: no route-19h INFEASIBLE is void.

Totals after H2: 1 FOUND (sanity), 2 INFEASIBLE, 6 UNKNOWN, 16 not yet run. Solver time 876 s over
10 CEGAR iterations.

## Predictions, graded as written

- **H-S1** h80d405 FOUND and certified by the end of H1 (85%): **yes** (15 s).
- **H-M** mean CP-SAT time per iteration below 60 s at the end of H2 (50%): **no**, 87.7 s (H1
  alone 73.1 s). The two-ladder menu is slower than route 19g's single ladders (24.8 s).
- **H-R1** at least one gain-2 tier at D = 405 decided directly by the end of H2 (45%): **yes**,
  h64g2d405 INFEASIBLE in 27 s.
- **H-R2** at least 12 of 24 targets decided by the end of the long run (40%): pending (the long
  run has not started).
- **H-R3** a certified rule for a new n (5%): **not so far**.

## What it means so far

Holding both known ladders at once does not give a two-runner gain at base 64 (n = 62), nor a
gain-1 rule at base 75 (n = 74). Six tiers ran into the 180 s cap, so the larger menu costs real
solver time; they need longer turns (probes H3, H4 and, when a machine takes it, the long run).

# Section 2: after gate probes H3 and H4 (graded 2026-11-29 about 00:15 UTC)

Probes H3 and H4 ran on the Dell publish gate on 28 Nov at 22:32-22:40 and 22:40-22:47 UTC (470 s
each, same settings as H1 and H2, state carried over). Because tiers are picked fewest turns first,
they ran the D = 225 and D = 2025 tiers.

## D = 225 is decided at every target (added speeds 1, 3, 5, 9, 15, 25, 45, 75, 225 up to 2N + 1)

| tier | base N, gain | n | status | seconds |
|---|---|---|---|---|
| h80g2d225 | 80, 2 | 78 | **INFEASIBLE** | 60 |
| h64g2d225 | 64, 2 | 62 | **INFEASIBLE** | 15 |
| h96g2d225 | 96, 2 | 94 | **INFEASIBLE** | 5 |
| h72d225 | 72, 1 | 71 | **INFEASIBLE** | 105 |
| h60d225 | 60, 1 | 59 | **INFEASIBLE** | 18 |
| h90d225 | 90, 1 | 89 | **INFEASIBLE** | 7 |
| h75d225 | 75, 1 | 74 | **INFEASIBLE** | 12 |
| h81d225 | 81, 1 | 80 | **INFEASIBLE** | 12 |

All eight in one CEGAR iteration each. The 5-heavy ladder (it adds 25, 75 and 225, which no known
rule uses) gives no rule of gain 2 at N = 80, 64, 96 and no rule of gain 1 at N = 72, 60, 90, 75,
81, in this menu.

## D = 2025 so far

H3 and H4 ran h80g2d2025, h64g2d2025, h96g2d2025, h72d2025 and h60d2025: all UNKNOWN (three hit
the 180 s cap; h64g2d2025 and h60d2025 were cut by the probe's end at 42 s and 99 s). Every
D = 2025 tier has 11 added speeds and is slower. Totals after H4 (probe H4 STATUS line): 1 FOUND
(sanity), 10 INFEASIBLE, 11 UNKNOWN, 3 not run; 26 CEGAR iterations, 1759 s of solver time,
67.7 s per iteration.

The route-19h long run (top_h.py, Inspiron, 2 workers, 900 s per turn, nice 19, started 28 Nov
22:49:52 UTC from the gate state, due to stop by 29 Nov about 18:50 UTC) has so far given three
more UNKNOWN turns of 900 s each (h90d2025, h75d2025, h81d2025, its first three turns).

## Predictions after H4

- **H-R2** (12 of 24 by the end of the long run): 10 of 24 decided so far; still pending.
- **H-R3** (a certified rule for a new n): not so far.

## What it means

Of the three two-ladder and 5-heavy menus, D = 225 is now an exact negative at all eight target
bases. With route 19g's nine single ladders ([RESULTS_rules_v.md](RESULTS_rules_v.md)) this leaves
the open part of route 19h at D = 405 (six tiers) and D = 2025 (eight tiers), which the long run is
working through. The next shape change is route 19i ([PREREG_rules_x.md](PREREG_rules_x.md)):
bases whose top speed cannot be touched.
