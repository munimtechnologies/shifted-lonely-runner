# Route 19k results: gain 2 in the copy menu at the second base N = n + 2 (final: 128 of 128 INFEASIBLE)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_z.md](PREREG_rules_z.md)
(committed before any route-19k output was seen). Code: top_k.py, test_top_k.py (release v0.31.0).
Long-run files: [runs/k1/](runs/k1/) (report.txt, progress.log, done.txt).

**Scope.** Every INFEASIBLE below says only that the finite menu j(D) holds no rule of gain >= 2 at
that base, checked by an exact CP-SAT model over exact class clauses. It is never a statement
about the shifted Lonely Runner Conjecture.

**Final result (2026-11-29 09:22 UTC).** At each of the 32 second bases N = n + 2 for the open
sizes n (N = 60..63, 66..79, 82..95 with N - 2 open), none of the four copy menus (ladders 81, 45,
27, 9) holds a fixed-base rule of gain 2: **128 of 128 menus INFEASIBLE**, while both sanity
tiers re-found and certified the known rules for n = 96 (Poliakova) and n = 79 (ours).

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
26 pending.

## 1d. Gate probe K4 (Dell publish gate, reported 2026-11-29 07:43 UTC, 211 s, 8 workers)

K4 ran in one gate call after route 19l's probe L2, with a budget of 225 s.

- Targets, gain 2, D = 45: **INFEASIBLE** at N = 87, 86, 85 (1 iteration each; 22, 13 and 9 s).
- k84g2d45 came back **UNKNOWN** (3 iterations, 165 s); k84g2d81 and k88g2d45 still UNKNOWN.
- No BUG lines; both sanity tiers still FOUND and certified. `SPEED iterations=59 solve_s=1154
  per_it=19.6`; `STATUS new_n=- -=22 FOUND=2 INFEASIBLE=103 UNKNOWN=3 elapsed=211`.

## 1e. Long run K1 (Dell, scheduled task MV2-slr-k1, 4 workers, idle priority)

Started 2026-11-29 08:46:47 UTC from a copy of the gate cache (108 tiers) and route 19j's state;
ended 09:22:11 UTC with every tier decided (`runs/k1/progress.log`, `runs/k1/report.txt`).

- D = 45 at the 20 remaining bases N = 83, 82, 79..66, 63..60: **INFEASIBLE**, each in 1
  iteration (2 to 777 s; k63g2d45 was the slowest at 777 s).
- D = 27 at N = 84: **INFEASIBLE** (11 s); D = 9 at N = 84 **INFEASIBLE** by implication.
- The three UNKNOWN tiers of the gate probes, on their second turn with the 900-s cap:
  k84g2d81 **INFEASIBLE** (280 s), k88g2d45 **INFEASIBLE** (321 s), k84g2d45 **INFEASIBLE** (27 s).
- Final report: `SPEED iterations=83 solve_s=3141 per_it=37.8`;
  `STATUS new_n=- FOUND=2 INFEASIBLE=128 all decided`.

## 2. Predictions graded (as written in PREREG_rules_z.md)

- **K-S1** (90%) both sanity tiers FOUND and certified: **yes** (both in K1, unchanged to the end).
- **K-R1** (40%) at least 32 of 128 targets decided by the end of K1: **yes** (36).
- **K-R2** (50%) all 128 decided by the end of the long run: **yes** (128 of 128, 35 minutes of
  long run after four gate probes).
- **K-R3** (2%) a certified rule for a new n: **no**.
- **K-R4** (60%, given a hit) the hit touches 2N: **not applicable** (no hit).

## 3. What this says

The n = 79 rule's two-copy shape (route 19j, gain 1 at N = n + 1) also fails at the second base:
at every one of the 32 bases N = n + 2 for the open n, no copy menu with ladder 81, 45, 27 or 9
holds a gain-2 rule. Route 19j closed the same copy menus at gain 1 at the 27 first bases
N = n + 1 whose top speed 2N is not 7-smooth; the other 8 first bases (N = 60, 63, 70, 72, 75, 81,
84, 90) were searched with single ladders in route 19g, and the 7-copy menus at the multiples of 7
are route 19l (still running). Route 19m adds runners in thirds (modulus 6).
This is a statement about these finite menus only; it says nothing about whether the open sizes
58..62, 64..78, 80..94 are counterexamples.
