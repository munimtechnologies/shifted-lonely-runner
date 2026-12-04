# PREREG_rules_bd: gate probe Z16, the route-24 transplant started from the nearest known cover

Written 2026-12-04 ~03:10 UTC, before test_probe_z16.py was run anywhere. Made with AI agents
working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0
(code), CC BY 4.0 (text).

## Status when written

- Route 24 (PREREG_rules_bc.md, RESULTS_rules_bc.md) found exact covers for n = 82 (Dell long run)
  and n = 83 (gate probe Z15), both with the pure shape (evens 2..2(n + 1) without
  {4, 16, 20, 40, 96, 120}, plus {3, 5, 9, 15, 45}) and shifts re-timed from the 80. Known sizes in
  58..94: 63 (Callens), 79, 80, 82, 83 (MV2). Open: 58..62, 64..78, 81, 84..94 (32 sizes).
- In Z15 (80 template, 5 s per size, e = 0.002) every size 81..93 ended with uncovered measure
  U < 1e-4, and 69 at 1.4e-06; all other sizes below 79 at 2.9e-04 or more.
- The Dell long run (80 template, 240 min) is still running and is graded separately (BC-10..15).

## The probe

For each size in the order 84, 81, 85, 86, 69, 88, 87, 89, 90, 91, 92, 93, 94: start from the
known cover nearest to n (80, 82 or 83; ties to the larger), with the shift of the largest speed
for evens above it; md80.descend at R = 1/(n + 1 + 0.002) for up to 16 s, no polish and no kicks
(gadget.scan_size). U = 0 goes to md80.finish (exact cover at 1/(n + 1) by verify_cover). Seed 16,
budget 370 s; the report prints per size n/template:U0>U and every certificate it has room for.

## Predictions

- BD-1: T1 PASS (the 82 and 83 templates give U = 0 at their own sizes with the shape's speeds).
  90%.
- BD-2: at least one new size in the probe: 50%. 84 found: 40%. 81 found: 10%. 69 found: 8%.
  Three or more new sizes: 15%.
- BD-3: at a majority of the sizes 84..94 scanned, the final U is below Z15's final U for the same
  size (Z15: 80 template, about 5 s). 70% (more time and a closer start both help, so this mainly
  tests that the closer start does not hurt).
- BD-4: all 13 sizes scanned. 85%.
- BD-5: the probe ends within 420 s. 85%.

## What follows

- Every certificate is copied by hand from the ledger, grep-verified, committed as
  cover_nNNN.json with a test in test_covers.py (test_first), then Lean-checked on Inspiron.
- If the nearest template helps, the next long run starts every size from its nearest known cover
  and re-uses each new cover as a template as soon as it is found (a ladder 83 -> 84 -> 85 ...).
- A float result is never quoted as exact. Only verify_cover results are stated as facts.
