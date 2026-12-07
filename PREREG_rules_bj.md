# PREREG_rules_bj: route 30, 3-smooth local rules in base 4 and base 6

Written 2026-12-07 (about 09:00 UTC), before lrule_s.py was run anywhere. lrule_s.py and its
tests were written in a run with no shell and are desk-checked only; the solver code they call is
lrule.py v3 exactly as committed in f79a515 (fetched in the job, sha256 recorded). Made with AI
agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence:
Apache-2.0 (code), CC BY 4.0 (text).

## Why

Poliakova (arXiv:2609.23952, Proposition 4): a local rule of gain g on the base b, 2b, ..., W
gives shifted Lonely Runner counterexamples for every n >= W/b - g. Her 9 -> 8 rule has b = 2 and
W = 192 (n >= 95). Scaling every speed by m keeps a rule local on the base 2m, ..., 192m, so it
again gives n >= 95; a different rule in base 4 or 6 could do better, because those bases allow
added speeds that base 2 does not (in base-2 units: half-speeds, and speeds that are even but not
multiples of 4, or of 6).

What is known for 3-smooth speeds (every touched, added and helping speed of the form 2^a 3^c):
- base 2: decided, L = 192 is optimal in our menu (RESULTS_rules_bh.md, 7.7 s);
- base 3: route 11's 5-smooth menu A58 was INFEASIBLE at the cap it was asked at (RESULTS_rules_e.md),
  so its 3-smooth part is too at that cap; base 3 is not in this route;
- base 4: NOT decided. Hinted with the doubled rule, CP-SAT returned L = 384 with a lower bound of
  only 12 after 367 s (RESULTS_rules_bh_m.md);
- base 6: not tried with 3-smooth speeds; route 11c's 5-smooth base-6 search left every cube
  above 36 undecided (RESULTS_rules_e.md).

The 3-smooth base-4 menu is small (19 touchable speeds, 11 addable speeds, about 110 thousand
clause literals at cap 384), so it is the cheapest open question of the local-rule routes.

## Thresholds

A capped tier only allows speeds up to its cap, so any rule it finds has W <= cap:

| tier | base | cap | any rule gives counterexamples for |
|---|---|---|---|
| S4_L216 | 4 | 216 | every n >= 53: all of 58..94 |
| S4_L288 | 4 | 288 | every n >= 71 |
| S4_L324 | 4 | 324 | every n >= 80 (the largest 3-smooth multiple of 4 below 384) |
| S6_L324 | 6 | 324 | every n >= 53: all of 58..94 |
| S6_L432 | 6 | 432 | every n >= 71 |
| S6_L486 | 6 | 486 | every n >= 80 (the largest 3-smooth multiple of 6 below 576) |

## Menu and tiers (job slr-lrule-s-v1, CP-SAT, 2 workers, 200 minutes)

Every removed, rephased, added or helping speed is 3-smooth and at most the cap; alphas in 1/D,
betas in halves within [-2, 2], helpers of q up to 8q; gain 1. Time is shared in proportion to
the minutes below; time a tier does not use passes on; a family stops at its first verified rule.

| tier | base | D | cap | minutes | note |
|---|---|---|---|---|---|
| A576s3b6 | 6 | 12 | 576 | 6 | sanity: hinted with Poliakova's rule tripled, minimise L |
| S4_L216, L288, L324 | 4 | 4 | 216, 288, 324 | 10, 20, 35 | feasibility |
| S4e_L324 | 4 | 8 | 324 | 25 | alphas in eighths |
| S4c_L324 | 4 | 4 | 324 | 25 | covering-length cuts, linearization level 2 |
| S6_L324, L432, L486 | 6 | 12 | 324, 432, 486 | 10, 20, 35 | feasibility |

Every rule found is checked by lrule.py's exact local_check (every duty k, Fractions), its
smallest valid W, and a direct exact closed-cover check of the actual configuration for every N
from W/b to 97.

## Predictions

- BJ-1: fetch_lrule.py succeeds and both test files pass in the job. 75%.
- BJ-2: A576s3b6 has hint_ok true and returns L = 576. 75%. It is proved OPTIMAL within its share: 25%.
- BJ-3: S4_L216 is decided (INFEASIBLE or a rule). 50%.
- BJ-4: S4_L324 is decided. 25%.
- BJ-5: some S6 tier is decided. 35%.
- BJ-6: some route-30 tier finds a rule. 6%. If it does, the rule passes local_check and every
  direct check (90%), and it gives new sizes in 58..94.
- BJ-7: a rule that settles all of 58..94 (from S4_L216 or S6_L324). 2%.
- BJ-8: S4c_L324 and S4_L324 end differently (one decided, the other not). 20%.
- BJ-9: no tier ends in ERROR or TOO_BIG and the job stays under 1.5 GB. 85%.

## What follows

- A rule: commit it with an exact test, per-size certificates from config(rule, N, base), Lean
  kernel checks on Inspiron, a second agent asked to break it, then a write-up crediting
  Poliakova's method (and aadrianvv's suggestion of other bases, issue 110).
- INFEASIBLE at S4_L324 (and S6_L486): with 3-smooth speeds the doubled and tripled rules are
  optimal in these menus, as in base 2; then the 5-smooth menus (route 11c) are next, with the
  cuts if route 29 shows they help.
- UNKNOWN: report the decided caps; split by the largest touched speed or the smallest touched
  speed and retry with more workers.
