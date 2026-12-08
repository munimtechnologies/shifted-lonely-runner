# PREREG_rules_bm: route 33 (the all-speed base-2 staircase with layer cuts) and 33b (a second solver)

Written 2026-12-08 (about 10:15 UTC), after routes 29 and 31 were graded
([RESULTS_rules_bi.md](RESULTS_rules_bi.md), [RESULTS_rules_bk.md](RESULTS_rules_bk.md)) and
before lrule_v.py or cnf_v.py ran anywhere. Route 32 (PREREG_rules_bl.md) is still queued; none
of its results has been seen. Both files were written in a run with no shell and are
desk-checked only; the code they call is lrule.py v3 (f79a515), lrule_u.py (8b2aaae), lrule_t.py
and cnf_check.py (5a80dfa) exactly as committed, fetched in the job with sha256 recorded. Made
with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence:
Apache-2.0 (code), CC BY 4.0 (text).

## Why

Is Poliakova's 9 -> 8 rule (base 2, W = 192; arXiv:2609.23952) the smallest local rule when every
speed is allowed? A base-2 rule needing only the base 2..W gives shifted Lonely Runner
counterexamples for every n >= W/2 - 1, so a rule with W <= 118 would settle every open size in
58..94 at once, and any W <= 190 gives at least n = 94. Route 29 decided the all-speed menu only
up to W = 40 (no rule); 48 and above stayed UNKNOWN after 30 to 64 minutes each.

The odd-part lemma ([LEMMA_odd_part.md](LEMMA_odd_part.md)) turns a decided cap into constraints
for larger W: if no menu rule of gain >= 1 exists on the base 2..W0, then every menu rule on a base
2..W satisfies, for every odd d >= 3 with W <= d * W0,

    #(removed speeds divisible by d)  <=  #(added speeds divisible by d).

With W0 = 40 that is every odd d for every W <= 120. These cuts are sound if the lemma is right
and C2_L40 is right (one solver; route 33b re-checks it). Each new INFEASIBLE answer raises W0
(bootstrap, logged in bootstrap.json); for the tiers below it changes nothing, since all W <= 120.

## Route 33: job slr-lrule-v-v1 (CP-SAT, 2 workers, 225 minutes)

Menu exactly as route 29's C2: base 2, gain 1, alphas in quarters, betas in halves within [-2, 2],
helpers up to 8q, every speed at most W, covering-length cuts at linearization level 2. Added: one
layer cut per odd d from 3 to W/2.

| tier | W | layer cuts | minutes (share) | route 29 (same menu, no layer cuts) |
|---|---|---|---|---|
| V2_L48 | 48 | d = 3, 5, ..., 23 | 40 | UNKNOWN after 2277 s |
| V2_L56 | 56 | d = 3, ..., 27 | 30 | not run |
| V2_L64 | 64 | d = 3, ..., 31 | 40 | UNKNOWN after 1923 s |
| V2_L80 | 80 | d = 3, ..., 39 | 35 | not run |
| V2_L96 | 96 | d = 3, ..., 47 | 40 | UNKNOWN after 2884 s |
| V2_L118 | 118 | d = 3, ..., 59 | 45 | UNKNOWN after 3842 s |

Any rule is checked by lrule.py's exact local_check and the direct exact cover checks.
test_lrule_v runs after the search (it includes a check that Poliakova's rule satisfies every
layer cut at W = 192, with d = 3 included when the cap allows it).

## Route 33b: job slr-cnf-v-v1 (Glucose 4.1 via PySAT, 1 CPU)

The same encodings as plain CNF (cnf_check.py, unchanged; covering and layer cuts left out), in
this order: C2_L24 (budget 5 M conflicts), C2_L32 (10 M), C2_L40 (30 M), then route 31's four
base-4 3-smooth pieces at W = 324: T4w324_t256, t216, t288, t324 (30 M each). All expected
UNSAT.

## Predictions

- BM-1: fetch, setup and test_lrule_v pass. 65%.
- BM-2: V2_L48 is decided. 40%.
- BM-3: some tier from 64 up is decided. 15%.
- BM-4: some tier finds a rule. 2%. If so it passes local_check and every direct check (90%) and
  is a local rule below Poliakova's 192 with every speed allowed.
- BM-5: no tier ERRORs and the job stays under 1.5 GB. 85%.
- BM-6: C2_L24, C2_L32 and C2_L40 are all UNSAT within budget. 70%.
- BM-7: all four T4w324 pieces are UNSAT within budget (base 4, 3-smooth, W <= 324 confirmed by a
  second solver). 45%.
- BM-8: no Glucose answer is SAT. 98%. A SAT answer is decoded and checked exactly; a valid rule
  would mean CP-SAT was wrong.

## What follows

- V2 caps decided: report the staircase "no all-speed base-2 local rule with W <= X" with its
  conditions (lemma, C2_L40), then continue past 120 with the bootstrapped d = 3 cut, splitting by
  the top speed as in route 31.
- V2_L48 still UNKNOWN: the cuts are not enough; split W = 48 by the top speed (44, 46, 48) and by
  which powers of two are removed.
- BM-6 and BM-7 hold: the base-4 3-smooth staircase up to 324 and the all-speed base-2 cap 40
  rest on two solvers. With route 32 (W <= 380) this completes "Poliakova's doubled rule is the
  smallest 3-smooth local rule in base 4" for this menu, the planned write-up.
- A rule: exact tests, per-size certificates, Lean kernel checks, a second agent asked to break it,
  then a write-up crediting Poliakova's method.
