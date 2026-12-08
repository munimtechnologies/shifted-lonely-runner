# PREREG_rules_bk: route 31, base 4 split by the top speed, and a second solver

Written 2026-12-08 (about 01:50 UTC), before lrule_t.py or cnf_check.py ran anywhere. Both were
written in a run with no shell and are desk-checked only; the solver code they call is lrule.py
v3 exactly as committed in f79a515 (fetched in the job, sha256 recorded). Made with AI agents
working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0
(code), CC BY 4.0 (text).

## Why

Route 30 (RESULTS_rules_bj.md): CP-SAT decided that no 3-smooth local rule in base 4 has
W <= 216, and left W <= 288 and W <= 324 undecided. A base-4 rule with W <= 324 would give
shifted Lonely Runner counterexamples for every n >= W/4 - 1 <= 80, so new sizes 81 and 84..94
at least (Poliakova, arXiv:2609.23952, Prop. 4). The 3-smooth multiples of 4 between 216 and the
doubled Poliakova rule's 384 are exactly 256, 288 and 324, so a capped tier splits exactly into
four pieces by its largest touched speed (top): top <= 216, top = 256, 288, 324. In each piece
the whole base 4..W is present and every untouched runner still helps; only the touched speeds
are limited. Forcing the top fixes the hardest part of the search, so the pieces may decide where
the capped tier did not.

## Tiers (job slr-lrule-t-v1, CP-SAT, 2 workers, 170 minutes)

Menu as in route 30: base 4, alphas in quarters, betas in halves within [-2, 2], helpers up to
8q, gain 1, touched and added speeds 3-smooth, added speeds at most W.

| tier | W | top | minutes |
|---|---|---|---|
| T4h_W384_t384 | 384 | forced 384, hinted with Poliakova's rule doubled (sanity) | 4 |
| T4w288_t216 / t256 / t288 | 288 | <= 216 / = 256 / = 288 | 12 each |
| T4w324_t216 / t256 / t288 / t324 | 324 | <= 216 / = 256 / = 288 / = 324 | 30 each |

Time a tier does not use passes on. Any rule is checked by lrule.py's exact local_check and the
direct exact cover checks for every N from W/4 to 97.

## Second solver (cnf_check.py, after the search)

The same encodings as plain CNF (sequential-counter cardinality), solved by Glucose 4.1 through
PySAT with a conflict budget: P2_assumed (Poliakova's rule assumed: must be SAT), B2_t162 (base 2,
W 192, top <= 162: route 27's CP-SAT optimum says UNSAT; budget 5 M conflicts) and S4_L216
(budget 20 M conflicts).

## Predictions

- BK-1: fetch, setup and the tests pass (test_lrule_t, test_lrule). 75%.
- BK-2: the sanity tier has hint_ok true and finds a rule with top 384. 80%.
- BK-3: T4w288_t216 is decided. 55%.
- BK-4: all three T4w288 pieces are decided (W <= 288 settled). 30%.
- BK-5: all four T4w324 pieces are decided (W <= 324 settled). 15%.
- BK-6: some piece finds a rule. 5%. If so, it passes local_check and every direct check (90%)
  and gives new sizes.
- BK-7: no tier ERRORs and the job stays under 1.5 GB. 85%.
- BK-8: P2_assumed is SAT and its decoded rule passes local_check. 85%.
- BK-9: B2_t162 is UNSAT within its budget. 60%.
- BK-10: S4_L216 is UNSAT within its budget (an independent confirmation of route 30's decided
  cap). 45%. If Glucose instead returns SAT, the decoded rule is checked exactly; a valid rule
  would mean CP-SAT was wrong (1%).

## What follows

- A rule: exact test, per-size certificates, Lean kernel checks on Inspiron, a second agent asked
  to break it, then a write-up crediting Poliakova's method.
- W <= 324 settled negative (and confirmed by the second solver): "with 3-smooth speeds, base 4
  gives nothing below the doubled rule's W = 384 except possibly 325..380" - then W in 325..380
  (n >= 81..94) is the last base-4 window, and a short write-up of the decided staircase is due.
- Pieces UNKNOWN: split further by the second-largest touched speed, or by which of the top's
  helpers (top/4, top/2, 3top/4) is used.
