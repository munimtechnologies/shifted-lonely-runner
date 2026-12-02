# Pre-registration, long runs Z1i (toward n = 78 and 62) and Z6 (toward n = 80) on MV2's Linux machine

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~20:45 UTC), before any run
of [z6n80.py](z6n80.py) and before any run of [lns19z.py](lns19z.py) on this machine. To be graded in
RESULTS_rules_at.md.

## Status when written

- Open sizes for the shifted Lonely Runner Conjecture: 58..62, 64..78, 80..94. Known: 5..57
  (Blanco-Criado-Santos arXiv:2603.24784 for 5..17; issue #110 of
  1337isnot1337/solved-conjectures for 18..57, Lean-checked there), 63 (Callens, kernel-checked
  Lean), 79 (MV2, [cover_n079.json](cover_n079.json), kernel-checked Lean), and n >= 95
  (Poliakova, arXiv:2609.23952). A web and arXiv search on 2 Dec 2026 (~20:30 UTC) found nothing
  newer on these sizes. Issue #110's last comment is from 26 Nov.
- Every move of at most two runners from MV2's two structured covers is now closed exactly:
  [RESULTS_rules_ap.md](RESULTS_rules_ap.md), [RESULTS_rules_ar.md](RESULTS_rules_ar.md) and
  [RESULTS_rules_as.md](RESULTS_rules_as.md). What remains near them is finite moves of many
  runners at once.
- Long run Z1 ([PREREG_rules_ao.md](PREREG_rules_ao.md)) was filed as a shared compute job on
  2 Dec (~08:30 UTC) and has not started after about 12 hours of waiting for memory.

## Z1i: the same program as Z1, on MV2's own Linux machine

The code is lns19z.py and test_lns19z.py, unchanged from release v0.59.0, plus fetch_deps_z1.py
from the same job folder (PREREG_rules_ao.md). [run_at.sh](run_at.sh) runs them in an existing Python 3.12 venv with
ortools and numpy, under a 4 GB memory cap at nice 19. They run for 600 minutes with 3 workers
instead of 170 minutes with 4, seed 61. The phases (S1, S3, S2 sanity, then N78, then N62 from
Callens's n = 63) and the meaning of every output line are as pre-registered in
PREREG_rules_ao.md. Its predictions AB-T..AB-6 are graded on the Z1i output, and the time
difference is noted. If the shared job also runs later, it counts as a second, independent run.

## Z6: toward n = 80 from the 79-runner certificate plus one runner

[z6n80.py](z6n80.py) starts from cert79 plus one added runner at radius 1/81. The added runner's
speed comes from {240, 162, 324, 108, 54, 270, 243}, and its shift j/324 is chosen by a full scan
of lns19z's float cost. The program then runs lns19z.lns_w unchanged from the three best starts,
240 minutes in all, with 3 workers, seed 80 and wildcard speeds up to 330. A smoke test of 4 minutes runs
first. Z6 starts only after Z1i ends, and only if the smoke test exits 0.

## Predictions

| id | prediction | prob. |
|---|---|---|
| AT-T | test_lns19z passes on this machine | 85% |
| AT-SM | the Z6 smoke test exits 0 and logs a STATUS Z6 line | 75% |
| AT-S1 | Z1i S1 returns an exactly verified 79-runner cover | 80% |
| AT-S3 | Z1i S3 returns an exactly verified cover with the wildcard | 70% |
| AT-S2 | Z1i S2 re-finds an exactly verified cover within 600 s | 50% |
| AT-78 | FOUND78 (exactly verified 78-runner cover at radius 1/79) | 4% |
| AT-62 | FOUND62 from Callens's 63 | 3% |
| AT-B78 | the best N78 state ends with at most 2 float components | 45% |
| AT-SW | at least one accepted wildcard move changes a speed in N78 | 40% |
| AT-ST | the best Z6 start is speed 240 | 50% |
| AT-80 | FOUND80 (exactly verified 80-runner cover at radius 1/81) | 2% |
| AT-B80 | the best Z6 state ends with at most 3 float components | 35% |

## How results will be read

- If AT-T fails, nothing from Z1i is read. If S1 or S3 fails, the search lines are not evidence.
- Every PROVEN neighbourhood is a small exact fact about the search (these runners free, these
  candidate speeds, the others fixed, grid j/25920: no cover). None is a statement about the
  conjecture.
- A FOUND line is only a candidate until four checks are done: the standalone exact check
  (verify_cover.py, standard library), a commit of the cover, a scoop check (issue #110, arXiv,
  Zenodo) and a kernel-only Lean check (gen_lean_cover.py version 5).

## Limits

Shifts on the grid j/25920 only. Free sets are heuristic, and candidate speeds are capped and
sampled. Starts come from two structured certificates only. A negative here rules nothing out.
