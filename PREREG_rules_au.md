# PREREG_rules_au: route 20, a grow-from-a-strong-base search for n = 58 (probe Z7, run Z8)

Written 2026-12-02 ~21:50 UTC, before any code in this file was run. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0 (text).

## Question

n = 58 is the smallest number of runners for which the shifted Lonely Runner Conjecture is still open.
Known counterexamples: n = 5..17 (Blanco, Criado and Santos, arXiv:2603.24784), 18..57 (the
community tracker github.com/1337isnot1337/solved-conjectures issue 110: aadrianvv for 18..54,
tomdif for 55..57, Lean in PR #755), 63 (Callens), 79 (MV2, Lean kernel) and every n >= 95
(Poliakova). Do 58 distinct positive integer speeds and shifts exist whose open arcs of radius 1/59
cover the circle? If they do, that is the first counterexample for 58 runners and the smallest open
size is closed.

Scoop check 2026-12-02 21:30 UTC: issue 110 has no comment after 2026-11-26 and lists 58..94 as open;
a web search finds no 58-runner counterexample.

## Why this route

tomdif's notes for PR #660 (PROOF.md in that repo) say how 55, 56 and 57 were found: anneal a cover
at n - 1, add the runner that covers most of what is left, re-anneal on a finer grid, then polish.
They also say what failed: 56 tries from a weak 56 base (margin E = 1/gamma - (n+1) = 0.027) all
failed, and the first try from a strong base (E = 0.667) worked. Their conclusion is that the chain
"needs strong (E >~ 0.5) bases at n - 1". Their only base at 57 has E = 0.1112. So the next step is:
strengthen 57 first, then grow. Nobody has reported doing this.

MV2's anneal58.py is written from scratch (their repo has no licence, so none of their code is
used). Their published 57 certificate is downloaded at run time as the starting point, with credit,
and is not redistributed. The engine:

- a grid heat bath that redraws a runner's shift, and with probability 0.03 its speed (up to 4n),
  from the exact Gibbs distribution over continuous shifts;
- a float check on the real circle, an exact single-runner repair (one shift that closes every
  remaining gap, as an intersection of arcs), and a coordinate centring polish;
- an exact Fraction re-check (verify_cover.py) of every claimed cover.

## Probe Z7 (publish gate, standard library only, budget 400 s)

Predictions:

- AU-1: S1 PASS. Our float gamma of MV2's Lean-checked 79-runner certificate equals 82/6561 within 1e-9.
- AU-2: S2 PASS. With speeds 1..5 fixed, a cover at 1/6 is found and verified exactly within 30 s
  (BCS: gamma_sh(1..5) = 5/58).
- AU-3: S3 PASS. With free speeds up to 21, a 7-runner cover at 1/8 is found and verified exactly
  within 60 s.
- AU-4: N1 is SKIP (no network in the gate). If it runs, it is PASS: our float gamma of their 57
  certificate matches 43021/2500000 within 1e-9, with the shift sign +1.
- AU-5: B1 measures between 0.5 and 20 grid sweeps per second at n = 58 with M = 2^17.
- AU-6: B2 (n = 18, free speeds up to 54, at most 150 s): no cover found. This is a speed check,
  not a test.

## Run Z8 (compete job slr-z8-v1: 2 workers, 300 min, seeds 58 and 1058)

Stage A, the first 35% of the time: re-anneal the 57 base at radius 1/(58 + 0.5 + 0.15), then centre
it. Stage B, the rest: add one runner, anneal at radius 1/(59 + 0.15), refine the grid 4x, repair,
and check exactly. Kicks re-draw 3 runners.

Predictions:

- AU-T: the unit tests pass in the container.
- AU-N: the downloaded 57 certificate reproduces gamma = 43021/2500000 (sign +1).
- AU-A1: at least one worker reaches a 57-runner configuration with float margin above 0.1112 (80%).
- AU-A2: at least one worker reaches 57-runner margin >= 0.5, a strong base (35%).
- AU-F: FOUND, a 58-runner cover at 1/59 that passes the exact check (7%).
- AU-B: if not found, the best 58-runner float margin over both workers lies in [-0.3, 0).

## Grading rules

- FOUND counts only after the saved certificate passes verify_cover.py again in a separate process
  (the next gate run), and only then is it announced. A Lean kernel check (gen_lean_cover.py v5 on
  Inspiron) follows before any article. Before anything public: a fresh scoop check of issue 110,
  arXiv and Zenodo.
- If the job never runs or crashes, Z8 is UNRUN, not negative. A heuristic search that finds
  nothing says only that this search did not find a 58-runner cover in this time.
- Stage A margins are float values from bisection. A margin is reported as exact only after a
  Fraction check at the stated radius.
