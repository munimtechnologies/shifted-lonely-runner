# RESULTS_rules_bj: route 30 graded (3-smooth local rules in base 4 and base 6)

Graded 2026-12-08 (about 01:40 UTC) against PREREG_rules_bj.md, which was committed before the
run (6af7fbb). Job slr-lrule-s-v1 ran on MV2's Dell in a sealed container (python 3.12.15,
OR-Tools 9.15.6755, 2 CP-SAT workers, 2026-12-07 09:36-13:03 UTC, peak memory 0.18 GB). The
solver code was lrule.py v3 as committed in f79a515, fetched in the job (sha256
7596c6bd...c844e2, out/fetched.json). Raw outputs: runs/lrule-s-v1/. Made with AI agents working
in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text).

## Outcome in one line

No rule. One decided cap: **in base 4, no 3-smooth Poliakova-type local rule of gain 1 has
W <= 216** (CP-SAT: INFEASIBLE in 558 s). Every larger base-4 cap and every base-6 cap is
UNKNOWN. The base-6 sanity tier reproduced Poliakova's rule tripled (L = 576) exactly.

## Per tier

| tier | base | cap W | status | seconds | conflicts | literals |
|---|---|---|---|---|---|---|
| A576s3b6 (sanity, hinted, minimise) | 6 | 576 | FEASIBLE, L = 576, bound 12 | 385 | 4.29 M | 409,982 |
| S4_L216 | 4 | 216 | **INFEASIBLE** | 558 | 3.76 M | 85,390 |
| S4_L288 | 4 | 288 | UNKNOWN | 1293 | 8.57 M | 99,672 |
| S4_L324 | 4 | 324 | UNKNOWN | 2263 | 13.73 M | 104,812 |
| S4e_L324 (alphas in eighths) | 4 | 324 | UNKNOWN | 1616 | 9.70 M | 231,300 |
| S4c_L324 (covering cuts, LP level 2) | 4 | 324 | UNKNOWN | 1204 | 4.73 M | 104,812 + 240 cuts |
| S6_L324 | 6 | 324 | UNKNOWN | 893 | 4.18 M | 311,982 |
| S6_L432 | 6 | 432 | UNKNOWN | 1353 | 11.59 M | 360,428 |
| S6_L486 | 6 | 486 | UNKNOWN | 2181 | 14.46 M | 373,050 |

The sanity rule returned is R = [24, 96, 576], S = {36, 72, 144, 288: (1/2, 1/2); 48, 192:
(0, -1)}, A = {9, 27: (1/4, 0)}: Poliakova's 9 -> 8 rule with every speed tripled. It passed the
exact local check (W = 576) and the direct exact cover checks at N = 96 and 97 (n = 95, 96); no
new sizes, as expected.

## What the decided cap says, exactly

In the menu of route 30 (every removed, rephased and added speed 3-smooth and at most W; alphas
in quarters; betas in halves within [-2, 2]; helpers of q up to 8q; every untouched base runner
4, 8, ..., W present at shift 0 and allowed to help; gain 1), CP-SAT reports that **no local
rule exists at the base 4, 8, ..., 216**. Since the local criterion only gets easier as W grows,
the same holds for every W <= 216. In base-2 units this says: allowing half-speeds and speeds
2 mod 4 does not let a 3-smooth rule reach the base 2..108.

For comparison, base 2 with 3-smooth speeds is decided completely (L = 192 is optimal,
RESULTS_rules_bh.md); Poliakova's rule doubled is a base-4 rule with W = 384. Between 216 and
384 the only 3-smooth multiples of 4 are **256, 288 and 324**, so the open base-4 question is
now just three possible top speeds. That split is route 31 (PREREG_rules_bk.md).

This is a statement by one solver (CP-SAT). It is not yet independently checked: route 31
re-solves the same encoding as plain CNF with a different solver (Glucose 4.1).

## Predictions

| id | prediction | prob. | outcome |
|---|---|---|---|
| BJ-1 | fetch succeeds and both test files pass | 75% | **held** (fetch exit 0, 41 tests OK) |
| BJ-2 | A576s3b6 hint_ok and L = 576 | 75% | **held** (hint_ok true, L = 576) |
| BJ-2b | ... proved OPTIMAL | 25% | failed (bound 12) |
| BJ-3 | S4_L216 decided | 50% | **held** (INFEASIBLE) |
| BJ-4 | S4_L324 decided | 25% | failed (UNKNOWN) |
| BJ-5 | some S6 tier decided | 35% | failed |
| BJ-6 | some tier finds a rule | 6% | did not happen |
| BJ-7 | a rule settling all of 58..94 | 2% | did not happen |
| BJ-8 | S4c_L324 and S4_L324 end differently | 20% | failed (both UNKNOWN) |
| BJ-9 | no ERROR / TOO_BIG, under 1.5 GB | 85% | **held** (0.18 GB) |

## Lessons

- The covering-length cuts did not change the outcome at base 4, cap 324 (BJ-8 failed): with
  cuts CP-SAT used fewer conflicts but still ended UNKNOWN.
- Doubling the alpha grid (eighths) did not help either.
- The cap 216 -> 288 step adds only two touchable speeds (256, 288) but turns a 9-minute proof
  into an undecided run. Splitting by the exact top speed is the cheapest next step.
