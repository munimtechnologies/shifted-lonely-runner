# PREREG_rules_ca: route 46, an exact one-runner repair of the near misses

Written 2026-12-15 (about 19:30 UTC), before any route-46 job ran anywhere. Written in a run with no
shell: `repair.py` is desk-checked only. It imports route 44's `lpnear.py` (pinned at 9332947) for
the exact checkers, the near-file loader and controls, and route 38's `lpshift.py` for the float
radius and the chain-LP descent. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no
human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Why

Route 44's first job ([RESULTS_rules_by.md](RESULTS_rules_by.md), partial: stopped by the host
after 2 of 7 hours) descended the saved near misses of 13 sizes with the exact chain LP. Every best
state ended with |E| < 5e-12, that is at radius exactly 1/(n + 1): a closed cover with a few
touching points, no better in E than speeds 1..n at shift 0. About 7,000 speed moves never improved
one. On that plateau the LP's objective is flat, so random speed moves cannot tell a step forward
from a step back.

The n = 81 start shows what the plateau is. Its uncovered measure at 1/(n + 1.001),
U = 5.3175755e-9, equals 2 (1/160 + 1/86)(1/82 - 1/82.001) to eight digits: exactly two touching
points between the rigid pair 160 + 86, nothing else. So U on the plateau counts touching points
(each weighted by 1/a + 1/b) rather than measuring a distance to a cover.

Route 46 asks an exact, exhaustive question: can **one** runner be given a new speed w (any unused
w <= 600, or its own speed) and a new shift so that, with every other runner fixed, the open arcs of
radius 1/(n + 1) cover the circle? For fixed others this has an exact answer: removing runner i
leaves gaps (the touching points plus what only i covered); a runner of speed w covers a gap
[x, y] inside one arc iff w (y - x) < 2R and its shift lies in an explicit window of length
2R - w (y - x); a sweep over the windows finds the best shift for each w. Our earlier speed moves
(route 16 swaps, route 44) picked w at random and placed the shift by one arc's centre; route 17
decided exactly whether one runner can be ADDED to a known cover. Nobody we know of has run the
exact one-runner replacement over all (i, w) on near misses (issue 110, Zenodo, arXiv checked
15 Dec 2026 ~19:00 UTC).

## Method (`repair.py`)

- Gaps are found at R (1 - 1e-9) (conservative: a touching point at R shows as a gap of length
  about 1e-9 R (1/a + 1/b)); windows use R itself. Gap weight = length + 1e-9, so the number of
  touching points counts.
- **Phase A** (35% of the time): every route-43 near file (fam-m6/m5/m4) of the 25 open sizes and of
  n = 81 (control; its c = 6 file is the known cover and is left out), raw and after one chain-LP
  descent: full scan of all n runners x all w. Records the gaps, the best replacement and its
  weight left, and how many (i, w) give a cover.
- **Phase B**: per open size, the lowest-weight state from A; repeated best responses (5 runners
  with the least sole cover + 5 random, all w), accepted if the weight drops (8% random walk),
  tabu 8, chain-LP polish every 10 steps (kept if the weight does not rise), restart from the best
  after 60 steps without progress. 4 workers, 10-minute slices round robin.
- Certification: every candidate goes to `lpnear.certify` (rational shifts, then `verify_cover.py`
  committed at 633f7f5 and `lpnear.own_check`, both at exactly 1/(n + 1), n distinct positive
  speeds), directly and after one LP descent. All found files are re-checked from disk at the end.
- Controls: **C1** lpnear's control (accept `cover_n083.json`, reject speeds 1..n). **C2** for every
  one of the 83 runners of `cover_n083.json`, removing it and scanning must find a repair (its own
  speed and some shift at least); also counted: runners with a repair at another speed.

Job `slr-repair-v1`: setup `python repair.py --fetch`, run
`python repair.py --out /out --minutes 400 --workers 4 --seed 46`, 4 CPUs, 1 GB.

## Predictions (graded in RESULTS_rules_ca.md)

- **CA-1** C1 and C2 pass (C2: at least 79 of 83 runners repaired) and the job exits 0. 75%.
- **CA-2** phase A finishes all its starts (about 150) before its deadline. 75%.
- **CA-3** on the LP-descended starts, the gaps at R (1 - 1e-9) are all tiny (< 1e-10, touching
  points only) for at least 15 of the 25 open sizes. 65%.
- **CA-4** the n = 81 control: one replacement turns a stalled start into a certified cover. 35%.
- **CA-5** phase A finds a certified cover for at least one open size. 5%.
- **CA-6** phase B lowers the gap weight below its start on at least 15 of the 25 open sizes. 60%.
- **CA-7** route 46 certifies at least one open size (A or B). 8%.
- **CA-8** every found file passes both exact checks in the final re-check. 95%.

## How the answer will be read

A found open size is only a candidate: it is called a counterexample only after a standalone run
of `check65.py` on the published file and a kernel-only Lean check, as for 65 and 67, and only if
no one has published that size first. If C2 fails, the gap and window code is wrong and the scan
means nothing. If C2 passes and no start has a covering replacement, the near misses are at least
two runners away from a cover with the other shifts fixed: a sharp negative statement about all
75 saved states, reported with the best weight left per size.

## Limits

Phase B is a heuristic search on a wall-clock budget, not reproducible step for step. "Others
fixed" is a strong restriction: a size can have counterexamples that no single replacement of
these states reaches. Float geometry only searches; only the two exact checks count.
