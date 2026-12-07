# RESULTS_rules_bh: route 27 (base 2, every speed) graded. Every speed cap undecided

Graded 2026-12-07 against PREREG_rules_bh.md (BH-1..BH-6, job slr-lrule-v2). BH-7..BH-12 belong
to job slr-lrule-m-v1 (bases 3 and 4), which was still running when this was written; they will
be graded in a later file. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human
expert has checked it. Licence: CC BY 4.0 (text).

Run graded: sealed job slr-lrule-v2 on MV2's Blade, 6 Dec 2026 13:58-16:57 UTC, lrule.py v2,
OR-Tools 9.15.6755, Python 3.12, 2 CP-SAT workers, 170 minutes, peak memory 0.23 GB.
Records: runs/lrule-v2/.

## Result in one paragraph

The sanity tier did what it should: on the 3-smooth menu, hinted with Poliakova's rule, CP-SAT
proved in 7.7 s that the smallest largest-touched speed is L = 192 (OPTIMAL, bound 192), and the
rule it returned passed the exact local check and the direct exact cover check at N = 96 and 97
(n = 95, 96). With every speed allowed, the new encoding builds quickly (the cap-190 model has
619,202 clause literals, built in 1.3 s; our earlier all-speed encoding of route 11 needed about
2.85 million), but
the solver decided **none** of the eight feasibility problems. Even the smallest cap, 48, was
UNKNOWN after 198 s. So route 27 has, so far, no new negative and no rule.

## Tiers

| tier | speed cap | gain | status | solver time (s) | clause literals |
|---|---|---|---|---|---|
| A192s3 (3-smooth, hinted, minimise L) | 192 | 1 | OPTIMAL, L = 192 | 7.7 | 71,576 |
| B2_L48 | 48 | 1 | UNKNOWN | 198.1 | 138,632 |
| B2_L64 | 64 | 1 | UNKNOWN | 297.1 | 196,454 |
| B2_L96 | 96 | 1 | UNKNOWN | 594.2 | 304,580 |
| B2_L118 | 118 | 1 | UNKNOWN | 1188.4 | 370,678 |
| B2_L150 | 150 | 1 | UNKNOWN | 1386.4 | 483,590 |
| B2_L190 | 190 | 1 | UNKNOWN | 2970.9 | 619,202 |
| G2_L120 | 120 | 2 | UNKNOWN | 792.3 | 386,746 |
| G2_L192 | 192 | 2 | UNKNOWN | 1980.6 | 628,810 |

The rule returned by A192s3 is Poliakova's except for the beta of runner 16 (it chose -3/2 where
she has -1); both versions pass the exact checks.

## Grades

| | prediction | grade |
|---|---|---|
| BH-1 | test_lrule passes in the job (75%) | HELD (24 tests, exit 0) |
| BH-2 | A192s3 has hint_ok true and returns L = 192 (85%) | HELD |
| BH-3 | B2 INFEASIBLE at all of 48, 64, 96, 118 (60%) | FAILED (all UNKNOWN) |
| BH-4 | B2 at 190 decided within its time (45%) | FAILED (UNKNOWN) |
| BH-5 | B2 finds a rule with W <= 190 (4%) | did not happen |
| BH-6 | G2 finds a gain-2 rule with W <= 192 (2%) | did not happen |

Two held, two failed, two low-probability events did not happen.

## What it means

- The size of the encoding is no longer the obstacle; the solver's proof search is. A plain
  clause model of "these intervals cover [-1, 1]" gives CP-SAT's linear relaxation almost
  nothing to work with, and an infeasibility proof then has to be found clause by clause.
- Next (route 29, PREREG_rules_bi.md): the same menu with covering-length cuts. If intervals
  cover a piece of [-1, 1], their overlaps with it add up to at least its length. These
  constraints are implied by the clauses (rounded up, so they remove no rule), but they put the
  geometry into the linear relaxation. The staircase also starts lower (cap 16) so that the
  first exact negatives come out even if 48 stays hard.

## Limits

UNKNOWN is not a result about local rules; it only says this solver, with 2 workers and these
time limits, did not decide. The menu (alphas in quarters, betas in halves within [-2, 2],
helpers up to 8q, every speed up to the cap) is ours; a negative in it would not exclude rules
outside it. All code was written by AI agents working in MV2's name and no human expert has
checked it.
