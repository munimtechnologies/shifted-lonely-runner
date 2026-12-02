# RESULTS_rules_av: gate probe Z9 graded (route 20, toward n = 58)

Graded 2026-12-02 ~23:45 UTC against PREREG_rules_av.md (committed in v0.71.0 before any run). Made
with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0. Run Z8 v2 (compete job slr-z8-v2) has not run yet; its predictions (AV-T, AV-N,
AV-A1, AV-A2, AV-F, AV-B) will be graded in this file when it returns.

## What ran

anneal58 v2 and its unit tests passed in the publish gate on 2026-12-02 at 22:36 UTC and were
committed (release v0.72.0). Gate probe Z9 ran at 22:41 UTC (standard library, 321 s).

**The head of the report was lost.** The publish ledger keeps only the last ~4,000 characters of a
failing test's output, and Z9 printed 20 long N2 lines after its S1, S2, P79 and N1 lines. What
survives is the tail: N2 tries 5 (partly) to 20, the N2 summary and the STATUS line:

```
N2 try7  add v=172 open=80 covered=17 {"e_start": 63, "best_e": 3,  ... "margin0": -6.637273}, "margin_float": -5.411627}
N2 try11 add v=172 open=80 covered=17 {"e_start": 63, "best_e": 4,  ... "margin0": -4.327363}, "margin_float": -3.58584}
N2 try14 add v=160 open=80 covered=16 {"e_start": 64, "best_e": 3,  ... "margin0": -3.179906}, "margin_float": -2.409091}
N2 try15 add v=88  open=80 covered=16 {"e_start": 64, "best_e": 32, ... "margin0": -17.91042}, "margin_float": -17.076369}
N2 tries=20 best58_margin=-2.409091 found=False
elapsed=321
STATUS S1=PASS S2=PASS P79=PASS N1=PASS N2=NONE
```

(Four of the 16 visible tries are shown; all are in the ledger entry of 22:41:40 UTC.) So we know
that S1, S2, P79 and N1 passed, but not the polished margins of the 79- and 57-runner
certificates. Gate probe Z10 (PREREG_rules_aw.md) measures them again and repeats every key number
in its last line.

## Grades

| id | prediction | outcome | grade |
|---|---|---|---|
| AV-1 | S1 PASS (7-runner cover chain-polished, exact chain certificate passes) | PASS | true |
| AV-2 | S2 PASS (polish never raises gamma on 6 random 12-runner configurations) | PASS | true |
| AV-3 | P79 PASS (exact certificate at 1/80 after polishing) | PASS | true |
| AV-3a | its margin rises strictly above 0.0122 (60%) | number lost | not graded |
| AV-3b | its margin reaches 0.1 (25%) | number lost | not graded |
| AV-4 | N1 runs and PASSES (exact certificate at 1/58 after polishing the published 57) | PASS | true |
| AV-4a/b/c | polished margin above 0.1125 (85%), at least 0.3 (30%), at least 0.5 (12%) | numbers lost | not graded |
| AV-5 | N2: no 58-runner cover (95%) | none in 20 tries | true |
| AV-5b | best 58-runner float margin in [-1.0, 0) | -2.409 | false |
| AV-6 | the probe ends within 400 s | 321 s | true |

Six graded status predictions true, one false (AV-5b); five margin predictions cannot be graded
because the numbers were cut from the ledger. They are not re-graded with Z10 numbers: Z10 is a
new run with its own pre-registered predictions.

## What we learned

- **The tries that grow 57 to 58 by one runner are far from a cover at this effort.** With the grid
  at M = 2^15, 120 sweeps from T0 = 4, the best 58-runner margin was -2.41 (gamma about 1/56.6,
  where a cover needs below 1/59). The added runner (in the visible tries always one of speeds 88,
  160, 172, 196 and 208) covered only 16 or 17 of the 80 grid points the 57 leaves open at radius 1/59.15. This
  fits F1Justin's bound on issue 110: a 58-runner cover at 1/59 can keep at most 50 of the 57
  published speed-and-phase pairs, so at least 8 runners must change, which one added runner and a
  short anneal do not do.
- **The grid does not see the real gaps.** Several tries reached grid energy 1 to 4 yet had float
  margins of -3 to -6. The arcs of the fastest runners (half-width 1/(59 x 232), about 7e-5) are
  only a few grid steps wide at M = 2^15, so gaps narrower than a grid step are missed. This is why
  the next move, the ratchet of anneal58 v3, works on the real circle, not on a grid.
- **The joint chain polish is strong on unpolished configurations.** On every visible try it raised
  the float margin by 0.25 to 1.23 (for example -3.18 to -2.41 and -15.78 to -15.01), never lowered it,
  and stopped with "no gain" after 2 or 3 rounds.
- **Lesson for every gate probe: print the key numbers last.** The report must stay short, with a
  STATUS line at the end that repeats every number a prediction depends on.
