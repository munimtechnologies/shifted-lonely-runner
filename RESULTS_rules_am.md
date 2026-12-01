# Results, route 19y2: calibrated deletion descent toward n = 78 (probe Y2; probe Y3 did not run)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0. Graded 2026-12-01 (~23:40 UTC) against
[PREREG_rules_am.md](PREREG_rules_am.md) (committed 1 Dec 14:39 UTC, release v0.57.0, before
either probe ran). Code: [probe_y2_lib.py](probe_y2_lib.py). Probe Y2 ran once in the publish gate
on the Dell (1 Dec 14:47 UTC, 438 s) and failed on purpose so that its report was kept. Probe Y3
(n = 62 from Callens's n = 63 certificate) has no entry in the publish ledger: it never ran, and
we do not know why.

## The report of Y2 (verbatim, apart from the long configuration line)

```
REPORT Y2 K=25920
SELF cert79 r=1/80 comps=0 meas=0
SELF best78_y1 n=78 speeds=78 comps=4 meas=0.00229
SANITY moved=9,136,30 start=88/0.0127 found=False less=False best=12/0.00226 moves=9751 kicks=0 sec=45 exact=0/0
DEL 9:4/0.0025 3:5/0.0028 45:8/0.0025 36:12/0.0015 8:5/0.0039 5:9/0.004 15:16/0.0053 28:24/0.0044
PAIR del=9,45 ins=45:6580 comps=4 meas=0.00251 est=13.92 sec=48
R0 warm=BEST78_Y1 start=4/0.00229 best=4/0.00222 moves=15262 kicks=1 sec=118 exact=0/0 found=False less=False
R1 del=9 start=4/0.00254 best=4/0.00237 moves=17863 kicks=0 sec=91 exact=0/0 found=False less=False
R2 del=36 start=12/0.00148 best=6/0.000812 moves=19189 kicks=1 sec=91 exact=0/0 found=False less=False
R3 pair del=9,45 ins=45:6580 start=4/0.00251 best=3/0.00268 moves=19512 kicks=2 sec=91 exact=0/0 found=False less=False
BEST78 comps=6 meas=0.000812 K=25920 (78 runners, from R2)
STATUS Y2 found78=False elapsed=438
```

`a/b` means a uncovered components of total measure b on the circle at the stated radius (1/80 in
the sanity tier, 1/79 elsewhere). Cost = components + 3950 x measure.

## Grades

| Prediction | Stated | Outcome | Grade |
|---|---|---|---|
| Z-S0 test_probe_y2_lib passes first try | 80% | commit b5a606e, release v0.57.0 | YES |
| Z-S1 calibrated sanity re-finds an exact 79-runner cover in 45 s | 65% | best 12/0.00226 (from 88/0.0127) | NO |
| Z-1 exact 78-runner cover at 1/79 | 4% | none | NO |
| Z-2 some Y2 restart ends with at most 2 components | 35% | 4, 4, 6, 3 | NO |
| Z-3 Y2 best cost below Y1's 13.05 | 50% | R2: 6 + 3950 x 0.000812 = 9.21 (R0: 12.77) | YES |
| Z-4 Y3 downloads and exactly confirms Callens's n = 63 | 50% | Y3 did not run | NOT RUN |
| Z-5 exact 62-runner cover at 1/63 | 3% | Y3 did not run | NOT RUN |
| Z-6 best Y3 restart ends with at most 3 components | 30% | Y3 did not run | NOT RUN |

## What it means

1. **The sanity test failed again, so Y2 is not evidence about n = 78.** With beta 14 to 140,
   moves aimed at gaps, and kicks, the annealer still could not rebuild the 79-runner cover after
   three of its shifts (speeds 9, 136, 30) were randomised.
2. **Our diagnosis of Y1 was incomplete.** Y1 (beta 2 to 8) and Y2 (beta 14 to 140, a different
   move rule) both ended the sanity tier at exactly 12 components of measure 0.00226. Two
   differently tuned searches stopping in the same state points to a trap that one-runner moves
   cannot leave, not only to the temperature. One-runner heat-bath moves are the wrong tool here.
3. The "delete two, add one" start was degenerate: its best insertion put speed 45 back (at shift
   6580 instead of its own 6480), so it was in effect the deletion of speed 9 alone.
4. Deleting speed 36 leaves the least uncovered measure, and its restart got furthest (6
   components, 0.000812 of the circle).

## Next

Route 19y2 is closed. Probe Y3 is withdrawn: its annealer is the one that just failed. Its download
and exact parse of Callens's certificate move into route 19z
([PREREG_rules_an.md](PREREG_rules_an.md)), an exact CP-SAT neighbourhood search. Route 19z's first
sanity tier has a cover by construction, so it tests the code and not the luck of the search.

## Limits

This is a search that found nothing. It is not evidence that no 78-runner cover exists, near the
79-runner structure or anywhere else.
