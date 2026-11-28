# Route 19g: divisor-ladder menus (pre-registration)

Written 2026-11-28 about 19:45 UTC, before any route-19g output was seen. MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name. Text CC BY 4.0, code Apache-2.0.

## Why

Routes 19d and 19e ([PREREG_rules_r.md](PREREG_rules_r.md), [PREREG_rules_t.md](PREREG_rules_t.md))
found the n = 79 cover ([RESULTS_n079.md](RESULTS_n079.md)) but then stalled: every CP-SAT call
took 150-430 s at the gate, and on a separate machine the long-run driver (long_run.py) spent
three full hours on three single solver calls (N = 63, 70, 84; 252-290 classes) with no answer.
Route 19f ([PREREG_rules_u.md](PREREG_rules_u.md)) swaps the solver. Route 19g instead shrinks the
menu, using a pattern that every known gain-1 rule on the even base 2, 4, ..., 2N shares:

| rule | added odd speeds | their shift | rephased s0 |
|---|---|---|---|
| Poliakova's 9 -> 8 rule ([arXiv:2609.23952](https://arxiv.org/abs/2609.23952)) | 3, 9 (divisors of 9) | 1/4 | 0, 1/2 |
| small n = 63 rule (top_q.SIMPLE_63) | 3, 9 (divisors of 9) | 3/4 | 0, 1/2 |
| Callens's n = 63 rule ([Zenodo 24051700](https://zenodo.org/records/24051700)) | 1, 3, 9, 27, 81 (divisors of 81) | 3/4 | 0, 1/2 |
| n = 79 rule (cover_n079.json) | 3, 5, 9, 15, 45 (divisors of 45) | 1/4 | 0, 1/2 |

(shifts are s0 + beta delta, delta = 1/(N+1).) The added speeds always divide one odd number D and
all sit at 1/4 or 3/4; rephased base speeds always have s0 in {0, 1/2}. This fits Poliakova's
construction, whose local rules act on copies of the base scaled by odd numbers.

## Menu and search

Menu g(D) at base N with smoothness P: touchable speeds as in routes 19d/19e (P-smooth multiples
of 4 and the top speed 2N), each removed, untouched or rephased with s0 in {0, 1/2} and beta in
halves on [-2, 2]; added speeds the divisors of D up to 2N + 1, at s0 in {1/4, 3/4} and beta in
halves on [-2, 2]. g(D) is a subset of route 19d's menu q, so FOUND here is FOUND there and
INFEASIBLE here says only "no rule in g(D)" (a negative for that finite menu, never a statement
about the conjecture). The search is unchanged otherwise: top_p's feasibility CP-SAT, the exact
fixed-N closed-cover test top_o.fixed_check at the slack radius 128/(128(n+1)+1), and any FOUND
rule counts only after four exact global checks (top_q.full_cert and verify_cover at
R = 1/(n+1)). If the added set of g(D) is contained in that of g(D') at the same N, g, P, an
INFEASIBLE for D' implies INFEASIBLE for D; a certified FOUND at some (N, g) skips the other D.

Tiers (top_g.py): sanity g80d45 (N = 80, g = 1, P5, D = 45; the n = 79 rule lies in it, tested in
test_top_g.py). Targets, for D in 45, 81, 135, 9, 27, 75, 63, 105, 15 (that order):
gain 1 at N = 72, 60, 75, 81, 90 (5-smooth; n = 71, 59, 74, 80, 89), gain 2 at N = 80, 64, 96
(5-smooth; n = 78, 62, 94), gain 1 at N = 63, 70, 84 (7-smooth; n = 62, 69, 83). 100 tiers.
Fewest turns first. Seeds: classes routes 19d/19e collected at the same N and g (gate caches
mv2-slr-r1, mv2-slr-t1) and classes other route-19g tiers at the same N and g collected.

Runs: gate probes G1, G2 (470 s each, cap 100 s per turn, sanity 150 s, cache %TEMP%/mv2-slr-g1),
and, if a machine is free, a long run (top_g.py main: cap 900 s per turn, 4 workers, up to 18 h,
lowest CPU priority).

## Predictions

- **G-S1** g80d45 comes back FOUND (and certified) by the end of probe G2. Probability 80%.
- **Sanity rule.** If g80d45 ever comes back INFEASIBLE, that is a bug: every route-19g
  INFEASIBLE is void until it is found.
- **G-M (the method question)** Mean CP-SAT time per CEGAR iteration over all route-19g turns
  (the SPEED line) is below 60 s by the end of probe G2, against 150-430 s in routes 19d/19e.
  Probability 65%.
- **G-R1** Over probes G1, G2 and the long run, at least 10 target tiers are decided directly
  (FOUND or INFEASIBLE by the solver, not by implication). Probability 50%.
- **G-R2** Route 19g gives a certified rule for any new n. Probability 8%.

Results go to RESULTS_rules_v.md after probe G2 and again when the long run ends, with each
prediction graded as written here.
