# RESULTS_rules_bq: route 37 graded. Ma's n = 64 and 66 pass an independent exact check, and a candidate cover for n = 65

Graded 2026-12-11 (about 00:30 UTC) against [PREREG_rules_bq.md](PREREG_rules_bq.md), written on
9 Dec before the code ran. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human
expert has checked any of it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

**Status of n = 65 (read this first).** The search wrote one exactly certified cover, for the open
size n = 65 ([cover_n065.json](cover_n065.json); raw output
[runs/fam-f-v1/found_n065_w0.json](runs/fam-f-v1/found_n065_w0.json)). As pre-registered, it is
called a counterexample only after a second exact checker and the Lean kernel check pass. Both are
queued (route 39, [PREREG_rules_bs.md](PREREG_rules_bs.md)). Until then it is a candidate with one
exact check passed (MV2's `verify_cover.py`, rational arithmetic, run twice: inside `md80.finish`
and again in `fam_f.recheck_found`). This is a result about one size of the **shifted** variant,
which is already known to fail for many sizes; it says nothing about the classical Lonely Runner
Conjecture.

## The run

Job `slr-fam-f-v1` on MV2's Blade: 4 workers, started 2026-12-09 20:04 UTC, finished 2026-12-10
01:27 UTC (320.3 min of search), peak memory 0.06 GB, all steps exit 0. Code: fam_f.py v1 with
MV2's route-24 code at 633f7f5 (sha256 in [runs/fam-f-v1/fam_f.json](runs/fam-f-v1/fam_f.json)),
and Zehao Ma's certificate file from Zenodo
([10.5281/zenodo.25010443](https://doi.org/10.5281/zenodo.25010443), CC BY 4.0, read as data).

## Grades

| id | prediction | p | outcome |
|---|---|---|---|
| BQ-1 | Ma's n = 64 certificate passes every Part-1 check | 92% | **held**: speeds = V_64, distinct, reduced shifts agree, arcs of radius 1/65 cover, stated L = 10213/670000 exact (gap at L, cover at L + 10^-15), margin and E agree; first gap at L is 579959/1340000, one of his stated loneliest times |
| BQ-2 | Ma's n = 66 certificate passes every Part-1 check | 90% | **held**: L = 10131/680000, first gap at L 629821/1360000 (a stated time), all checks true |
| BQ-3 | V_64, V_66 from Ma's shifts have uncovered measure <= 1e-13 at 1/(n + 1) | 90% | **held**: 0 for both |
| BQ-4 | at least one new size found and certified (md80.finish and verify_cover) | 25% | **held**: n = 65 (see status above) |
| BQ-5 | n = 65 is found | 15% | **held** |
| BQ-6 | three or more new sizes | 8% | **failed**: one |
| BQ-7 | test_fam_f passes | 85% | **held**: 5 tests OK |

Six of seven held. The two low-probability hits (BQ-4, BQ-5) came from the first size worker 0
tried, after 96 descent iterations.

## The n = 65 configuration

- Speeds: Ma's family V_65 = (evens 2..132 without {8, 32, 96}) with {3, 9} added, **except that
  the top speed 132 is replaced by 396 = 3 x 132**. The swap was made by md80's speed move during
  the descent, not by design (`"changed": [132, 396]` in
  [runs/fam-f-v1/w0.jsonl](runs/fam-f-v1/w0.jsonl)); so the configuration is not in V_65 itself
  (`in_family: false`).
- Shifts: start from Ma's n = 64 shifts; after descent, chain polish and rounding, every shift is
  a multiple of 10^-8.
- Exact margin bound 0.321: the open arcs already cover at radius 1/66.321 (float estimate 0.328).
- Why the swap can help: a runner of speed 3w and shift 3x is within r of an integer whenever the
  runner (w, x) is within r/3 (||3y|| <= 3||y||), and also at two times in between, so the top
  runner's arcs are traded for three times as many arcs a third as wide.

## Near misses on the other sizes (best uncovered measure, smaller is closer)

From `search[].best` in [runs/fam-f-v1/fam_f.json](runs/fam-f-v1/fam_f.json) (measure of the
uncovered set at radius 1/(n + 1 + e), e = 0.004 or 0.001):

| n | best U | n | best U | n | best U |
|---|---|---|---|---|---|
| 58 | 2.5e-4 | 68 | 2.9e-6 | 77 | 5.8e-7 |
| 59 | 3.4e-6 | 69 | 6.9e-7 | 78 | 2.0e-3 |
| 60 | 2.1e-4 | 70 | 5.1e-6 | 81 | 4.0e-3 |
| 61 | 1.0e-6 | 71 | 2.9e-6 | 84-94 | 4.1e-3 to 9.0e-3 |
| 62 | 4.9e-4 | 72 | 4.0e-6 | | |
| 67 | 1.1e-6 | 73 | 3.7e-5 | | |
| | | 74 | 6.4e-7 | 75, 76 | 3.1e-3, 6.1e-3 |

Sizes 59, 61, 67-72, 74 and 77 got the uncovered measure down to between 5.8e-7 and 5.1e-6 in
20-minute slices; 84-94 stayed far. Route 39b ([PREREG_rules_bs.md](PREREG_rules_bs.md)) restarts the open sizes from the
n = 65 shape with the top speed tripled, 40-minute slices.

## Prior work and credit

The family and the starting shifts are Zehao Ma's (n = 64 and 66, reported on the
solved-conjectures tracker, [issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110),
9 Dec 2026); the 9 -> 8 local rule behind it is Daria Poliakova's
([arXiv:2609.23952](https://arxiv.org/abs/2609.23952)); the n = 63 construction is Xavier
Callens's ([10.5281/zenodo.24051700](https://doi.org/10.5281/zenodo.24051700)). Checked on
2026-12-11 00:05 UTC: issue 110 (24 comments, last 9 Dec 12:04 UTC), arXiv ("lonely runner",
newest 2611.38398) and Zenodo ("shifted lonely runner", "lonely runner") show no n = 65 cover.

## Limits

One search, one family. The independent check of Ma's certificates is by a different program, not
by different mathematics (both use exact rational arithmetic). The n = 65 cover has passed one
exact checker; the second checker and the Lean kernel check are pending. Carried out with AI
agents working in MV2's name; no human expert has checked it.
