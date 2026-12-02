# Results, gate probe Z5: delete one and add two (toward n = 80 and 64), delete two and add one (toward n = 62)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Graded 2026-12-02 (~20:40 UTC) against
[PREREG_rules_as.md](PREREG_rules_as.md), which was committed before the probe ran (release
v0.67.0). The library [probe_z5_lib.py](probe_z5_lib.py) and its tests were committed in
v0.68.0 (the tests passed in the publish gate). The gate probe itself fails on purpose so that
its report is written to the publish log; it is copied below unchanged.

## The report (from the publish log, 2026-12-02 19:33 UTC)

```
REPORT Z5 part D d2a1 on n63 (toward 62), part E d1a2 on n79 (toward 80) and n63 (toward 64), stdlib
S4 toy delete-two-add-one: found=10 hit(5,6,+4)=True -> PASS
S5 pruned vs brute force: toys=21 mismatches=0 positives=21 bad_covers=0 -> PASS
S6 cover2 vs grid: pairs=64 grid_positives=3 missed=0 bad_witness=0 -> PASS
S7 toy delete-one-add-two: found=1 hit(-7,+5,+6)=True complete=True -> PASS
sanity sec=23
D0 cover_n063_simple (embedded, 63 runners) covers at 1/64: True; at 1/65: False
D1 redundant=[] useful_runners=63 vb_max=1559 pairs=1953 done=1953 triples=0 sweeps=0 capped_pairs=0 complete=True sec=11
D1 first candidates (a,b,+v): 
E80 comps=189 points=129 q=25920 lattice162=81 pairs=49245 pt_pass=0 full_pass=0 pruned=0 checked=0 complete=True 
E80 top point covers (count, v): 81@324 81@162 47@108 45@54 43@270 43@243 cands: 
E80 sec=1
E64 comps=172 points=112 q=4160 lattice162=0 pairs=31717 pt_pass=0 full_pass=0 pruned=0 checked=0 complete=True 
E64 top point covers (count, v): 72@260 72@130 37@195 37@65 36@224 36@96 cands: 
E64 sec=0
STATUS S45=PASS S6=PASS S7=PASS | D NONE62-d2a1 | E80 NONE80-d1a2 | E64 NONE64-d1a2 elapsed=35
```

## Grades

| id | prediction | prob. | outcome |
|---|---|---|---|
| AS-S0 | test_probe_z5_lib.py passes in the gate on the first try | 55% | **yes** (v0.68.0) |
| AS-S45 | S4 and S5 pass again | 95% | **yes** |
| AS-S6 | S6 passes | 75% | **yes** (64 speed pairs, 3 grid positives, 0 missed, 0 bad witnesses) |
| AS-S7 | S7 passes | 80% | **yes** (delete 7, add 5 and 6 found and verified) |
| AS-D0 | the embedded 63-runner cover covers at 1/64 | 95% | **yes** (and not at 1/65) |
| AS-D1 | FOUND62 | 2% | no |
| AS-D2 | part D completes with no capped pairs and NONE62-d2a1 | 80% | **yes** (1,953 pairs, 0 triples, 11 s) |
| AS-E1 | E80: fewer than 1,000 speed pairs pass the point filter | 55% | **yes** (0 pairs) |
| AS-E2 | E80 completes within the budget with NONE80-d1a2 | 55% | **yes** (1 s) |
| AS-E3 | FOUND80 | 2% | no |
| AS-E4 | E64 runs and completes with NONE64-d1a2 | 35% | **yes** (0 pairs pass) |
| AS-E5 | FOUND64 | 2% | no |

All nine ordinary predictions came true. None of the three 2% predictions that a cover would be
found came true.

## What is now settled (exact statements about one configuration each)

**Part D (n = 62, delete two, add one).** In MV2's 63-runner cover cover_n063_simple, no single
runner is redundant at radius 1/63. No choice of two runners a, b and one new runner (v, s), with
any speed and any real shift, gives 62 runners whose open arcs of radius 1/63 cover the circle.
Not one of the 1,953 pairs passed the necessary filter (no single speed can stand in for both
deleted runners). Speeds were bounded exactly (largest bound 1559), so there is no speed cap.

**Part E80 (n = 80, delete one, add two).** At radius 1/81 the uncovered set of the 79-runner
certificate cover_n079 has 189 components, 129 of them isolated points. All 129 points have
denominators dividing q = 25920, and 81 of them lie on the lattice j/162. One added runner of
speed at most 324 covers at most 81 of them, at speeds 162 and 324 (2 x 81 and 4 x 81). **No pair of
added speeds up to 324 can cover all 129 points**: 0 of the 49,245 allowed pairs passed. Deleting
a runner only enlarges the uncovered set, so this closes delete-one-add-two below the cap. It also
rules out adding two runners with nothing deleted.

**Part E64 (n = 64, delete one, add two).** The same holds for cover_n063_simple at radius 1/65:
112 isolated points (q = 4160 = 64 x 65). The best single speeds cover 72 of them (130 and 260,
2 x 65 and 4 x 65), and 0 of the 31,717 pairs of speeds up to 260 cover all 112.

## A pattern worth keeping

In both configurations the isolated uncovered points are the binding constraint. The speeds that
cover the most of them are 2(N + 1) and 4(N + 1), where N + 1 is the radius denominator, and those
two speeds still miss about a third of the points. Any repair of these covers by a few runners
must therefore move several existing runners by finite amounts. The mirror lock of
[RESULTS_rules_ar.md](RESULTS_rules_ar.md) already shows why infinitesimal moves are not enough
at n = 80.

## Limits

These are exact statements about two fixed configurations, one move type each. In part E the added
speeds are capped at 4(N + 1), and the cap is a real limit. The point filter depends only on each
speed modulo q, so speeds above q add no new point patterns. But a speed that is a multiple of q
puts an arc on every point at once, so the points alone cannot rule out very fast runners. A very
fast added runner would leave the other added runner to cover almost all of the interval
components alone (there are 60 in each case, 189 - 129 and 172 - 112). That case is not excluded
here. Nothing about the original Lonely
Runner Conjecture follows either way. The code was written by AI agents working in MV2's name; no
human expert has checked it.

## Next

Local moves of up to two runners from MV2's two structured covers are now closed: one added
runner, one added runner with infinitesimal moves, delete two and add one, and delete one and add
two. The next step is finite moves of many runners at once. That is the CP-SAT neighbourhood
search of [PREREG_rules_ao.md](PREREG_rules_ao.md) (long run Z1, toward 78 and 62) and its
extension toward 80, pre-registered in [PREREG_rules_at.md](PREREG_rules_at.md).
