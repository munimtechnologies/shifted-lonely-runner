# RESULTS_rules_bm: routes 33 and 33b graded (the all-speed base-2 staircase with layer cuts; Glucose re-checks)

Graded 2026-12-09 (about 04:15 UTC) against [PREREG_rules_bm.md](PREREG_rules_bm.md), which was
committed (5c07702, 8 Dec 09:57 UTC) before either job ran. Made with AI agents working in MV2's
name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0
(code).

Raw records: [runs/lrule-v-v1/](runs/lrule-v-v1/) (`summary_lrule.json`, `bootstrap.json`,
`route33_tiers.json`, `fetched.json`, `job_summary.json`) and [runs/cnf-v-v1/](runs/cnf-v-v1/)
(`cnf_check.json`, `job_summary.json`).

## The jobs

`slr-lrule-v-v1` (route 33) ran on the Dell in a sealed container, 2 CPUs, 1.5 GB limit, from
15:03:24 to 18:57:00 UTC on 8 Dec 2026 (peak memory 0.25 GB). Python 3.12, OR-Tools >= 9.10
(CP-SAT, 2 workers, 225 minutes shared by six tiers). `test_lrule_v` passed 12 tests after the
search. `slr-cnf-v-v1` (route 33b) ran on the Dell, 1 CPU, from 21:10:23 to 21:24:18 UTC the same
day (16 s of solving; the rest was pip). PySAT 1.9.dev26, Glucose 4.1. Both fetched lrule.py v3
(f79a515), lrule_u.py (8b2aaae), lrule_t.py and cnf_check.py (5a80dfa) with sha256 recorded. Every
step exited 0.

## Route 33: what came out

Menu exactly as route 29's C2: base 2, gain >= 1, alphas in quarters, betas in halves within
[-2, 2], helpers up to 8q, every speed allowed and at most W, covering-length cuts at linearization
level 2, plus one layer cut per odd d from 3 to W/2 (sound by the odd-part lemma while W <= 3 W0,
where W0 is the decided cap).

| tier | W | layer cuts (d) | cap used | CP-SAT | seconds | conflicts | route 29 (no layer cuts) |
|---|---|---|---|---|---|---|---|
| V2_L48 | 48 | 3, 5, ..., 23 (251 cuts) | 40 | **INFEASIBLE** | 61.0 | 367,782 | UNKNOWN after 2277 s |
| V2_L56 | 56 | 3, ..., 27 (293) | 48 | UNKNOWN | 2255.0 | 1,693,058 | not run |
| V2_L64 | 64 | 3, ..., 31 (335) | 48 | UNKNOWN | 2780.5 | 2,582,706 | UNKNOWN after 1923 s |
| V2_L80 | 80 | 3, ..., 39 (419) | 48 | UNKNOWN | 2920.0 | 2,849,724 | not run |
| V2_L96 | 96 | 3, ..., 47 (503) | 48 | UNKNOWN | 2550.3 | 2,514,201 | UNKNOWN after 2884 s |
| V2_L118 | 118 | 3, ..., 59 (619) | 48 | UNKNOWN | 2866.5 | 3,016,053 | UNKNOWN after 3842 s |

The bootstrap worked as written: after V2_L48 came back INFEASIBLE, `bootstrap.json` raised the
cap from 40 to 48, and the five later tiers used it (for them it changes nothing, since every
W <= 118 is already within 3 x 40). V2_L56 overran its 2112 s limit by 143 s, as CP-SAT does at
linearization level 2.

## Route 33b: what came out

Second solver (Glucose 4.1 on the same encodings written as plain CNF, every cut left out):

| check | base, speeds | W | top | expected | Glucose | seconds | conflicts |
|---|---|---|---|---|---|---|---|
| C2_L24 | 2, all | 24 | any | UNSAT | **UNSAT** | 0.1 | 3,797 |
| C2_L32 | 2, all | 32 | any | UNSAT | **UNSAT** | 0.2 | 8,623 |
| C2_L40 | 2, all | 40 | any | UNSAT | **UNSAT** | 0.5 | 13,910 |
| T4w324_t256 | 4, 3-smooth | 324 | = 256 | UNSAT | **UNSAT** | 2.4 | 50,934 |
| T4w324_t216 | 4, 3-smooth | 324 | <= 216 | UNSAT | **UNSAT** | 3.4 | 69,813 |
| T4w324_t288 | 4, 3-smooth | 324 | = 288 | UNSAT | **UNSAT** | 3.5 | 70,615 |
| T4w324_t324 | 4, 3-smooth | 324 | = 324 | UNSAT | **UNSAT** | 3.6 | 70,307 |

No answer was SAT, so nothing had to be decoded.

## Grades

| | prediction | p | outcome |
|---|---|---|---|
| BM-1 | fetch, setup and test_lrule_v pass | 65% | **held** (12 tests OK) |
| BM-2 | V2_L48 decided | 40% | **held** (INFEASIBLE in 61 s) |
| BM-3 | some tier from 64 up decided | 15% | did not happen (all UNKNOWN) |
| BM-4 | some tier finds a rule | 2% | did not happen |
| BM-5 | no ERROR, under 1.5 GB | 85% | **held** (0.25 GB) |
| BM-6 | C2_L24, C2_L32, C2_L40 all UNSAT within budget | 70% | **held** (under 14,000 of 5-30 M conflicts each) |
| BM-7 | all four T4w324 pieces UNSAT within budget | 45% | **held** (under 71,000 of 30 M conflicts each) |
| BM-8 | no Glucose answer is SAT | 98% | **held** |

## What it means

1. **Every speed, base 2: no local rule with W <= 48 in this menu.** The cap rises from 40 (route
   29, CP-SAT alone) to 48. The new step rests on CP-SAT plus the layer cuts, so on the odd-part
   lemma and on the cap 40; the cap 40 itself now rests on two solvers (CP-SAT in route 29, Glucose
   here). A cut-free second solver for W = 48 is route 35's first check
   ([PREREG_rules_bo.md](PREREG_rules_bo.md)).
2. **The layer cuts are what decided W = 48**: without them route 29 gave up after 2277 s and
   3.6 M conflicts; with them CP-SAT needed 61 s and 368 K conflicts. They were not enough for
   56 and above within 35-48 minutes each. A rule with W <= 118 would settle every open size at
   once, and W <= 190 would give at least n = 94; the staircase is at 48.
3. **Base 4, 3-smooth speeds, W <= 324: now by two solvers.** Route 31's CP-SAT INFEASIBLE on the
   four top pieces is matched by Glucose UNSAT on each, in 2.4 to 3.6 s. With routes 32 and 34
   this completes the base-4 staircase ([RESULTS_rules_bn.md](RESULTS_rules_bn.md)).

No new size of the shifted Lonely Runner Conjecture came from these routes.

## Limits

- One menu (alphas in quarters, betas in halves up to 2, helpers up to 8q, gain >= 1); a negative
  says nothing about other shift grids, wider betas, or counterexamples that are not local rules.
- V2_L48 is one solver with cuts that rest on a hand-proved lemma; the Glucose re-check of W = 48
  without cuts is queued, not done.
- Glucose and CP-SAT solve the same encoding (lrule.encode, f79a515); they are two solvers, not
  two encodings. The encoding is unit-tested and reproduces the known rules, but it was written by
  AI agents and no human expert has read it.
- The work was carried out with AI agents working in MV2's name.
