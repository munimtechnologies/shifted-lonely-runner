# Route 19l pre-registration: the 7-copy menu at the open bases divisible by 7

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this work. Text CC BY 4.0. Written and committed on 2026-11-29 (about 05:50 UTC)
before any route-19l solver output exists. Code: top_l.py, test_top_l.py.

**Scope.** Every INFEASIBLE this route reports says only that the finite menu l(D) holds no
fixed-base rule of the stated gain at that base. It is never a statement about the shifted Lonely
Runner Conjecture. A FOUND rule is only reported as a new case after the four exact global checks
(sweep, endpoints, distinct speeds, stand-alone) pass for n = N - g at R = 1/(n + 1).

## 1. Why this menu

The n = 79 rule (base N = 80) is two copies of one pattern: the 1-copy (touched 4, 8, 12, 16, 24,
32, 48, 96; added 3, 9) and the 5-copy (touched 5 times 4, 8, 12, 16, 24, 32; added 5, 15, 45).
Route 19j added the m-copy at bases where m (N with its factors 2 and 3 removed) is a prime part
of N larger than 5, and route 19i's 5-smooth menus already hold every 5-copy. The one small odd
factor not yet tried as a copy factor at gain 1 is 7:

- at N = 63, 70, 84 (2N 7-smooth), route 19g searched 7-smooth touchables but only with added
  speeds dividing one D, so 27 or 81 next to 7, 21, 63, and the 7 x 45 ladder (35, 105) next to
  45, were never offered together (D = 9 here equals route 19g's g(63), which it found
  INFEASIBLE; 7 x 27 = 189 and larger never fit below 2N + 1);
- at N = 77, 91, route 19j used m = 77 and 91, whose copies hold only the top speed, so the
  7-copy speeds 28, 56, 84, 112 and the added 7, 21, 63 were never offered;
- at gain 2, route 19k used m = 35, 77, 91 at N = 70, 77, 91, so the 7-copy is missing there too.
  (At N = 63 and 84 route 19k already had m = 7; those gain-2 bases are left out.)

## 2. Menu l(D) at base N (top_l.menu_l)

- touchable: the 7-smooth multiples of 4 up to 2N (top_o.pools_o(N, P7)) plus the top speed 2N;
  s0 in {0, 1/2} as routes 19g-19k;
- added: the divisors of D and 7 times the divisors of D, up to 2N + 1; s0 in {1/4, 3/4};
- offsets: halves of delta on [-2, 2]; exact class clauses, CEGAR loop, exact fixed-N test and the
  four global checks are those of routes 19g-19k (top_g.class_clauses_g, top_p.solve_feas,
  top_o.fixed_check, top_i.certify), unchanged.

## 3. Tiers (34)

- Sanity l80d45 (N = 80, gain 1, D = 45): holds the n = 79 rule (test_top_l checks it lies in the
  menu and passes the exact fixed-N test). Sanity l97d9 (N = 97, gain 1, D = 9): holds
  Poliakova's 9 -> 8 rule (n = 96, arXiv:2609.23952).
- Targets, gain 1, at N = 91, 84, 77, 70, 63 (n = 90, 83, 76, 69, 62) and gain 2 at N = 91, 77, 70
  (n = 89, 75, 68), each for D = 81, 45, 27, 9 (32 target tiers). A decided INFEASIBLE tier settles
  every tier at the same base and gain whose added set it contains (so D = 81 settles 27 and 9).

## 4. Predictions (graded in RESULTS_rules_aa.md)

- **L-S1** (85%): both sanity tiers FOUND and certified. If either is INFEASIBLE, every
  route-19l INFEASIBLE is void.
- **L-R1** (45%): at least 10 of the 32 targets decided by the end of gate probe L1.
- **L-R2** (55%): all 32 decided by the end of gate probe L4 (or a long run, if one is started).
- **L-R3** (3%): a certified rule for a new n (one of 62, 68, 69, 75, 76, 83, 89, 90).
- **L-R4** (70%, given a hit): the hit removes or rephases a speed divisible by 7, or adds one.

## 5. What a result would mean

A hit would be a new case of the shifted Lonely Runner counterexample family in the open range
58..94 (known: 5..57, 63, 79, and 95 up). A full negative closes the last small copy factor for
the two-copy pattern of the n = 79 rule at gain 1 and 2, and goes into the planned combined
negative write-up together with routes 19g, 19i, 19j and 19k.
