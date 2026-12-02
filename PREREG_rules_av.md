# PREREG_rules_av: the chain LP, gate probe Z9 and run Z8 v2 (route 20, toward n = 58)

Written 2026-12-02 ~22:45 UTC, before any code in this file was run. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0
(text).

## Question (unchanged from PREREG_rules_au.md)

n = 58 is the smallest number of runners for which the shifted Lonely Runner Conjecture is still
open. Do 58 distinct positive integer speeds and shifts exist whose open arcs of radius 1/59 cover
the circle? tomdif's notes for the n = 55..57 certificates (github.com/1337isnot1337/solved-conjectures,
PR #660) say growth needs a strong base at n - 1 (margin E = 1/gamma - (n+1) of about 0.5); the only
published 57 has E = 0.1112.

## What is new in anneal58 v2: a joint polish of every shift

Runner i's arcs are centred at (j - s_i)/v_i + Q = K - y_i, with y_i = s_i/v_i and K = j/v_i + Q a
fixed rational. Read a cyclic chain of arcs off the current cover (each arc overlaps the next and the
last overlaps the first shifted by 1). Any shifts that keep every consecutive pair overlapping still
cover the circle, because the union of the chain is connected and contains an interval of length 1.
Two arcs X, Y overlap at radius R exactly when |c_Y - c_X| < R (1/v_X + 1/v_Y), which is a pair of
difference constraints y_t - y_u <= C + R H. So the smallest radius this chain allows, moving all
shifts at once, is a minimum cycle ratio on a graph with one node per runner:
R* = max over cycles of (-sum C)/(sum H). v2 finds it by bisection with Bellman-Ford, moves the shifts
to the potentials, reads a new chain and repeats (never raising gamma). When R* < 1/(n+1), it rebuilds
the shifts exactly (Bellman-Ford in Fractions at a rational radius between R* and 1/(n+1)), and
verify_cover.py checks the result. This polish runs on the base before stage A, after every stage A
try, and after every stage B try.

v1's centring moves one runner at a time; the chain LP moves all of them jointly, so it can improve
configurations where every single-runner move is blocked.

## Gate probe Z9 (standard library, budget 380 s; the gate has network)

- AV-1: S1 PASS. A 7-runner cover (free speeds up to 21, seed 7) is chain-polished without raising
  gamma, and the exact chain certificate passes verify_cover.
- AV-2: S2 PASS. On 6 random 12-runner configurations the polish never raises gamma and its result
  covers in floats at its own gamma.
- AV-3: P79 PASS (exact certificate at 1/80 after polishing MV2's 79-runner certificate). Its margin
  (raw 6561/82 - 80 = 0.0122) rises strictly: 60%. It reaches 0.1 or more: 25%.
- AV-4: N1 runs and PASSES (exact certificate at 1/58 after polishing the published 57). Its polished
  margin is above 0.1125 (what one centring round reached): 85%; at least 0.3: 30%; at least 0.5,
  a strong base from polishing alone: 12%.
- AV-5: N2 (grow-to-58 tries with the time left, M = 2^15): no 58-runner cover (95%). The best
  58-runner float margin lies in [-1.0, 0).
- AV-6: the probe ends within 400 s.

## Run Z8 v2 (compete job slr-z8-v2: 2 workers, 300 min, seeds 58 and 1058)

Same plan as PREREG_rules_au.md with anneal58 v2: polish the base, stage A (35% of the time)
re-anneals toward margin 0.5 and chain-polishes each try, stage B adds a runner, anneals, refines,
repairs and chain-polishes. Predictions (they replace AU-T..AU-B):

- AV-T: the unit tests pass in the container.
- AV-N: the downloaded 57 reproduces gamma = 43021/2500000 (sign +1).
- AV-A1: some worker reaches a 57-runner margin above 0.1112 (90%).
- AV-A2: some worker reaches a strong 57-runner base, margin >= 0.5 (40%).
- AV-F: FOUND, a 58-runner cover at 1/59 that passes the exact check (8%).
- AV-B: if not found, the best 58-runner float margin lies in [-0.3, 0).

## Grading rules (unchanged)

FOUND counts only after the certificate passes verify_cover.py again in a separate process (the next
gate run). Then a fresh scoop check (issue 110, arXiv, Zenodo) and a Lean kernel check on Inspiron
come before anything public. A heuristic search that finds nothing says only that this search found
nothing in this time. A strong base reported from floats becomes an exact claim only after an exact
check at the stated radius.
