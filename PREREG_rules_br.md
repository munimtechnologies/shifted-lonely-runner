# PREREG_rules_br: route 38, an exact-for-the-chain LP shift optimiser on Ma's family V_n

Written 2026-12-10 (about 01:40 UTC), before lpshift.py ran anywhere, while route 37
(fam_f.py, PREREG_rules_bq) was still running. Written in a run with no shell: desk-checked
only. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked
it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Why

Zehao Ma's counterexamples for n = 64 and 66 (solved-conjectures
[issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110), 9 Dec 2026;
[Zenodo 10.5281/zenodo.25010443](https://doi.org/10.5281/zenodo.25010443), CC BY 4.0) use the
family V_n = ({2, 4, ..., 2(n + 1)} without {8, 32, 96}) with {3, 9} added, with shifts found by
a large-neighbourhood search and an LP. Our earlier routes searched shift menus or descended a
float measure; route 19's grid menus failed on the very family where Ma's free shifts worked.
Route 37 points our route-24 heuristic at V_n. Route 38 puts an exact step inside the search
loop: for fixed speeds and a fixed covering chain, the shifts minimising the covering radius are
an LP that can be solved exactly as a maximum-ratio cycle problem. This is the radius version of
our earlier polishes (route 6 `slr_lp.py` and route 17 `polish_l.py` maximised a uniform overlap
margin, a minimum cycle mean, once at the end of a search); the LP-polish idea for this problem
is aadrianvv's (issue 110) and Ma's search uses one too. New here: the radius form, solved after
every move of a large-neighbourhood search, on Ma's family.

## Method (lpshift.py)

Runner i is within r of an integer for t in ((j - s_i - r)/v_i, (j - s_i + r)/v_i). A cyclic chain
of arcs, each overlapping the next and the last overlapping the first moved by one turn, covers
the circle. With w_i = s_i / v_i, "arc (i, j) overlaps arc (i', j')" is the difference
constraint w_i - w_i' <= r (1/v_i + 1/v_i') + (j/v_i - j'/v_i'). For a fixed chain the least
feasible r is the largest ratio -sum(gamma)/sum(alpha) over cycles of the constraint graph;
we get it by Bellman-Ford negative-cycle detection with Dinkelbach steps, and the potentials
give the shifts. Search per size: greedy chain at the current radius, then LP, then repeat
(the radius never rises); kicks (perturb 1-12 shifts, or take a randomised chain) with threshold
acceptance. Starts from Ma's shifts (the nearer of n = 64, 66; Ma's sign convention is chosen by
matching his stated exact loneliness). Floats search; a size counts only when MV2's exact checker
verify_cover.py (Fractions, commit 633f7f5) says the open arcs of radius 1/(n + 1) cover.

Calibration: (a) Ma's two certificates: float loneliness of his own shifts against his stated
exact L, one descent from them, and an exact check of the descended shifts. (b) n = 63 (already
known, Callens; also this repository's cover_n063_simple) for 15 minutes from Ma's 64 template.
Search: the 30 open sizes 58..62, 65, 67..78, 81, 84..94, four workers, 400 minutes, rounds of 7
minutes per size (doubled for the better half after round 1). Job slr-lp-g-v1 (4 CPUs, 1.5 GB).

## Predictions (graded in RESULTS_rules_br.md)

- **BR-1** For both of Ma's certificates, the float loneliness of his shifts matches his stated
  exact L within 1e-9 for one sign convention. 90%.
- **BR-2** One descent from Ma's shifts never raises the radius, and the descended shifts pass
  the exact check at 1/(n + 1), for both n = 64 and 66. 85%.
- **BR-3** For at least one of 64, 66 the descent lowers the radius below Ma's L by more than
  1e-9 (his shifts sit on a 1/10000 grid). 65%.
- **BR-4** The calibration finds a certified n = 63 cover in V_63 within 15 minutes. 35%.
- **BR-5** At least one open size is found and certified exactly. 20%.
- **BR-6** n = 65 is found. 12%.
- **BR-7** test_lpshift passes. 85%.

## How the answer will be read

A found size is a counterexample only after its exact certificate passes verify_cover here and
a second exact checker, then the Lean kernel check on Inspiron (as for 79, 80, 82, 83), before
any write-up. Credit: the family and the n = 64, 66 shifts are Ma's, the 9 -> 8 rule
Poliakova's. Nothing found: this search does not reach the other sizes in this time; it says
nothing about the sizes themselves. The best E = 1/rho - (n + 1) per size is published either way
as near-miss data.

## Limits

One family, one chain-LP local search, float search with exact final checks only. The LP is
exact for a fixed chain, not over all chains.
