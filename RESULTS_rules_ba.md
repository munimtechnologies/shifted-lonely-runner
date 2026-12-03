# RESULTS_rules_ba: gate probe Z13 graded (route 22, measure descent toward 80 runners)

Graded 2026-12-03 ~16:20 UTC against PREREG_rules_ba.md (written before md80.py ran anywhere).
Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0 (text).

## What ran

Gate probe Z13 (`md80.probe_z13`, budget 370 s) ran in MV2's publish gate on his Dell on
2026-12-03 at 04:41 UTC, as the failing-on-purpose test `test_probe_z13.py`, whose report is kept
in the publish ledger. Its full report, verbatim except that the certificate line is shortened
here (the full certificate is `cover_n080.json`):

```
REPORT Z13 md80 v1 (anneal58 v3, grow80 v1), stdlib
S1 gaps match anneal58 bad=0 -> PASS
S2 removed runner put back cases=25 bad=0 -> PASS
P79 margin 0.469030 exact>=0.459 sec=10 -> PASS
G R=1/81.02 gaps=130 U79=4.803e-04 add w=162 cov=0.487 U_add=2.463e-04
D U 2.463e-04 -> 0.000e+00 (0.000 of U_add) rounds=2 shift=43 speed=0 sec=2 -> PASS
I U 0.000e+00 -> 0.000e+00 (0.000 of U_add) iters=0 accepts=0 news=0 sec=0 -> PASS
FOUND80 exact_margin>=0.444 2:0;3:37495133/50000000;5:1512267/2000000; ... ;162:99329341/100000000
elapsed=26
STATUS S1=PASS S2=PASS P79=PASS D=PASS I=PASS | m79 0.469030 exact>=0.459 | R=1/81.02 gaps=130 U79=4.803e-04 | add w=162 cov=0.487 U_add=2.463e-04 | desc U=0.000e+00 rounds=2 shift=43 speed=0 | ils U=0.000e+00 iters=0 acc=0 news=0 | FOUND80=YES
```

## Headline

**An 80-runner cover was found and checked exactly.** Adding a runner of speed 162 to MV2's
chain-polished 79-runner cover and running one measure descent (43 exact single-runner shift
moves, about 2 seconds) left no uncovered time at radius 1/81.02. `md80.finish` then rounded every
shift to a multiple of 1/10^8 and `verify_cover` confirmed in exact rational arithmetic that the
open arcs of radius 1/81 cover the circle, with an exact margin bound of 0.444 (the arcs already
cover at radius 1/81.444). The certificate is `cover_n080.json`; `test_cover_n080.py` re-checks it
with verify_cover and with a second, independent exact method (see that file), and it is committed
only if both pass.

n = 80 was open: the known sizes for the shifted Lonely Runner Conjecture are n = 5..57
(Blanco-Criado-Santos arXiv 2603.24784; the solved-conjectures tracker, issue 110, with Lean proofs
in PR #755), 63 (Callens), 79 (MV2, 28 Nov 2026) and every n >= 95 (arXiv 2609.23952). Re-checked
2026-12-03 ~16:10 UTC: issue 110 still lists 58..94 as open and does not mention 79 or 80; the
newest arXiv "lonely runner" entries (2611.38398 of 27 Nov; 2610.40694v2 of 1 Dec) give no shifted
counterexamples for specific n in 58..94.

In the notation of arXiv 2609.23952 (1/(n+1+E_n) is the infimum of the loneliness over n runners),
this gives E_80 >= 0.444 (test_cover_n080.py asserts the slightly weaker 0.44). The polished 79
reached an exact bound of 0.459 in Z10, Z12 and Z13, but its re-shifted certificate is not committed
yet, so E_79 >= 0.459 is not stated as a checked fact here.

## Grading (BA-1 .. BA-9; the long runs BA-10 .. BA-14 are graded when they report)

| id | prediction | probability | outcome |
|---|---|---|---|
| BA-1 | S1 PASS | 95% | held |
| BA-2 | S2 PASS | 90% | held (25 cases, 0 bad) |
| BA-3 | P79 reproduces 0.469030 / exact 0.459 | 95% | held |
| BA-4a | at least 128 gaps at 1/81.02 | 80% | held (130) |
| BA-4b | U79 in [4.6e-4, 1.0e-3] | 70% | held (4.803e-4) |
| BA-5 | best added runner covers 40-60% of U79 | 70% | held (48.7%, speed 162) |
| BA-6a | D PASS | 92% | held |
| BA-6b | U_desc <= 0.5 U_add | 55% | held (U_desc = 0) |
| BA-6c | U_desc <= 0.2 U_add | 25% | held |
| BA-6d | U_desc = 0 | 3% | held |
| BA-7a | I PASS | 90% | held |
| BA-7b | kicks find a new best (news >= 1) | 75% | failed (vacuous: U was already 0, so no kick ran) |
| BA-7c | U_ils <= 0.1 U_add | 15% | held |
| BA-8 | FOUND80 in the probe | 2% | held |
| BA-9 | probe ends within 400 s | 85% | held (26 s) |

14 of 15 held. The predictions were badly underconfident about the new objective: the gamma-based
moves of Z12 saw a flat landscape, while the measure of the uncovered times dropped to zero in one
descent. The one failure is vacuous (no kick was needed).

BA-10 .. BA-14 (the 200-minute md80 runs): the run on MV2's Dell was not started (free memory below
the 3 GB rule at 05:01 and 05:12 UTC); the compete job slr-md80-v1 is still queued. They are now
superseded by route 23 (PREREG_rules_bb.md), which chains the same descent upward from 80 and
downward from 79.

## Limits

- The cover is checked exactly in rational arithmetic (two independent methods in
  test_cover_n080.py). A Lean kernel check, as done for the 79, is filed but has not run yet.
- One new size is a partial result about a conjecture already known to be false for many other n.
- The search code and these notes were written with AI agents working in MV2's name; no human
  expert has checked them yet.
