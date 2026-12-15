# shifted-lonely-runner

Does the **shifted Lonely Runner Conjecture** fail for every number of runners n >= 5?
Counterexamples are known for 5 <= n <= 17 (Blanco, Criado and Santos,
[arXiv:2603.24784](https://arxiv.org/abs/2603.24784)), for 18 <= n <= 54 (aadrianvv with
Claude, published 2026-11-22), for n = 55, 56 and 57 (tomdif, published 2026-11-25; all in
[1337isnot1337/solved-conjectures](https://github.com/1337isnot1337/solved-conjectures/tree/main/results/shifted-lonely-runner-counterexamples),
unrefereed; 18..57 Lean-checked there in PR 755), for n = 63 (Callens,
[Zenodo 24051700](https://doi.org/10.5281/zenodo.24051700), 2026-11-08, unrefereed), for
n = 64 and 66 (Zehao Ma, [Zenodo 25010443](https://doi.org/10.5281/zenodo.25010443), 2026-12-09,
unrefereed), for
**n = 65, 67, 79, 80, 82 and 83 (this repository, 28 Nov to 12 Dec 2026, each checked by two
exact programs and by the Lean kernel, unrefereed)**, for n = 81 and 84 (reported by the
solved-conjectures tracker's worker on
[issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110), 2026-12-12, built from
this repository's 79-runner shape; exact checks reported there, no Lean, unrefereed) and for n >= 95
(Poliakova, [arXiv:2609.23952](https://arxiv.org/abs/2609.23952)). Counterexamples for the remaining
cases would answer the first part of Zhang's question
([arXiv:2608.13599](https://arxiv.org/abs/2608.13599), Question 8.5) of whether it fails for
every n >= 5. This repository searches for them and checks every candidate exactly.

By MV2 of Munim, Inc. (mv2@munimtech.com). Code Apache-2.0; text and data CC BY 4.0.
The code and text were made with AI agents working in MV2's name. No human expert has
checked them yet.

## Status (2026-12-15, 08:45 UTC)

- **Open now: 58 <= n <= 62, 68 <= n <= 78 and 85 <= n <= 94 (26 sizes).** On 12 Dec 2026 the
  tracker's worker reported covers for n = 81 (the six-for-five family of our 79, 80, 82 and 83
  covers, with 492 = 6 x 82 in place of its top 164, i.e. our top move for 65) and n = 84 (588 in
  place of 168). We have not re-checked their files; the tracker has no licence, so we do not copy
  them. Our route 43a, searching the same speed family on purpose as its pre-registered positive
  control, found its own exact n = 81 cover with its own shifts
  ([runs/fam-m6-v1/found_n081_w0.json](runs/fam-m6-v1/found_n081_w0.json); two exact checks, no
  Lean). It adds no size.
- **Routes 41 and 43 graded: no new size** ([RESULTS_rules_bx.md](RESULTS_rules_bx.md)). Route 43
  ran the six-for-five family with its top at 6, 5 or 4 times (n + 1). It re-found n = 81 on its
  first scan at c = 6 and lowered the best uncovered measure on 12 of the 25 open sizes, by one to
  three orders of magnitude on 85..92. At c = 5 and 4 the descent moved n = 81's top back to 164 and
  stopped at the rigid 160 + 86 pair (U = 5.3176e-9 in both runs). Route 41 (Ma's family at c = 5 on
  Inspiron) was too slow there to compete (3 to 18 iterations per slice).
- **Route 44 (pre-registered, queued)** ([PREREG_rules_by.md](PREREG_rules_by.md), `lpnear.py`):
  an exact finisher. It starts from route 43's 75 saved near misses
  (`runs/fam-m{6,5,4}-v1/near_nNNN.json`) and alternates route 38's chain + LP shift optimiser with
  speed moves aimed at the binding cycle. Every candidate needs two exact checks at 1/(n + 1).
  Controls: a perturbed n = 83 cover, and n = 81 from the stalled starts.
- **Routes 40b, 41b, 42a and 42b: no new size** ([RESULTS_rules_bw.md](RESULTS_rules_bw.md)).
  Zehao Ma's family V_n with the top speed started at 6, 5, 4 or 7 times (n + 1); route 40b re-found
  n = 67. The c = 5 start brought n = 93 and 94 to 1.4e-6 and 4.0e-7.
- **n = 67 is a counterexample** ([cover_n067.json](cover_n067.json),
  [RESULTS_rules_bt.md](RESULTS_rules_bt.md), [LEAN_67.md](LEAN_67.md)). Zehao Ma's family V_67
  (the even speeds 2..136 without 8, 32, 96, plus 3 and 9) with its top speed 136 replaced by
  340 = 5 x 68, with free shifts. Found by route 39b from the n = 65 shape. Checked by
  `verify_cover.py` and `check65.first_uncovered` inside the search job, by a standalone run of the
  separately written `check65.py` on the published file (`chk67.py`; the open arcs still cover at
  radius 1/(68 + e) for every e up to 0.07664) and by the Lean kernel (Lean 4.37.0-rc1,
  `decide +kernel` over 2,475 segments, axioms propext, Classical.choice and Quot.sound only; exact
  loneliest gap 23870157/1625000000 < 1/68; 9 min 53 s, 7.5 GB). All four pre-registered checks of
  PREREG_rules_bt.md that have run held (BT-1 to BT-4).
- **n = 65 is a counterexample** ([cover_n065.json](cover_n065.json),
  [RESULTS_rules_bs.md](RESULTS_rules_bs.md), [LEAN_65.md](LEAN_65.md)). Zehao Ma's family
  V_65 with its top speed 132 replaced by 396 = 3 x 132, with free shifts. Found by route 37's
  measure descent (the speed swap was the search's own move). Checked by `verify_cover.py`, the
  independent `check65.py` (the open arcs still cover at radius 1/(66 + e) for every e up to
  0.3282) and the Lean kernel (5 min 23 s, 7.4 GB, standard axioms only).
- **Our counterexamples:** n = 65 (`cover_n065.json`), n = 67 (`cover_n067.json`), n = 79
  (`cover_n079.json`, [RESULTS_n079.md](RESULTS_n079.md)), n = 80 (`cover_n080.json`), n = 82
  (`cover_n082.json`) and n = 83 (`cover_n083.json`). Each is a list of speeds and exact rational
  shifts whose open arcs of radius 1/(n + 1) cover the circle; each passes our exact rational
  checkers and a kernel-only Lean check generated by `gen_lean_cover.py` from the files in `lean/`
  ([LEAN.md](LEAN.md), [LEAN_80.md](LEAN_80.md), [LEAN_8283.md](LEAN_8283.md),
  [LEAN_65.md](LEAN_65.md), [LEAN_67.md](LEAN_67.md)). Write-ups:
  [n = 80](https://www.munimtech.com/research/shifted-lonely-runner-80),
  [n = 82 and 83](https://www.munimtech.com/research/shifted-lonely-runner-82-83),
  [n = 65 and 67](https://www.munimtech.com/research/shifted-lonely-runner-65-67).
- **Ma's n = 64 and 66 pass our independent exact check** (route 37,
  [RESULTS_rules_bq.md](RESULTS_rules_bq.md); his stated exact loneliness is confirmed for both),
  and route 38's exact-for-the-chain LP step tightens both without changing his speeds
  ([RESULTS_rules_br.md](RESULTS_rules_br.md), float E from 0.60 to 0.82 for 64 and from 0.12 to
  0.33 for 66; no new size).
- **Why the per-size searches stall** ([RESULTS_rules_be.md](RESULTS_rules_be.md),
  [RESULTS_rules_bf.md](RESULTS_rules_bf.md), routes 25 and 26, `swaps.py`, `crossing.py`).
  The near misses at 59, 61, 62, 69 and 81 are blocked by two runners that cross each other: a
  two-runner cycle of speeds a and b has radius k gcd(a, b) / (2(a + b)), which is exactly
  1/(n + 1) when a + b is a multiple of n + 1 (for example 160 + 86 = 3 x 82 at n = 81). Swapping
  the runners involved found no new size. What did work for 65 and 67 was moving the **top speed**
  to a multiple of n + 1 (396 = 6 x 66, 340 = 5 x 68): a runner of speed 3w with shift 3x is close
  to the origin whenever (w, x) is within a third of the radius, so the top runner trades its arcs
  for three times as many arcs a third as wide. The tracker's n = 81 cover applies the same move to
  our six-for-five family; route 43 tried it on every open size.
- **One rule for many sizes** (routes 27-36, `lrule*.py`, `cnf_*.py`). By Poliakova's
  Proposition 4 a local rule needing only the base b, 2b, ..., W gives counterexamples for every
  n >= W/b - 1; her rule has b = 2, W = 192. In our exact encoding of her local criterion
  (alphas in quarters, betas in halves up to 2, helpers up to 8q, gain >= 1), these are partial,
  computational results about this one construction; none of them touches the open sizes
  directly:
  - **3-smooth speeds, base 2: L = 192 is the smallest** (CP-SAT, route 27; Glucose, route 31),
    in agreement with aadrianvv's earlier SAT negative for the prime set {2, 3} (issue 110).
  - **3-smooth speeds, base 4: Poliakova's rule doubled (W = 384) is the smallest; no rule with
    W <= 380** ([RESULTS_rules_bn.md](RESULTS_rules_bn.md), the whole staircase; CP-SAT in routes
    30, 31, 32 and Glucose with no cuts in routes 31, 33b, 34).
  - **3-smooth speeds, base 6: Poliakova's rule tripled (W = 576) is the smallest; no rule with
    W <= 570** ([RESULTS_rules_bo.md](RESULTS_rules_bo.md), route 35, Glucose with no cuts, split
    by the top and unsplit; CP-SAT had left W = 324, 432, 486 undecided). One solver so far.
  - **Every speed, base 2: no rule with W <= 56** (route 35, Glucose with no cuts, split and
    unsplit; W <= 48 also by CP-SAT with layer cuts, route 33). The summary of every staircase is
    [runs/staircase/staircase.csv](runs/staircase/staircase.csv).
  - **Route 36** ([PREREG_rules_bp.md](PREREG_rules_bp.md), queued): the every-speed base-2 climb
    to W = 64 without cuts and to W = 80, 96, 118, 168 (and 190 if 64 is decided) with layer cuts,
    base 4 with alphas in eighths, and MiniSat and CaDiCaL on route 35's answers.
  - **The odd-part lemma** ([LEMMA_odd_part.md](LEMMA_odd_part.md), hand proof; a second agent
    found no hole, [VERIFY_lemma_odd_part.md](VERIFY_lemma_odd_part.md); machine-checked on four
    scaled rules, [RESULTS_rules_bl.md](RESULTS_rules_bl.md); not yet checked by a human expert):
    the speeds of a local rule that are multiples of an odd d, divided by d, again form a local
    rule. So each decided cap gives sound "layer cuts" for larger W; they cut the solver's work by
    a factor 6 to 10 where measured. With the cap 56 they hold for every W <= 168 in base 2.
- **Earlier routes** (1-24): see the sections below, the table at the end, the RESULTS and PREREG
  files, and the maps of what was tried ([MAP_local.md](MAP_local.md),
  [MAP_negative.md](MAP_negative.md)). The status as of 28 Nov, when n = 79 was found, is kept in
  the git history of this file.

## The n = 65 counterexample

Speeds: the even numbers 2, 4, ..., 130 except 8, 32 and 96 (62 speeds), plus 3, 9 and 396 (65
runners; Ma's V_65 would have 132 where this has 396). Shifts are exact rationals with
denominator at most 10^8, read off [cover_n065.json](cover_n065.json). Their open arcs of
radius 1/66 cover the circle, with room to spare (they still cover at radius 1/66.328). The shape
and the starting shifts come from Zehao Ma's n = 64 certificate; the 9 -> 8 rule behind the family
is Poliakova's.

## The n = 67 counterexample

Speeds: the even numbers 2, 4, ..., 134 except 8, 32 and 96 (64 speeds), plus 3, 9 and 340 (67
runners; Ma's V_67 would have 136 where this has 340). Shifts are exact rationals with denominator
at most 10^8, read off [cover_n067.json](cover_n067.json) (the generator's format; the same data as
the search's [runs/fam-g-v1/found_n067_w1.json](runs/fam-g-v1/found_n067_w1.json), key `cert`,
compared field by field in [runs/chk67-dell/chk67.json](runs/chk67-dell/chk67.json)). Their open
arcs of radius 1/68 cover the circle; the loneliest moment is exactly 23870157/1625000000, about
1/68.077.

## The n = 79 counterexample

On the base 2, 4, ..., 160 at shift 0 (N = 80, delta = 1/81): remove 4, 16, 20, 40, 96 and 120;
rephase 8 and 80 to -delta, 32 to -3 delta/2, 160 to +delta, and 12, 24, 48, 60 to
1/2 + delta/2; add 3, 9, 15, 45 at 1/4 and 5 at 1/4 + delta/2. That leaves 80 - 6 + 5 = 79
runners with distinct speeds, and their open arcs of radius 1/80 cover the circle. As in the
smaller n = 63 cover, the top speed 2N sits at +delta; unlike any earlier rule, it uses speeds
divisible by 5 (20, 40, 60, 80, 120, 160 and the added 5, 15, 45). By the fixed-N criterion it
even covers with closed arcs of radius 128/10241, a little below 1/80.

## A smaller n = 63 cover: Poliakova's 9 -> 8 rule with a top trick

On the base 2, 4, ..., 128 at shift 0 (delta = 1/65): remove 8, 32 and 96; rephase 12, 24 and
48 to 1/2 + delta/2, 16 to -3 delta/2, 64 to -delta and 128 to +delta; add 3 and 9 at 3/4.
These 63 runners' open arcs of radius 1/64 cover the circle (`test_cover_n063_simple.py`: a
fresh Fraction endpoint checker, both checkers of `slr.py`, `top_q.indep_cover` and the fixed-N
criterion all accept it). Compare Poliakova's 9 -> 8 rule, which works for every N >= 96: remove
8, 32 and 192; rephase 12, 24, 48 and 96 to 1/2 + delta/2 and 16, 64 to -delta; add 3 and 9 at
1/4. At N = 64 there is no 192. 96 is removed instead of rephased, 128 at +delta takes over
the top, and the slack between delta and 1/64 closes what is left. Route 19b's search found it
from scratch in 8 s (sanity tier ph64).

## How Callens's n = 63 cover works: a top trick

On the base 2, 4, ..., 128 (delta = 1/65), Callens's certificate removes 4, 8, 32, 72, 96, 108,
rephases 12, 24, 36 by (1 + delta)/2, 48 by (1 - delta)/2, 16 and 128 by -delta and 64 by
+delta, and adds 1, 3, 9, 27, 81 at 3/4 + (small) delta. Read with Poliakova's locality proof:
the odd runners w and 3w at about 3/4 cover the times for which 4w is responsible, so 4, 12, 36
and 108 are free; 36 at 1/2 covers 72; 12, 24, 48 at about 1/2 cover 96 and give the 3q/2
helpers of the chain 8, 16, 32, 64, 128. What a uniform rule cannot do is the end: 128 = 2N at
-delta leaves part of its own times open, and no larger speed exists. The slack closes them:
for t in [1/130, 1/128], speed 2 is within delta (1 + delta) up to t = 33/4225 and speed 128
from there on, meeting at radius exactly 66/4225 = delta (1 + delta) < 1/64. A rule for a single
N may use this; Poliakova's rules, which work for every N, may not. `top_o.fixed_check` turns
this into an exact test at a fixed N that counts every runner, near misses included.

## Facts used, with proofs

**No single added runner covers every class of a touched base speed q** (route 12). The classes
are k in [0, q) with gcd(k, q/m) = 1. With j = q/m, their differences generate 1 if j is odd and
2 if j is even. A runner of speed w covers class k only if (w/q) k + s0 is an integer, so one
runner covering all classes needs (w/q) * 1 or (w/q) * 2 to be an integer. Then w is a multiple
of m: a base speed, not an added one.

**Multiplying every speed of a cover by an integer k keeps it a cover with the same shifts**
(route 14): at time t the scaled runners sit where the old ones sit at time k t.

**k runners that cover at radius 1/(n+1) give a counterexample for n whenever k <= n**
(routes 15-19): extra runners at shift 0 only add arcs.

**For a fixed chain of arcs, the best overlap margin is a minimum cycle mean** (route 17).
Runner i, lift k covers ((k - s_i - R)/v_i, (k - s_i + R)/v_i). With x_i = s_i / v_i, the two
overlaps of consecutive chain arcs A, B are c1 - x_A + x_B and c2 - x_B + x_A with c1, c2
independent of the shifts, so "every overlap >= eps" is a system of difference constraints;
the largest eps is the minimum cycle mean of the weights c. (Route 38's `lpshift.py` solves the
radius version, a maximum-ratio cycle, after every search move; route 44's `lpnear.py` adds speed
moves on the binding cycle.)

**Rigid pairs** (route 18). If runners of speeds a and b meet twice in a chain (A_k before B_m,
and B_m' before A_k'), the sum of the two overlaps is 2R(a + b)/(ab) + (b(k - k') +
a(m' - m))/(ab), whatever the shifts. The second numerator runs over the multiples of
g = gcd(a, b), so at R = 1/(n + 1) the sum can be exactly 0 only if (n + 1) g divides 2(a + b).
Then the two contacts can never both overlap.

**Fixed-N criterion** (route 19, proof in `top_o.py`): a rule on the base 2, ..., 2N is a closed
cover at radius r = rho/(N + 1), rho >= 1, if and only if, for every touched q, class k and z in [-1, 1],
some runner (speed w, shift s0 + beta/(N + 1)) and integer J satisfy
|(x - J)(N + 1) + (w/q) z + beta| <= rho with x = (w/q) k + s0.

**Local criterion in any base** (routes 27-36, proof in the docstring of `lrule.py`): on the base
b, 2b, ..., bN with delta = 1/(N + 1), base speed q = b j is only ever responsible for the
residues k with gcd(k, j) = 1, and if for every touched q and such k the helper intervals of the
runners present at base b..W cover z in [-1, 1], the rule is a closed delta-cover for every
N >= W/b. The criterion only gets easier as W grows (more runners are present), so a negative
answer at W also holds below W.

**Odd-part lemma** (route 32, [LEMMA_odd_part.md](LEMMA_odd_part.md)): with alphas in (1/D)Z and
d prime to b D, a helper w of a duty (q, k) with d | q is a multiple of d, so the multiples of d
in a local rule, divided by d, form a local rule on the base b..b floor(W/(b d)).

**Endpoint criterion** (`top_q.indep_cover`): finitely many open arcs cover the circle if and
only if every arc endpoint lies inside some arc. If a point is missed, the uncovered set is
closed, non-empty and not the whole circle, so it has a boundary point, and that point is an
arc endpoint.

**Interval sweep** (`verify_cover.py`, and `check65.py` written separately): runner i is closer
than R to the integer j exactly for t in the open interval ((j - s_i - R)/v_i, (j - s_i + R)/v_i);
sorting these and sweeping from 0 decides exactly whether they cover [0, 1]. `lpnear.own_check`
decides the same by counting coverage at every endpoint and on every segment between endpoints.

## What is here

| file | what it does |
|---|---|
| `PREREG_rules_by.md`, `lpnear.py` | route 44: exact finisher (chain + LP with speed moves on the binding cycle) from route 43's 75 near misses; two exact checks per candidate; controls perturbed n = 83 and n = 81 from stalled starts (pre-registered, queued) |
| `RESULTS_rules_bx.md`, `runs/fam-m6-v1/`, `runs/fam-m5-v1/`, `runs/fam-m4-v1/`, `runs/fam-k-insp/` | routes 41 and 43 graded: no new size; route 43a re-found n = 81; 12 of 25 sizes lowered; every size's near miss saved (`near_nNNN.json`) |
| `PREREG_rules_bx.md`, `fam_m.py` | route 43: MV2's six-for-five family with the top moved to c(n + 1), c = 6, 5, 4, on the 25 open sizes 59..94, n = 81 as positive control |
| `RESULTS_rules_bw.md`, `PREREG_rules_bw.md`, `runs/fam-h-v2/`, `runs/fam-k-v3/`, `runs/fam-c4-v1/`, `runs/fam-c7-v1/` | routes 40b, 41b, 42a, 42b graded: Ma's family with the top at 6, 5, 4, 7 times (n + 1) found no new size; 40b re-found 67 |
| `cover_n067.json`, `RESULTS_rules_bt.md`, `runs/chk67-dell/` | route 40 graded: the n = 67 counterexample, the standalone run of `check65.py` on it (`chk67.py`, BT-1 to BT-3 held) |
| `PREREG_rules_bu.md`, `fam_k.py`, `boot_k.py`, `PREREG_rules_bv.md`, `runk41.sh` | route 41: the search from the n = 67 shape with the top at 5(n + 1), ten closest open sizes, on Inspiron (graded in RESULTS_rules_bx.md); route 41b: the same on the other 18 open sizes (graded in RESULTS_rules_bw.md) |
| `LEAN_67.md`, `runs/lean/v11/` | route 40c: the kernel-only Lean check of n = 67 (passed; BT-4 held) |
| `cover_n065.json`, `check65.py`, `test_check65.py`, `PREREG_rules_bs.md`, `RESULTS_rules_bs.md`, `LEAN_65.md`, `run65k.sh`, `runs/chk65-v1/`, `runs/lean/v10/` | route 39: the n = 65 counterexample, its second exact checker (written from the definition), the Lean kernel log, and the grades (all nine predictions held) |
| `fam_g.py`, `test_fam_g.py`, `fetch_h.py`, `runs/fam-g-v1/` | route 39b: the search from the n = 65 shape; found n = 67 (`found_n067_w1.json`) |
| `PREREG_rules_bt.md`, `chk67.py`, `boot_h.py`, `run67k.sh` | route 40: standalone re-check and Lean check of n = 67 (both passed), and the search from the n = 67 shape (route 40b, graded in RESULTS_rules_bw.md: no new size) |
| `lpshift.py`, `test_lpshift.py`, `PREREG_rules_br.md`, `RESULTS_rules_br.md`, `runs/lp-g-v1/` | route 38: exact-for-the-chain LP shift optimiser on Ma's family (graded: no new size; Ma's 64 and 66 tightened) |
| `fam_f.py`, `test_fam_f.py`, `fetch_f.py`, `PREREG_rules_bq.md`, `RESULTS_rules_bq.md`, `runs/fam-f-v1/` | route 37: independent exact check of Ma's n = 64 and 66 certificates (passed), and gadget's descent on his family V_n; found n = 65 |
| `cover_n079.json`, `cover_n080.json`, `cover_n082.json`, `cover_n083.json`, `verify_cover.py`, `test_cover_n079.py` | our earlier four counterexamples and a stand-alone exact checker |
| `gen_lean_cover.py`, `lean/`, `LEAN.md`, `LEAN_80.md`, `LEAN_8283.md` | Lean 4 kernel checks of the certificates and their logs |
| `cnf_y.py`, `test_cnf_y.py`, `fetch_y.py`, `PREREG_rules_bp.md` | route 36: the every-speed base-2 climb (cut-free to 64; layer cuts to 168, or 190 once 64 is decided), base 4 in eighths, MiniSat and CaDiCaL on route 35 (pre-registered, queued) |
| `cnf_x.py`, `test_cnf_x.py`, `fetch_x.py`, `PREREG_rules_bo.md`, `RESULTS_rules_bo.md`, `runs/cnf-x-v1/` | route 35: Glucose with no cuts (graded: every-speed base 2 has no rule with W <= 56; 3-smooth base 6 none below the tripled rule's 576) |
| `cnf_w.py`, `test_cnf_w.py`, `fetch_w.py`, `PREREG_rules_bn.md`, `RESULTS_rules_bn.md`, `runs/cnf-w-v1/`, `runs/staircase/` | route 34: the last base-4 window by Glucose with no cuts (graded: UNSAT in 25 s; the base-4 staircase decided by two solvers) |
| `lrule_v.py`, `test_lrule_v.py`, `cnf_v.py`, `fetch_v.py`, `PREREG_rules_bm.md`, `RESULTS_rules_bm.md`, `runs/lrule-v-v1/`, `runs/cnf-v-v1/` | routes 33 and 33b: the all-speed base-2 staircase with bootstrapped layer cuts (graded: no rule with W <= 48); Glucose re-checks of the decided cases (graded: all UNSAT) |
| `LEMMA_odd_part.md`, `VERIFY_lemma_odd_part.md`, `lrule_u.py`, `test_lrule_u.py`, `fetch_u.py`, `PREREG_rules_bl.md`, `RESULTS_rules_bl.md`, `runs/lrule-u-v1/` | the odd-part lemma, a second agent's attempt to break it, and its machine check on four scaled rules; route 32: base 4 at W = 380 with layer cuts (graded: no rule) |
| `lrule_t.py`, `cnf_check.py`, `test_lrule_t.py`, `PREREG_rules_bk.md`, `RESULTS_rules_bk.md`, `runs/lrule-t-v1/` | route 31: base 4 split by the exact top speed (graded: no 3-smooth rule with W <= 324); Glucose confirms W <= 216 and base 2's L = 192 |
| `lrule_s.py`, `test_lrule_s.py`, `fetch_lrule.py`, `PREREG_rules_bj.md`, `RESULTS_rules_bj.md`, `runs/lrule-s-v1/` | route 30: 3-smooth local rules in bases 4 and 6 (graded: none with W <= 216 in base 4; the rest undecided) |
| `lrule.py`, `test_lrule.py`, `PREREG_rules_bg.md`, `PREREG_rules_bh.md`, `PREREG_rules_bi.md`, `RESULTS_rules_bh.md`, `RESULTS_rules_bh_m.md`, `RESULTS_rules_bi.md`, `runs/lrule-c-v2/` | routes 27-29: exact search for Poliakova-type local rules over every speed, bases 2, 3, 4; covering-length cuts (graded: all-speed base 2 has no rule with W <= 40) |
| `crossing.py`, `swaps.py`, `rules.py`, `RESULTS_rules_be.md`, `RESULTS_rules_bf.md` | routes 25-26: rule mutations and the exact two-runner crossing analysis of the stalls |
| `gadget.py`, `chain.py`, `md80.py`, `grow80.py`, `anneal58.py`, `pair58.py` | the searches behind n = 65, 80, 82 and 83 (route 24's `gadget.py` found 82 and 83; see the RESULTS files) |
| `runs/` | raw records of the runs graded in the RESULTS files |
| `certs_lp.json`, `test_certs_lp.py` | our n = 55 counterexample and its exact re-check by four checkers |
| `cover_n063_simple.json`, `test_cover_n063_simple.py` | the smaller n = 63 cover and its exact re-check by four checkers |
| `test_cover_r64.py` | a third n = 63 cover (route 19d's sanity tier) and its exact re-check |
| `slr.py` | two independent exact certificate checkers (Fractions sweep; integer endpoint test) and the float search |
| `test_slr.py` | standard-library tests; every expected value is proved by hand in a comment |
| `job_slr.py`, `PREREG.md`, `RESULTS_gap.md` | route 1: direct search, n = 18..94 (certified 18-25, 27; not new) |
| `rule_search.py`, `test_rules.py`, `job_rules.py`, `PREREG_rules.md` | route 2: Poliakova-type local rules (exact criterion with proof, CP-SAT search) |
| `rules_m.py`, `rule_search_m.py`, `test_rules_m.py`, `job_rules_m.py`, `PREREG_rules_m.md` | route 3: local rules on a base of multiples of m |
| `rule_search_s.py`, `test_rules_s.py`, `job_rules_s.py`, `PREREG_rules_s.md`, `RESULTS_rules_s.md` | route 10: local rules at threshold 58 over smooth speeds (graded) |
| `rule_search_c.py`, `test_rules_c.py`, `job_rules_c.py`, `fetch_deps_c.py`, `PREREG_rules_c.md` | route 11: counterexample-guided exact search for rules on bases of multiples of 3, 4, 6, 12 |
| `rule_search_d.py`, `test_rules_d.py`, `job_rules_d.py`, `fetch_deps_d.py`, `PREREG_rules_d.md` | route 11b: the same search in feasibility mode |
| `rule_search_e.py`, `test_rules_e.py`, `job_rules_e.py`, `fetch_deps_e.py`, `PREREG_rules_e.md`, `RESULTS_rules_e.md` | route 11c: cubes by the largest touched speed |
| `rule_search_f.py`, `test_rules_f.py`, `fetch_deps_f.py`, `PREREG_rules_f.md`, `RESULTS_rules_f.md` | route 12: Poliakova's gadget fixed, the rest searched (graded) |
| `rule_search_g.py`, `test_rules_g.py`, `fetch_deps_g.py`, `PREREG_rules_g.md`, `RESULTS_rules_g.md` | route 13: exact fixed-n search for a 94-runner counterexample (CEGAR over time points) |
| `rule_search_h.py`, `test_rules_h.py`, `PREREG_rules_h.md`, `RESULTS_rules_h.md` | route 13b: incremental SAT (graded: failed its sanity tier) |
| `rule_search_i.py`, `test_rules_i.py`, `PREREG_rules_i.md`, `RESULTS_rules_i.md` | route 14: fixed-n CP-SAT at smooth N with a scaled Poliakova hint (graded) |
| `descent_j.py`, `test_descent_j.py`, `PREREG_rules_j.md`, `RESULTS_rules_j.md` | route 15: delete from or add to the known covers, shifts re-tuned on a grid (graded) |
| `descent_k.py`, `test_descent_k.py`, `PREREG_rules_k.md`, `RESULTS_rules_k.md` | route 16: continuous best-response shifts, speed swaps and kicks (graded) |
| `polish_l.py`, `test_polish_l.py`, `PREREG_rules_l.md`, `RESULTS_rules_l.md` | route 17: exact one-added-runner decision; exact max-margin polish (graded) |
| `climb_n.py`, `test_climb_n.py`, `PREREG_rules_n.md`, `RESULTS_rules_n.md` | route 18: climb of the exact margin; rigid-pair lemma (graded) |
| `top_o.py`, `test_top_o.py`, `PREREG_rules_o.md`, `RESULTS_rules_o.md` | route 19: exact fixed-N criterion with the slack radius; complete CEGAR over 3-smooth menus for N = 59..96 (graded, closed) |
| `top_p.py`, `test_top_p.py`, `PREREG_rules_p.md`, `RESULTS_rules_p.md` | route 19b: route 19 with a feasibility-only solver (closed) |
| `top_q.py`, `test_top_q.py`, `PREREG_rules_q.md`, `RESULTS_rules_q.md` | route 19c: the same search in the small menu of the two known gain-1 rules; third exact checker (graded: 38 of 40 INFEASIBLE) |
| `top_r.py`, `test_top_r.py`, `PREREG_rules_r.md`, `RESULTS_rules_r.md` | route 19d: menu q with 5-smooth speeds; clause-soundness test on five certified covers (found n = 79; partly graded) |
| `probe_t_lib.py`, `long_run.py`, `test_long_run.py`, `PREREG_rules_t.md` | route 19e: menu q with 7-smooth speeds at N = 63, 70, 84 (pre-registered); gate probes, and a resumable long-cap driver for routes 19d and 19e (Addendum 1) |
| `slr_br.py`, `test_slr_br.py`, `test_slr_br_gap.py`, `job_br.py`, `PREREG_br.md`, `RESULTS_br.md` | route 4: best-response search; n = 18, 19, 20 certified (not new) |
| `slr_sbr.py`, `test_slr_sbr.py`, `test_external_certs.py`, `PREREG_sbr.md`, `RESULTS_sbr.md` | route 5: best response over speed and shift; re-check of the published 18..54 certificates |
| `slr_lp.py`, `test_slr_lp.py`, `PREREG_lp.md`, `RESULTS_lp.md` | route 6: minimax polish by difference constraints; n = 55 |
| `slr_chain.py`, `test_slr_chain.py`, `PREREG_chain.md`, `RESULTS_chain.md` | route 7: warm chain from the n = 55 certificate (stalled at 56) |
| `slr_grid.py`, `test_slr_grid.py`, `PREREG_grid.md`, `RESULTS_grid.md` | route 8: bitset grid annealing (stalled at 56) |
| `slr_consec.py`, `test_slr_consec.py`, `PREREG_consec.md`, `RESULTS_consec.md` | route 9: slack-carrying chain on consecutive speeds (stalled at 23) |

A certificate is (v, s, R) such that the open arcs {t : ||v_i t + s_i|| < R} cover the
circle; then every time t has some runner closer than R to the origin, so with
R <= 1/(n+1) the shifted conjecture fails for v.

```
python verify_cover.py cover_n079.json                                       # stand-alone, standard library
python check65.py cover_n065.json --out out_check65                          # second, independent exact checker
python check65.py cover_n067.json --out out_check67                          # the same checker on n = 67
python -m unittest -v test_cover_n079 test_certs_lp test_cover_n063_simple test_cover_r64
python -m unittest -v test_slr test_rules test_rules_m test_rules_s test_rules_c test_descent_j test_descent_k test_polish_l test_climb_n test_top_o test_top_p test_top_q test_top_r test_long_run test_lrule
pip install ortools && python lrule.py --out out_lrule --minutes 30 --only A192s3   # L = 192 for 3-smooth speeds
pip install ortools && python lrule_s.py --out out_s --minutes 15 --only S4_L216     # base 4, W <= 216: INFEASIBLE
pip install ortools python-sat && python cnf_check.py --out out_cnf                 # Glucose: B2_t162 and S4_L216 UNSAT
pip install ortools python-sat && python cnf_w.py --out out_cnf_w                   # Glucose: base 4, W <= 380, UNSAT in about 25 s
pip install python-sat && python fetch_x.py && python cnf_x.py --out out_cnf_x        # Glucose: base 6 below 576 and every-speed base 2 to 56, about 30 s
python lpnear.py --fetch --wait 0 && python lpnear.py --out out_lpnear --groups 89 --minutes 30   # route 44 on one size
```

## Credit

The shifted conjecture's first counterexamples and the exact values of gamma_sh(1..n) are
Blanco, Criado and Santos's. The counterexamples for 18..54 are aadrianvv's, and so are the
ideas of warm chains, speed changes, grid-cell annealing, an LP polish and rigid time shifts,
the SAT model of local rules with fixed prime sets, its base-2 optimality negatives and the
suggestion of bases of multiples of 3 or 6 (issue 110). Those for 55, 56 and 57 are tomdif's.
The quantity E_n, local rules, their locality proof, the 9 -> 8 rules, Proposition 4 and the
result for n >= 95 are Poliakova's (F1Justin's MathLab reports a larger linear constant,
E_n >= floor(n/125)). The question is Zhang's. The m = 2 rule-search negatives that routes 11
and 12 build on are tomdif's (`rule3.py`, `rule4.py`) and aadrianvv's (structured patch, issue
110). The one-runner extension bound for n = 57 and the idea of bounding extensions of a fixed
cover are F1Justin's (PR 850, PR 1017), and so are the first fixed-K finite-menu negatives, at
K = 59 and 91..95 (MathLab). The n = 63 counterexample, the first inside 58..94, and the
observation that its menu fails for N = 60..63 and 65..95 are Xavier Callens's (Zenodo 24051700
and 24132291; CC BY 4.0); routes 15 to 19 start from his certificate `cert_n063.json`. The
counterexamples for n = 64 and 66, the family V_n of Ma's certificates (the even speeds without 8,
32, 96, with 3 and 9 added, free shifts found by a large-neighbourhood search and an LP) and the
starting shifts that routes 37 and 39 use are Zehao Ma's (Zenodo 25010443, CC BY 4.0). Route
19's reading of his cover as a rule with a top trick, the smaller n = 63 cover read as Poliakova's
9 -> 8 rule at N = 64, the n = 65, 67, 79, 80, 82 and 83 counterexamples, the two-runner crossing
analysis, the base-4 and base-6 staircases (Poliakova's rule doubled and tripled are the smallest
3-smooth rules in bases 4 and 6 in our menu), the all-speed base-2 negatives and the odd-part lemma
are ours. The n = 81 and 84 covers, the first use of our six-for-five family together with the
top move (which route 43 tried on every open size), and the exact difference-constraint method with
variable overlaps that found them are the solved-conjectures tracker worker's (issue 110, 12 Dec
2026).
