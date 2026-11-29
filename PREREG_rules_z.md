# Route 19k: gain 2 in the odd-scaled copy menu, base N = n + 2 (pre-registration)

Written 2026-11-29 about 03:50 UTC, before any route-19k output was seen. MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name. Text CC BY 4.0, code Apache-2.0
(top_k.py, test_top_k.py).

## Why

Routes 19g, 19i and 19j searched every open case n in 58..62, 64..78, 80..94 at its natural base
N = n + 1 with gain-1 rules. All decided target menus so far are INFEASIBLE
([RESULTS_rules_v.md](RESULTS_rules_v.md), [RESULTS_rules_x.md](RESULTS_rules_x.md),
[RESULTS_rules_y.md](RESULTS_rules_y.md)). A gain-g rule at base N gives n = N - g, so a second,
arithmetically different base exists for every open case: N = n + 2 with gain 2. The copy menu
depends on m = N without its factors 2 and 3, so the second base brings a different scaled copy:
for example n = 86 has m = 29 at N = 87 but m = 11 at N = 88; n = 76 has m = 77 at N = 77 but
m = 13 at N = 78; n = 70 has m = 71 at N = 71 but m = 1 at N = 72.

Gain 2 has only been searched at N = 64, 80 and 96 (routes 19g and 19h, divisor-ladder menus):
no FOUND, several UNKNOWN for the large ladders. No gain-2 rule is known at any base, so this
route has no positive control at gain 2; the sanity tiers test the unchanged pipeline at gain 1.

## Menu and search

Menu j(D) of route 19j (top_j.menu_j), unchanged: touchable speeds are the 5-smooth multiples of 4
up to 2N plus the m-copy C(N) and the top speed 2N, rephased with s0 in {0, 1/2}; added speeds are
the divisors of D and m times the divisors of D, up to 2N + 1, with s0 in {1/4, 3/4}; offsets in
halves of delta on [-2, 2]. Search: top_j.cegar_j with g = 2 (exact class clauses, feasibility
CP-SAT model asking for gain >= 2, exact fixed-N closed-cover test top_o.fixed_check at the slack
radius for n = N - 2), and for any FOUND rule the four exact global checks at R = 1/(n + 1)
(top_i.certify with g = 2). INFEASIBLE means only "no rule of gain >= 2 in menu j(D) at this base".

Tiers (top_k.py, 130):

- Sanity k97g1d9 (N = 97, gain 1, Poliakova's 9 -> 8 rule) and k80g1d9 (N = 80, gain 1, the n = 79
  rule). Both must be FOUND.
- Targets, gain 2, D = 81, 45, 27, 9 in that order, at the 32 bases N = n + 2 for every open n
  except N = 64, 80, 96 (already searched at gain 2): N = 95..82, 79..66, 63..60.

A directly decided INFEASIBLE settles another D at the same base when its added set contains the
other's. Seeds: class ids from route 19j's state at the same N (gate cache mv2-slr-j1).

Runs: gate probe K1 (Dell publish gate, 470 s, 8 workers, cap 180 s per turn, sanity 120 s,
cache %TEMP%/mv2-slr-k1), then a long run (top_k.py main: cap 900 s per turn, 4 workers, up to
18 h, lowest priority) seeded from the K1 cache.

## Predictions

- **K-S1** Both sanity tiers FOUND and certified (in K1 or the long run). 90%.
- **Sanity rule.** If either sanity tier comes back INFEASIBLE, that is a bug: every route-19k
  INFEASIBLE is void until it is found.
- **K-R1** At least 32 of the 128 target tiers decided by the end of K1. 40%.
- **K-R2** All 128 target tiers decided by the end of the long run. 50%.
- **K-R3** Route 19k gives a certified rule for any new n. 2%.
- **K-R4** If any target is FOUND, the rule touches the top speed 2N. 60%, conditional on a hit.

Results go to RESULTS_rules_z.md after probe K1 and again when the long run ends, each prediction
graded as written here.
