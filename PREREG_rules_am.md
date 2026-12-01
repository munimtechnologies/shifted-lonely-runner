# Pre-registration, route 19y2: calibrated deletion descent toward n = 78 and n = 62

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-01 (~14:50 UTC), before any run
of [probe_y2_lib.py](probe_y2_lib.py). To be graded in RESULTS_rules_am.md.

## Why

Route 19y ([RESULTS_rules_al.md](RESULTS_rules_al.md)) deleted one runner from our 79-runner
certificate and re-annealed the shifts freely at radius 1/79. It found nothing, but its annealer
failed its own sanity test, so that result says nothing about n = 78. The diagnosis: a heat-bath
draw over K = 25920 grid shifts at beta = 8 throws away runners that alone cover a small gap.
Route 19y2 repeats the idea with a calibrated search and adds a second structured starting point:
Callens's published n = 63 certificate (Zenodo
[10.5281/zenodo.24051700](https://doi.org/10.5281/zenodo.24051700), CC BY 4.0), toward the open
size n = 62. The open sizes are still 58..62, 64..78 and 80..94 (issue #110 of
1337isnot1337/solved-conjectures, read 1 Dec 2026: no comment after 26 Nov).

## What changes in the search (anneal2)

- beta from 14 to 140 (above ln 25920 = 10.2), greedy for the last 25%;
- with probability 0.7 the moved runner borders a current gap;
- after budget/6 seconds (at least 8 s) without a better cost, return to the best configuration
  and re-draw two random shifts (a kick);
- speed swaps as before (probability 0.2, 6 random unused speeds from the pool 1..2(n+2) plus
  7-smooth numbers up to 4(n+1));
- cost and scoring unchanged: uncovered components + 50(n+1) x uncovered measure; every float
  cover is checked in exact rational arithmetic before it is reported.

## Probes (publish gate on the Dell, about 450 s each, one CPU, fail on purpose)

**Y2 (n = 78, radius 1/79, grid j/25920).** Sanity: the same three randomised runners as Y1
(speeds 9, 136, 30), 45 s at radius 1/80. Then four restarts: warm start from Y1's BEST78
(weight 1.3), deletion of the best single runner (speed 9), deletion of speed 36, and "delete two,
add one": over the 15 pairs among the 6 best single deletions, the one insertion from the pool
that covers most of what the pair leaves.

**Y3 (n = 62, radius 1/63).** Download Callens's archive from Zenodo inside the probe, take
cert_n063.json, check its SHA-256 against the record's manifest, read it in whichever of a few
formats covers the circle exactly at radius 1/64 (the parser accepts a reading only if the exact
check passes), and put its shifts on a grid K = lcm of denominators x m (about 25000). Then four
restarts at radius 1/63 from the four best single deletions. If the download or parse fails, Y3
runs three more n = 78 restarts instead (deletions of speed 3 and 45, warm start).

## Predictions

- **Z-S0** (80%) test_probe_y2_lib passes in the publish gate on the first try.
- **Z-S1** (65%) the calibrated sanity tier re-finds an exact 79-runner cover at 1/80 within 45 s.
- **Z-1** (4%) Y2 finds an exact 78-runner cover at radius 1/79 (FOUND78).
- **Z-2** (35%) some Y2 restart ends with at most 2 uncovered components at 1/79.
- **Z-3** (50%) Y2's best cost is below Y1's best (4 components + 3950 x 0.00229 = 13.05).
- **Z-4** (50%) Y3 downloads Callens's certificate and the exact check confirms it covers at 1/64.
- **Z-5** (3%) Y3 finds an exact 62-runner cover at radius 1/63 (FOUND62).
- **Z-6** (30%, only if Z-4) the best Y3 restart ends with at most 3 uncovered components.

## How results will be read

- A FOUND line is only a candidate. It becomes a result only after a standalone exact check
  (verify_cover.py, standard library), a commit of the cover as JSON, a scoop check of the
  tracker, arXiv and Zenodo, and a Lean check.
- If Z-S1 holds and nothing is found, route 19y2 is a calibrated negative: this search does not
  close the gap left by deleting one runner of the 79- (or 63-) runner structure. That is a fact
  about the search, not about the conjecture.
- If Z-S1 fails again, the annealer itself is the problem and the next step is a different search
  (an exact CP-SAT neighbourhood around the certificate), not more annealing.

## Limits

Grid shifts j/K miss covers that need other shifts. The pool of speeds is bounded. A failed search
is not evidence that no cover exists.
