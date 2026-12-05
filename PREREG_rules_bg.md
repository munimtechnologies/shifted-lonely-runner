# PREREG_rules_bg: route 27 (lrule.py), the smallest local uniform rule over ALL speeds

Written 2026-12-05 ~15:30 UTC, before lrule.py was run anywhere (it was written in a run with no
shell and desk-checked only). Made with AI agents working in MV2's name (MV2, Munim, Inc.); no
human expert has checked it. Licence: Apache-2.0 (code), CC BY 4.0 (text).

## Why

Poliakova (arXiv:2609.23952, Proposition 4): a uniform rule of gain g whose largest removed or
rephased speed is L gives shifted Lonely Runner counterexamples for **every** n >= L/2 - g. Her
9 -> 8 rule has L = 192, hence n >= 95. A local rule with L <= 118 would settle all 32 open sizes
in 58..94 at once; any L < 192 settles a whole tail (L = 160 would settle 79..94).

Known negatives: aadrianvv (solved-conjectures issue 110, 21 Nov 2026): no gain-1 rule with
L <= 190 when all speeds have prime factors in {2,3}, {2,3,5} or {2,3,7}; no gain-2 rule with
L <= 238 there. MV2's route 10 (RESULTS_rules_s.md): 5-smooth INFEASIBLE at L <= 118; the
all-speed menu "allA2" was too big to build (2.85M literals); route 11 timed out. Nobody has
decided the menu with every speed allowed.

## The criterion (proof in lrule.py's docstring)

Base 2, 4, ..., 2N at shift 0, delta = 1/(N + 1), a closed delta-cover by Dirichlet. The
responsible runner of t is the smallest even q with ||q t|| <= delta; writing t = (k + delta z)/q,
q is responsible only for its duties k (no even q2 < q with q2 k = 0 mod q; these are the k with
gcd(k, q) = 1, or = 2 when q = 2 mod 4). A runner of speed w and shift alpha + beta delta is at
(w k/q + alpha) + delta (w z/q + beta): when w k/q + alpha is an integer it is within delta for
|w z/q + beta| <= 1, for every N. If for every touched q and duty k these intervals of the
runners present at base 2..W cover z in [-1, 1], the rule is a closed delta-cover with N - g
runners for every N >= W/2, so E_n >= g for every n >= W/2 - g. Untouched base runners may help
(Poliakova's Definition 5 uses only the rule's own runners; for one application this is still a
proof).

Duty classes: all duties with the same gcd c = gcd(k, q) and the same (k/c) mod gcd(q/c, D) need
the same alpha from every helper, so one representative per class goes into the model (a few per
q instead of up to q). That is what makes the all-speed menu small.

## Menu and tiers (CP-SAT, minimise L)

alpha in (1/D)Z, beta in a grid within [-2, 2], helpers of q only up to 8q, even speeds up to
Lmax, odd speeds up to Lmax. Every rule found is re-checked exactly (every duty k, every runner,
Fractions; then the smallest valid base W) and the actual configuration is checked directly as a
closed cover, in exact arithmetic, for every N from W/2 to 96 (gain 1) or 97 (gain 2).

| tag | gain | Lmax | speeds | D | beta grid | minutes |
|---|---|---|---|---|---|---|
| A192s3 | 1 | 192 | 3-smooth (sanity, hinted with Poliakova's rule) | 4 | halves | 12 |
| B190 | 1 | 190 | all | 4 | halves | 70 |
| C190g2 | 2 | 190 | all | 4 | halves | 35 |
| E190b4 | 1 | 190 | all | 4 | quarters | 40 |
| D190a12 | 1 | 190 | all (helpers only up to 6q) | 12 | halves | 45 |

Tiers run in this order; the time limits are scaled to the job's --minutes (200).

## Predictions (graded from the compete job slr-lrule-v1)

- BG-1: test_lrule passes in the job before the search. 80%.
- BG-2: A192s3 returns Poliakova-type L = 192 (OPTIMAL or FEASIBLE with L = 192). 85%.
- BG-3: A192s3 proves L = 192 optimal in its menu (OPTIMAL), agreeing with aadrianvv. 50%.
- BG-4: B190 is decided (INFEASIBLE or OPTIMAL) within its time. 55%.
- BG-5: B190 finds a rule with L <= 190. 5%.
- BG-6: any tier finds a rule with L <= 118 (would settle 58..94). 1%.
- BG-7: every rule found passes local_check and every direct check (no encoding bug). 90% if any.
- BG-8: the encodings build in under 5 minutes each and need under 3 GB. 75%.
- BG-9: C190g2, D190a12, E190b4: no rule (INFEASIBLE or UNKNOWN). 90%.

## What follows

- A rule with L < 192: commit it with an exact test, Lean-check the criterion's instances for the
  new sizes on Inspiron, write it up (a uniform construction, credited to Poliakova's method).
- INFEASIBLE for B190 (and D, E): the first all-speed negative: no local rule of this menu
  reaches below n = 95, so 58..94 needs per-N constructions (top trick, crossings); route 26
  continues there.
- UNKNOWN: a smaller encoding (dominance: drop helpers whose interval lies inside another of the
  same runner set) or a longer run.
