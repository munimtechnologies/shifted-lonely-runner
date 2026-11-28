# Route 19g results: divisor-ladder menus (complete)

Graded against [PREREG_rules_v.md](PREREG_rules_v.md). Section 1 was written after gate probes G1
and G2 (28 Nov about 21:00 UTC). Section 2 was added on 28 Nov about 22:50 UTC, after the long run
had ended with every tier decided. MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents
working in MV2's name; no human expert has checked it. Text CC BY 4.0, code Apache-2.0 (top_g.py,
release v0.26.0).

## What ran

Gate probes G1 and G2 (Dell publish gate, Windows, 8 CPU workers, 470 s each, cap 100 s per turn,
28 Nov 19:34-19:48 UTC), state carried between them. Menu g(D) at base N: touchable speeds
removed, untouched or rephased with s0 in {0, 1/2}; added speeds the divisors of D up to 2N + 1,
at s0 in {1/4, 3/4}; offsets beta in halves of delta = 1/(N+1) on [-2, 2]. Every INFEASIBLE below
means only "no rule of gain >= g in menu g(D) at base N"; it is not a statement about the shifted
Lonely Runner Conjecture.

# Section 1: after gate probes G1 and G2

## Sanity tier

g80d45 (N = 80, gain 1, D = 45) came back FOUND after 1 solver iteration and 5 s, and all four
exact global checks accepted the rule at radius 1/80 (CERT ok, stand-alone check true, 79
runners). The rule found removes the same six speeds (4, 16, 20, 40, 96, 120) and adds the same
five (3, 5, 9, 15, 45, now at shift 3/4) as the committed n = 79 cover
([cover_n079.json](cover_n079.json)), with different small offsets on six of the eight rephased
speeds. It is the same n, not a new case; it shows the n = 79 rule is not isolated inside its menu.

## Decisions (target tiers)

| D | added speeds (N = 72) | 72 (n 71) | 60 (59) | 75 (74) | 81 (80) | 90 (89) | 80 g2 (78) | 64 g2 (62) | 96 g2 (94) | 63 (62) | 70 (69) | 84 (83) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 45 | 1, 3, 5, 9, 15, 45 | I 35 s | I 20 s | I 13 s | I 14 s | I 7 s | I 21 s | I 14 s | I 5 s | I 53 s | I 22 s | I 12 s |
| 81 | 1, 3, 9, 27, 81 | I 14 s | I 7 s | I 6 s | I 11 s | I 4 s | I 20 s | I 7 s | I 6 s | I 11 s | I 7 s | I 12 s |
| 135 | 1, 3, 5, 9, 15, 27, 45, 135 | U 98 s | U 97 s | I 89 s | I 25 s | U 98 s | U 97 s | I 20 s | - | - | - | - |
| 9, 27 | (inside 81) | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I |
| 15 | (inside 45) | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I | implied I |

I = INFEASIBLE decided by the solver (time = total seconds for the tier), U = UNKNOWN at the 100 s
cap, implied I = settled because the tier's added set lies inside a directly decided INFEASIBLE
tier at the same base and gain, - = not yet run. D = 75, 63, 105 have not been run yet. Bases 63,
70, 84 use 7-smooth touchable speeds, the others 5-smooth.

Totals after G2: 1 FOUND (sanity), 25 target tiers INFEASIBLE directly, 33 implied, 4 UNKNOWN,
37 not yet run. Solver time 769 s over 31 CEGAR iterations (the SPEED line of G2, which counts
both probes).

## Predictions, graded as written

- **G-S1** g80d45 FOUND by the end of G2 (80%): **yes** (G1, 5 s, certified).
- **G-M** mean CP-SAT time per iteration below 60 s by the end of G2 (65%): **yes**, 24.8 s
  (G1 alone 14.4 s), against 150-430 s per call in routes 19d/19e and over 3,500 s per call in the
  long run of route 19e Addendum 1.
- **G-R1** at least 10 target tiers decided directly over G1, G2 and the long run (50%):
  **yes** already after G2 (25).
- **G-R2** a certified rule for a new n (8%): **not so far**; graded again when the long run ends.

# Section 2: the long run (complete, every tier decided)

## What ran

top_g.py main on MV2's Dell desktop (Windows, Idle CPU priority, 4 workers, cap 900 s per turn,
18 h allowed), started 28 Nov 2026 20:20:59 UTC from the gate's state, ended 21:28:09 UTC with
"all decided" after 67 minutes. Raw output: [runs/g1/progress.log](runs/g1/progress.log) and
[runs/g1/report.txt](runs/g1/report.txt) (GIT tokens: F/I/U, CEGAR iterations, seconds).

## Result

**100 tiers, 100 decided: 1 FOUND (the sanity tier g80d45, certified again: 79 runners, four exact
checks, stand-alone check true), 99 INFEASIBLE, 0 UNKNOWN.** 66 INFEASIBLE (six ladders times eleven targets)
were decided directly by the solver and 33 by implication (D = 9, 15, 27 inside D = 45 or 81). Solver time 3,498 s over 71
CEGAR iterations, 49.3 s per iteration (the long run's SPEED line, which includes its long D = 135
calls).

| D | added speeds (largest ladder) | 11 targets |
|---|---|---|
| 45 | 1, 3, 5, 9, 15, 45 | all I |
| 81 | 1, 3, 9, 27, 81 | all I |
| 135 | 1, 3, 5, 9, 15, 27, 45, 135 | all I (g72d135 after a second turn, 1,095 s in all) |
| 75 | 1, 3, 5, 15, 25, 75 | all I (1-5 s each) |
| 63 | 1, 3, 7, 9, 21, 63 | all I (1-11 s each) |
| 105 | 1, 3, 5, 7, 15, 21, 35, 105 | all I (2-62 s each) |
| 9, 15, 27 | inside 45 or 81 | all implied I |

The 11 targets are the bases N = 72, 60, 75, 81, 90 at gain 1 (n = 71, 59, 74, 80, 89), N = 80,
64, 96 at gain 2 (n = 78, 62, 94) and N = 63, 70, 84 at gain 1 (n = 62, 69, 83). Divisors above
2N + 1 are not available at a base and are dropped there.

## G-R2, graded as written

- **G-R2** a certified rule for a new n (8%): **no.** No target tier in any of the nine ladders
  gives a rule.

## What it means

Within the shape that every known gain-1 rule shares (one ladder of divisors of an odd D added at
a quarter lap, base speeds only rephased at 0 or a half lap, offsets in halves of delta), no
ladder with D in {9, 15, 27, 45, 63, 75, 81, 105, 135} gives a rule at any of the eleven target
bases, at gain 1 or (for 80, 64, 96) gain 2. This is a complete, exact negative for that finite
family, not a statement about the conjecture: rules outside it (two ladders, other shifts, finer
offsets, other bases) are untouched. Route 19h ([PREREG_rules_w.md](PREREG_rules_w.md)) tests two
ladders at once (D = 405, 225, 2025).
