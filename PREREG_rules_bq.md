# PREREG_rules_bq: route 37, an independent check of Ma's n = 64 and 66 and their family on every other open size

Written 2026-12-09 (about 20:30 UTC), before fam_f.py ran anywhere. Written in a run with no
shell: desk-checked only. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human
expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Why

On 9 Dec 2026 at 12:04 UTC Zehao Ma reported, on the solved-conjectures tracker
([issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110)), counterexamples to
the shifted Lonely Runner Conjecture for the open sizes **n = 64 and n = 66**, with certificates
and a verifier on Zenodo ([10.5281/zenodo.25010443](https://doi.org/10.5281/zenodo.25010443),
CC BY 4.0). The tracker had not verified them when this was written. Both live in one family:

    V_n = ({2, 4, ..., 2(n + 1)} without {8, 32, 96}) with {3, 9} added      (n runners),

the truncated Poliakova 9 -> 8 family of the smaller n = 63 cover in this repository
(`cover_n063_simple.json`), with free shifts on a grid of 1/10000 instead of the shift menu our
route 19 searched. Two things follow. First, a check by different code is worth doing and
publishing. Second, if free shifts make V_n work at 63, 64 and 66, they may make it work at other
open sizes, and our route-24 search (`gadget.py`, which found n = 82 and 83 by re-timing a fixed
shape) can be pointed at V_n directly.

## Method

fetch_f.py downloads MV2's code exactly as committed (633f7f5) and Ma's certificate JSON from
Zenodo (data only; none of Ma's code is fetched or run), with sha256 recorded.

**Part 1, independent check** (exact Fractions, MV2's `verify_cover.py`, which shares no code with
Ma's verifier): for each certificate, the speeds are n distinct positive integers and equal V_n;
shift_num / shift_den equals shifts_reduced; the open arcs of radius 1/(n + 1) cover the circle;
the stated exact loneliness L is right (arcs of radius L leave a gap, arcs of radius
L + 10^-15 cover); the margin 1/(n + 1) - L and E = 1/L - (n + 1) match the stated values; the
first uncovered time at radius L is recorded and compared with the stated loneliest times.

**Part 2, the family on the other 30 open sizes**: 58..62, 65, 67..78, 81, 84..94. gadget.worker
(route 24, unchanged) with its start replaced by V_n and shifts from Ma's nearest certificate
(n = 64 for 58..62 and 65; n = 66 for the rest; the new top 2(n + 1) takes the template top's
shift, every even speed not in the template takes 0). Then md80's measure descent (shift and speed
moves), chain polish and kicks at R = 1/(n + 1 + e), e = 0.004 then 0.001. Only a configuration
that md80.finish certifies exactly at 1/(n + 1) is written, and every written file is re-checked
by verify_cover.check_certificate. Four workers, 400 minutes; job slr-fam-f-v1 (4 CPUs, 2 GB).

## Predictions (graded in RESULTS_rules_bq.md)

- **BQ-1** Ma's n = 64 certificate passes every Part-1 check (all_ok true). 92%.
- **BQ-2** Ma's n = 66 certificate passes every Part-1 check. 90%.
- **BQ-3** sanity: V_64 and V_66 started from Ma's own shifts have uncovered measure <= 1e-13 at
  R = 1/(n + 1). 90%.
- **BQ-4** at least one new size is found and certified (exactly, by md80.finish and again by
  verify_cover). 25%.
- **BQ-5** n = 65 is found. 15%.
- **BQ-6** three or more new sizes are found. 8%.
- **BQ-7** test_fam_f passes. 85%.

## How the answer will be read

- BQ-1 or BQ-2 fails: the specific failed check is reported to the tracker as a fact, with the
  numbers, after a second look; nothing is claimed beyond the check.
- A found size is a counterexample only after its exact certificate passes two exact checkers,
  then goes to the Lean kernel check on Inspiron (as for 79, 80, 82, 83) before any write-up.
  Credit: the family and the n = 64, 66 shifts are Ma's (and the 9 -> 8 rule Poliakova's).
- Nothing found: the free-shift family does not reach the other sizes with this search in this
  time, which says nothing about better searches.

## Limits

One family and one search. Our checker and Ma's both use exact rational arithmetic; they are
independent programs, not independent mathematics.
