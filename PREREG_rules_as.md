# Pre-registration, gate probe Z5: delete one and add two (toward n = 80 and 64), delete two and add one on the 63-runner cover (toward n = 62)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~19:50 UTC), before any
run of the code. Graded in RESULTS_rules_as.md.

## Status when written

Open sizes for the shifted Lonely Runner Conjecture: 58..62, 64..78, 80..94 (known: 5..57, 63
by Callens, 79 by us in [cover_n079.json](cover_n079.json), and n >= 95 by Poliakova, arXiv
2609.23952; issue 110 of 1337isnot1337/solved-conjectures and arXiv re-checked 2 Dec 2026, 19:20
UTC, nothing newer). Gate probe Z4 ([RESULTS_rules_ar.md](RESULTS_rules_ar.md)) closed three
exact local routes from cover_n079 and proved the mirror lock between runners 10 and 152.

## Part D: delete two, add one on the 63-runner cover, toward n = 62

[cover_n063_simple.json](cover_n063_simple.json) (MV2's own 63-runner cover, Poliakova's 9 -> 8
rule with the top trick; n = 63 itself is Callens's case) is embedded in
[probe_z5_lib.py](probe_z5_lib.py) and re-checked to cover at 1/64. Then
`probe_z4_lib.pair_scan`, unchanged from Z4 (where its sanity tiers passed), decides exactly and
completely whether two of its runners can be replaced by one runner of any speed and shift so that
the 62 runners cover with open arcs of radius 1/63. Sanity: S4 and S5 of PREREG_rules_ar.md, re-run.

## Part E: delete one, add two (route d1a2), toward n = 80 and n = 64

Question: does some runner u of a cover and two new runners (v1, s1), (v2, s2) exist such that the
other runners plus the two new ones cover with open arcs of radius 1/(n+1)? E80: cover_n079 at
1/81 (n = 80); E64: cover_n063_simple at 1/65 (n = 64). Added speeds are at most 324 (E80) and 260
(E64), twice the base N + 1; the shifts are any reals. The added speeds must differ from the kept
speeds (the deleted speed may come back at a new shift).

Method, all exact (`d1a2` in probe_z5_lib.py):
1. Point filter (necessary, independent of u): the uncovered set U of all the runners only grows
   when u is deleted, so each isolated point of U must lie in an arc of v1 or of v2. For each
   speed, the maximal point sets one arc can hold are computed in integer arithmetic; a pair
   survives only if two such sets cover every point.
2. `cover2` on U itself (necessary): an exact decision of whether two runners of speeds v1, v2 can
   cover a set of closed components. It sweeps s1 over the cells between breakpoints; on each cell
   the s2-constraints have slopes 0 or v2/v1 only, so feasibility is four linear inequalities in s1
   after a lift that is provably right on sub-cells of width at most 1/(8 v2/v1) (R < 3/16).
3. For every u, an exact measure bound (two runners cover at most 4RL + 4R(1/v1 + 1/v2) of an
   interval of length L), then `cover2` on U_u. Any shifts found are re-checked by the independent
   exact sweep z2.covers.

Sanity tiers, which must pass before a negative counts:
- **S6** (brute force): on 8 small instances, 8 speed pairs each, every pair of shifts on a 24 x 24
  grid (shift 0 included) that covers must be matched by cover2 (no false negative), every cover2
  witness must pass the exact sweep (no false positive), with at least one grid positive (speeds
  1..4 plus 5 and 6 at radius 1/7 + 1/1000 is one by construction).
- **S7** (cover by construction): speeds 1..4 at shift 0 plus 7 at 1/3, radius 1/7 + 1/1000;
  deleting 7 and adding 5 and 6 must be found and verified.

Run: gate probe Z5 (test_probe_z5.py, budget 420 s), reported through the publish ledger; library
tests (test_probe_z5_lib.py) gate the library commit.

## Predictions

| id | prediction | prob. |
|---|---|---|
| AS-S0 | test_probe_z5_lib.py passes in the gate on the first try | 55% |
| AS-S45 | S4 and S5 pass again | 95% |
| AS-S6 | S6 passes | 75% |
| AS-S7 | S7 passes | 80% |
| AS-D0 | the embedded 63-runner cover covers at 1/64 | 95% |
| AS-D1 | FOUND62: an exactly verified 62-runner cover at 1/63 | 2% |
| AS-D2 | part D completes with no capped pairs and NONE62-d2a1 | 80% |
| AS-E1 | E80: fewer than 1,000 speed pairs pass the point filter | 55% |
| AS-E2 | E80 completes within the budget with NONE80-d1a2 | 55% |
| AS-E3 | FOUND80: an exactly verified 80-runner cover at 1/81 | 2% |
| AS-E4 | E64 runs and completes with NONE64-d1a2 | 35% |
| AS-E5 | FOUND64 | 2% |

Grading rules. A negative counts only if its sanity tiers passed and its part is complete; it is
then an exact statement about one move type on one configuration with the stated speed cap. A
FOUND is re-checked by verify_cover.py, then by Lean's kernel (gen_lean_cover.py version 5), and
the closest records are read in full before any public claim. Nothing about the original Lonely
Runner Conjecture follows either way.

## Limits

Two fixed configurations, one move type each, added speeds capped in part E. Part E's cap is a
real limit: a very fast added runner with tiny arcs is not excluded.
