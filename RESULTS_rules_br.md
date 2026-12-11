# RESULTS_rules_br: route 38 graded. An exact-for-the-chain LP shift search on Ma's family finds no new size, and tightens Ma's own n = 64 and 66

Graded 2026-12-11 (about 21:50 UTC) against [PREREG_rules_br.md](PREREG_rules_br.md), written on
10 Dec before lpshift.py ran. Job `slr-lp-g-v1` on MV2's Blade: 4 workers, started 2026-12-10
19:55 UTC, finished 2026-12-11 02:50 UTC (24,000 s of search), peak memory 0.05 GB, every step exit
0. Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0 (text), Apache-2.0 (code). Raw output: [runs/lp-g-v1/](runs/lp-g-v1/).

| id | prediction | p | outcome |
|---|---|---|---|
| BR-1 | for both of Ma's certificates, the float loneliness of his shifts matches his stated exact L within 1e-9 for one sign | 90% | **held**: n = 64 (sign +1) 0.015243283582092815 against L = 0.015243283582089552; n = 66 (sign -1) 0.014898529411768282 against 0.014898529411764706 |
| BR-2 | one descent never raises the radius, and the descended shifts pass the exact check at 1/(n + 1), for 64 and 66 | 85% | **held**: `not_worse` and `descended_certified` true for both |
| BR-3 | for at least one of 64, 66 the descent lowers the radius below Ma's L by more than 1e-9 | 65% | **held**, for both, by a lot: n = 64 from L = 0.0152433 to 0.0151932 (float E from 0.603 to 0.819); n = 66 from 0.0148985 to 0.0148515 (float E from 0.121 to 0.333). The descended certificates are in [runs/lp-g-v1/descended_n064.json](runs/lp-g-v1/descended_n064.json) and [descended_n066.json](runs/lp-g-v1/descended_n066.json); the E values are float estimates, only the exact check at 1/(n + 1) is exact |
| BR-4 | the calibration finds a certified n = 63 cover in V_63 within 15 minutes | 35% | **failed**: best E -12.0 after 5,462 kicks in 900 s |
| BR-5 | at least one open size is found and certified exactly | 20% | **failed**: `sizes_found` is empty |
| BR-6 | n = 65 is found | 12% | **failed** in this route (route 37's family search had found it first, unknown to this job): best E = -0.0497, radius 0.015163 against 1/66 = 0.015152, after 22,212 kicks |
| BR-7 | test_lpshift passes | 85% | **held**: 11 tests OK |

Five of seven held. What the run says: on the open sizes this search got no closer than route 37's
descent did (for n = 65 it came within 0.05 of the needed radius, short of the cover that route 37 had
already found with a speed swap); the LP step only moves shifts, and the successful covers for 65 and
67 each needed a changed top speed (396 and 340). So the missing ingredient is the speed move, not
the exactness of the shifts. The best E per size, as near-miss data, is `best_E` in
[runs/lp-g-v1/lpshift.json](runs/lp-g-v1/lpshift.json).

Side result: the exact-for-the-chain LP step improves Ma's published margins for n = 64 and 66 (above)
without changing his speeds. That is about the quality of his certificates, not about any new size.

Credit: the family and the n = 64 and 66 shifts are Zehao Ma's; the LP-polish idea for this problem is
aadrianvv's (issue 110); the 9 -> 8 rule is Daria Poliakova's.
