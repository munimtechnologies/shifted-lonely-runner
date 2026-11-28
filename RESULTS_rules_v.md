# Route 19g results after gate probes G1 and G2: divisor-ladder menus

Graded 2026-11-28 about 21:00 UTC against [PREREG_rules_v.md](PREREG_rules_v.md), after probe G2 as
pre-registered. The long run is not finished; this file gets a second section when it is. MV2,
Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has
checked it. Text CC BY 4.0, code Apache-2.0 (top_g.py, release v0.26.0).

## What ran

Gate probes G1 and G2 (Dell publish gate, Windows, 8 CPU workers, 470 s each, cap 100 s per turn,
28 Nov 19:34-19:48 UTC), state carried between them. Menu g(D) at base N: touchable speeds
removed, untouched or rephased with s0 in {0, 1/2}; added speeds the divisors of D up to 2N + 1,
at s0 in {1/4, 3/4}; offsets beta in halves of delta = 1/(N+1) on [-2, 2]. Every INFEASIBLE below
means only "no rule of gain >= g in menu g(D) at base N"; it is not a statement about the shifted
Lonely Runner Conjecture.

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

## What it means

Restricting the menu to the shape every known gain-1 rule shares turns hour-long undecided solver
calls into decisions in seconds. The answer it gives so far is negative: neither the n = 79
ladder (divisors of 45) nor Callens's n = 63 ladder (divisors of 81) gives a rule at any of the
eleven target bases, at gain 1 or gain 2. That points either to bigger ladders (D = 135 is still
open at five targets) or to ingredients outside this shape. Route 19h
([PREREG_rules_w.md](PREREG_rules_w.md)) tests the first: menus that hold both known ladders at
once.
