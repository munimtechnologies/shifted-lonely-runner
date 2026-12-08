# PREREG_rules_bn: route 34, a cut-free second solver for base 4 at W = 380

Written 2026-12-08 ~15:10 UTC, before route 34 ran and before routes 32, 33 and 33b had any
results (all three were still queued for memory). Written by AI agents working in MV2's name (MV2,
Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Question

Is Poliakova's 9 -> 8 rule doubled (base 4, L = 384; D. Poliakova, *More (shifted) runners, less
loneliness*, [arXiv:2609.23952](https://arxiv.org/abs/2609.23952)) the smallest Poliakova-type
local rule in base 4 with 3-smooth speeds, in our menu (alphas in quarters, betas in halves with
|beta| <= 2, helpers up to 8q, added speeds at most W, gain 1)?

Decided so far: no such rule with W <= 324 (route 31, CP-SAT, four pieces by top speed;
RESULTS_rules_bk.md). The last window is W 328..380. Route 32 (PREREG_rules_bl.md) asks CP-SAT
with layer cuts that rest on the odd-part lemma (LEMMA_odd_part.md) and on route 30's cap 216.
Route 34 asks the same question with Glucose 4.1 **without any cut**, so its answer does not depend
on the lemma or on route 30.

Facts used to split (tested in test_cnf_w.py): the 3-smooth multiples of 4 up to 380 are those up
to 216 plus 256, 288 and 324; no 3-smooth number lies in 325..380, so W = 380 adds only untouched
base helpers (multiples of 4 in 328..380) to the W = 324 question.

## Method

cnf_w.py writes lrule.encode (f79a515) with lrule_t's top split (5a80dfa) as plain CNF through
cnf_check.to_cnf (5a80dfa, unchanged; it leaves every cut out) and runs Glucose 4.1 (PySAT) with a
conflict budget. Files are fetched by commit and hashed (fetch_w.py, fetched.json). Job
slr-cnf-w-v1: 1 CPU, 1.5 GB, budget 2M conflicts for the sanity check and 15M for each other check.

## Predictions (graded in RESULTS_rules_bn.md)

- **BN-1** P4_assumed (W 384, the doubled rule assumed literal by literal) is SAT, and
  assumed_rule_eval is [true, null].
- **BN-2** T4w380_t216 is UNSAT.
- **BN-3** T4w380_t256 is UNSAT.
- **BN-4** T4w380_t288 is UNSAT.
- **BN-5** T4w380_t324 is UNSAT.
- **BN-6** T4w380_all (no split) is UNSAT.
- **BN-7** test_cnf_w passes (5 tests).

## How the answer will be read

- BN-1 fails: the encoding does not hold the rule the question is about; route 34 says nothing.
- BN-2..5 all hold (or BN-6 holds): with Glucose and no cuts, no 3-smooth base-4 rule in this menu
  has W <= 380. With route 31 (W <= 324, CP-SAT) and route 32 (W <= 380, CP-SAT with cuts), that
  makes the doubled rule the smallest in this menu by two solvers, one of them lemma-free.
- Any SAT answer with local_ok true: a 3-smooth base-4 rule with W <= 380 exists, i.e. CP-SAT
  (routes 31/32) was wrong. It would give E_n >= 1 for every n >= W/4 - 1 (between 81 and 94 for
  W in 328..380), so new sizes among the open 81, 84..94 are possible; it goes straight to exact
  certificates and Lean.
- BUDGET: undecided by this solver; route 32 stands alone and the piece is re-run with a larger
  budget or split further by removed powers of two.

## Limits

One menu only. A negative here says nothing about wider betas, other alpha grids, helpers beyond
8q, or rules that are not local in Poliakova's sense.
