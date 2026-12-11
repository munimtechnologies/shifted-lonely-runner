# PREREG_rules_bt: route 40, checking the n = 67 candidate and searching from its shape

Written 2026-12-11 (about 22:00 UTC), before chk67.py, the Lean run for 67 or the continuation
search ran anywhere. Written in a run with no shell: desk-checked only. Made with AI agents working
in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text),
Apache-2.0 (code).

## Why

Route 39b ([RESULTS_rules_bs.md](RESULTS_rules_bs.md)) wrote an exactly certified cover for the open
size n = 67 ([runs/fam-g-v1/found_n067_w1.json](runs/fam-g-v1/found_n067_w1.json)): Ma's family V_67
with its top speed 136 replaced by 340 = 5 x 68, found in the first slice of worker 1 from the
n = 65 shape. Inside that job `verify_cover.py` and `check65.first_uncovered` both accepted it. The
rule set in PREREG_rules_bq and PREREG_rules_bs is: a found size is called a counterexample only
after a standalone run of the independent checker on the published file and the Lean kernel check.
This route does those two checks and starts a second search from the n = 67 shape.

## Route 40a: standalone re-check (chk67.py, job `slr-chk67-v1`)

`chk67.py` fetches `check65.py` at commit 709c30d (sha256 recorded), polls GitHub for the published
`runs/fam-g-v1/found_n067_w1.json`, runs `check65.check` with the 30-step margin bisection,
converts the file mechanically to cover_n067.json and compares it field by field with the original,
re-checks the published n = 65 cover as a control and the guaranteed non-cover (speeds 1..67, zero
shifts, uncovered at 1/68).

## Route 40c: the Lean kernel check (Inspiron, `run67k.sh`)

The same pipeline as for 65 (gen_lean_cover.py v5, SLRCover.lean v3, SLRSharp.lean v2), after a short
python3 step that converts found_n067_w1.json to the generator's format without retyping.

## Route 40b: the search from the n = 67 shape (fam_g.py, job `slr-fam-h-v1`)

fam_g.py as committed (709c30d), unchanged, with `--template cover_n067_tmpl.json` (the n = 67
certificate as the shift template instead of the n = 65 one), `--seed 40`, `--per-size 50`, 400
minutes, 4 workers on the Blade. The groups are fam_g's: they still include 67 (already found), so
worker 1's first slice repeats it; the other 28 open sizes are 58..62, 68..78, 81, 84..94.

## Predictions (graded in RESULTS_rules_bt.md)

- **BT-1** chk67 finds the published found_n067_w1.json a counterexample (n = 67, R = 1/68, the
  arcs cover [0, 1]). 96%.
- **BT-2** its bisected margin bracket has e_hi >= 0.075 (the md80 bound). 93%.
- **BT-3** the converted cover_n067.json equals the original field by field; the n = 65 control and
  the negative control behave. 97%.
- **BT-4** the Lean kernel check of n = 67 exits 0 with propext, Classical.choice, Quot.sound only.
  88%.
- **BT-5** route 40b certifies at least one more open size (besides 67). 25%.
- **BT-6** route 40b's best uncovered measure is below route 39b's on at least 10 of the 28 other
  open sizes. 45%.

## How the answer will be read

- BT-1, BT-3 and BT-4 hold: n = 67 is reported as a kernel-checked counterexample, with the same
  credits (Ma's family and shifts, Poliakova's rule, Callens's n = 63).
- BT-1 fails: the uncovered time is reported, the disagreement between the checkers is traced
  before anything is said, and 67 stays a candidate.
- A new size from 40b goes through the same checks.

## Limits

check65 and verify_cover are two programs on the same mathematics. Lean checks the statement the
generator writes.
