# Route 19k results: gain 2 in the copy menu at the second base N = n + 2 (interim, after probe K1)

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
  The rule the solver returned this time is not the one J1 returned: it removes only 8, 32 and 192,
  rephases 12, 16, 24, 48, 64, 96, adds 3 and 9, and leaves the top speed 194 and the speed 4 alone.
  n = 96 is already covered by Poliakova (arXiv:2609.23952), so this is no new case; it does show
  that at N = 97 a gain-1 rule exists without the top trick, inside the 5-smooth part of the menu.
- Sanity k80g1d9 (N = 80, gain 1): **FOUND** in 1 iteration (9 s) and certified at R = 1/80 for
  n = 79 (the n = 79 rule's family: removes 4, 16, 20, 40, 96, 120; adds 3, 5, 9, 15, 45).
- Targets, gain 2, D = 81, at N = 95, 94, 93, 92, 91, 90, 89, 88, 87, 86, 85, 83: **INFEASIBLE**
  (1 or 2 iterations each; 4 to 93 s, most under 15 s). By implication D = 27 and D = 9
  **INFEASIBLE** at the same 12 bases (36 tiers in all).
- k84g2d81 came back **UNKNOWN** after one 178-s turn; it is re-run in a later turn.
- Not yet run: D = 81 at N = 82, 79..66, 63..60 (19 bases), D = 45 at all 32 bases, and the D = 27
  and D = 9 tiers those settle (91 tiers).
- No BUG lines. `SPEED iterations=17 solve_s=386 per_it=22.7`;
  `STATUS new_n=- -=91 FOUND=2 INFEASIBLE=36 UNKNOWN=1 elapsed=427`.

So after K1: 36 of 128 target tiers decided, all INFEASIBLE; 1 UNKNOWN; 91 pending. Gate probe K2
(filed 2026-11-29 about 04:40 UTC) continues from the same cache, and a Dell long run (cap 900 s
per turn) is requested for the rest.

## 2. Predictions graded so far (as written in PREREG_rules_z.md)

- **K-S1** (90%) both sanity tiers FOUND and certified: **yes** (both in K1).
- **K-R1** (40%) at least 32 of 128 targets decided by the end of K1: **yes** (36).
- **K-R2** (50%) all 128 decided by the end of the long run: pending.
- **K-R3** (2%) a certified rule for a new n: pending (none so far).
- **K-R4** (60%, given a hit) the hit touches 2N: pending.

## 3. What this already says

At the twelve largest second bases (N = 83 and 85..95, for n = 81 and 83..93), the copy menu with
ladder 81, 27 or 9 holds no gain-2 rule. Gain 2 is harder than gain 1 for the solver (22.7 s per
iteration against 13.4 s in route 19j), but most tiers still close in one iteration.
