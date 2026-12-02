# Pre-registration, route 19z long run Z1: CP-SAT neighbourhoods with a wildcard speed

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~08:30 UTC), before any run
of [lns19z.py](lns19z.py). To be graded in RESULTS_rules_ao.md.

## Status when written

- Open sizes for the shifted Lonely Runner Conjecture: 58..62, 64..78, 80..94. Known: 5..57
  (Blanco-Criado-Santos; issue #110 of 1337isnot1337/solved-conjectures, Lean-checked), 63
  (Callens, Zenodo 10.5281/zenodo.24051700, kernel-checked Lean), 79 (ours,
  [cover_n079.json](cover_n079.json), Lean native_decide), >= 95 (Poliakova, arXiv:2609.23952).
  Issue #110 read 2026-12-02 ~08:20 UTC: no comment after 26 Nov. arXiv/web search the same day:
  nothing newer on these sizes.
- Route 19z ([PREREG_rules_an.md](PREREG_rules_an.md), release v0.58.0) ran as gate probes Y4 and
  Y5 (about 440 s each). Their reports were not readable from the machine that wrote this file; they
  are graded separately in RESULTS_rules_an.md. Z1 does not depend on them.

## What Z1 adds

1. **Time.** A compete job of about 170 minutes on 4 cores, instead of 440 s. Every line is flushed
   and the best states are saved as JSON while it runs, so later runs can restart from them.
2. **Wildcard speed.** With probability 0.3 a neighbourhood also lets one free runner change its
   speed: CP-SAT chooses one speed from a candidate list (its own speed plus up to 39 random speeds
   in 1..170 that no other runner uses; Booleans y_s with exactly one true; every coverage literal
   of speed s implies y_s) together with its shift. That is a "delete one runner, add another" move,
   which F1Justin's analysis on issue #110 suggests is needed (a cover one size down keeps at most
   50 of the 57-runner configuration's pairs). Speeds stay distinct by construction.
3. **Free sets of size 10, 13, 16 or 20**, 10 s per CP-SAT solve, otherwise the step of
   PREREG_rules_an.md unchanged (sample points of the part of the circle the fixed runners leave
   open, exact integer coverage ranges, point CEGAR, exact rational check, PROVEN when CP-SAT is
   OPTIMAL with objective > 0).
4. **A brute-force test of the model.** test_lns19z.py compares the CP-SAT optimum with an
   exhaustive search over every shift (and every wildcard speed) on a grid of 60, for fixed and
   wildcard neighbourhoods. It runs inside the job before the search.

## Phases

- **S1** oracle sanity at radius 1/80: the three randomised runners of Y1/Y2/Y4 (speeds 9, 136,
  30) plus the 5 runners of least private coverage are free; the original shifts cover by
  construction; 120 s.
- **S3** wildcard oracle sanity at radius 1/80: speed 9 of the 79-runner certificate replaced by
  speed 7 at a random shift; that runner is the wildcard (candidates include 9) and 5 more runners
  are free; a cover exists by construction; 150 s.
- **S2** blind sanity: the main loop (same settings, wildcards included) from the perturbed
  configuration of S1, 600 s.
- **N78** radius 1/79, LNS from the 6 best single deletions of the 79-runner certificate (by
  float cost), sharing 62% of the remaining time (97% if the Zenodo download fails).
- **N62** radius 1/63, LNS from the 3 best single deletions of Callens's n = 63 certificate
  (downloaded from Zenodo and checked exactly at 1/64), the rest of the time.

## Predictions

- **AB-T** (85%) test_lns19z passes in the job.
- **AB-S1** (80%) S1 returns an exactly verified cover.
- **AB-S3** (70%) S3 returns an exactly verified cover.
- **AB-S2** (50%) S2 re-finds an exactly verified 79-runner cover within 600 s.
- **AB-1** (5%) FOUND78: an exactly verified 78-runner cover at radius 1/79.
- **AB-2** (40%) the best N78 state ends with at most 2 float components.
- **AB-3** (75%) at least one N78 neighbourhood is PROVEN.
- **AB-4** (30%) at least one accepted wildcard move changes a speed in some N78 run (swaps > 0).
- **AB-5** (55%) Callens's certificate downloads and checks exactly at 1/64.
- **AB-6** (3%) FOUND62 (only if AB-5).

## How results will be read

- AB-T failing means the model is wrong: nothing after it is read.
- S1 or S3 failing means the CEGAR loop or the wildcard encoding is wrong: the search lines are not
  evidence. If both pass and S2 fails, the free-set choice is the weak part and N78/N62 negatives
  are weak evidence.
- Every PROVEN neighbourhood is a small exact fact about this search (these runners free, these
  candidate speeds, the others fixed, grid j/25920: no cover), not about the conjecture.
- A FOUND line is only a candidate until a standalone exact check (verify_cover.py, standard
  library), a commit of the cover, a scoop check (issue #110, arXiv, Zenodo) and a Lean check.

## Limits

Grid shifts j/K miss covers that need other shifts. Candidate speeds are capped at 170 and sampled.
The free sets are heuristic. Starting points are deletions of two structured certificates only.
