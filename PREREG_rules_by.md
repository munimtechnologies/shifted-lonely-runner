# PREREG_rules_by: route 44, an exact finisher from route 43's near misses

Written 2026-12-15 (about 08:40 UTC), before any route-44 job ran anywhere. Written in a run with no
shell: `lpnear.py` is desk-checked only. It imports route 38's `lpshift.py` (committed; it ran
without errors in `slr-lp-g-v1`) for the chain, the LP, the kicks and the float radius. Made with
AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence:
CC BY 4.0 (text), Apache-2.0 (code).

## Why

Route 43 ([RESULTS_rules_bx.md](RESULTS_rules_bx.md)) saved the best configuration of every open
size 59..62, 68..78, 85..94 at c = 6, 5 and 4: 75 near misses with uncovered measure 6.3e-8 to
3.2e-3 at radius 1/(n + 1.001). Measure descent moves shifts in small steps and stalls. For a fixed
cyclic chain of overlapping arcs, the best shifts are the solution of a difference-constraint LP
whose optimum radius is a maximum ratio cycle. Route 38's `lpshift.py` solves that LP. Route 38 ran
it only on Zehao Ma's family with shift moves, and two-runner obstructions held every size there at
E <= -6 ([RESULTS_rules_br.md](RESULTS_rules_br.md)). The tracker's worker found n = 81 and 84 with
an exact difference-constraint method (issue 110). Route 44 joins the two: chain + LP started from
our own near misses, plus speed moves.

E = 1/r - (n + 1), r the float covering radius. E > 0 means the open arcs of radius 1/(n + 1)
cover the circle.

## Method (`lpnear.py`)

- Per size, the up-to-three near files are each descended by chain + LP. Then, in 15-minute slices
  per size, round robin until the deadline:
  - 70% of moves: lpshift's kick (perturb 1 to 12 shifts, or take a randomised chain), then
    chain + LP descent;
  - 30% of moves: a **speed move**. Pick a runner on the binding cycle of the chain LP (80%) or any
    runner. Give it a new speed: a nearby speed, a multiple of n + 1, an even speed up to 2(n + 1),
    or a small odd speed, at most 600 and unused. Its shift is set so that one of its chain arcs
    keeps its centre. Then descend.
  - Threshold acceptance (3e-4 relative, shrinking to 0 within a slice).
- Certification: as soon as the float radius is below 1/(n + 1), rational shifts (denominators up
  to 10^6, 10^8, 10^10, then exact) must pass **both** `verify_cover.py` (sweep, committed at
  633f7f5) and `own_check` (coverage counting, written fresh in lpnear.py) at radius exactly
  1/(n + 1), with n distinct positive integer speeds. All found files are re-checked from disk at
  the end.
- Controls: **C1** (both jobs) the two exact checkers accept `cover_n083.json` and reject speeds
  1..n with zero shifts, or the search does not run. **C2** (job b, 10 minutes) every shift of
  `cover_n083.json` is perturbed by N(0, 10^-3), and the finisher must bring it back to a certified
  cover without speed moves. **n = 81** (known since 12 Dec) is searched first in job a, from route
  43's c = 5 and c = 4 near misses only. Both are the plain six-for-five family stopped at the
  rigid 160 + 86 pair. The c = 6 file is route 43a's cover itself and is left out, so only speed
  moves can reach a cover from these starts.

## Jobs

Both: setup `python lpnear.py --fetch --wait 90` (code at pinned commits; route 43's near files from
`runs/fam-m{6,5,4}-v1/` on main, retried for up to 90 minutes because they are committed right
after this run), then `python lpnear.py --out /out --minutes 420 --slice 900 ...`, 4 CPUs, 1 GB.

- `slr-lpnear-a-v1`, seed 44: groups `81,61,76,73/62,74,60,59/89,71,91/85,86,69`, the control and
  the 13 sizes with the smallest route-43 U.
- `slr-lpnear-b-v1`, seed 144, `--c2 600`: groups `75,78,93/72,68,94/88,90,70/87,92,77`, the other
  12.

n = 58 is not covered (route 43 had no family for it).

## Predictions (graded in RESULTS_rules_by.md)

- **BY-1** C1 passes, both jobs exit 0, and no worker reports an error that stopped a size. 80%.
- **BY-2** C2 certifies the perturbed n = 83 cover again within its 10 minutes. 60%.
- **BY-3** job a certifies n = 81 from the stalled c = 5 / c = 4 starts (a speed move has to break
  the rigid pair). 30%.
- **BY-4** route 44 certifies at least one of the 25 open sizes (both exact checks). 12%.
- **BY-5** for at least 20 of the 25 open sizes, the final best E is above the best E reached by
  the first descent of its starts (the search adds something beyond one LP descent). 70%.
- **BY-6** speed moves improve the best configuration at least once on at least 10 of the 25 open
  sizes. 50%.
- **BY-7** every `found_n*.json` passes both exact checks in the final re-check from disk. 95%.

## How the answer will be read

A found open size is only a candidate. It is called a counterexample only after a standalone run of
`check65.py` on the published file and a kernel-only Lean check, as for 65 and 67, and only if no one
has published that size first (checked again at grading). If BY-2 fails, the LP finisher cannot
recover even a perturbed known cover, and its misses mean little. If BY-2 holds and BY-4 fails,
the near misses are blocked by structure (rigid pairs, a binding cycle the speed moves did not
break), not by poorly placed shifts. Per-size final E values and the speeds changed are reported
either way.

## Limits

This is a heuristic search on wall-clock budgets, not reproducible step for step. A miss says
nothing about whether a size has a counterexample. Float radii only guide the search; only the two
exact checks count.
