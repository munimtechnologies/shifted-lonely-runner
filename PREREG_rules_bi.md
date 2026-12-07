# PREREG_rules_bi: route 29, local rules with covering-length cuts

Written 2026-12-07 (about 03:00 UTC), before lrule.py v3 was run anywhere. v3 was written in a
run with no shell and is desk-checked only; its unit tests run first in the job. Made with AI
agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence:
Apache-2.0 (code), CC BY 4.0 (text).

## Why

Route 27 (RESULTS_rules_bh.md) asks for the smallest Poliakova-type local rule when every speed
is allowed. Its encoding now builds in about a second even at the speed cap 190, but CP-SAT with
2 workers decided no cap at all, not even 48 (UNKNOWN after 198 s). A local rule with largest
touched speed L gives counterexamples for every n >= L/2 - 1 (Poliakova, arXiv:2609.23952,
Proposition 4), so even an exact "no rule below cap X" in a broad menu is a statement about the
method that nobody has made for all speeds (the published negatives, issue 110 of the
solved-conjectures tracker, fix the prime set of the speeds to {2,3}, {2,3,5} or {2,3,7}).

## What changes (lrule.py v3)

For every touched base speed q, duty class and piece P of [-1, 1] (the four quarters
[-1,-1/2], [-1/2,0], [0,1/2], [1/2,1] and the whole interval), the model gets

    sum over helper states i of ceil(S |I_i cap P|) x_i  +  S |P| kept_q  >=  S |P|,  S = 10^6.

If the chosen helper intervals cover [-1, 1] they cover P, so their overlaps with P add up to at
least |P|; rounding the coefficients up keeps the constraint true for every rule the clauses
allow. The cuts therefore remove no rule (the tests check this on Poliakova's rule, its base-4
double, and by comparing decided answers with and without cuts at caps 12, 16 and 20). They give
the solver's linear relaxation the interval geometry. CP-SAT runs with linearization_level 2 and
8 workers; time a tier does not use passes to later tiers.

Menu (same as route 27's B2): base 2, gain 1, alphas in quarters, betas in halves within
[-2, 2], helpers of q up to 8q, every removed, rephased, added or helping speed at most the cap.

## Job slr-lrule-c-v1 (Blade, 8 CPUs, 3 GB, --only A192s3c C2, 185 minutes)

| tier | cap | minutes (share) |
|---|---|---|
| A192s3c (3-smooth, hinted with Poliakova, minimise L) | 192 | 4 |
| C2_L16, L24, L32, L40 | 16, 24, 32, 40 | 3, 4, 6, 10 |
| C2_L48, L64 | 48, 64 | 20, 30 |
| C2_L96, L118 | 96, 118 | 45, 60 |

## Predictions

- BI-1: the unit tests (34, including the cut soundness tests) pass in the job. 75%.
- BI-2: A192s3c has hint_ok true and returns L = 192. 80%.
- BI-3: C2_L16 is decided INFEASIBLE. 85%.
- BI-4: every cap up to 32 is decided (INFEASIBLE). 60%.
- BI-5: C2_L48 is decided. 35%.
- BI-6: some cap of 64 or more is decided. 15%.
- BI-7: some C2 tier finds a rule. 3%. If it does, the rule passes local_check and every
  direct check (90%), and it is a new local rule below Poliakova's 192.
- BI-8: no decided tier is OPTIMAL (all decided ones are INFEASIBLE). 95%.
- BI-9: peak memory below 3 GB and no tier ends in ERROR. 85%.

## What follows

- Exact negatives up to some cap X: "no gain-1 local rule of this menu with every speed at most
  X". Report the staircase, then push X with the same cuts (more time, or split by the smallest
  touched speed).
- Still UNKNOWN at 16-32: the geometry is not the bottleneck; next is splitting the problem by
  the smallest touched speed q0 (its k = 1 duty needs helpers that are multiples of q0/4 above
  q0, rephased, or odd speeds o with q0 dividing 4 gcd(o, q0)), one sub-problem per q0.
- A rule below 192: exact test file, per-size certificates, Lean on Inspiron, a second agent
  asked to break it, then a write-up crediting Poliakova's method.
