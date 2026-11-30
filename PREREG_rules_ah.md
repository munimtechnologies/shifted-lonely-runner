# Pre-registration amendment, route 19x: the exact loneliest moment as the Lean radius

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Committed 2026-11-30 before any Lean run and
before any run of the new code (no shell was available to the run that wrote it).
Amends [PREREG_rules_ag.md](PREREG_rules_ag.md); its predictions keep their grades in
[RESULTS_rules_ag.md](RESULTS_rules_ag.md).

## What went wrong in version 1

PREREG_rules_ag.md fixed the Lean radius at 1/81 for the 79-runner certificate (lean/cert_j80d9.json).
The publish gate ran the version-1 test on 2026-11-30 at 04:00 UTC: the closed windows of radius
1/81 do **not** cover [0, 1); the first hole starts right after t = 1/160. The certificate only
promises what the conjecture needs, an open cover at radius 1/80, so 1/81 was our own assumption,
not a property of the configuration. Nothing about the counterexample itself changed: four
earlier exact checks covered [0, 1) at 1/80.

A hand look at t = 1/160: the runner of speed 160 and shift 1/81 is at distance 1/81 and moving
away from its integer, while the runner of speed 158 and shift 0 is at distance 1/80 and moving
toward its integer. They meet at distance 160/12879, which lies between 1/81 and 1/80. So the
loneliest moment of the configuration is at least that close to 1/80, unless another runner is
nearer at that time.

## What changes

gen_lean_cover.py version 2 computes the configuration's exact loneliest moment

  gap = max over t of min over the 79 runners of ||v t + s||

by exact bisection on the radius (a closed cover of radius d exists if and only if gap <= d),
then recovers gap and its time t* with continued fractions under a proven denominator bound
Q = L * 2 * vmax (L = lcm of the shift denominators; here Q = 324 * 2 * 160 = 103680), and then
checks both exactly: the closed cover at radius gap exists (so no time is lonelier) and
min over runners of ||v t* + s|| equals gap (so t* attains it). The Lean radius becomes gap. The
Lean file proves the cover at radius gap and, separately, gap < 1/80 (theorem delta_lt).

lean/SLRCover.lean version 2 has the same theorems with sturdier proofs: each Bool check is
`decide` of one proposition, unpacked with `of_decide_eq_true`; the period-1 step rewrites with
an explicit cast identity; every fragile step has a fallback tactic.

## Predictions (graded in RESULTS_rules_ag.md)

- **X-S0b** (85%) the version-2 test_gen_lean_cover passes in the publish gate on the first try,
  including the exact gap of the 79-runner certificate with gap strictly between 1/81 and 1/80.
- **X-G1** (60%) the exact gap is 160/12879 (the meeting point found by hand at t just after
  1/160). If another time is lonelier, X-G1 fails and we report the true value.
- **X-S1**, **X-R1**, **X-R2**, **X-R3**: unchanged from PREREG_rules_ag.md, applied to the
  version-2 files (X-R1 is now "SLR79.lean v2 checks with no error on its first Lean try").

## Limits

Unchanged: `native_decide` trusts Lean's compiler in addition to its kernel, and the theorem is
about one explicit configuration; it says nothing about other sizes in 58 to 94.
