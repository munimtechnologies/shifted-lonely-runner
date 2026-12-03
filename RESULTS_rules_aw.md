# RESULTS_rules_aw: gate probe Z10 graded (the ratchet; route 20, toward n = 58)

Graded 2026-12-03 ~02:20 UTC against PREREG_rules_aw.md (committed in v0.73.0, commit d40e726,
before the probe ran). Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human
expert has checked it. Licence: CC BY 4.0.

## What ran

anneal58 v3 (the ratchet) passed its unit tests in the publish gate on 2026-12-02 at 23:33 UTC and
was committed (67513b4, release v0.74.0). Gate probe Z10 ran right after it (standard library,
6 s). Its full report, as kept in the publish ledger:

```
REPORT Z10 anneal58 v3 ratchet, stdlib
S1 n=12 ratchet bad=0 steps:gain=5:1.539,2:1.294,4:1.599 -> PASS
S2 cert79 exact covers at 1/80.012=True at 1/80.0123=False -> PASS
P79 margin 0.012195 -> 0.469030 exact>=0.459 rounds=2 stop=no gain sec=2 -> PASS
N1 n57 sign=1 margin 0.111155 -> 0.112788 rounds=3 stop=no gain sec=1 -> PASS
R1 ratchet steps=0 tries=6 stall=True speed_changes=0 new_speeds=[] last=[] sec=1
elapsed=6
STATUS S1=PASS S2=PASS P79=PASS N1=PASS R1=PASS | m79 0.0122->0.4690 exact>=0.459 | m57 0.1112->0.1128 ratchet->0.1128 exact>=0.11 steps=0/6 speed_changes=0
```

The margin of an n-runner configuration is E = 1/gamma - (n + 1); it is positive exactly when the
open arcs of radius 1/(n + 1) cover the circle.

## Grades

| id | prediction | outcome | grade |
|---|---|---|---|
| AW-1 | S1 PASS (ratchet never raises gamma on 3 random 12-runner configurations) | PASS (5, 2, 4 steps; gamma fell by factors 1.54, 1.29, 1.60) | true |
| AW-2 | S2 PASS (the 79 covers exactly at 1/80.012, not at 1/80.0123) | PASS | true |
| AW-3 | P79 PASS (exact margin bound after chain-polishing the 79) | PASS, exact >= 0.459 | true |
| AW-3a | its float margin rises above 0.0122 (60%) | 0.469030 | true |
| AW-3b | it reaches 0.1 (20%) | 0.469030 | true |
| AW-4 | N1 PASS (polish does not lower the 57's margin) | 0.111155 -> 0.112788 | true |
| AW-4a | polished 57 margin above 0.1125 (85%) | 0.112788 | true |
| AW-4b | at least 0.3 (25%) | 0.112788 | false |
| AW-5a | R1: at least one accepted ratchet step (75%) | 0 steps | false |
| AW-5b | a step changes a speed (40%) | none | false |
| AW-5c | final margin exceeds N1's by 0.05 (40%) | +0 | false |
| AW-5d | final margin at least 0.3 (15%) | 0.1128 | false |
| AW-5e | at least 0.5 (5%) | 0.1128 | false |
| AW-5f | it stalls before the time runs out (50%) | stalled after 6 tries, 1 s | true |
| AW-6 | R1 PASS: exact margin bound for the ratcheted 57 (95%); BASE57 printed only if the margin rose | exact >= 0.11; margin did not rise, no BASE57 line | true |
| AW-7 | ends within 400 s | 6 s | true |

Ten true, six false. Every structural prediction held; every prediction that the ratchet would
improve the 57 failed.

## What we learned

- **The published 57 is locked against every single-runner change at six radii.** At
  R = gamma (1 - eps) for eps = 3e-3, 1e-3, 3e-4, 1e-4, 3e-5 and 1e-5, try_repair looked at every
  runner, every speed it could take (its own or any unused speed up to 228) and every shift, and
  found no change that covers the circle at R. This search is exhaustive over runners and speeds
  and exact over shifts (an intersection of shift arcs), but it is done in floating point and only
  at those six radii, so it is a strong float-level observation, not a theorem.
- **Chain-polishing MV2's own 79-runner cover makes it much stronger: the margin rises from 0.0122
  to 0.469 (exact bound 0.459).** With the same 79 speeds and new shifts (rounded to denominator
  10^8), the open arcs of radius 1/80.459 cover the circle, which was checked exactly with
  Fractions (verify_cover.py). The original certificate only covers down to radius 1/80.0122. The
  polished shifts were not printed by Z10; gate probe Z12 (PREREG_rules_ay.md) prints them so they
  can be committed and checked independently.
- **Why this matters.** tomdif's notes for n = 55..57 (issue 110) say a configuration grows by one
  runner only from a base with margin about 0.5. Our 57 base is at 0.11 and will not move; our 79
  is now at 0.47. The open size 80 is therefore a better next target than 58, and route 21
  (grow80.py, probe Z12) tries it.
