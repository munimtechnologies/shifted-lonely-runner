# RESULTS_rules_be: route 25 graded, and what the walls at 81 and 69 are

Written 2026-12-05 ~11:00 UTC. Grades PREREG_rules_be.md (written 4 Dec ~21:00 UTC, before any
run). Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked
it. Licence: Apache-2.0 (code), CC BY 4.0 (text).

**Short version.** Route 25 found no new size: gate probe Z17 and the 240-minute run on MV2's Dell
(seed 25, 4 workers, 54 (size, rule) pairs) ended with uncovered time > 0 everywhere. The new
swap rules were no better than the old shape (R5c/R5cc tie R5 within a few percent; R7 and R57 are
10 to 100 times worse). The wall diagnosis came out differently from what we predicted, and it
explains the walls exactly: **each wall is a crossing of two runners whose speeds add up to a
multiple of n + 1**, and such a crossing costs radius exactly 1/(n + 1).

## The code that ran

`swaps.py` in this repository is byte-for-byte the `rules.py` v1 that MV2's Dell ran (the name
`rules.py` here already belongs to the older local-rules checker, so the publish step skipped it
on 4 Dec). `test_swaps.py` is its unit test file with the import renamed. Before the run all 30
tests of test_rules, test_gadget and test_covers passed on the Dell (runs/rules/TESTS.txt, 73 s).
Run records: runs/rules/summary_rules.json, runs/rules/rules.jsonl and w0..w3.jsonl, runs/rules/stdout.txt
(start line, every result line and the STATUS line),
runs/rules/wall_n081.json and wall_n069.json (final wall configurations), runs/rules/best/
(the 54 near-miss configurations, speeds and float shifts).

## Grades

Gate probe Z17 (publish ledger, 4 Dec): `S1=PASS S2=PASS | scanned=16/16 zero=0 found=0 |
best 84:R5c:1.6e-06 85:R5c:7.1e-06 86:R5c:1.4e-05 88:R5c:1.8e-05 | beatZ16=2/4 | R57best=0/4 |
R7U0>R5cU0=4/4 | FOUND=NONE | elapsed=131`.

| id | prediction | prior | result |
|---|---|---|---|
| BE-1 | S1 and S2 pass | 95% | **held** |
| BE-2 | best new rule beats Z16 at 3 or 4 sizes | 45% | **failed** (2 of 4: 84 and 85; not 86, 88) |
| BE-3 | R57 best at 3 or 4 sizes | 30% | **failed** (0 of 4) |
| BE-4 | an exact cover in the probe | 12% | **failed** (none) |
| BE-5 | 16 pairs scanned within 420 s | 85% | **held** (131 s) |
| BE-6 | R7's start worse than R5c's at all four sizes | 75% | **held** (4 of 4) |
| BE-7 | tests pass before the long run | 85% | **held** (30 tests, exit 0) |
| BE-8 | at least one new size | 30% | **failed** (none) |
| BE-9 | at 81 or 69, U on the final configuration halves with each halving of e | 60% | **failed** (81: ratios 0.75, 0.83, 0.90, 0.94; 69: 0.52, 0.55, 0.60, 0.66) |
| BE-10 | float E of the wall configurations within 1e-6 of 0 | 55% | **failed** (81: -0.0039996; 69: -0.0039995) |
| BE-11 | summary, STATUS line, no worker error | 85% | **held** (`STATUS rules v1 | found - | errors 0 | 240.1 min`) |
| BE-12 | every found file verifies | 97% | not applicable (no found file) |

6 held, 5 failed, 1 not applicable.

## Long run: best uncovered time per size (e = 0.002, radius 1/(n + 1.002))

| n | best rule | U | n | best rule | U |
|---|---|---|---|---|---|
| 59 | R5cc | 1.73e-06 | 87 | R5c | 1.97e-05 |
| 61 | R5c | 9.28e-07 | 88 | R5cc | 1.19e-05 |
| 62 | R5cc | 1.25e-07 | 89 | R5c | 1.29e-05 |
| 69 | R5cc | 1.31e-06 | 90 | R5cc | 2.98e-05 |
| 81 | R5c | 1.06e-08 | 91 | R5c | 3.51e-05 |
| 84 | R5c | 1.57e-06 | 92 | R5cc | 2.94e-05 |
| 85 | R5c | 6.20e-06 | 93 | R5c | 5.38e-05 |
| 86 | R5cc | 8.61e-06 | 94 | R5cc | 1.27e-04 |

R7 and R57 never won a size (their best: 86:R57 4.2e-05, 89:R57 6.4e-05, 92:R57 8.3e-05; all
others 2.4e-04 or more). Every value is in runs/rules/summary_rules.json.

## What the walls are

BE-9 and BE-10 failed, but not in the way that would mean "real holes". On one fixed final
configuration, U is affine in the slack, U(e) = U(0) + c e, not proportional to it, and the
float E is -0.0040 at both sizes, which is minus the search slack e = 0.004. Both facts follow
exactly from one structure.

**Two-runner crossing.** A runner of speed v is within R of an integer on arcs of half-width R/v
around the times (j - s)/v. Suppose a chain of arcs that covers the circle has an a-arc directly
followed by a b-arc at one place, and a b-arc directly followed by an a-arc at another, with the
a-arcs p laps apart and the b-arcs q laps apart. Both junctions must overlap, and adding the two
overlap conditions removes the shifts entirely:

    |p/a - q/b| <= 2 R (1/a + 1/b),   i.e.   R >= |p b - q a| / (2 (a + b)).

No change of shifts can take this chain below that radius. With g = gcd(a, b) the numerator is
k g for an integer k, so the crossing costs k g / (2 (a + b)), and this equals 1/(n + 1) exactly
when k g (n + 1) = 2 (a + b).

**At 81.** The last gap of wall_n081.json sits at t = 0.83328, between an arc of speed 160 and an
arc of speed 86 (gaps0005: `1664/1997:160|86`). From the stored shifts (0.687285... for 160,
0.325665... for 86), the arcs centred at 0.8332045 (160, j = 134) and 0.8334225 (86, k = 72) meet
there, and 41 laps of 160 and 22 laps of 86 later, at t = 0.0894, the order is reversed: 86 at
1.0892365, then 160 at 1.0894545, exactly touching (difference 0.0002180 = R H). And

    41/160 - 22/86 = 6/13760 = 2 * (1/82) * (1/160 + 1/86)     (k = 3, g = 2, 160 + 86 = 3 * 82).

**At 69.** The gap that closes last is between 114 and 26 (t = 0.80704), and 44 laps of 114 and 10
of 26 later the order is reversed: 44/114 - 10/26 = 4/2964 = 2 * (1/70) * (1/114 + 1/26) (k = 2,
114 + 26 = 2 * 70). All ten of the widest remaining gaps at 69 lie between two runners whose speeds
add up to exactly 140 = 2(n + 1): 2|138 (four gaps), 114|26, 102|38, 18|122 (two), 62|78 and 6|134.

**The numbers it predicts.** A search that minimises uncovered time at R_e = 1/(n + 1 + e) can
push the whole deficit of such a crossing into one junction. Then the other junction is exactly
tight at R_e, the gap is H (2 R0 - R_e - R) at radius R (H = 1/a + 1/b, R0 = 1/(n + 1)), the
uncovered time at R_e is 2 H (R0 - R_e), and the gap closes at R = 2 R0 - R_e, i.e. at
E = 1/R - (n + 1) of about -e. Checked against the run's own records:

| quantity | predicted | logged |
|---|---|---|
| 81, U at e = 0.004 (H = 1/160 + 1/86) | 2.12695e-08 | 2.12695e-08 (wall job) |
| 81, U at e = 0.002, rule R5c (worker 3) | 1.06351e-08 | 1.06350e-08 |
| 81, float E of the final configuration | -0.0039996 | -0.0039996 |
| 69, gap 114\|26 at e = 0.0005 | 4.33e-08 | 4.3e-08 |
| 69, float E of the final configuration | -0.0039995 | -0.0039995 |
| 69, each 2\|138 gap at e = 0.0005 if it closes at R0 exactly: H (R0 - R) | 5.18e-08 | 5.2e-08 |

So the "exactly 4.000" ratio seen on 4 Dec (two separate searches at e = 0.004 and e = 0.001)
is 2 H (R0 - R_e) for the same crossing at two slacks; the walls are tight at exactly 1/(n + 1)
for their chain, as we thought, but the reason is now explicit, and our reading of BE-9/BE-10
(one fixed configuration should scale like e) was wrong: on one configuration the deficit of the
crossing is already placed, so U is affine in e with value H (R0 - R_e) at e = 0, half its value
at the search slack (81: 1.0635e-08 against 2.1270e-08).

**What it means for the search.** A wall is not a property of the speeds alone: the same 81
speeds may have chains without this crossing. But every descent that keeps both junctions of a
resonant pair (a + b a multiple of n + 1, which in the even base 2, 4, ..., 2(n + 1) includes all
pairs 2j, 2(n + 1) - 2j) cannot go below 1/(n + 1). To get past a wall, one of the two junctions has
to go: a third runner must cover it, or one of the two runners must change speed. Single-runner
moves of the ratchet and descent did not find such a change; route 26 (crossing.py,
PREREG_rules_bf.md) aims swaps of one and two runners at exactly the runners of the critical
cycle, which it computes exactly.

## Limits

The crossing identities are exact rational arithmetic; the statement that these crossings are
the binding constraints of the stored configurations rests on float data (gap positions,
uncovered times and E to 4-5 significant digits) and on hand arithmetic from the stored shifts.
Gate probe Z18 computes the critical cycles exactly. Nothing here is a statement about all
configurations of 81 or 69 runners: those sizes remain open.
