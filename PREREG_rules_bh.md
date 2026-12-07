# PREREG_rules_bh: route 27 as a staircase, and route 28 (local rules in base 3 and base 4)

Written 2026-12-06 (morning, UTC), before lrule.py (v1 or v2) was run anywhere. Both versions
were written in runs with no shell and are desk-checked only. Made with AI agents working in MV2's
name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0
(text).

## What happened to PREREG_rules_bg (route 27)

Its compete job slr-lrule-v1 never started. It asked for 3 GB; it was queued on 5 Dec at
15:01 UTC and on 6 Dec it was still waiting, because none of MV2's three job machines had that
much memory free. Nothing was run, so BG-1..BG-9 are not graded. This file replaces the job, keeps route 27's question and menu, and
adds route 28. The v1 tiers C190g2, E190b4 and D190a12 are not in this job (G2 replaces C190g2).

## Route 27, unchanged question

Poliakova (arXiv:2609.23952, Proposition 4): a uniform rule of gain g that needs only the base
2, 4, ..., W gives shifted Lonely Runner counterexamples for every n >= W/2 - g. Her rule has
W = 192, hence n >= 95. Is there a local rule with W < 192 when every speed is allowed? W <= 118
would settle all 32 open sizes in 58..94.

Change of method: instead of one model at Lmax 190 that minimises L, a staircase of feasibility
problems at speed caps 48, 64, 96, 118, 150, 190. At cap Lmax every speed that is removed,
rephased, added or used as a helper is at most Lmax, so INFEASIBLE at Lmax is an exact negative
for that cap inside the menu, and a run that cannot decide 190 still returns the smaller ones.

## Route 28, new: other base steps

The base runners need not be the even speeds. For a base step b the base is b, 2b, ..., bN at
shift 0 with delta = 1/(N + 1), a closed delta-cover by Dirichlet's theorem applied to b t. A
rule removes or rephases multiples of b and adds speeds that are not multiples of b. The whole
criterion carries over with "even" replaced by "multiple of b":

- the responsible runner of t is the smallest base speed q with ||q t|| <= delta, and with
  t = (k + delta z)/q it is responsible only for its duties, the k with gcd(k, q/b) = 1;
- a runner of speed w and shift alpha + beta delta sits at (w k/q + alpha) + delta (w z/q + beta)
  and helps where w k/q + alpha is an integer and |w z/q + beta| <= 1;
- if for every touched q and duty k the helpers present at base b..W cover z in [-1, 1], the
  rule's N - g runners are a closed delta-cover for every N >= W/b, so E_n >= g for every
  n >= W/b - g.

In units of the base step the added speeds are fractions with denominator b. Base 2 (every rule
published or searched so far, as far as we found) allows half-integers only. Base 3 allows
thirds and base 4 quarters. Doubling every speed of a base-2 rule gives a base-4 rule, so base 4
contains base 2: Poliakova's rule doubled ({16, 64, 384} out, {6, 18} in) is a base-4 rule with
W = 384, and lrule.py's tests check that by the exact criterion and directly at N = 96.

Thresholds: base 3 settles 58..94 at W <= 177 and reaches n = 94 at W <= 285; base 4 at
W <= 236 and W <= 380.

## Menu and tiers (CP-SAT, 2 workers)

alpha in (1/D)Z, beta in half-integers within [-2, 2], helpers of q only up to ratio*q, added
speeds up to Lmax. Every rule found is re-checked exactly (every duty k, every runner,
Fractions; then the smallest valid base W) and the actual configuration is checked directly as
a closed cover, in exact arithmetic, for every N from W/b to 96 + g.

Job slr-lrule-v2 (--only A192s3 B2 G2):

| family | base | gain | D | ratio | speed caps Lmax |
|---|---|---|---|---|---|
| A192s3 | 2 | 1 | 4 | 8 | 192, 3-smooth, hinted with Poliakova's rule, minimise L (sanity) |
| B2 | 2 | 1 | 4 | 8 | 48, 64, 96, 118, 150, 190 |
| G2 | 2 | 2 | 4 | 8 | 120, 192 |

Job slr-lrule-m-v1 (--only A384s3b4 B4 B3 B3n B4e):

| family | base | gain | D | ratio | speed caps Lmax |
|---|---|---|---|---|---|
| A384s3b4 | 4 | 1 | 4 | 8 | 384, 3-smooth, hinted with the doubled rule, minimise L (sanity) |
| B4 | 4 | 1 | 4 | 8 | 236, 380 |
| B3 | 3 | 1 | 6 | 8 | 177, 285 |
| B3n | 3 | 1 | 9 | 4 | 177, 285 |
| B4e | 4 | 1 | 8 | 4 | 236, 380 |

A family stops at its first verified rule. An encoding above 6 million clause literals is not
built (status TOO_BIG).

## Predictions

Job slr-lrule-v2:
- BH-1: test_lrule passes in the job (exit 0). 75%.
- BH-2: A192s3 has hint_ok true and returns L = 192. 85%.
- BH-3: B2 is INFEASIBLE at all of 48, 64, 96 and 118 (no base-2 local rule of this menu
  settles 58..94). 60%.
- BH-4: B2 at 190 is decided (INFEASIBLE or a rule) within its time. 45%.
- BH-5: B2 finds a rule with W <= 190. 4%.
- BH-6: G2 finds a gain-2 rule with W <= 192. 2%.

Job slr-lrule-m-v1:
- BH-7: A384s3b4 has hint_ok true and returns L = 384. 80%.
- BH-8: B4 at 236 is decided within its time. 50%.
- BH-9: some family finds a rule with W/b < 96, i.e. at least one new size. 6%.
- BH-10: some rule settles all of 58..94. 1%.
- BH-11: every rule found passes local_check and every direct check. 90% if any.
- BH-12: no tier is TOO_BIG and neither job is killed for memory (cap 1.5 GB). 60%.

## What follows

- A rule with W/b < 96: commit it with an exact test, generate per-size certificates from
  config(rule, N, base), Lean-check them on Inspiron, ask a second agent to break it, then
  write it up as a uniform construction (credit: Poliakova's method).
- All INFEASIBLE: the first exact negatives with every speed allowed, in bases 2, 3 and 4: in
  these menus 192 is the smallest base a local rule can use, so 58..94 needs per-size
  constructions or a different kind of rule (wider menus: larger helpers, finer betas, base 6).
- UNKNOWN at the large caps: report the decided caps; shrink the encoding or split the cap.
