# PREREG_rules_bu: route 41, the search from the n = 67 shape with the top at 5(n + 1)

Written 2026-12-12 (about 01:00 UTC), before fam_k.py ran anywhere. Written in a run with no shell:
fam_k.py and boot_k.py are desk-checked only (a thin wrapper; fam_g.py itself is unchanged).
Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Why

Both new sizes came from Zehao Ma's family V_n (the even speeds 2..2(n + 1) without 8, 32, 96, plus
3 and 9) with only the top speed moved: n = 65 has 396 = 6 x 66 in place of 132, and n = 67 has
340 = 5 x 68 in place of 136 ([LEAN_67.md](LEAN_67.md), [RESULTS_rules_bs.md](RESULTS_rules_bs.md)).
fam_g.py (routes 39b and 40b) starts every open size at 6(n + 1); the n = 67 cover was reached only
because its speed move went from 408 down to 340. Route 41 starts directly at the shape that worked
for 67:

    K_n = V_n with its top speed 2(n + 1) replaced by 5(n + 1),

with the n = 67 cover's shifts as the template (the new top takes the shift of 340, speeds the
template has keep theirs, other speeds start at 0), and otherwise the unchanged route-39b search
(gadget.worker: md80 measure descent with shift and speed moves, chain polish, kicks, vmax 600,
R = 1/(n + 1 + e), e = 0.004 then 0.001) with exact certification by md80.finish and the two
re-checks (verify_cover.check_certificate and check65.check) on every file it writes.

## Job

`slr-fam-k-v1` on the Dell (2 CPUs, 1.5 GB, 400 minutes): `boot_k.py` fetches check65.py, fam_g.py,
fetch_h.py, cover_n065.json at commit 709c30d and found_n067_w1.json at commit 12bd3fc; `fetch_h.py`
fetches the rest at their pinned commits; then
`fam_k.py --c 5 --groups 69,73,61,77,62/71,74,68,70,72 --seed 41 --per-size 50 --template cover_n067_tmpl.json`.
The ten sizes are the closest misses of route 39b (69: 1.3e-7, 71: 2.8e-7, 73: 4.1e-7, 74: 4.8e-7,
61: 4.9e-7, 77: 5.8e-7, 62: 7.2e-7, 68: 8.3e-7) plus 70 and 72. The output file is still called
fam_g.json and says route "39b" inside (fam_g.py writes it); the job name and the printed FAMK line
identify route 41.

## Predictions (graded in RESULTS_rules_bu.md)

- **BU-1** the self-check passes (K_67 at c = 5 equals the n = 67 cover's speed set; every K_n
  defined, top <= 600) and the job finishes with no worker error. 85%.
- **BU-2** route 41 writes an exactly certified cover for at least one of the ten sizes. 20%.
- **BU-3** its best uncovered measure is below route 39b's on at least 5 of the 8 sizes route 39b
  measured (61, 62, 68, 69, 71, 73, 74, 77). 45%.
- **BU-4** any found file passes both in-job re-checks (verify_cover and check65 agree). 95% given
  BU-2.

## How the answer will be read

- A found size is only a candidate. It is called a counterexample only after a standalone run of
  check65.py on the published file and a kernel-only Lean check, as for 65 and 67.
- BU-2 failing is a negative result about this start, not about the sizes.

## Limits

check65 and verify_cover are two programs on the same mathematics. The search is a heuristic; a miss
says nothing about whether a size has a counterexample.
