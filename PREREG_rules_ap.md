# Pre-registration, route 19w: can one added runner extend the 79-runner cover to 80?

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~13:40 UTC), before any
run of the code. Graded in RESULTS_rules_ap.md.

## Question

The published 79-runner certificate [cover_n079.json](cover_n079.json) covers the circle at
radius 1/80, and its loneliest moment is exactly 82/6561 (Lean kernel,
[RESULTS_rules_ak.md](RESULTS_rules_ak.md)). Since 1/81 = 81/6561 is only 1/6561 smaller, its
runners come very close to covering at radius 1/81 as well. **Is there one more runner, of any new
speed v and any shift s, whose arcs of radius 1/81 fill everything the 79 leave uncovered?** If so,
the 80 runners are a counterexample to the shifted Lonely Runner Conjecture for n = 80, a size
open today (known: 5..57, 63, 79, and n >= 95).

The question has an exact, finite answer. Route 17 (README) decided the same question for
Callens's n = 63 cover; F1Justin bounded one-runner extensions of the n = 57 cover. Nobody has
asked it of the n = 79 cover (searched: this repository, the tracker issue #110, arXiv to
2609.23952).

## Method ([probe_z2_lib.py](probe_z2_lib.py), standard library only, every number a Fraction)

1. U = the closed set of times at which all 79 runners are at least 1/81 from an integer, as exact
   components [c, d].
2. A component lies inside one open arc of runner (v, s) iff s lies in the open arc
   (-1/81 - v c, 1/81 - v d) mod 1 (empty when v (d - c) >= 2/81). The feasible shifts for speed v
   are the intersection over all components (one arc or empty). Useful speeds satisfy
   v Lmax < 2/81 (Lmax = longest component); the scan covers every speed up to that bound (cap
   300,000, reported if it binds), skipping the 79 used speeds.
3. Every non-empty intersection is checked by an independent exact sweep of all 80 runners.
4. Diagnostics: number, measure and longest length of U's components; how many contain a tight
   time j/162 of the base speeds 2..160; for v <= 1200, the most components one shift can cover
   (floats, diagnostic only); the speed-162 runner separately.
5. M2: the same for the second Lean-checked configuration lean/cert_j80d9.json.
6. M3 (only if M1 finds nothing): bisection on the radius R between 1/81 and 82/6561 for the
   smallest R at which one added runner suffices (the extension radius R*).

Sanity tiers, which must pass before any negative counts:
- **S1** (cover by construction): delete one runner (speeds 9, 3, 45, 160, 2) from the
  certificate; at radius 1/80 the scan of the other 78 must return the deleted speed, its original
  shift inside the feasible arc, and an exact cover.
- **S2** (brute force): on small random instances (3 runners plus one added, radius just under
  1/4, including speeds 1, 2, 3 completed by 4), predicted feasibility must equal an exact sweep
  for every speed up to 14 and every shift on an 89-point grid, with at least one positive.

Run: gate probe Z2 (test_probe_z2.py, budget 420 s), reported through the publish ledger.

## Predictions

| id | prediction | prob. |
|---|---|---|
| AP-S0 | test_probe_z2_lib.py passes in the publish gate on the first try | 70% |
| AP-S1 | S1 passes for all five deletions | 85% |
| AP-S2 | S2: zero mismatches, at least one positive | 85% |
| AP-1 | FOUND80: one added runner extends cover_n079 to an 80-runner cover at 1/81 | 3% |
| AP-2 | U at 1/81 has more than 20 components | 80% |
| AP-3 | no speed v <= 1200 covers more than half of U's components with one shift | 70% |
| AP-4 | the scan is complete and not capped | 75% |
| AP-5 | M2 (cert_j80d9) gives the same verdict as M1 | 90% |
| AP-6 | if no extension: the extension radius R* exceeds 81.5/6561 (more than half the slack) | 55% |

Grading rules. A negative ("no single added runner extends cover_n079 to n = 80") is reported only
if S1 and S2 pass and the scan is complete and uncapped; otherwise the run is uninformative. A
FOUND80 is checked again by verify_cover.py and, before any public claim, by Lean's kernel
(gen_lean_cover.py version 5) and a prior-work check; nothing about the original Lonely Runner
Conjecture follows either way.

## Limits

One fixed configuration plus one runner; the other 79 runners are not re-timed (that larger
neighbourhood is route 19z, run Z1, still waiting for compute). A negative here says nothing about
80-runner covers of other shapes.
