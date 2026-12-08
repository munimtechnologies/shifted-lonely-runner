# RESULTS_rules_bk: route 31 graded (base 4 split by the top speed; a second solver)

Graded 2026-12-08 (about 10:00 UTC) against [PREREG_rules_bk.md](PREREG_rules_bk.md), which was
committed (5ebda1a) before the job ran. Made with AI agents working in MV2's name (MV2, Munim,
Inc.); no human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

Raw records: [runs/lrule-t-v1/](runs/lrule-t-v1/) (`summary_lrule.json`, `cnf_check.json`,
`rule_T4h_W384_t384.json`, `route31_tiers.json`, `fetched.json`, `job_summary.json`).

## The job

`slr-lrule-t-v1` ran on the Dell in a sealed container, 2 CPUs, 1.5 GB limit, from 07:27:32 to
09:00:41 UTC on 8 Dec 2026 (peak memory 0.13 GB). Python 3.12, OR-Tools 9.15.6755, PySAT
1.9.dev26 (Glucose 4.1). lrule.py v3 was fetched from commit f79a515 with its sha256 recorded.
Every step exited 0.

## What came out

Menu (as in route 30): base 4, alphas in quarters, betas in halves within [-2, 2], helpers up to
8q, gain 1, touched and added speeds 3-smooth, added speeds at most W. "top" is the largest
touched base speed.

| tier | W | top | CP-SAT | seconds | conflicts |
|---|---|---|---|---|---|
| T4h_W384_t384 (sanity, hinted) | 384 | = 384 | rule found (Poliakova's rule doubled) | 0.1 | 0 |
| T4w288_t216 | 288 | <= 216 | INFEASIBLE | 598.8 | 5,322,576 |
| T4w288_t256 | 288 | = 256 | INFEASIBLE | 124.8 | 1,227,349 |
| T4w288_t288 | 288 | = 288 | INFEASIBLE | 769.7 | 4,903,731 |
| T4w324_t216 | 324 | <= 216 | INFEASIBLE | 517.0 | 4,282,384 |
| T4w324_t256 | 324 | = 256 | INFEASIBLE | 153.4 | 1,327,873 |
| T4w324_t288 | 324 | = 288 | INFEASIBLE | 1158.2 | 4,541,081 |
| T4w324_t324 | 324 | = 324 | INFEASIBLE | 1290.9 | 6,815,948 |

The sanity rule passed lrule.py's exact local_check (W = 384, gain 1) and the direct exact cover
checks at N = 96 and 97 (n = 95, 96). It gives no new size, as expected.

Second solver (Glucose 4.1 on the same encodings written as plain CNF):

| check | expected | Glucose | seconds | conflicts |
|---|---|---|---|---|
| P2_assumed (base 2, W 192, Poliakova's rule assumed) | SAT | SAT, decoded rule passes local_check | 0.0 | 0 |
| B2_t162 (base 2, 3-smooth, W 192, top <= 162) | UNSAT | UNSAT | 1.5 | 35,798 |
| S4_L216 (base 4, 3-smooth, W 216) | UNSAT | UNSAT | 4.8 | 74,484 |

## Grades

| | prediction | p | outcome |
|---|---|---|---|
| BK-1 | fetch, setup and tests pass | 75% | **held** (test_lrule_t and test_lrule OK) |
| BK-2 | sanity tier hint_ok and a rule with top 384 | 80% | **held** (hint_ok (True, None)) |
| BK-3 | T4w288_t216 decided | 55% | **held** |
| BK-4 | all three T4w288 pieces decided | 30% | **held** |
| BK-5 | all four T4w324 pieces decided | 15% | **held** |
| BK-6 | some piece finds a rule | 5% | did not happen (no rule) |
| BK-7 | no ERROR, under 1.5 GB | 85% | **held** (0.13 GB) |
| BK-8 | P2_assumed SAT, decoded rule local | 85% | **held** |
| BK-9 | B2_t162 UNSAT within budget | 60% | **held** (35,798 of 5,000,000 conflicts) |
| BK-10 | S4_L216 UNSAT within budget | 45% | **held** (74,484 of 20,000,000 conflicts) |

## What it means

1. **Base 4, 3-smooth speeds: no local rule with W <= 324 in this menu** (CP-SAT, one solver).
   The four W = 324 pieces cover every possible top (the 3-smooth multiples of 4 above 216 and
   at most 324 are 256, 288 and 324). A rule needing only the base 4..W with W < 324 is also a
   rule on the base 4..324, so every W <= 324 is settled. The W = 288 pieces are implied by the
   W = 324 ones and agree with them.
2. **The W <= 216 case is now confirmed by a second, independent solver** (route 30's CP-SAT
   INFEASIBLE; Glucose UNSAT here).
3. **Base 2, 3-smooth speeds: Poliakova's L = 192 is the smallest, by two solvers.** Route 27's
   CP-SAT run proved L = 192 optimal; Glucose now finds no rule with top <= 162 even with the
   whole base 2..192 present. The 3-smooth even speeds between 162 and 192 are none, so every
   3-smooth base-2 rule of this menu touches 192, and none needs only a base 2..W with W < 192.
   This is not new: it agrees with aadrianvv's earlier SAT negative for the prime set {2, 3} in
   base 2 (no rule with L <= 190; issue 110 of the solved-conjectures tracker). It is an
   independent re-check in our own encoding.
4. What is left in base 4 with 3-smooth speeds is W = 328..380 (n >= 81..94), the window
   between 324 and the doubled rule's 384. Route 32 ([PREREG_rules_bl.md](PREREG_rules_bl.md),
   queued) asks exactly that, with layer cuts from the odd-part lemma
   ([LEMMA_odd_part.md](LEMMA_odd_part.md)). Route 33b ([PREREG_rules_bm.md](PREREG_rules_bm.md))
   re-solves the four W = 324 pieces with Glucose.

No new size of the shifted Lonely Runner Conjecture came from this route.

## Limits

- A negative here is about one menu (alphas in quarters, betas in halves up to 2, helpers up to
  8q, 3-smooth speeds), not about every possible rule, and not about counterexamples that are not
  local rules.
- The base-4 W <= 324 pieces rest on one solver (CP-SAT); the encoding code is unit-tested and
  reproduces the known rules, but it was written by AI agents and no human expert has read it.
- The work was carried out with AI agents working in MV2's name.
