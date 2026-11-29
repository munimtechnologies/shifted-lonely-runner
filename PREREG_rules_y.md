# Route 19j: the odd-scaled copy menu (pre-registration)

Written 2026-11-29 about 03:00 UTC, before any route-19j output was seen. MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name. Text CC BY 4.0, code Apache-2.0
(top_j.py, test_top_j.py).

## Why

Route 19i ([RESULTS_rules_x.md](RESULTS_rules_x.md)) ended with all 81 target menus INFEASIBLE at
the 27 open cases whose base N = n + 1 has a top speed 2N that is not 7-smooth. In that menu every
touchable speed was 5-smooth, so the top speed and everything built on it stayed fixed.

The two known rules that use the top speed (Callens's n = 63 cover, Zenodo 24051700, and our
n = 79 cover, cover_n079.json) share a structure we had not used as a menu. Write N = m 2^a 3^b
with m prime to 6. The n = 79 rule (N = 80, m = 5) touches

- the 1-copy 4, 8, 12, 16, 24, 32, 48, 96 (3-smooth) and adds 3, 9;
- the m-copy 20, 40, 60, 80, 120, 160 = 5 x (4, 8, 12, 16, 24, 32) and adds 5, 15, 45 = 5 x (1, 3, 9);

and its top speed 160 is the largest element of the m-copy. At N = 64 (m = 1) the two copies
coincide, and both n = 63 rules touch the chain 16, 32, 64, 128 ending in the top speed. This
matches Poliakova's construction (arXiv:2609.23952), whose local rules act on copies of the base
scaled by odd numbers, except that here the scaled copy is cut off at 2N and the cut-off is what
the slack radius pays for.

At the 27 route-19i bases, m always has a prime factor >= 7 (for example N = 88 = 8 x 11,
m = 11; N = 78 = 6 x 13, m = 13; N = 89, m = 89), and no menu so far contained the m-copy.

## Menu j(D) and search

At base N with m = N without its factors 2 and 3 (top_j.m_of):

- touchable: route 19i's touchable speeds (5-smooth multiples of 4 up to 2N) plus the m-copy
  C(N) = {m 2^a 3^b <= 2N : a >= 2} together with the top speed 2N (top_j.copy_touch); removed,
  untouched or rephased with s0 in {0, 1/2};
- added: the divisors of D and m times the divisors of D, up to 2N + 1 (top_j.added_j), with
  s0 in {1/4, 3/4};
- offsets in halves of delta on [-2, 2].

Examples (tested in test_top_j.py): N = 88 adds the touchable speeds 44, 88, 132, 176 and, for
D = 9, the added speeds 11, 33, 99; N = 78 adds 52, 104, 156 and 13, 39, 117; N = 95 adds only the
top speed 190 and the added speed 95. At N = 80, menu j(9) equals route 19g's menu g(45).

Everything else is route 19g's exact machinery, unchanged: class clauses (top_g.class_clauses_g),
the CEGAR loop with the feasibility CP-SAT model (top_j.cegar_j is top_g.cegar_g with menu j in
place of menu g), the exact fixed-N closed-cover test top_o.fixed_check at the slack radius
128/(128(n+1)+1), and for any FOUND rule the four exact global checks at R = 1/(n+1)
(top_i.certify). INFEASIBLE means only "no rule of gain >= 1 in menu j(D) at that base".

Tiers (top_j.py, 110):

- Sanity j97d9: N = 97 (m = 97), holds Poliakova's 9 -> 8 rule (n = 96, known). Must be FOUND.
- Sanity j80d9: N = 80 (m = 5), equals menu g(45), holds the n = 79 rule. Must be FOUND.
- Targets, gain 1, D = 81, 45, 27, 9 in that order, at the 27 bases of route 19i:
  N = 95, 94, 93, 92, 91, 89, 88, 87, 86, 85, 83, 82, 79, 78, 77, 76, 74, 73, 71, 69, 68, 67, 66,
  65, 62, 61, 59 (n = N - 1).

A directly decided INFEASIBLE settles another D at the same base when its added set contains
the other's (81 settles 27 and 9; 45 settles 9). Seeds: class ids from route 19i's final state at
the same base (they stay valid, since menu j contains menu 19i's touchable set).

Consistency check: route 19i's INFEASIBLE results mean that any rule found at a target base must
touch a speed of C(N) outside route 19i's touchable set or add a multiple of m. A certified rule
that uses neither is still reported as FOUND, with a BUG line, because it would show that some
route-19i result was wrong.

Runs: gate probe J1 (Dell publish gate, 470 s, 8 workers, cap 180 s per turn, sanity 240 s,
cache %TEMP%/mv2-slr-j1, seeds from %TEMP%/mv2-slr-i1) and a long run on the Dell (top_j.py
main: cap 900 s per turn, 4 workers, up to 18 h, Idle priority), seeded from the J1 cache if
present and from route 19i's final state.

## Predictions

- **J-S1** Both sanity tiers come back FOUND and certified (in J1 or in the long run). 85%.
- **Sanity rule.** If either sanity tier comes back INFEASIBLE, that is a bug: every route-19j
  INFEASIBLE is void until it is found.
- **J-R1** At least 27 of the 108 target tiers are decided by the end of probe J1. 40%.
- **J-R2** All 108 target tiers are decided by the end of the long run. 55%.
- **J-R3** Route 19j gives a certified rule for any new n. 4%.
- **J-R4** If any target is FOUND, the rule touches the top speed 2N. 70%, conditional on a hit.

Results go to RESULTS_rules_y.md after probe J1 and again when the long run ends, each prediction
graded as written here.
