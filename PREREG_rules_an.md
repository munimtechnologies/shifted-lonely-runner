# Pre-registration, route 19z: exact CP-SAT neighbourhood search around structured certificates

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-01 (~23:45 UTC), before any run
of [probe_y4_lib.py](probe_y4_lib.py). To be graded in RESULTS_rules_an.md.

## Why

Routes 19y and 19y2 ([RESULTS_rules_al.md](RESULTS_rules_al.md),
[RESULTS_rules_am.md](RESULTS_rules_am.md)) tried to reach n = 78 by deleting one runner from our
79-runner certificate and re-annealing the shifts. Both failed their sanity tests and stopped in the
same state (12 components, measure 0.00226). Moving one runner at a time does not work here. Route
19z moves many runners at once and is exact: for a chosen set of free runners it asks CP-SAT
whether some grid shifts cover what the other runners leave uncovered. The open sizes are still
58..62, 64..78 and 80..94 (issue #110 of 1337isnot1337/solved-conjectures, read 1 Dec 2026 ~23:30
UTC: no comment after 26 Nov; arXiv searched the same day: nothing newer than Poliakova,
arXiv:2609.23952, on these sizes).

## One neighbourhood step

1. Choose k free runners (k drawn from 10, 13, 16). For a few current gaps, the runners whose
   arcs come closest to the gap's midpoint (smallest phase distance), then the runners whose
   removal uncovers the least, in random order.
2. U = the part of the circle the other runners leave uncovered (float sweep). Sample points of U
   with spacing one third of the shortest free arc (at most 1500 points).
3. CP-SAT (ortools): one integer shift j in [0, 25919] per free runner; for each sample point t
   and free runner (v, j) a literal that forces j into the exact integer range with
   ||v t + j/K|| < R (computed in rational arithmetic whenever a float bound is within 1e-6 of an
   integer); minimise the number of uncovered sample points; hint = current shifts.
4. Objective 0: check the whole configuration. Float gaps add their midpoints as samples, and the
   step solves again. With no float gap, an exact rational check (as in verify_cover.py) either
   finds a cover (FOUND) or adds its exact gap point and the step solves again. At most 8 solves
   per step.
5. Objective above 0 with status OPTIMAL: **proven** that no grid shifts of these free runners,
   with the others fixed, cover the circle (they do not even cover the samples).
6. The search accepts the new configuration if its float cost (components + 50(n+1) x measure)
   does not increase.

## Probes (publish gate on the Dell, about 440 s each, fail on purpose)

**Y4.** S1 (oracle sanity): the three randomised runners of Y1/Y2 (speeds 9, 136, 30) plus the
5 runners of least private coverage are free; at radius 1/80 their original shifts cover by
construction, so a correct model must return FOUND (40 s). S2 (blind sanity): the LNS loop from
the same perturbed configuration, 70 s, without being told which runners moved. Then n = 78 at
radius 1/79: LNS from the four best single deletions (by cost), sharing the rest of the time.

**Y5.** Download Callens's archive (Zenodo 10.5281/zenodo.24051700, CC BY 4.0), check
cert_n063.json's SHA-256 against the record's manifest, read it in whichever format covers exactly
at 1/64, put it on a grid, and run LNS toward n = 62 at radius 1/63 from the three best deletions.
Fallback if the download or parse fails: n = 80 at radius 1/81 from the 79-runner certificate plus
one new speed (4, 16, 20 or 40, the new runner always free).

## Predictions

- **AA-S0** (75%) test_probe_y4_lib passes in the publish gate on the first try.
- **AA-S1** (80%) S1 returns FOUND (an exact 79-runner cover at 1/80).
- **AA-S2** (50%) S2 re-finds an exact 79-runner cover within 70 s.
- **AA-1** (4%) Y4 finds an exact 78-runner cover at radius 1/79 (FOUND78).
- **AA-2** (35%) the best n = 78 run ends with at most 2 components at 1/79.
- **AA-3** (60%) at least one n = 78 neighbourhood is proven (proven > 0 in some L line).
- **AA-4** (50%) Y5 downloads Callens's certificate and the exact check confirms it at 1/64.
- **AA-5** (3%) Y5 finds an exact 62-runner cover at radius 1/63 (FOUND62).
- **AA-6** (30%, only if AA-4) the best n = 62 run ends with at most 2 components.
- **AA-7** (70%, only if Y5 falls back) the 79-runner certificate leaves more than 30 float
  components at radius 1/81; FOUND80 (2%) is graded with it.

## How results will be read

- If S1 fails, the model or the code is wrong (a cover exists by construction): fix it before
  reading anything else in Y4.
- If S1 passes and S2 fails, the choice of free runners is the weak part; the n = 78 lines are then
  only weak evidence.
- If both pass and nothing is found, route 19z is a calibrated negative near the 79-runner
  structure. Every proven neighbourhood is a small exact fact (these k runners free, the others
  fixed, grid j/25920: no cover). That is still a fact about this search, not about the conjecture.
- A FOUND line is only a candidate. It becomes a result after a standalone exact check
  (verify_cover.py, standard library), a commit of the cover as JSON, a scoop check of the
  tracker, arXiv and Zenodo, and a Lean check.

## Limits

Grid shifts j/K miss covers that need other shifts. Speeds stay those of the starting certificate
(minus the deleted one). The free sets are heuristic and small compared with the 79 runners.
F1Justin's analysis on issue #110 (a 58-runner cover can keep at most 50 of the 57-runner
configuration's pairs) suggests that covers one size down may need many runners changed at once.
