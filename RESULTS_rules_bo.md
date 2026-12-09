# RESULTS_rules_bo: route 35 graded (base 6 below the tripled rule; every-speed base 2 up to 56)

Graded 2026-12-09 (about 19:30 UTC) against [PREREG_rules_bo.md](PREREG_rules_bo.md), written
on 9 Dec at about 04:30 UTC before cnf_x.py ran anywhere. (The pre-registration was meant to be
committed together with the code at 05:42 UTC; that commit failed on a dropped network connection,
so it is committed now, unchanged, next to these grades. Its text and the job's input folder are
the same files: the job ran from them, and their sha256 for cnf_x.py and test_cnf_x.py is recorded
in `runs/cnf-x-v1/cnf_x.json`.) Made with AI agents working in MV2's name (MV2, Munim, Inc.); no
human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

Raw records: [runs/cnf-x-v1/](runs/cnf-x-v1/) (`cnf_x.json`, `job_summary.json`). The staircase
rows are added to [runs/staircase/staircase.csv](runs/staircase/staircase.csv).

## The job

`slr-cnf-x-v1` ran on the Blade in a sealed container, 1 CPU, 1.5 GB limit, from 11:35:38 to
11:43:49 UTC on 9 Dec 2026; the solving step took 27 s. Python 3.12, PySAT 1.9.dev26 (Glucose
4.1). lrule.py v3 (f79a515), lrule_t.py and cnf_check.py (5a80dfa) were fetched by commit, every
marker found, sha256 recorded. Every step exited 0; `test_cnf_x` passed 6 tests.

## What came out

Menu as always: alphas in quarters, betas in halves within [-2, 2], helpers up to 8q, gain >= 1,
added speeds at most W. The encoding is lrule.encode with lrule_t's top split, written as plain
CNF by cnf_check.to_cnf, which leaves every cut out: nothing here uses the odd-part lemma or an
earlier cap.

| check | base, speeds | W | top | expected | Glucose | seconds | conflicts |
|---|---|---|---|---|---|---|---|
| P2all_assumed (Poliakova's rule assumed) | 2, every speed | 192 | any | SAT | **SAT**, eval [true, null], local_ok true | 0.1 | 0 |
| C2_L48 | 2, every speed | 48 | any | UNSAT | **UNSAT** | 1.2 | 32,646 |
| C2_L56_all | 2, every speed | 56 | any | UNSAT | **UNSAT** | 10.8 | 191,810 |
| P6_assumed (her rule tripled assumed) | 6, 3-smooth | 576 | any | SAT | **SAT**, eval [true, null], local_ok true | 0.0 | 0 |
| S6_L324 | 6, 3-smooth | 324 | any | UNSAT | **UNSAT** | 0.7 | 22,566 |
| S6w570_t324 | 6, 3-smooth | 570 | <= 324 | UNSAT | **UNSAT** | 0.7 | 21,020 |
| S6w570_t384 | 6, 3-smooth | 570 | = 384 | UNSAT | **UNSAT** | 0.5 | 15,889 |
| S6w570_t432 | 6, 3-smooth | 570 | = 432 | UNSAT | **UNSAT** | 0.5 | 16,200 |
| S6w570_t486 | 6, 3-smooth | 570 | = 486 | UNSAT | **UNSAT** | 0.0 | 199 |
| S6w570_all (no split) | 6, 3-smooth | 570 | any | UNSAT | **UNSAT** | 1.0 | 29,622 |
| C2_L56_t48 | 2, every speed | 56 | <= 48 | UNSAT | **UNSAT** | 1.6 | 43,433 |
| C2_L56_t50 | 2, every speed | 56 | = 50 | UNSAT | **UNSAT** | 0.0 | 536 |
| C2_L56_t52 | 2, every speed | 56 | = 52 | UNSAT | **UNSAT** | 1.8 | 55,643 |
| C2_L56_t54 | 2, every speed | 56 | = 54 | UNSAT | **UNSAT** | 0.0 | 51 |
| C2_L56_t56 | 2, every speed | 56 | = 56 | UNSAT | **UNSAT** | 1.3 | 35,047 |

Budgets were 2 M conflicts for the two sanity checks and 15 to 40 M for the others; the largest
used was 191,810. For contrast, CP-SAT on the same encoding left S6_L324 UNKNOWN after 893 s and
4.18 M conflicts, S6_L432 after 1,353 s and S6_L486 after 2,181 s (route 30,
[RESULTS_rules_bj.md](RESULTS_rules_bj.md)).

## Grades

| | prediction | given | outcome |
|---|---|---|---|
| BO-1 | P2all_assumed SAT with assumed_rule_eval [true, null] | 90% | **held** |
| BO-2 | C2_L48 UNSAT within 30 M | 55% | **held** (32,646 conflicts) |
| BO-3 | C2_L56_all UNSAT within 40 M | 25% | **held** (191,810) |
| BO-4 | P6_assumed SAT with assumed_rule_eval [true, null] | 85% | **held** |
| BO-5 | S6_L324 UNSAT within 30 M | 50% | **held** (22,566) |
| BO-6 | all four S6w570 pieces UNSAT | 25% | **held** (53,308 in all) |
| BO-7 | S6w570_all UNSAT within 30 M | 20% | **held** (29,622) |
| BO-8 | some answer SAT with local_ok true (a real new rule) | 3% | **failed**: the only SAT answers are the two sanity checks, which are Poliakova's own rule and its triple |
| BO-9 | all five C2_L56 pieces UNSAT | 20% | **held** (134,710 in all) |
| BO-10 | test_cnf_x passes and no check records an error | 80% | **held** |

Nine of ten held; the one that failed was the 3% hope of a new rule. The low numbers we gave
BO-3, BO-6, BO-7 and BO-9 came from CP-SAT's record on these questions; Glucose on the cut-free
CNF was again far faster than expected.

## What it means

**Base 6, 3-smooth speeds.** In this menu no local rule of positive gain lives on a base
6, 12, ..., W with W < 576. The 3-smooth multiples of 6 above 324 and below 576 are 384, 432 and
486 only (tested in test_cnf_x.py), so W = 570 split by the top is the whole question, and it was
answered twice by the same solver: split into four pieces and unsplit. Poliakova's rule tripled
(W = 576) is therefore the smallest 3-smooth base-6 rule in this menu, as her rule doubled is in
base 4 ([RESULTS_rules_bn.md](RESULTS_rules_bn.md)). This rests on one solver (Glucose) so far; a
second, independent SAT solver on the same CNF is pre-registered in
[PREREG_rules_bp.md](PREREG_rules_bp.md). The odd-part lemma gives no cut in base 6 (3 divides the
base), so nothing here depends on it.

**Every speed, base 2.** No local rule of positive gain lives on the base 2, 4, ..., W with
W <= 56 when every speed may be touched or added. The cap 48 now rests on two solvers (CP-SAT with
layer cuts, route 33; Glucose with no cuts, here) and the cap 56 on Glucose alone, split and
unsplit. Because 56 is decided without cuts, the odd-part lemma now gives sound layer cuts for every
odd d >= 3 on every W <= 168 (the d-part of such a rule lives on a base up to 2 * floor(W / 6) <= 56).
Poliakova's rule has W = 192; a rule with W <= 118 would give counterexamples for every open size
58..94 at once, and one with W <= 190 would give at least n = 94.

## Limits

- One menu: alphas in quarters, betas in halves with |beta| <= 2, helpers up to 8q, added speeds at
  most W, gain >= 1. Nothing is said about other grids or about counterexamples that are not local
  rules in Poliakova's sense; the 32 open sizes in 58..94 stay open.
- Base 6 is answered by one solver on one encoding; base-2 cap 56 by one solver on one encoding.
- The work was carried out with AI agents working in MV2's name; no human expert has checked it.
