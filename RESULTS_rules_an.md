# Results, route 19z probes Y4 and Y5 (CP-SAT neighbourhoods): uninformative, solver missing

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~12:30 UTC). Grades
[PREREG_rules_an.md](PREREG_rules_an.md). Source: the publish gate's test output for the two
probe commits of 2026-12-01 23:43 UTC (a probe reports through a failing test, so "tests failed"
is the expected way for it to return; nothing from these probes was committed).

## What happened

Both probes ran their pure-Python parts and then stopped at the first CP-SAT call with
`ModuleNotFoundError: No module named 'ortools'`. The publish gate's Python environment no longer
has OR-Tools (earlier probes in this repository relied on it). So **no CP-SAT neighbourhood was
solved, and none of the search predictions can be graded**. This is a setup failure, not a
negative result about 78 or 62 runners.

What did run:

- Y4: the S1 perturbation of the 79-runner certificate (runners at speeds 9, 136, 30 moved;
  88 uncovered float components, measure 0.0127 at 1/80); the deletion scan at 1/79
  (deleting speed 9: 4 components / measure 0.0025; 3: 5 / 0.0028; 45: 8 / 0.0025;
  36: 12 / 0.0015; 8: 5 / 0.0039; 5: 9 / 0.004), the same numbers as probes Y1/Y2.
- Y5: Callens's n = 63 certificate downloaded from Zenodo 24051700 (sha256 matched) and checked
  in exact arithmetic: it covers at 1/64 (exact_cover true, 0 float components). Deletion scan at
  1/63, as printed by the probe (deleted runner's label: components / measure; we have not
  re-checked whether the label is the speed or an index for this certificate): 1: 2 / 0.0042; 81: 18 / 0.0017; 3: 6 / 0.0076;
  20: 16 / 0.0049; 120: 31 / 0.0011; 9: 16 / 0.0061.

## Grades

| id | prediction | prob. | result |
|---|---|---|---|
| AA-S0 | test_probe_y4_lib passes in the publish gate on the first try | 75% | **YES** (committed with release v0.58.0) |
| AA-S1 | S1 returns FOUND | 80% | **not graded** (ERROR: no ortools) |
| AA-S2 | S2 re-finds an exact 79-runner cover within 70 s | 50% | **not graded** (ERROR) |
| AA-1 | FOUND78 | 4% | **not graded** (no search ran) |
| AA-2 | best n = 78 run ends with at most 2 components | 35% | **not graded** |
| AA-3 | some n = 78 neighbourhood proven | 60% | **not graded** |
| AA-4 | Y5 downloads Callens's certificate and the exact check confirms it at 1/64 | 50% | **YES** |
| AA-5 | FOUND62 | 3% | **not graded** |
| AA-6 | best n = 62 run ends with at most 2 components | 30% | **not graded** |
| AA-7 | only if Y5 falls back to the 79 certificate | 70% | **not applicable** (no fallback) |

## What follows

The same search, with a wildcard-speed move added, is pre-registered as run Z1
([PREREG_rules_ao.md](PREREG_rules_ao.md)) and runs as a separate compute job whose setup
installs OR-Tools itself, with the sanity tiers run first. CP-SAT work is no longer sent to the
publish gate.
