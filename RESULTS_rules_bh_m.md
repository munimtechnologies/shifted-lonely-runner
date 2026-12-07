# RESULTS_rules_bh_m: route 28 (local rules in base 3 and base 4) graded. No new rule, nothing decided

Graded 2026-12-07 against PREREG_rules_bh.md, predictions BH-7..BH-12 (job slr-lrule-m-v1).
BH-1..BH-6 (job slr-lrule-v2, base 2) are graded in RESULTS_rules_bh.md. Made with AI agents
working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text).

Run graded: sealed job slr-lrule-m-v1 on MV2's Dell, 6 Dec 2026 23:56 UTC to 7 Dec 03:35 UTC,
lrule.py v2 (the version committed in dcf3e6e), OR-Tools 9.15.6755, Python 3.12.15, 2 CP-SAT
workers, 210 minutes, peak memory 0.47 GB, every step exit 0. The 24 unit tests ran after the
search, in the same container, and passed. Records: runs/lrule-m-v1/.

## Result in one paragraph

The base-4 sanity tier found the rule it was hinted with: Poliakova's 9 -> 8 rule with every
speed doubled ({16, 64, 384} removed, {6, 18} added at 1/4), L = 384, and that rule passed the
exact local check at base 4..384 and the direct exact cover check at N = 96 and 97 (n = 95, 96).
Unlike the base-2 sanity tier (RESULTS_rules_bh.md: OPTIMAL L = 192 in 7.7 s), the solver could
**not** prove that 384 is the smallest L in the base-4 3-smooth menu: after its 367 s share the
best lower bound was 12. All eight all-speed tiers in base 3 and base 4 (caps 177 to 380) ended
UNKNOWN. So route 28 gives no rule and no negative; it leaves one sharp, small question open,
which route 30 (PREREG_rules_bj.md) asks directly.

## Tiers

| tier | base | menu | speed cap | status | seconds | clause literals | build (s) |
|---|---|---|---|---|---|---|---|
| A384s3b4 (hinted, minimise L) | 4 | 3-smooth, alphas /4 | 384 | FEASIBLE, L = 384, bound 12 | 367.0 | 109,920 | 0.5 |
| B4_L236 | 4 | all speeds, alphas /4, helpers <= 8q | 236 | UNKNOWN | 1223.3 | 932,388 | 5.1 |
| B4_L380 | 4 | same | 380 | UNKNOWN | 2141.0 | 1,524,278 | 8.0 |
| B3_L177 | 3 | all speeds, alphas /6, helpers <= 8q | 177 | UNKNOWN | 917.7 | 1,141,573 | 10.3 |
| B3_L285 | 3 | same | 285 | UNKNOWN | 1835.1 | 1,861,009 | 12.6 |
| B3n_L177 | 3 | all speeds, alphas /9, helpers <= 4q | 177 | UNKNOWN | 1223.3 | 1,388,715 | 6.5 |
| B3n_L285 | 3 | same | 285 | UNKNOWN | 1835.0 | 2,269,323 | 9.5 |
| B4e_L236 | 4 | all speeds, alphas /8, helpers <= 4q | 236 | UNKNOWN | 1223.3 | 1,255,912 | 11.1 |
| B4e_L380 | 4 | same | 380 | UNKNOWN | 1698.9 | 2,065,316 | 9.5 |

Rule returned by A384s3b4 (rule_A384s3b4.json): R = [16, 64, 384],
S = {24: 1/2, 1/2; 32: 0, -1; 48: 1/2, 1/2; 96: 1/2, 1/2; 128: 0, -1; 192: 1/2, 1/2},
A = {6: 1/4, 0; 18: 1/4, 0} (speed: alpha, beta; shift alpha + beta delta). It is Poliakova's rule
doubled, as hinted.

## Grades

| | prediction | grade |
|---|---|---|
| BH-7 | A384s3b4 has hint_ok true and returns L = 384 (80%) | HELD (FEASIBLE, not proved optimal: bound 12) |
| BH-8 | B4 at 236 decided within its time (50%) | FAILED (UNKNOWN after 1223 s) |
| BH-9 | some family finds a rule with W/b < 96 (6%) | did not happen |
| BH-10 | some rule settles all of 58..94 (1%) | did not happen |
| BH-11 | every rule found passes local_check and every direct check (90% if any) | HELD (one rule, the sanity rule) |
| BH-12 | no tier TOO_BIG, no job killed for memory (60%) | HELD (largest encoding 2.27 M literals, peak 0.47 GB) |

With RESULTS_rules_bh.md, PREREG_rules_bh.md is now fully graded: BH-1, 2, 7, 11, 12 held;
BH-3, 4, 8 failed; BH-5, 6, 9, 10 (all low-probability) did not happen.

## What it means

- Encoding size is not the obstacle in any base: the all-speed models for bases 3 and 4 build in
  5 to 13 seconds and fit in half a gigabyte. The solver's proof search is the obstacle, as in
  base 2.
- The base-4 sanity tier shows a difference between bases that we did not expect. In base 2 the
  3-smooth menu is decided in seconds (L = 192 is optimal); in base 4 the same kind of menu, which
  also allows the added speeds 1, 3, 9, 27, 81, 243 (half-speeds in base-2 units) and 2, 6, 18,
  54, 162, was not decided in six minutes. A 3-smooth base-4 rule with L < 384 is therefore still
  possible, and it would give counterexamples for every n >= L/4 - 1, i.e. new sizes in 58..94
  as soon as L <= 380. Its menu is small (19 touchable speeds, 11 addable speeds, 110 thousand
  clause literals), so it is the cheapest open question this route has produced.
- Prior work on the same bases: route 11c (RESULTS_rules_e.md, 26 Nov) searched bases 4 and 6
  with 5-smooth speeds by cubes of the largest touched speed and left them undecided above 32
  (base 4) and 36 (base 6); base 3 with its 5-smooth menu A58 was INFEASIBLE there. aadrianvv
  suggested bases of multiples of 3 or 6 in issue 110 of the solved-conjectures tracker. Nobody
  has reported a decided answer for a 3-smooth base-4 or base-6 menu with every cap up to the
  doubled or tripled Poliakova rule.

## Limits

UNKNOWN is not a result about local rules: it only says that this solver, with 2 workers and these
time limits, did not decide. The menus (alphas in sixths, ninths, quarters or eighths, betas in
halves within [-2, 2], helpers up to 4q or 8q) are ours; a negative in them would not exclude
rules outside them. All code was written by AI agents working in MV2's name and no human expert
has checked it.
