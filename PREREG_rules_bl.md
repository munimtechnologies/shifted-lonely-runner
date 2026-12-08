# PREREG_rules_bl: route 32, the last base-4 window (W <= 380) with layer cuts

Written 2026-12-08 (after 03:33 UTC, when route 29 had just started), before lrule_u.py ran
anywhere and before any result of route 31 (job slr-lrule-t-v1, still queued) or route 29
(slr-lrule-c-v2, running) was seen.
lrule_u.py and its tests were written in a run with no shell and are desk-checked only; the
solver code they call is lrule.py v3 exactly as committed in f79a515 (fetched in the job, sha256
recorded). Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has
checked it. Licence: Apache-2.0 (code), CC BY 4.0 (text).

## Why

The open base-4 question for 3-smooth speeds is one sentence: is Poliakova's rule doubled
(W = 384) the smallest local rule? A base-4 rule on the base 4..W gives shifted Lonely Runner
counterexamples for every n >= W/4 - 1 (Poliakova, arXiv:2609.23952, Prop. 4), so any rule with
W <= 380 gives at least the new size n = 94, and a smaller W gives more of 81, 84..94.

Route 30 decided W <= 216 (no rule; CP-SAT). Route 31 (queued) splits W = 288 and 324 by the top
speed without any new constraint. This route adds one, from LEMMA_odd_part.md: the speeds of a
rule that are multiples of an odd d, divided by d, again form a local rule (on the base
4..W/d). Because nothing of gain 1 exists up to 216, in every rule with W <= 648

    #(removed speeds divisible by d) <= #(added speeds divisible by d),   d = 3, 9, 27, 81.

So the whole gain has to come from the powers of two. These layer cuts go into the model as
linear constraints. They are sound only if the lemma is right and route 30's decided cap is
right (one solver so far; route 31 re-checks it with Glucose). Every negative of this route
inherits both conditions and will be reported with them.

The local criterion only gets easier as W grows, and between 324 and 384 there is no new
3-smooth multiple of 4, so W = 380 with the four possible tops (<= 216, 256, 288, 324) is the
whole remaining question.

## Tiers (job slr-lrule-u-v1, CP-SAT, 2 workers, 150 minutes)

Menu as in routes 30 and 31: base 4, alphas in quarters, betas in halves within [-2, 2], helpers
up to 8q, gain 1, touched and added speeds 3-smooth, added speeds at most W.

| tier | W | top | layer cuts | minutes |
|---|---|---|---|---|
| U4h_W384_t384 | 384 | forced 384, hinted with Poliakova's rule doubled (sanity) | 3, 9, 27, 81 | 3 |
| U4w380_t256 | 380 | = 256 | 3, 9, 27, 81 | 32 |
| N4w380_t256 | 380 | = 256 | none (twin) | 14 |
| U4w380_t216 | 380 | <= 216 | 3, 9, 27, 81 | 32 |
| U4w380_t288 | 380 | = 288 | 3, 9, 27, 81 | 32 |
| U4w380_t324 | 380 | = 324 | 3, 9, 27, 81 | 32 |

Time a tier does not use passes on. Any rule is checked by lrule.py's exact local_check and the
direct exact cover checks for every N from W/4 to 97.

Before the search the job writes lemma_check.json: an exact check (Fractions, every duty) that
Poliakova's rule at scales 1 (base 2), 2 (base 4), 5 (base 2) and 10 (base 4) is local and that
each of its d-parts (d from 3, 5, 9, 15, 27) is local on its own base.

## Predictions

- BL-1: fetch, setup and the tests pass (test_lrule_u). 70%.
- BL-2: lemma_check.json has no error and every part is local in all four cases. 90%. If a part
  fails, the lemma or its code is wrong and no layer-cut result of this route counts.
- BL-3: the sanity tier has hint_ok true (the doubled rule satisfies the layer cuts) and finds a
  rule with top 384. 80%.
- BL-4: U4w380_t256 is decided. 45%.
- BL-5: the cuts help on the twin: U4w380_t256 is decided and N4w380_t256 is not, or both are
  decided and U needs fewer conflicts. 35%.
- BL-6: U4w380_t216 is decided. 40%.
- BL-7: all four U4w380 pieces are decided (the base-4 3-smooth question settled). 12%.
- BL-8: some piece finds a rule. 3%. If so it passes local_check and every direct check (90%)
  and gives new sizes.
- BL-9: no tier ERRORs and the job stays under 1.5 GB. 85%.

## What follows

- A rule: exact test, per-size certificates, Lean kernel checks on Inspiron, a second agent
  asked to break it, then a write-up crediting Poliakova's method.
- All four pieces INFEASIBLE: "in this menu, base 4 has no 3-smooth local rule below Poliakova's
  rule doubled", conditional on the lemma and on route 30's cap. Then a second solver on the
  pieces, and a write-up of the decided staircase together with the lemma.
- Pieces UNKNOWN: by the lemma a rule must remove a power of two; split each piece by which of
  4, 8, ..., 256 are removed.
- Next use of the lemma: layer cuts for the all-speed staircase in base 2 (route 29), one decided
  cap bootstrapping the next.
