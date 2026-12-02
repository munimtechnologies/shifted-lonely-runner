# RESULTS_rules_au: gate probe Z7 graded (route 20, toward n = 58)

Graded 2026-12-02 ~22:40 UTC against PREREG_rules_au.md (committed in v0.70.0 before any run). Made
with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0.

## What ran

Gate probe Z7 ran in the publish gate on 2026-12-02 at 21:40 UTC (standard library, 141 s). The unit
tests of anneal58 v1 ran in the gate at 21:38 UTC: 7 passed, 2 failed, so anneal58.py v1 was NOT
committed. Report, as printed:

```
S1 cert79 gamma_float=0.012498094803 exact 82/6561=0.012498094803 covers_float(1/80)=True -> PASS
S2 n=5 speeds 1..5: found=False tries=6 sec=30.0 gamma=None -> FAIL
S3 n=7 free speeds<=21: found=True tries=1 sec=0.6 speeds=[2, 3, 4, 5, 6, 9, 15] -> PASS
N1 n57 {"n": 57, "gamma_ref": "43021/2500000", "gamma_plus": 0.0172084000000012, "sign": 1,
        "margin_ref": 0.11115501731713096, "max_speed": 216} -> PASS
B1 add_runner to n57: v=232 open=387 covered=64
B1 n=58 M=2^17 E0=323 E_best=77 sweeps=6 sec=3.0 sweeps_per_sec=1.977
B1 center_polish n57 one round: margin 0.111155 -> 0.112476 sec=0.8
B2 n=18 free speeds<=54: found=True tries=3 sec=105.3
STATUS S1=PASS S2=FAIL S3=PASS N1=PASS
```

## Grades

| id | prediction | outcome | grade |
|---|---|---|---|
| AU-1 | S1 PASS: float gamma of the 79-runner certificate equals 82/6561 within 1e-9 | PASS | true |
| AU-2 | S2 PASS: speeds 1..5 covered at 1/6 within 30 s | FAIL, nothing in 6 tries | false |
| AU-3 | S3 PASS: a 7-runner cover at 1/8 (free speeds up to 21) within 60 s | PASS in 0.6 s | true |
| AU-4 | N1 SKIP (no network in the gate); if it runs, PASS with sign +1 | it ran and PASSED, sign +1 | false as stated (the conditional part held) |
| AU-5 | B1 between 0.5 and 20 sweeps/s at n = 58, M = 2^17 | 1.977 | true |
| AU-6 | B2: no 18-runner cover in at most 150 s | found in 105 s | false |

## What we learned

- **AU-2 rested on a misread.** The prediction cited Blanco, Criado and Santos for gamma_sh(1..5) =
  5/58. That cannot be right: each runner's arcs have total length 2R, so five runners cover the
  circle only if 10R >= 1, i.e. gamma >= 1/10 > 5/58. The value 5/58 belongs to a larger n in their
  table. Whether speeds 1..5 can be covered at 1/6 was never the point of the test; the v2 tests use
  a 7-runner search with free speeds instead (S3 solved it in under a second).
- **The publish gate has network.** It downloaded the published 57-runner certificate, and our float
  gamma reproduces its stated gamma 43021/2500000 (margin E = 0.1112, largest speed 216).
- **The engine is faster than predicted at small n.** It found an 18-runner cover from random free
  speeds in 105 s (n = 18 is already known; this is a speed check only).
- **Centring alone barely moves the 57 base:** one round took the margin from 0.111155 to 0.112476.
  That motivates the joint chain-LP polish of anneal58 v2 (PREREG_rules_av.md).

## Consequence for run Z8

Compete run Z8 (job slr-z8-v1) starts with the same unit tests, which fail, so it would stop before
the search. It is superseded by slr-z8-v2 with anneal58 v2 (PREREG_rules_av.md). Z8 v1 is UNRUN,
not negative.
