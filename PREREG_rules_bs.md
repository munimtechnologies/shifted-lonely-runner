# PREREG_rules_bs: route 39, checking the n = 65 cover three ways and searching from its shape

Written 2026-12-11 (about 00:40 UTC), before check65.py or fam_g.py ran anywhere and before the
Lean run. Written in a run with no shell: desk-checked only. Made with AI agents working in MV2's
name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0
(code).

## Why

Route 37 ([RESULTS_rules_bq.md](RESULTS_rules_bq.md)) wrote an exactly certified cover for the
open size n = 65 ([cover_n065.json](cover_n065.json)): Zehao Ma's family V_65 with its top speed
132 replaced by 396. PREREG_rules_bq said a found size counts only after two exact checkers and the
Lean kernel check. This route does those checks, and starts a search on the other open sizes from
the new shape.

## Route 39a: a second exact checker (check65.py)

Written from the definition, sharing no code with verify_cover.py, grow80.py or md80.py. For each
runner and each integer k it forms the open interval of times ((k - r - s)/v, (k + r - s)/v) with
r = 1/(n + 1) and sweeps them in exact rationals; the configuration is a counterexample when the
speeds are n distinct positive integers and the intervals cover [0, 1]. It also bisects (30 steps)
for the largest e with a cover at radius 1/(n + 1 + e), compares cover_n065.json field by field
with the search's own output file, and runs controls: Ma's n = 64 and 66 (with his stated exact
loneliness L), MV2's 63, 79, 80, 82 and 83 certificates, and speeds 1..65 with zero shifts (which
must leave t = 1/66 uncovered). Job `slr-chk65-v1` (1 CPU, 1 GB).

## Route 39c: the Lean kernel check (Inspiron)

The same pipeline that checked 79, 80, 82 and 83: gen_lean_cover.py v5, SLRCover.lean v3,
SLRSharp.lean v2, `decide +kernel`, no native_decide; a statement that the open arcs of radius
1/66 cover and that the loneliest moment is exactly the generator's delta.

## Route 39b: the search from the new shape (fam_g.py)

G_n = V_n with its top speed 2(n + 1) replaced by 6(n + 1), shifts from cover_n065.json (speeds it
has keep their shift; the new top takes the shift of 396; other speeds start at 0), then the
unchanged route-24/37 search (gadget.worker, md80 descent with speed moves, chain polish, kicks),
vmax 600, e = 0.004 then 0.001, 40-minute slices, on the 29 sizes still open: 58..62, 67..78, 81,
84..94, closest first. Every found file is re-checked by verify_cover and by check65. Job
`slr-fam-g-v1` (4 CPUs, 1.5 GB, 400 min).

## Predictions (graded in RESULTS_rules_bs.md)

- **BS-1** check65 finds cover_n065.json a counterexample (distinct speeds, n = 65, cover at 1/66). 97%.
- **BS-2** its bisected margin bracket contains or lies above 0.321 (e_hi >= 0.321). 93%.
- **BS-3** cover_n065.json is identical, field by field, to the search's found_n065_w0.json. 97%.
- **BS-4** every control that was fetched behaves as expected (Ma's 64, 66 and MV2's 63, 79, 80,
  82, 83 are counterexamples; Ma's L is exact; the negative control is uncovered at 1/66). 93%.
  (cover_n063_simple.json uses another format, speeds plus nonzero_shifts; check65 reads it
  best-effort, and a parse failure there is a reader bug, graded separately, not a failed control.)
- **BS-5** the Lean kernel check of n = 65 finishes with exit 0 and axioms propext,
  Classical.choice, Quot.sound only. 88%.
- **BS-6** fam_g's sanity: G_65 from the cover has uncovered measure 0 at 1/66. 97%.
- **BS-7** route 39b certifies at least one more open size. 20%.
- **BS-8** route 39b's best uncovered measure is below route 37's on at least 15 of the 29 sizes. 45%.
- **BS-9** test_check65 and test_fam_g pass. 85%.

## How the answer will be read

- BS-1, BS-3 and BS-5 all hold: n = 65 is reported as a kernel-checked counterexample, crediting
  Ma's family and shifts, Poliakova's rule and Callens's n = 63; a facts-only note is offered to
  the solved-conjectures tracker (issue 110).
- BS-1 fails: the specific uncovered time is reported, the two checkers' disagreement is traced
  before anything is said, and n = 65 stays open.
- BS-5 fails but BS-1 holds: the Lean log is read; a resource failure is rerun, a proof failure
  is reported as such.
- A new size from 39b goes through the same three checks before it is called a counterexample.

## Limits

check65 and verify_cover use the same mathematics (exact interval covering); they are independent
programs. Lean checks the statement the generator writes; the generator is MV2's own.
