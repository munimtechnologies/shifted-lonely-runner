# PREREG_rules_ay: route 21, growing the polished 79 to 80 runners (gate probe Z12)

Written 2026-12-03 ~02:40 UTC, before any code in this file was run. Made with AI agents working in
MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0
(text).

## Status when written

- Known sizes for the shifted Lonely Runner Conjecture: counterexamples for n = 5..57
  (Blanco-Criado-Santos arXiv 2603.24784 and the solved-conjectures tracker, issue 110, with Lean
  proofs in PR #755), 63 (Callens), 79 (MV2, 28 Nov 2026, kernel-checked in Lean) and every
  n >= 95 (arXiv 2609.23952). Open: 58..62, 64..78 and 80..94. Re-checked 2026-12-03 ~02:15 UTC:
  the newest comment on issue 110 is still F1Justin's of 26 Nov ("58-94 remain open"); the newest
  arXiv "lonely runner" papers (2611.38398, 28 Nov; 2610.40694v2, updated 1 Dec) give no shifted
  counterexamples.
- Route 20 (n = 58 from the published 57) is stuck: gate probes Z10 and Z11 (RESULTS_rules_aw.md,
  RESULTS_rules_ax.md) found no single-runner change and no sampled pair change that lowers the
  57's gamma (margin 0.1128).
- Z10 also found that chain-polishing MV2's 79-runner cover raises its margin
  E = 1/gamma - 80 from 0.0122 to 0.469 (exact bound 0.459). tomdif's growth notes ask for a base
  margin of about 0.5. So the next target is n = 80 from the polished 79.

## The method (grow80.py v1)

1. P79: chain-polish the 79 exactly as in Z10; exact margin bound with verify_cover.
2. Q79: the single-runner ratchet of anneal58 v3 on the polished 79 (speeds up to 316), at most
   50 s. If it raises the margin and an exact bound holds, the ratcheted 79 is the base.
3. The base is printed as a BASE79 line (shifts as numerators over 10^8) with its exact bound, so
   that it can be committed and checked independently.
4. G: at R = 1/81 the base leaves gaps. Every unused speed up to 320 is scored by the exact maximum
   of the gap measure it can cover (a sweep over a piecewise linear function of the shift). The 6
   best are each added, all 80 shifts are chain-polished, and the single-runner ratchet runs for
   12 s.
5. H: pair58.ratchet2 (single and pair moves) on the best of the six with the time left.
6. A positive float margin is checked exactly (exact_margin, chain_exact_cert, verify_cover) and
   only then printed as FOUND80.

None of these steps can raise gamma, so the 80-runner margin E80 = 1/gamma - 81 is never below the
base margin minus 1 (about -0.531 for the polished 79). That bound is the zero point for the
predictions below.

## Gate probe Z12 (standard library, budget 370 s; the gate has network)

The report is short and its last line (STATUS) repeats every number below.

- AY-1: S1 PASS (on random 12-runner covers, the sweep recovers the full measure of the gaps left
  by removing a runner). 95%.
- AY-2: S2 PASS (the 79 certificate covers exactly at 1/80). 98%.
- AY-3: P79 reproduces Z10: float margin 0.469030 and exact bound 0.459. 95%.
- AY-4: Q79: at least one accepted ratchet step on the 79: 35%; margin at least 0.5 afterwards:
  10%; it stalls before its time runs out: 70%.
- AY-5: gaps at R = 1/81: at least 10: 75%; at least 100: 35%; total measure below 0.01: 70%.
- AY-6: the best added speed covers at least 25% of the gap measure: 40%; at least 50%: 15%.
- AY-7: G PASS (every candidate keeps 80 distinct speeds up to 320 and E80 >= base - 1). 95%.
- AY-8: best E80 after polish and ratchet: above -0.48 (at least 0.05 above the zero point): 60%;
  at least -0.3: 25%; at least -0.1: 8%.
- AY-9: H PASS: 95%. At least one accepted pair step: 30%. Final float E80 > 0: 3%. An exactly
  checked 80-runner cover (FOUND80): 2%.
- AY-10: a BASE79 line is printed. 95%.
- AY-11: the probe ends within 400 s. 90%.

## What follows

- FOUND80: re-check in a separate gate test with verify_cover, a fresh scoop check, then the Lean
  kernel check on Inspiron (gen_lean_cover.py v5), and only then an article. Nothing is said in
  public before the exact check, and a single new size is a partial result about the shifted
  conjecture, which is already known to fail for other n.
- Best E80 at least -0.15: a long run (many added speeds, longer ratchet2, kicks) on Inspiron after
  its current runs end, or as a compete job.
- E80 stuck within 0.05 of the zero point: one added runner cannot use the 79's slack. Next:
  strengthen the 79 further (pair moves on the 79 toward E >= 0.6), or add two runners and remove
  one.
- BASE79 with exact bound >= 0.45: commit it as base79_polished.json after a separate exact test.
  It is a stronger form of MV2's published 79-runner counterexample (the same speeds cover at a
  smaller radius) and goes into the update of that article together with the Lean kernel check.
- A float margin is never claimed as exact. Only verify_cover results are quoted as facts.
