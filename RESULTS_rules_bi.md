# RESULTS_rules_bi: route 29 graded (every speed, base 2, covering-length cuts)

Graded 2026-12-08 (about 10:00 UTC) against [PREREG_rules_bi.md](PREREG_rules_bi.md), which was
committed before the job ran. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no
human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

Raw records: [runs/lrule-c-v2/](runs/lrule-c-v2/) (`summary_lrule.json`, `rule_A192s3c.json`,
`job_summary.json`).

## The job, and one change from the plan

The pre-registration named job `slr-lrule-c-v1` on the Blade with 8 CP-SAT workers. That job
waited in the Blade's queue, so it was re-filed as `slr-lrule-c-v2` with **2 workers** and a
1.5 GB limit, with no machine pinned. The tiers, menu, cuts and the 185-minute budget are
unchanged. It ran on the Dell from 03:33:09 to 06:46:14 UTC on 8 Dec 2026 (peak memory
0.25 GB), Python 3.12.15, OR-Tools 9.15.6755, lrule.py v3 from commit f79a515.

## What came out

Menu: base 2, gain 1, alphas in quarters, betas in halves within [-2, 2], helpers of q up to 8q,
**every** removed, rephased, added or helping speed at most the cap W. Covering-length cuts are on, at
linearization level 2.

| tier | W | status | seconds | conflicts |
|---|---|---|---|---|
| A192s3c (3-smooth sanity, hinted) | 192 | rule, L = 192, bound 192 | 10.5 | 101,860 |
| C2_L16 | 16 | INFEASIBLE | 0.2 | 3,254 |
| C2_L24 | 24 | INFEASIBLE | 1.3 | 17,351 |
| C2_L32 | 32 | INFEASIBLE | 7.1 | 74,070 |
| C2_L40 | 40 | INFEASIBLE | 85.8 | 800,253 |
| C2_L48 | 48 | UNKNOWN | 2277.0 | 3,615,038 |
| C2_L64 | 64 | UNKNOWN | 1923.3 | 7,306,916 |
| C2_L96 | 96 | UNKNOWN | 2884.4 | 9,155,454 |
| C2_L118 | 118 | UNKNOWN | 3841.7 | 13,734,338 |

C2_L48 used 2277 s against a time limit of 1411 s (CP-SAT overran its limit at this
linearization level). The later tiers got correspondingly less time.

## Grades

| | prediction | p | outcome |
|---|---|---|---|
| BI-1 | the 34 unit tests pass | 75% | **held** |
| BI-2 | A192s3c hint_ok and L = 192 | 80% | **held** |
| BI-3 | C2_L16 INFEASIBLE | 85% | **held** |
| BI-4 | every cap up to 32 decided | 60% | **held** (and 40 too) |
| BI-5 | C2_L48 decided | 35% | failed (UNKNOWN) |
| BI-6 | some cap >= 64 decided | 15% | failed |
| BI-7 | some C2 tier finds a rule | 3% | did not happen |
| BI-8 | every decided C2 tier is INFEASIBLE | 95% | **held** |
| BI-9 | under 3 GB, no ERROR | 85% | **held** (0.25 GB) |

## What it means

- **With every speed allowed, no gain-1 local rule of this menu needs only the base 2..W for
  W <= 40** (CP-SAT, one solver). This is the first decided cap of the all-speed staircase. It is
  far below Poliakova's W = 192, and it says nothing about W = 48 and above.
- Route 27 (no cuts) started its staircase at 48 and decided nothing, so this run does not show
  whether the covering-length cuts are what decided 16..40.
- Through the odd-part lemma ([LEMMA_odd_part.md](LEMMA_odd_part.md), Corollary 3) a decided
  cap W0 gives sound layer cuts, #(removed speeds divisible by d) <= #(added speeds divisible by
  d), for every odd d >= 3 on any base up to d * W0. With W0 = 40 that is every odd d for every
  W <= 120. Route 33 ([PREREG_rules_bm.md](PREREG_rules_bm.md)) re-runs the staircase 48..118
  with those cuts, and route 33b re-solves C2_L24..L40 with a second solver.

No new size of the shifted Lonely Runner Conjecture came from this route.

## Limits

- One menu, one solver, desk-checked encoding with unit tests; a negative here is not a statement
  about rules outside the menu or about counterexamples that are not local rules.
- The work was carried out with AI agents working in MV2's name; no human expert has checked it.
