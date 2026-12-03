# PREREG_rules_bc: route 24, the 79/80 swap transplanted to every open size (gadget.py, gate probe Z15)

Written 2026-12-03 ~22:50 UTC, before gadget.py was run anywhere. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code),
CC BY 4.0 (text).

## Status when written

- Known sizes for the shifted Lonely Runner Conjecture: 5..57, 63 (Callens), 79 and 80 (MV2; the 80
  is now kernel-checked in Lean, LEAN_80.md), every n >= 95 (arXiv 2609.23952). Open: 58..62,
  64..78, 81..94 (34 sizes). Scoop check 2026-12-03 ~22:15 UTC: issue 110 of the solved-conjectures
  tracker still lists 58..94 as open (newest comment 26 Nov) and nothing on arXiv or the web names a
  counterexample for a specific size in 58..94 other than 63, 79 and 80.
- Route 23 (chain.py) stalled at 81 going up and at 78 going down (RESULTS_rules_bb.md). Going up,
  the uncovered measure was exactly proportional to the radius slack (U / dR = 0.035756 at
  e = 0.02, 0.01 and 0.005), so that step reaches a configuration tight at exactly 1/82 and no
  smaller slack can close it. Going down, U fell faster than the slack, and a straight line through
  the three points reaches 0 near e = 0.001, below the walk's smallest e (0.002).
- Both of MV2's covers have one shape: evens 2..2(n + 1) without D = {4, 16, 20, 40, 96, 120},
  plus A = {3, 5, 9, 15, 45}. The walk never tried that shape at other n (it added 164 to the 80,
  which is the shape at 81, but it never removed 160 from the 79, which is the shape at 78).

## The method (gadget.py v1, on md80 v1 and chain v1)

Per open size n: speeds = evens 2..2(n + 1) without D, plus A (for n = 58, where 120 > 118, the
runner whose removal leaves the least uncovered measure is also removed); shifts from
cover_n080.json, the shift of 162 for evens above 162; md80.descend at R = 1/(n + 1 + e); in the
long run then chain polish, descend again and md80.search (kicks). U = 0 goes to md80.finish
(exact cover at 1/(n + 1) by verify_cover, exact margin bound). Only such certificates count.

## Gate probe Z15 (budget 370 s, e = 0.002, about 5 s of descent per size, nearest sizes first)

- BC-1: S1 PASS (gadget_speeds gives exactly the speeds of cover_n079.json and cover_n080.json). 97%.
- BC-2: S2 PASS (the start configuration at n = 80 is the 80-runner cover, U = 0 at 1/81.02). 95%.
- BC-3: all 34 sizes scanned within the time. 65%.
- BC-4: an exactly checked 78-runner cover in the probe. 30%.
- BC-5: an exactly checked 81-runner cover in the probe. 10% (route 23 says the shape is tight at
  1/82 there; descent with speed moves may still leave it).
- BC-6: at least one new size found in the probe. 35%. Three or more: 10%.
- BC-7: some size other than 79 and 80 has U = 0 before any descent (U0 = 0). 10%.
- BC-8: the smallest U among the scanned sizes 81..94 is smaller than among 58..78. 50%.
- BC-9: the probe ends within 420 s. 85%.

## The long run (gadget v1; 240 minutes; e = 0.004, then 0.001 for sizes left open; polish 60 s;
## 18 minutes per size and pass)

Filed on MV2's Dell through his hands (4 workers, seed 24) and as compete job slr-gadget-v1
(2 workers, seed 25); graded separately.

- BC-10: test_gadget, test_chain and test_cover_n080 pass before the run. 85%.
- BC-11: at least one new size. 45%. Five or more: 15%. All 34: 2%.
- BC-12: 78 found. 40%. 81 found. 15%. 58 found. 3%.
- BC-13: summary_gadget.json and a STATUS line, no worker error. 85%.
- BC-14: every found_*.json passes verify_cover when re-checked by the next run. 97%.
- BC-15 (Windows): gadget.lower_priority returns True and the workers show BelowNormal. 80%.

## What follows

- Every new size: commit its certificate with a test that re-checks it with verify_cover and the
  independent pointwise method of test_cover_n080.py (test_first), a fresh scoop check, then the
  Lean kernel check on Inspiron (gen_lean_cover.py v5).
- If the transplant fails everywhere: record U per size (a map of where this shape is close), then
  try the shape's relatives: D and A scaled by 3 or 5, or a second swap on top of the first.
- A float result is never quoted as exact. Only verify_cover results are stated as facts.
