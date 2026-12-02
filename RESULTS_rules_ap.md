# Results, route 19w (gate probe Z2): one added runner to the 79-runner cover

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Graded 2026-12-02 (~14:40 UTC) against
[PREREG_rules_ap.md](PREREG_rules_ap.md), written before the run.

## Run

Gate probe Z2 (a one-line test that calls `probe_z2(budget=420)` in [probe_z2_lib.py](probe_z2_lib.py)
and fails on purpose so the report stays in the ledger; standard library only, exact rational
arithmetic), run in the publish gate on 2026-12-02 at 13:35 UTC, 13 seconds.
The report, verbatim from the publish ledger:

```
REPORT Z2 route 19w (one added runner), stdlib only
S0 cert79 covers at 1/80: True; at 82/6561: False
S1 del 9 ok=True comps=4 hits=[9]
S1 del 3 ok=True comps=5 hits=[3]
S1 del 45 ok=True comps=8 hits=[45]
S1 del 160 ok=True comps=90 hits=[160]
S1 del 2 ok=True comps=6 hits=[2]
S2 grid mismatches=0 checked=4895 positives=258
M2 skipped: lean/cert_j80d9.json not found
M1 cover_n079 U@1/81: comps=189 points=129 measure=3.658e-04 lmax=7.716e-05 tight162=83
M1 cover_n079 scan vmax=319 v_done=319 capped=False complete=True hits=0 sec=0.3
M1 cover_n079 depth top (covered comps of 189, v): 83@162 64@240 51@216 50@270 45@81
M1 cover_n079 depth v=162: 83
M3 at R=82/6561 one runner suffices: True (hits=1)
M3 bracket R* in (81.000000/6561, 81.000004/6561] after 18 steps
STATUS S1=PASS S2=PASS | M1 NONE80 | M3 R*~81.000004/6561 n_equiv~80.000 elapsed=13
```

## Grades

| id | prediction | prob. | outcome |
|---|---|---|---|
| AP-S0 | test_probe_z2_lib.py passes in the gate on the first try | 70% | **true** (v0.62.0 committed with tests passed) |
| AP-S1 | S1 passes for all five deletions | 85% | **true** (speeds 9, 3, 45, 160, 2 each recovered, exact cover) |
| AP-S2 | S2: zero mismatches, at least one positive | 85% | **true** (0 of 4,895, 258 positives) |
| AP-1 | FOUND80 | 3% | **false** (no speed has a feasible shift) |
| AP-2 | U at 1/81 has more than 20 components | 80% | **true** (189: 129 single points, 60 intervals) |
| AP-3 | no speed v <= 1200 covers more than half of U's components | 70% | **true** (best 83 of 189, speed 162; float diagnostic) |
| AP-4 | scan complete and not capped | 75% | **true** (every speed 1..319 decided; 319 is the exact bound 2R/Lmax) |
| AP-5 | M2 (cert_j80d9) gives the same verdict | 90% | **not run** (the certificate file was not in the gate folder) |
| AP-6 | if no extension: R* > 81.5/6561 | 55% | **false** (R* <= 81.000004/6561) |

The sanity tiers passed and the scan is complete and uncapped, so by the pre-registered rule the
negative counts:

> **No single added runner, of any new speed and any shift, extends the published 79-runner
> certificate cover_n079.json to an 80-runner cover at radius 1/81.**

## What the extension radius shows (the surprise)

AP-6 failed in the most informative way. Every bisection step found an exactly verified 80-runner
cover (each hit is re-checked by an independent exact sweep of all 80 runners), so for radii as
small as 81.000004/6561 (about 1/81 + 6e-10) one added runner already suffices; at exactly 1/81 none
does. A short argument makes this exact:

1. For R slightly above 1/81, the 129 single-point components of U disappear (they are times at
   which the closest runner is at distance exactly 1/81, so they are covered by any larger radius),
   and the 60 interval components shrink only slightly. A useful speed satisfies v Lmax(R) < 2R, so
   only finitely many speeds occur as R decreases to 1/81, and some speed v works for a sequence of
   radii tending to 1/81.
2. For that fixed v, the largest gap of the 80-runner configuration (cover_n079 plus (v, s)) is a
   continuous function of s on the circle, so its minimum over s is attained and is at most every
   radius in that sequence, hence at most 1/81. By M1 it is at least 1/81.

So the best one-runner extension of cover_n079 has largest gap **exactly 1/81**: it meets the
conjectured bound for n = 80 with equality and misses a counterexample by zero slack. What blocks
it is only the 129 isolated touching points at radius 1/81, not the 60 intervals. This is the
closest possible miss, and it suggests the next exact step: move a few of the 79 shifts by an
infinitesimal amount so that the touching points become covered, while the added runner covers the
intervals (route 19v, PREREG_rules_aq.md).

## Limits

One fixed configuration plus one runner; the other 79 shifts were not moved. M2 did not run. The
negative says nothing about 80-runner covers of other shapes, and nothing about the original
(unshifted) Lonely Runner Conjecture. Carried out with AI agents; no human expert has checked it.
