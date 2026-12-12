# PREREG_rules_bw: route 42, the top speed started at 4(n + 1) and 7(n + 1); queued jobs re-sized

Written 2026-12-12 (about 08:20 UTC), before any route-42 job ran anywhere. Written in a run with
no shell: desk-checked only. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no
human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Why

Both new counterexamples moved the top speed of Zehao Ma's family V_n from 2(n + 1) to a multiple
of n + 1: 396 = 6 x 66 for n = 65 ([RESULTS_rules_bs.md](RESULTS_rules_bs.md)) and 340 = 5 x 68 for
n = 67 ([RESULTS_rules_bt.md](RESULTS_rules_bt.md)). Routes 40b (c = 6 from the n = 67 shifts), 41
(c = 5, ten sizes, running on Inspiron) and 41b (c = 5, the other 18 sizes) try the two multipliers
that worked. Route 42 tries the two neighbouring multipliers, c = 4 and c = 7, with the same code,
so the four routes together start every open size from c = 4, 5, 6 and (where 7(n + 1) <= 600) 7.

On 12 Dec 2026 (04:32 UTC) another team reported on the solved-conjectures tracker (issue 110)
that phase optimisation seeded from Ma's and MV2's configurations gave no new certificate for
58..62; that is a different method (shifts only, no speed move) and does not change these routes.

## Route 42a (job `slr-fam-c4-v1`)

`fam_k.py` and `boot_k.py` exactly as committed in 99313fd, `--c 4`, on all 28 open sizes ordered by
route 39b's best uncovered measure (closest first) and dealt alternately into two workers:

- worker 0: 69, 73, 61, 77, 62, 59, 58, 90, 78, 60, 91, 92, 88, 89
- worker 1: 71, 74, 68, 70, 72, 81, 75, 86, 76, 84, 85, 93, 87, 94

`--minutes 420 --per-size 30 --seed 43 --template cover_n067_tmpl.json`, 2 CPUs, 0.5 GB, any host.
4(n + 1) <= 380 <= 600 = vmax for every size.

## Route 42b (job `slr-fam-c7-v1`)

The same with `--c 7` on the 18 open sizes with 7(n + 1) <= 600, i.e. n <= 84, same order:

- worker 0: 69, 73, 61, 77, 62, 59, 58, 78, 60
- worker 1: 71, 74, 68, 70, 72, 81, 75, 76, 84

`--minutes 420 --per-size 45 --seed 44`, 2 CPUs, 0.5 GB, any host.

## Re-sized queued jobs (no change to what they compute)

Route 40b (`slr-fam-h-v1`) and route 41b (`slr-fam-k-v2`) have waited since 11 Dec 22:05 UTC and
12 Dec 00:33 UTC because every job host keeps a 2-4 GB Windows memory reserve on top of the job's
request, and none had 1.5 GB + reserve free. The same search code (route 39b, `slr-fam-g-v1`) peaked
at 0.05 GB in its sealed job, and route 41's whole service on Inspiron peaked at 33.9 MB in its first five minutes. They are re-filed unchanged
except for `memory_gb` 0.5 (`slr-fam-h-v2`, `slr-fam-k-v3`); their predictions stay those of
PREREG_rules_bt.md (BT-5, BT-6) and PREREG_rules_bv.md (BV-1, BV-2, BV-4).

## Predictions (graded in RESULTS_rules_bw.md)

- **BW-1** route 42a (c = 4) certifies at least one open size (both in-job re-checks pass). 10%.
- **BW-2** route 42b (c = 7) certifies at least one open size. 10%.
- **BW-3** on at least half of the sizes each of 42a and 42b ran, its best uncovered measure is
  below route 39b's (c = 6 from the n = 65 shifts; RESULTS_rules_bs.md). 35%.
- **BW-4** every `found_n*.json` route 42 writes passes both in-job re-checks (`verify_cover` and
  `check65`). 95%.
- **BW-5** every job named here that runs reports `peak_memory_gb` <= 0.25 and none fails for
  memory. 90%.

## How the answer will be read

A found size is called a counterexample only after a standalone `check65.py` run on the published
file and a kernel-only Lean check, as for 65 and 67. A negative (no size) is a negative for these
start families and time budgets only; the descent's speed moves can change the top speed, so c is
the start, not a constraint.

## Limits

Same search code as routes 39b, 40b and 41; only the start multiplier, sizes, seeds and memory
request change. Wall-clock slices are machine-dependent, so runs are not exactly reproducible.
