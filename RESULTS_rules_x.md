# Route 19i results: bases whose top speed cannot be touched

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_x.md](PREREG_rules_x.md)
(committed before any route-19i output was seen). Code: top_i.py, test_top_i.py (release v0.29.0).
Raw output: [runs/i1/](runs/i1/) (report.txt, progress.log, state.json of the long run).

**Scope.** Every INFEASIBLE below says only that the finite menu g(D) holds no rule of gain >= 1 at
that base, checked by an exact CP-SAT model over exact class clauses. It is never a statement
about the shifted Lonely Runner Conjecture.

## 1. Gate probe I1 (Dell publish gate, 470 s, 8 workers)

- Sanity tier i97d45 (N = 97, Poliakova's 9 -> 8 rule in the menu): **FOUND** and certified by the
  four exact global checks at R = 1/97 for n = 96 (already known from arXiv:2609.23952; this only
  tests the pipeline at a base without the top trick).
- Targets: 32 tiers decided INFEASIBLE (directly or by implication), 49 not yet run, 0 UNKNOWN,
  no BUG lines. Solver time 366 s over 76 iterations (4.8 s per iteration).

## 2. Long run (Dell, Idle priority, 4 workers, cap 900 s per turn)

Started 2026-11-29 00:16:11 UTC from the I1 cache (17 tiers carried over), ended 00:50:11 UTC
with "all decided" (34 minutes).

| Ladder D | Added odd speeds (divisors of D up to 2N + 1) | Result at the 27 bases |
|---|---|---|
| 45 | 1, 3, 5, 9, 15, 45 | INFEASIBLE at all 27 (1 to 3 CEGAR iterations, at most 55 s each) |
| 81 | 1, 3, 9, 27, 81 | INFEASIBLE at all 27 (1 to 2 iterations, at most 6 s each) |
| 135 | 1, 3, 5, 9, 15, 27, 45, 135 (135 only where 2N + 1 >= 135) | INFEASIBLE at all 27 (1 to 2 iterations, 13 to 127 s each) |

Final report line: `STATUS new_n=- FOUND=1 INFEASIBLE=81 all decided`; `SPEED iterations=148
solve_s=1860 per_it=12.6`. The 27 bases are N = 59, 61, 62, 65-69, 71, 73, 74, 76-79, 82, 83,
85-89, 91-95, that is the open cases n = N - 1 = 58, 60, 61, 64-68, 70, 72, 73, 75-78, 81, 82,
84-88, 90-94.

## 3. Predictions, graded as written

- **I-S1** (75%) sanity i97d45 FOUND and certified by the end of I1: **yes**.
- **I-R1** (35%) at least 20 of 81 targets decided by the end of I1: **yes** (32).
- **I-R2** (55%) all 81 targets decided by the end of the long run: **yes** (81 of 81).
- **I-R3** (3%) a certified rule for a new n: **no**.
- **I-R4** (50%, conditional on a hit) neighbour also passes: **not applicable** (no hit).

## 4. What this adds, together with route 19g

Route 19g ([RESULTS_rules_v.md](RESULTS_rules_v.md)) ran the same menu shape at the eleven bases
whose top speed 2N is 5- or 7-smooth (gain 1 at N = 60, 63, 70, 72, 75, 81, 84, 90; gain 2 at
N = 64, 80, 96), with nine ladders including D = 45, 81 and 135: all INFEASIBLE, while the
sanity tier re-found the n = 79 rule. Route 19i covers the other 27 open cases at their natural
base N = n + 1. Together: **for every one of the 35 open cases n in 58..62, 64..78, 80..94, there is
no gain-1 rule at base N = n + 1 in the divisor-ladder menus g(45), g(81) and g(135)**, the menu
shape that holds every known fixed-base rule (Poliakova's 9 -> 8 rule, the small n = 63 rule,
Callens's n = 63 rule and our n = 79 rule). Any further counterexample in the open range needs
a rule outside this shape, a gain above 1, or a different base.

## 5. What we noticed, and the next route

At the 27 route-19i bases every touchable speed is 5-smooth, so no rule there could touch the
top speed 2N or anything built on it. In both top-trick rules the touched set splits into odd-
scaled copies of one pattern: the n = 79 rule (N = 80) touches the 1-copy 4, 8, 12, 16, 24, 32,
48, 96 and the 5-copy 20, 40, 60, 80, 120, 160 = 5 x (4, 8, 12, 16, 24, 32), and adds 3, 9 and
5 x (1, 3, 9); its top speed lies in the 5-copy, and 5 is N = 80 with its factors 2 and 3
removed. Route 19j ([PREREG_rules_y.md](PREREG_rules_y.md)) adds that copy, scaled by the
non-3-smooth part m of N, to the menu at the same 27 bases.
