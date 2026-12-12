# RESULTS_rules_bt: route 40 graded. n = 67 is a counterexample, checked by two exact programs and the Lean kernel

Graded 2026-12-12 (about 04:00 UTC) against [PREREG_rules_bt.md](PREREG_rules_bt.md), written on
11 Dec 2026 before chk67.py, the Lean run for 67 or the continuation search ran anywhere. Made with
AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked any of it. Licence:
CC BY 4.0 (text), Apache-2.0 (code).

**Status (read this first).** A partial result about one more size of the **shifted** variant of
the Lonely Runner Conjecture, which is already known to fail for many sizes; it says nothing about
the classical conjecture.

- **n = 67** ([cover_n067.json](cover_n067.json), the same data as the search's
  [runs/fam-g-v1/found_n067_w1.json](runs/fam-g-v1/found_n067_w1.json)): **a counterexample**. All
  three pre-registered checks passed: two exact checks inside the search job (`verify_cover.py`,
  `check65.first_uncovered`), the standalone run of the separately written exact checker
  `check65.py` on the published file (route 40a, this file) and the kernel-only Lean proof (route
  40c, [LEAN_67.md](LEAN_67.md)).
- Route 40b (the search from the n = 67 shape, job `slr-fam-h-v1`) and route 41 (job
  `slr-fam-k-v1`, [PREREG_rules_bu.md](PREREG_rules_bu.md)) have not run yet; both are waiting for
  memory in the job queue. BT-5 and BT-6 are **pending**.

## The runs

| step | machine | what | result |
|---|---|---|---|
| 40c | Inspiron (MV2's own Linux machine, via his hands), 12 Dec 00:01-00:13 UTC | Lean 4.37.0-rc1 kernel check of `SLR067K.lean` ([runs/lean/v11/](runs/lean/v11/)) | `lean_exit=0`, wall 9:53, peak 7.5 GB, axioms propext, Classical.choice, Quot.sound only |
| 40a | Dell desktop (MV2's own machine, via his hands), 12 Dec 02:17-02:19 UTC | `python chk67.py` (Python 3.11.9, standard library only), the script committed in 12bd3fc; the compete job `slr-chk67-v1` was still queued, so the same script was run directly instead | exit 0 in 0.09 min, stderr empty; [runs/chk67-dell/chk67.json](runs/chk67-dell/chk67.json), [runs/chk67-dell/stdout.txt](runs/chk67-dell/stdout.txt) |

sha256 of the chk67.py that ran: 0cb4dd0b12ece6f805a6a959c7476a33dc4e31144c0b3d25e1e2277d9a2d9e39.
chk67.py fetched `check65.py` at commit 709c30d and confirmed its sha256
(22351b1ab09aa2b803a542ce337980bbc2df57f12e8cef623bfbdf1d65ec996f, `sha_ok: true`), and read the
published `runs/fam-g-v1/found_n067_w1.json` from GitHub (3,149 bytes, sha256
19b95022dcc21f735dc1855df46d9ca2f7d0eb8cc548f8f857b3e8bf687f5c0d, the same file Lean checked).

## Grades

| id | prediction | p | outcome |
|---|---|---|---|
| BT-1 | chk67 finds the published found_n067_w1.json a counterexample (n = 67, R = 1/68, the arcs cover [0, 1]) | 96% | **held**: 67 distinct positive speeds, R = 1/68, the 4,966 open arcs cover [0, 1], `first_uncovered` is None |
| BT-2 | its bisected margin bracket has e_hi >= 0.075 | 93% | **held**: e_lo = 82287757/1073741824 = 0.0766364457, e_hi = 41143879/536870912 = 0.0766364466 (the open arcs of radius 1/(68 + e) still cover up to e = 0.07664) |
| BT-3 | the converted cover_n067.json equals the original field by field; the n = 65 control and the negative control behave | 97% | **held**: n, R, speeds in order and shifts in order all equal (`same: true`), and the converted file is itself a counterexample; cover_n065.json is a counterexample (4,751 arcs); speeds 1..67 with zero shifts leave exactly t = 1/68 uncovered, as expected |
| BT-4 | the Lean kernel check exits 0 with propext, Classical.choice, Quot.sound only | 88% | **held** (graded in [LEAN_67.md](LEAN_67.md)): `SLR067K.not_shifted_lonely` and `SLR067K.exact_gap`, loneliest gap exactly 23870157/1625000000 = 0.0146893 < 1/68 = 0.0147059, `decide +kernel` over 2,475 segments, no `native_decide` |
| BT-5 | route 40b certifies at least one more open size | 25% | **pending** (job queued since 11 Dec 22:05 UTC) |
| BT-6 | route 40b's best uncovered measure is below route 39b's on at least 10 of the 28 other open sizes | 45% | **pending** |

BT-1, BT-3 and BT-4 hold, so by the rule in PREREG_rules_bt.md **n = 67 is reported as a
kernel-checked counterexample**.

Two independent numbers agree: the bisection margin e_hi = 0.0766364 says the loneliest moment is at
radius 1/(68 + 0.0766364), and Lean's exact gap 23870157/1625000000 is 1/68.0766364...

## The n = 67 counterexample

Speeds: the even numbers 2, 4, ..., 134 except 8, 32 and 96 (64 speeds), plus 3, 9 and 340 (67
runners). This is Zehao Ma's family V_67 with its top speed 136 = 2 x 68 replaced by 340 = 5 x 68.
Shifts are exact rationals with denominator at most 10^8, in [cover_n067.json](cover_n067.json).
Route 39b's search found it from the n = 65 shape (whose top is 396 = 6 x 66): it started at top
408 = 6 x 68 and its speed move changed 408 to 340 ([runs/fam-g-v1/w1.jsonl](runs/fam-g-v1/w1.jsonl),
`"changed": [340, 408]`).

## What is open now

Known shifted counterexamples: 5..57 (Blanco-Criado-Santos; aadrianvv; tomdif), 63 (Callens), 64 and
66 (Ma), **65, 67, 79, 80, 82, 83 (this repository)**, n >= 95 (Poliakova). Open: 58..62, 68..78, 81
and 84..94, **28 sizes** (5 + 11 + 1 + 11).

## Prior-art check at grading (12 Dec 2026, about 03:55 UTC)

- [issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110) of the
  solved-conjectures tracker: 24 comments, the last Zehao Ma's of 9 Dec (n = 64 and 66); none claims
  65 or 67.
- arXiv, `all:"lonely runner"`, newest 8: newest 2611.38398 (28 Nov); none gives a shifted
  counterexample for 65 or 67.
- Zenodo, `"shifted lonely runner"` (8 records): Ma 25010443 (64, 66), Callens 24051700 (63), 23842167
  (18..38) and 24132291 (negative search), DannyExperiments 24640984 (a finite-menu result, no
  counterexample), Fang 24990681 and Bonfioli 24189338 (no counterexample), and this repository's own
  v0.94.1 archive. None has 67.

## Credit

The family and the starting shifts are Zehao Ma's (Zenodo 10.5281/zenodo.25010443, CC BY 4.0); the
9 -> 8 local rule behind the family is Daria Poliakova's
([arXiv:2609.23952](https://arxiv.org/abs/2609.23952)); the first counterexample inside 58..94, n = 63,
is Xavier Callens's ([10.5281/zenodo.24051700](https://doi.org/10.5281/zenodo.24051700)). The
question is Zhang's ([arXiv:2608.13599](https://arxiv.org/abs/2608.13599), Question 8.5).

## Limits

check65 and verify_cover use the same mathematics (exact interval covering) in two separately
written programs. Lean checks the statement MV2's own generator writes (the same generator and core
files that were kernel-checked on 65, 79, 80, 82 and 83). The standalone re-check ran on MV2's Dell
directly rather than in the sealed job queue, with the same committed script. Carried out with AI
agents working in MV2's name; no human expert has checked it.
