# RESULTS_rules_bn: route 34 graded, and the base-4 staircase decided by two solvers

Graded 2026-12-09 (about 04:15 UTC) against [PREREG_rules_bn.md](PREREG_rules_bn.md), which was
committed (7a6ef04, 8 Dec 14:37 UTC) before the job ran and before routes 32, 33 and 33b had any
result. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked
it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

Raw records: [runs/cnf-w-v1/](runs/cnf-w-v1/) (`cnf_w.json`, `job_summary.json`). The staircase
table below is also in [runs/staircase/staircase.csv](runs/staircase/staircase.csv).

## The job

`slr-cnf-w-v1` ran on the Blade in a sealed container, 1 CPU, 1.5 GB limit, from 03:30:56 to
03:37:48 UTC on 9 Dec 2026 (24 s of solving; the rest was pip and fetching). Python 3.12, PySAT
1.9.dev26 (Glucose 4.1). lrule.py v3 (f79a515), lrule_t.py and cnf_check.py (5a80dfa) were
fetched by commit with sha256 recorded. Every step exited 0; `test_cnf_w` passed 5 tests.

## What came out

Menu: base 4, alphas in quarters, betas in halves within [-2, 2], helpers up to 8q, gain >= 1,
touched and added speeds 3-smooth, added speeds at most W. The encoding is lrule.encode with
lrule_t's top split, written as plain CNF by cnf_check.to_cnf, which leaves every cut out: no
covering-length cut, no layer cut, nothing that depends on the odd-part lemma or on an earlier
decided cap.

| check | W | top | expected | Glucose | seconds | conflicts | decisions |
|---|---|---|---|---|---|---|---|
| P4_assumed (Poliakova's rule doubled, assumed literal by literal) | 384 | = 384 | SAT | **SAT**, assumed_rule_eval [true, null], local_ok true | 0.0 | 0 | 11 |
| T4w380_t216 | 380 | <= 216 | UNSAT | **UNSAT** | 3.3 | 69,813 | 116,964 |
| T4w380_t256 | 380 | = 256 | UNSAT | **UNSAT** | 2.8 | 50,934 | 91,745 |
| T4w380_t288 | 380 | = 288 | UNSAT | **UNSAT** | 3.5 | 73,171 | 133,125 |
| T4w380_t324 | 380 | = 324 | UNSAT | **UNSAT** | 3.6 | 76,028 | 128,160 |
| T4w380_all (no split) | 380 | any | UNSAT | **UNSAT** | 8.3 | 130,337 | 218,046 |

Budgets were 2 M conflicts for the sanity check and 15 M for each other check; the largest used
was 130,337. The t216 and t256 pieces show the same solver statistics as route 33b's W = 324
pieces with the same top (`cnf_check.json`): their CNFs differ by only four clauses (the W = 380
base adds the untouched helpers 328..380, which matter for few duties and whose clauses are
satisfied at once by the constant-true literal), so Glucose's deterministic search is unchanged.
The t288 and t324 pieces differ a little more and so do their statistics.

## Grades

| | prediction | outcome |
|---|---|---|
| BN-1 | P4_assumed SAT, assumed_rule_eval [true, null] | **held** |
| BN-2 | T4w380_t216 UNSAT | **held** (3.3 s) |
| BN-3 | T4w380_t256 UNSAT | **held** (2.8 s) |
| BN-4 | T4w380_t288 UNSAT | **held** (3.5 s) |
| BN-5 | T4w380_t324 UNSAT | **held** (3.6 s) |
| BN-6 | T4w380_all UNSAT | **held** (8.3 s) |
| BN-7 | test_cnf_w passes (5 tests) | **held** |

## The base-4 staircase, decided by two solvers

Every window below Poliakova's rule doubled (W = 384) has now been answered twice, by CP-SAT
(routes 30, 31, 32) and by Glucose on the same encoding written as CNF (routes 31, 33b, 34), and
the cut-free Glucose path never uses the odd-part lemma:

| W | CP-SAT | Glucose (no cuts) | notes |
|---|---|---|---|
| <= 216 | INFEASIBLE, route 30 (S4_L216), 558 s, 3.76 M conflicts | UNSAT, route 31 (S4_L216), 4.8 s, 74,484 | one call each |
| <= 324 | INFEASIBLE, route 31, four top pieces, 3,119.5 s, 16.97 M in all | UNSAT, route 33b, four pieces, 12.9 s, 261,669 in all | tops <= 216, 256, 288, 324 |
| <= 380 | INFEASIBLE, route 32, four pieces with layer cuts, 199.9 s, 1.70 M in all (rests on the lemma and on W0 = 216) | UNSAT, route 34, four pieces, 13.2 s, 269,946; and unsplit, 8.3 s, 130,337 | no 3-smooth multiple of 4 lies in 325..383, so 380 is the last window |
| = 384 | rule found at once from the hint (routes 31, 32) | SAT with the rule assumed (routes 31, 34) | Poliakova's 9 -> 8 rule with every speed doubled |

**Result.** In this menu, Poliakova's 9 -> 8 rule doubled (R = {16, 64, 384}; S = {24, 48, 96, 192
at (1/2, 1/2); 32, 128 at (0, -1)}; A = {6, 18 at (1/4, 0)}; base 4, W = 384) is the 3-smooth
local rule in base 4 with the smallest W. No 3-smooth base-4 rule of positive gain lives on a base
4, 8, ..., W with W < 384. By Poliakova's Proposition 4 such a rule with W <= 380 would have given
counterexamples for every n >= 94 or lower; that road to the open sizes 81 and 84..94 is closed,
for this menu.

What the two solvers share and do not share: both solve lrule.encode (f79a515), one encoding of
Poliakova's local criterion; CP-SAT in routes 31 and 32 ran with covering-length cuts and, in route
32, with layer cuts; Glucose ran the CNF with no cut at all. So the result does not depend on the
lemma, on any cut, or on either solver alone, but it does depend on the one encoding and on the
menu.

## Limits

- One menu: alphas in quarters, betas in halves with |beta| <= 2, helpers up to 8q, 3-smooth
  speeds, added speeds at most W, gain >= 1. Nothing is said about alphas in eighths, wider betas,
  helpers beyond 8q, speeds with a prime factor 5 or more, or counterexamples that are not local
  rules in Poliakova's sense. Route 30 tried alphas in eighths at W = 324 and got UNKNOWN.
- "Smallest" is by W, the largest base speed the rule needs. That is the quantity that sets the
  range n >= W/4 - 1 of sizes the rule settles.
- Both solvers run the same encoding; the encoding is unit-tested and recovers the known rules at
  scales 1, 2, 3, 5 and 10, but it was written by AI agents and no human expert has read it.
- The work was carried out with AI agents working in MV2's name; no human expert has checked it.
