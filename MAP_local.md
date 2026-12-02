# The local map: small moves from MV2's two structured covers (status 2026-12-02 20:45 UTC)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. The companion map of fixed-base rule menus is
[MAP_negative.md](MAP_negative.md).

**Scope.** Each row is an exact statement about ONE configuration and ONE move type, decided by a
gate probe whose sanity tiers passed first (covers built by hand plus brute force on toys). The
starting configurations are [cover_n079.json](cover_n079.json) (79 runners, covers at radius 1/80)
and cover_n063_simple (63 runners, covers at 1/64; embedded in [probe_z5_lib.py](probe_z5_lib.py)).
No row says anything about the shifted Lonely Runner Conjecture at any n.

| start | target n | radius | move | speeds | result | results file |
|---|---|---|---|---|---|---|
| cover_n079 | 80 | 1/81 | add one runner | all (exact bound) | no cover; the best one has largest gap exactly 1/81 | [RESULTS_rules_ap.md](RESULTS_rules_ap.md) |
| cover_n079 | 80 | 1/81 | add one runner, then infinitesimal shift moves of all 80 | all that can cover the 60 intervals (only 240) | no cover; mirror lock of runners 10 and 152, proved by hand | [RESULTS_rules_ar.md](RESULTS_rules_ar.md) |
| cover_n079 | 80 | 1/81 | delete one, add two | added speeds up to 324 | no cover; no pair covers the 129 isolated points | [RESULTS_rules_as.md](RESULTS_rules_as.md) |
| cover_n079 | 78 | 1/79 | delete two, add one | all (exact bound 1459) | no cover; 0 of 3,081 pairs pass the filter | [RESULTS_rules_ar.md](RESULTS_rules_ar.md) |
| cover_n063_simple | 64 | 1/65 | delete one, add two | added speeds up to 260 | no cover; no pair covers the 112 isolated points | [RESULTS_rules_as.md](RESULTS_rules_as.md) |
| cover_n063_simple | 62 | 1/63 | delete two, add one | all (exact bound 1559) | no cover; 0 of 1,953 pairs pass the filter | [RESULTS_rules_as.md](RESULTS_rules_as.md) |

## What the rows have in common

- At the target radius, the uncovered set of each cover has many isolated points (129 for
  cover_n079 at 1/81, 112 for cover_n063_simple at 1/65). These points sit where two arcs just touch. The single
  speeds that cover the most of them are 2(N + 1) and 4(N + 1), and those still miss about a third.
- The mirror lock: two runners at shift 0 that meet at mirror times in opposite roles need
  overlaps that sum to zero, so small moves cannot open both touching points
  ([RESULTS_rules_ar.md](RESULTS_rules_ar.md)).
- So any new size near these covers needs finite moves of many runners at once. Those are
  searched heuristically, not decided, by the CP-SAT neighbourhood runs Z1 and Z6
  ([PREREG_rules_ao.md](PREREG_rules_ao.md), [PREREG_rules_at.md](PREREG_rules_at.md)).

## Limits

Two configurations, four move types (the delete-one-add-two row for cover_n063_simple also
rules out adding a single runner of speed up to 260), and speed caps where stated. The work was carried out with
AI agents working in MV2's name; no human expert has checked it.
