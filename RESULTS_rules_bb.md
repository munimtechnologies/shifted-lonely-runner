# RESULTS_rules_bb: route 23 graded (chain walk up from 80 and down from 79; gate probe Z14 and the Dell run)

Graded 2026-12-03 ~22:40 UTC against PREREG_rules_bb.md (written before chain.py ran anywhere).
Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0 (text).

## What ran

1. Gate probe Z14 (`chain.probe_z14`, budget 370 s), in MV2's publish gate on his Dell,
   2026-12-03 16:10-16:16 UTC. Its report, verbatim:

```
REPORT Z14 chain v1 (md80 v1, anneal58 v3)
P80 m=0.453723 exact>=0.444 sec=2
UP n=81 R=1/82.02 gaps=130 U0=4.18e-04 w=166 Ua=1.91e-04 Ud=1.34e-05 sh=42 sp=0 it=8 U=7.84e-06 ex=N / w=164 Ua=2.10e-04 Ud=2.34e-06 sh=58 sp=0 it=11 U=2.34e-06 ex=N
DN n=78 R=1/79.02 Uall=0.00e+00 rm=156 Ua=5.04e-04 Ud=2.45e-04 sh=23 sp=0 it=11 U=2.42e-04 ex=N / rm=158 Ua=8.98e-04 Ud=1.45e-05 sh=82 sp=0 it=6 U=1.45e-05 ex=N sec=166
elapsed=341
STATUS S1=PASS C80=PASS P80=PASS UP=NO DN=NO | m80 0.453723 exact>=0.444 | up gaps=130 w=164 U=2.34e-06 e>=- | m79 0.469030 | down Uall=0.00e+00 rm=158 U=1.45e-05 e>=- | FOUND81=NO FOUND78=NO
```

2. The long run on MV2's Dell (chain v1, seed 23, 2 workers, 240 minutes asked), started by his
   hands at 20:34 UTC; it stopped by itself after 75.2 minutes because both walks had three
   failures in a row at one size. Its full logs are summarised below (w0 = up, w1 = down; per size
   25 minutes, three candidate runners each).

| walk | step | e | runner tried | U after descent | U after kicks |
|---|---|---|---|---|---|
| up | 80 -> 81 | 0.02 | add 332 / 166 / 164 | 8.56e-6 / 7.24e-6 / 8.49e-6 | 8.56e-6 / 7.24e-6 / **1.063e-7** |
| up | 80 -> 81 | 0.01 | add 332 / 166 / 164 | 6.39e-6 / 3.62e-6 / 5.69e-6 | 3.62e-6 / 3.39e-6 / **5.317e-8** |
| up | 80 -> 81 | 0.005 | add 332 / 166 / 164 | 1.81e-6 / 7.84e-6 / 7.01e-6 | 1.81e-6 / 6.80e-6 / **2.659e-8** |
| down | 79 -> 78 | 0.02 | remove 156 / 158 / 152 | 2.45e-4 / 1.38e-5 / 1.16e-3 | 2.45e-4 / 9.95e-6 / 1.17e-5 |
| down | 79 -> 78 | 0.01 | remove 156 / 158 / 152 | 2.43e-4 / 6.00e-6 / 1.16e-3 | 1.37e-4 / 4.89e-6 / 5.41e-6 |
| down | 79 -> 78 | 0.005 | remove 156 / 158 / 152 | 2.42e-4 / 8.95e-6 / 1.15e-3 | 2.42e-4 / 8.57e-6 / **2.49e-6** |

U is the float measure of the times in one lap that no open arc of radius 1/(n + 1 + e) covers
(n = 81 or 78). The compete copy (slr-chain-v1, seed 24) is still queued and is graded when it
reports.

## Grading

| id | prediction | probability | outcome |
|---|---|---|---|
| BB-1 | S1 PASS | 97% | held |
| BB-2 | C80 PASS | 97% | held |
| BB-3a | P80 PASS | 90% | held (exact >= 0.444) |
| BB-3b | float m80 >= 0.444 | 85% | held (0.453723) |
| BB-3c | float m80 >= 0.46 | 40% | failed |
| BB-4 | UP finds an exactly checked 81-runner cover | 55% | failed (best U 2.34e-6) |
| BB-5 | DN finds an exactly checked 78-runner cover | 50% | failed (best U 1.45e-5) |
| BB-6 | probe ends within 400 s | 85% | held (341 s) |
| BB-7 | test_chain and test_cover_n080 pass before the run (Dell) | 85% | held (14 tests, OK) |
| BB-8 | up walk reaches 82 or more | 45% | failed (stuck at 81) |
| BB-9 | down walk reaches 77 or less | 40% | failed (stuck at 78) |
| BB-10 | summary_chain.json and a STATUS line, no worker error | 85% | held |
| BB-11 | every found_*.json passes verify_cover | 97% | vacuous (none found) |

7 of 11 decided predictions held; every prediction about finding a new size failed. Our chances
for the walk were too high: after the 80 came in two seconds (RESULTS_rules_ba.md) we expected the
same step to repeat, and it did not.

## What the failures show

**Going up, the walk hits an exact wall at radius 1/82.** For the best try (add 164) the final
uncovered measure divided by the radius slack dR = 1/82 - 1/(82 + e) is the same constant at all
three slacks:

| e | U | dR | U / dR |
|---|---|---|---|
| 0.02 | 1.0632687e-7 | 2.97370e-6 | 0.035756 |
| 0.01 | 5.3169920e-8 | 1.48703e-6 | 0.035756 |
| 0.005 | 2.6586581e-8 | 7.43558e-7 | 0.035756 |

These were three separate searches (different kicks, U after the first descent 8.5e-6, 5.7e-6 and
7.0e-6), and all three ended in configurations whose leftover gaps shrink exactly linearly to zero
as the radius reaches 1/82. In other words, the search found 81-runner configurations whose
closed arcs of radius 1/82 cover the circle (a tight case of the conjecture, to float accuracy)
but never open arcs of that radius. No smaller slack can fix this; the structure itself has to
change. This is a float observation, not an exact statement.

**Going down, the walk did not hit such a wall.** For the best try (remove 152) U / dR fell from
3.66 to 3.38 to 3.11 as e halved, and a straight line through the three points reaches U = 0 near
e = 0.001, below the walk's smallest slack (0.002). That is only a hint (three different
searches), but it suggests the step to 78 may need only a smaller slack. Any slack e > 0 gives a
counterexample once verify_cover accepts it.

**The walk never tried the natural step down.** MV2's 79 and 80 have the same structure: the even
speeds 2..2(n + 1) without {4, 16, 20, 40, 96, 120}, plus {3, 5, 9, 15, 45} (a swap of six runners
for five, the kind of local rule of arXiv 2609.23952). Going up, the walk's best try (add 164)
was exactly that shape at 81. Going down, the shape at 78 means removing 160, but the walk only
tried the three removals that leave the least uncovered measure (156, 158, 152).

## What follows

Route 24 (PREREG_rules_bc.md, gadget.py): the same swap on the even base for every open size
58..94, shifts started from the 80, descent and kicks at small slacks (0.002 to 0.004, then
0.001).

## Limits

- All numbers here are float measures from the search; none is an exact statement except the
  checks of the 80 (verify_cover, the pointwise method, and Lean's kernel, LEAN_80.md).
- The search code and these notes were written with AI agents working in MV2's name; no human
  expert has checked them yet.
