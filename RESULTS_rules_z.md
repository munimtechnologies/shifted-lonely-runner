# Route 19k results: gain 2 in the copy menu at the second base N = n + 2 (interim, after probes K1, K2 and K3)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_z.md](PREREG_rules_z.md)
(committed before any route-19k output was seen). Code: top_k.py, test_top_k.py (release v0.31.0).

**Scope.** Every INFEASIBLE below says only that the finite menu j(D) holds no rule of gain >= 2 at
that base, checked by an exact CP-SAT model over exact class clauses. It is never a statement
about the shifted Lonely Runner Conjecture.

## 1. Gate probe K1 (Dell publish gate, 2026-11-29 03:45 UTC, 427 s, 8 workers)

Seeds came from route 19j's gate cache (after J2). Report as printed by top_k.report:

- Sanity k97g1d9 (N = 97, gain 1, menu j(9)): **FOUND** in 1 iteration (3 s) and certified by the
  four exact global checks at R = 1/97 for n = 96 (sweep, endpoints, distinct speeds, stand-alone).
  The rule returned removes 8, 32 and 192, rephases 12, 16, 24, 48, 64, 96 and adds 3 and 9.
  **Correction (2026-11-29 05:40 UTC):** an earlier version of this file called this "not the one
  J1 returned" and read it as a sign that a gain-1 rule at N = 97 exists without the top trick. The
  first half is true, but the rule is exactly Poliakova's published 9 -> 8 rule (arXiv:2609.23952;
  rules_m.POLIAKOVA_9_8 in this repository), which by construction leaves the top speed alone. So
  it shows nothing new about N = 97: it only confirms that the pipeline re-finds her rule. It needs
  2N >= 192, so it cannot apply at any base in the open range.
- Sanity k80g1d9 (N = 80, gain 1): **FOUND** in 1 iteration (9 s) and certified at R = 1/80 for
  n = 79 (the n = 79 rule's family: removes 4, 16, 20, 40, 96, 120; adds 3, 5, 9, 15, 45).
- Targets, gain 2, D = 81, at N = 95, 94, 93, 92, 91, 90, 89, 88, 87, 86, 85, 83: **INFEASIBLE**
  (1 or 2 iterations each; 4 to 93 s, most under 15 s). By implication D = 27 and D = 9
  **INFEASIBLE** at the same 12 bases (36 tiers in all).
- k84g2d81 came back **UNKNOWN** after one 178-s turn; it is re-run in a later turn.
- No BUG lines. `SPEED iterations=17 solve_s=386 per_it=22.7`;
  `STATUS new_n=- -=91 FOUND=2 INFEASIBLE=36 UNKNOWN=1 elapsed=427`.

So after K1: 36 of 128 target tiers decided, all INFEASIBLE; 1 UNKNOWN; 91 pending.

## 1b. Gate probe K2 (Dell publish gate, 2026-11-29 04:48 UTC, 440 s, 8 workers)

- Targets, gain 2, D = 81, at the 16 bases N = 82, 79, 78, 77, 76, 75, 74, 73, 72, 71, 70, 69, 68,
  67, 66, 63: **INFEASIBLE** (1 to 3 iterations each; 6 to 77 s). By implication D = 27 and D = 9
  **INFEASIBLE** at the same 16 bases (48 tiers in all).
- k84g2d81 still UNKNOWN (its menu is the largest of the route: at N = 84 the copy factor is m = 7,
  so the copy adds 28, 56, 84, 112, 168 and the added speeds 7, 21, 63).
- `SPEED iterations=41 solve_s=771 per_it=18.8`; `STATUS new_n=- -=43 FOUND=2 INFEASIBLE=84
  UNKNOWN=1 elapsed=440`.

So after K2: 84 of 128 target tiers decided, all INFEASIBLE; 1 UNKNOWN; 43 pending.

## 1c. Gate probe K3 (Dell publish gate, reported 2026-11-29 06:03 UTC, 210 s, 8 workers)

K3 ran in one gate call together with route 19j's probe J4, with a budget of 225 s.

- Targets, gain 2, D = 81, at the last three bases N = 62, 61, 60: **INFEASIBLE** (k62g2d81 1
  iteration, 43 s; k61g2d81 1 iteration, 11 s; k60g2d81 2 iterations, 32 s). By implication D = 27
  and D = 9 **INFEASIBLE** there too. Ladder 81 is now INFEASIBLE at 31 of the 32 second bases
  (all but N = 84, still UNKNOWN).
- Targets, gain 2, D = 45 (the n = 79 rule's own ladder; not contained in the D = 81 menu, so run
  directly): **INFEASIBLE** at N = 95, 94, 93, 92, 91, 90, 89 (1 iteration each; 2 to 29 s).
  k88g2d45 came back **UNKNOWN** when the budget ended (34 s).
- No BUG lines; both sanity tiers still FOUND and certified. `SPEED iterations=53 solve_s=953
  per_it=18.0`; `STATUS new_n=- -=26 FOUND=2 INFEASIBLE=100 UNKNOWN=2 elapsed=210`.

So after K3: **100 of 128** target tiers decided, all INFEASIBLE; 2 UNKNOWN (k84g2d81, k88g2d45);
26 pending (D = 45 at the 24 bases N = 60..87 not yet run, and D = 27, 9 at N = 84). Gate probe
K4 (filed 2026-11-29 about 07:40 UTC) continues from the same cache.

## 2. Predictions graded so far (as written in PREREG_rules_z.md)

- **K-S1** (90%) both sanity tiers FOUND and certified: **yes** (both in K1).
- **K-R1** (40%) at least 32 of 128 targets decided by the end of K1: **yes** (36).
- **K-R2** (50%) all 128 decided by the end of the long run: pending (100 so far).
- **K-R3** (2%) a certified rule for a new n: pending (none so far).
- **K-R4** (60%, given a hit) the hit touches 2N: pending.

## 3. What this already says

At 31 of the 32 second bases (N = 60..63, 66..79, 82, 83, 85..95, for n = N - 2), the copy menu
with ladder 81, 27 or 9 holds no gain-2 rule, and ladder 45 holds none at the seven largest bases.
Gain 2 is harder for the solver than gain 1 (18 to 23 s per iteration against 16 s in route 19j
at the same stage), but most tiers still close in one iteration.
