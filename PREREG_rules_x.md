# Route 19i: bases whose top speed cannot be touched (pre-registration)

Written 2026-11-29 about 00:10 UTC, before any route-19i output was seen. MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name. Text CC BY 4.0, code Apache-2.0
(top_i.py, test_top_i.py).

## Why

Every exact fixed-base search so far (routes 19d to 19h) used bases N whose top speed 2N is
5-smooth or 7-smooth, so that the "top trick" (Callens's n = 63 cover, Zenodo 24051700; our n = 79
cover) is available: the top speed 2N is rephased by about delta = 1/(N+1) and the slack radius
128/(128(n+1)+1) closes what it leaves open. That restricts the targets to eleven bases (N = 60,
63, 64, 70, 72, 75, 80, 81, 84, 90, 96), and route 19g ([RESULTS_rules_v.md](RESULTS_rules_v.md))
has exhausted single divisor ladders at all of them.

Most open cases have no such base: n = 58, 60, 61, 64..68, 70, 72, 73, 75..78, 81, 82, 84..88,
90..94 (27 values) have N = n + 1 with a prime factor of 2N above 7. Poliakova's uniform rules
(arXiv:2609.23952) never touch the top speed, and her 9 -> 8 rule (largest touched speed L = 192)
covers at radius exactly delta at every N >= 96. Below N = 96 a uniform rule needs L <= 2N, and
our exact m = 2 uniform search below L = 192 (offsets in halves) was negative. Route 19i asks the
fixed-N version of that question at the 27 non-smooth bases: does the small fixed-N slack (rho =
r (N + 1), about 1 + 1/N) rescue a rule that leaves the top speed alone? Because such a rule does
not use the top speed, a hit at one N is a candidate at the neighbouring N as well.

## Menu and search

Exactly route 19g's menu g(D) and CEGAR loop (top_g.cegar_g and top_g.menu_g, unchanged):
touchable speeds the 5-smooth multiples of 4 up to 2N (the top speed is touchable only when it is
5-smooth, so at these bases it is a fixed, untouched runner), removed, untouched or rephased with
s0 in {0, 1/2}; added speeds the divisors of D up to 2N + 1 at s0 in {1/4, 3/4}; offsets in halves
of delta on [-2, 2]; the exact fixed-N closed-cover test top_o.fixed_check at the slack radius;
any FOUND rule counts only after the four exact global checks at R = 1/(n+1) (top_q.full_cert and
verify_cover via probe_t_lib.stand_alone). INFEASIBLE means only "no rule of gain >= 1 in menu
g(D) at that base"; it is never a statement about the conjecture.

Tiers (top_i.py, 82):

- Sanity i97d45: N = 97 (2N = 194 = 2 x 97, top not touchable), gain 1, D = 45. Poliakova's
  9 -> 8 rule lies in this menu (test_top_i.py checks it and checks that it passes fixed_check at
  N = 97), so the tier must come back FOUND, and the certified rule is for n = 96 (already known
  by Poliakova; it only tests the pipeline at a base without the top trick).
- Targets, gain 1, for D = 45, 81, 135 in that order: N = 95, 94, 93, 92, 91, 89, 88, 87, 86, 85,
  83, 82, 79, 78, 77, 76, 74, 73, 71, 69, 68, 67, 66, 65, 62, 61, 59 (n = N - 1; 81 tiers).

Fewest turns first. Implication as in routes 19g/19h: a directly decided INFEASIBLE at D' settles D
at the same base when the added set of D lies inside that of D' (135 covers 45); a certified FOUND
skips the other D at that base. No seeds from earlier routes (none ran at these bases).

Runs: gate probe I1 (Dell publish gate, 470 s, 8 workers, cap 180 s per turn, sanity 240 s,
cache %TEMP%/mv2-slr-i1) and a long run on the Dell (top_i.py main: cap 900 s per turn, 4 workers,
up to 18 h, Idle priority), seeded from the I1 cache if present.

## Predictions

- **I-S1** i97d45 comes back FOUND and certified by the end of probe I1. Probability 75%.
- **Sanity rule.** If i97d45 ever comes back INFEASIBLE, that is a bug: every route-19i
  INFEASIBLE is void until it is found.
- **I-R1** At least 20 of the 81 target tiers are decided (directly or by implication) by the end
  of probe I1. Probability 35%.
- **I-R2** All 81 target tiers are decided by the end of the long run. Probability 55%.
- **I-R3** Route 19i gives a certified rule for any new n. Probability 3%.
- **I-R4** If any target is FOUND, the same rule (unchanged) also passes fixed_check at N - 1 or
  N + 1. Probability 50%, conditional on a hit.

Results go to RESULTS_rules_x.md after probe I1 and again when the long run ends, each
prediction graded as written here.
