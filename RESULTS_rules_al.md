# Results, route 19y: deletion descent from the 79-runner certificate toward n = 78 (probe Y1)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0. Graded 2026-12-01 (~14:40 UTC) against
[PREREG_rules_al.md](PREREG_rules_al.md) (committed 1 Dec 03:53 UTC, release v0.56.0, before
the probe ran). Code: [probe_y_lib.py](probe_y_lib.py). The probe ran once in the publish gate on
the Dell (1 Dec 04:00 UTC, 440 s, one CPU) and failed on purpose so that its report was kept.

## The report (verbatim, apart from the long configuration line)

```
REPORT Y1 K=25920
SELF cert79 r=1/80 comps=0 meas=0
SELF del45 comps=8 full_at_own=8 max_full=8 argmax_S=6386 own=6480
SANITY moved=9,136,30 start=88/0.0127 found=False less=False best=12/0.00226 moves=8182 sec=40 exact=0/0
DEL 9:4/0.0025 3:5/0.0028 45:8/0.0025 36:12/0.0015 8:5/0.0039 5:9/0.004 15:16/0.0053 28:24/0.0044
R0 del=9 start=4/0.0025 best=4/0.00242 moves=16202 sec=100 exact=0/0 found=False less=False
R1 del=3 start=5/0.0028 best=4/0.00229 moves=16085 sec=100 exact=0/0 found=False less=False
R2 del=45 start=8/0.0025 best=6/0.00277 moves=17319 sec=100 exact=0/0 found=False less=False
R3 del=36 start=12/0.0015 best=3/0.00268 moves=18336 sec=100 exact=0/0 found=False less=False
BEST78 comps=4 meas=0.00229 K=25920 (78 runners; embedded as BEST78_Y1 in probe_y2_lib.py)
STATUS Y1 found78=False elapsed=440
```

`a/b` means a uncovered components of total measure b on the circle at the stated radius.

## Grades

| Prediction | Stated | Outcome | Grade |
|---|---|---|---|
| Y-S0 test_probe_y_lib passes first try | 80% | commit 60f4e3e, release v0.56.0 | YES |
| Y-S1 deleted runner at its own shift covers all its gaps | 75% | full_at_own = comps = 8 | YES |
| Y-S2 sanity tier re-finds an exact 79-runner cover in 40 s | 60% | best 12 components left (from 88) | NO |
| Y-D best single deletion leaves at most 10 components at 1/79 | 50% | deleting speed 9 leaves 4 (measure 0.0025) | YES |
| Y-1 exact 78-runner cover at 1/79 | 5% | none | NO |
| Y-2 best restart ends with at most 3 components | 25% | best by cost (R1) ends with 4; R3 reached 3 at larger measure | NO |
| Y-3 exact 77-runner cover at 1/79 | 1% | none | NO |

Y-2 is graded NO because the probe ranks restarts by its cost (components + 3950 x measure), and
the best restart by that rule (R1, cost 13.05) ended with 4 components. R3 ended with 3 components
but more uncovered measure (cost 13.59). We record both.

## What it means

1. **The annealer was miscalibrated, so Y1 is not evidence about n = 78.** It failed its own
   sanity test: with only 3 of the 79 shifts randomised, it could not rebuild the cover. The cause
   is the temperature. Each move re-samples one runner's shift from K = 25920 grid values with
   weights exp(beta x score). A correctly placed runner that alone covers one small gap scores
   only about 1 more at its own shift than anywhere else. At beta = 8 its chance of staying put is
   about e^8 / (e^8 + 25920), or about 10%. Most moves early in each restart therefore knocked
   good runners out of place. Beta has to be well above ln 25920 = 10.2 before a one-component
   difference counts. The schedule spent its first third below beta = 15.
2. **The hole left by one runner is large and hardly shrinks when the radius widens.** Deleting
   speed 45 leaves 8 components both at 1/80 (SELF line) and at 1/79 (DEL line). The best
   deletions leave 0.0015 to 0.0053 of the circle uncovered, about 6 to 21% of the 2/79 that one
   runner covers. The 1.3% wider arcs do not make up for it, and the shifts must be rearranged.
3. The two counting totals (158/80 = 1.9750 against 156/79 = 1.9747) say nothing about whether
   such a rearrangement exists.

## Next

Route 19y2 ([PREREG_rules_am.md](PREREG_rules_am.md)): the same deletion starts with a calibrated
annealer (beta 14 to 140, moves aimed at runners next to a gap, restart-from-best kicks), a warm
start from the BEST78 configuration above, a "delete two, add one" start, and a second structured
certificate (Callens's n = 63, CC BY 4.0, Zenodo 10.5281/zenodo.24051700) as the starting point
for n = 62.

## Limits

This is a search that found nothing. It is not evidence that no 78-runner cover exists, and because
the sanity tier failed, it is not even evidence that none exists near the 79-runner structure.
