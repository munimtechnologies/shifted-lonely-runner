# PREREG_rules_bv: route 41 moves to Inspiron; route 41b covers the other 18 open sizes at c = 5

Written 2026-12-12 (about 04:10 UTC), before route 41 or route 41b ran anywhere. Written in a run
with no shell: desk-checked only. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no
human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Why

n = 65 (top speed 396 = 6 x 66) and n = 67 (top 340 = 5 x 68) are now both checked counterexamples
([RESULTS_rules_bs.md](RESULTS_rules_bs.md), [RESULTS_rules_bt.md](RESULTS_rules_bt.md)). Route 41
([PREREG_rules_bu.md](PREREG_rules_bu.md)) searches the family K_n = V_n with its top 2(n + 1)
moved to 5(n + 1), from the n = 67 shifts, on the ten closest open sizes. Its sealed job
`slr-fam-k-v1` has waited since 12 Dec 00:33 UTC because none of the three job hosts has the free
Windows memory the queue reserves. Inspiron (MV2's own Linux machine) has about 11 GB free.

## Route 41 (unchanged, new machine)

`fam_k.py` and `boot_k.py` exactly as committed in 99313fd, the same command as PREREG_rules_bu
(`--c 5 --groups 69,73,61,77,62/71,74,68,70,72 --minutes 400 --seed 41 --per-size 50 --template
cover_n067_tmpl.json`), run on Inspiron at the lowest CPU weight (`systemd-run --user -p
CPUWeight=1`), detached. Inspiron's four threads are shared, so the search gets less CPU than in a
sealed job; predictions BU-1..4 are kept as written and graded as they come out. Results are copied
back and committed as `runs/fam-k-insp/`.

## Route 41b (job `slr-fam-k-v2`, replaces the queued v1)

The same `fam_k.py` at c = 5 on the 18 open sizes route 41 does not cover, ordered by route 39b's
best uncovered measure (closest first) and dealt alternately into two workers:

- worker 0: 59, 58, 90, 78, 60, 91, 92, 88, 89
- worker 1: 81, 75, 86, 76, 84, 85, 93, 87, 94

`--minutes 420 --per-size 45 --seed 42`, 2 CPUs, 1.5 GB, any host. Every size satisfies
5(n + 1) <= 600 = vmax.

## Predictions (graded in RESULTS_rules_bv.md)

- **BV-1** route 41b certifies at least one open size (both in-job re-checks pass). 15%.
- **BV-2** route 41b's best uncovered measure is below route 39b's on at least 9 of its 18 sizes. 40%.
- **BV-3** route 41 on Inspiron writes a `fam_g.json` whose `search` is a list (not an error) within
  9 hours of its start. 80%.
- **BV-4** every `found_n*.json` that either route writes passes both in-job re-checks
  (`verify_cover` and `check65`). 95%.

## How the answer will be read

A found size is called a counterexample only after a standalone `check65.py` run on the published
file and a kernel-only Lean check, as for 65 and 67. A negative (no size) is reported as a negative
for this family and these time budgets only.

## Limits

Same search code as routes 39b and 41; only the sizes, seed and machine change.
