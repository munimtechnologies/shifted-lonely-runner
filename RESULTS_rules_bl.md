# RESULTS_rules_bl: route 32 graded (base 4 at W = 380 with layer cuts; the lemma machine-checked)

Graded 2026-12-09 (about 04:15 UTC) against [PREREG_rules_bl.md](PREREG_rules_bl.md), which was
committed (8b2aaae, 8 Dec 05:44 UTC) before the job ran. Made with AI agents working in MV2's name
(MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

Raw records: [runs/lrule-u-v1/](runs/lrule-u-v1/) (`summary_lrule.json`, `lemma_check.json`,
`route32_tiers.json`, `rule_U4h_W384_t384.json`, `fetched.json`, `job_summary.json`).

## The job

`slr-lrule-u-v1` ran on the Dell in a sealed container, 2 CPUs, 1.5 GB limit, from 20:13:39 to
20:28:12 UTC on 8 Dec 2026 (peak memory 0.10 GB; the search itself took 360 s of the 150 minutes
allowed). Python 3.12, OR-Tools >= 9.10 (CP-SAT, 2 workers). lrule.py v3 was fetched from commit
f79a515 with its sha256 recorded. Every step exited 0; `test_lrule_u` passed 17 tests.

## The lemma, checked by machine

Before the search, `lemma_check.json` evaluated the odd-part lemma
([LEMMA_odd_part.md](LEMMA_odd_part.md)) exactly (Fractions, every duty of every touched speed) on
Poliakova's rule at four scales. In every case the whole rule is local and every d-part, divided
by d, is local on its own base:

| case | base | W | d-parts (W of the part, gain of the part) | all parts local |
|---|---|---|---|---|
| Poliakova's rule | 2 | 192 | d = 3 (64, -1), d = 9 (20, -1), d = 5 (38, 0) | yes |
| the rule doubled | 4 | 384 | d = 3 (128, -1), d = 9 (40, -1), d = 27 (12, 0) | yes |
| the rule times 5 | 2 | 960 | d = 3 (320, -1), d = 5 (192, +1), d = 15 (64, -1), d = 9 (106, -1) | yes |
| the rule times 10 | 4 | 1920 | d = 3 (640, -1), d = 5 (384, +1), d = 15 (128, -1) | yes |

The 3-part of her rule is the tower R = {64}, S = {4, 8, 16, 32 at (1/2, 1/2)}, A = {1, 3 at
(1/4, 0)} of gain -1, as the lemma file says; the 5-part of the rule times 5 is the rule itself
(gain +1), the case the lemma file warns the cuts need their premise for. This is a check of the
statement on four instances, not a proof; the proof is the hand proof in LEMMA_odd_part.md, which
a second agent tried and failed to break ([VERIFY_lemma_odd_part.md](VERIFY_lemma_odd_part.md)).

## What came out

Menu (as in routes 30 and 31): base 4, alphas in quarters, betas in halves within [-2, 2], helpers
up to 8q, gain >= 1, touched and added speeds 3-smooth, added speeds at most W. "top" is the
largest touched base speed. Layer cuts for d = 3, 9, 27, 81 rest on the lemma and on the decided
cap W0 = 216 (route 30 by CP-SAT, route 31 by Glucose).

| tier | W | top | layer cuts | CP-SAT | seconds | conflicts |
|---|---|---|---|---|---|---|
| U4h_W384_t384 (sanity, hinted) | 384 | = 384 | 3, 9, 27, 81 | rule found (Poliakova's rule doubled), hint_ok | 0.3 | 0 |
| U4w380_t256 | 380 | = 256 | 3, 9, 27, 81 | INFEASIBLE | 12.9 | 208,108 |
| N4w380_t256 (twin, no cuts) | 380 | = 256 | none | INFEASIBLE | 142.5 | 1,327,873 |
| U4w380_t216 | 380 | <= 216 | 3, 9, 27, 81 | INFEASIBLE | 73.0 | 527,178 |
| U4w380_t288 | 380 | = 288 | 3, 9, 27, 81 | INFEASIBLE | 49.0 | 411,673 |
| U4w380_t324 | 380 | = 324 | 3, 9, 27, 81 | INFEASIBLE | 65.0 | 553,099 |

The sanity rule passed lrule.py's exact local_check (W = 384, gain 1) and the direct exact cover
checks at N = 96 and 97 (n = 95, 96); it gives no new size, as expected. The twin pair measures
what the cuts buy: the same piece took 6.4 times fewer conflicts and 11 times less time with them.

## Grades

| | prediction | p | outcome |
|---|---|---|---|
| BL-1 | fetch, setup and tests pass | 70% | **held** (17 tests OK) |
| BL-2 | lemma_check.json: no error, every part local in all four cases | 90% | **held** |
| BL-3 | sanity tier hint_ok and a rule with top 384 | 80% | **held** (hint_ok (True, None), OPTIMAL L = 384) |
| BL-4 | U4w380_t256 decided | 45% | **held** (INFEASIBLE, 12.9 s) |
| BL-5 | the cuts help on the twin | 35% | **held** (208,108 vs 1,327,873 conflicts) |
| BL-6 | U4w380_t216 decided | 40% | **held** (INFEASIBLE, 73.0 s) |
| BL-7 | all four U4w380 pieces decided | 12% | **held** (all INFEASIBLE, 199.9 s in all) |
| BL-8 | some piece finds a rule | 3% | did not happen (no rule) |
| BL-9 | no ERROR, under 1.5 GB | 85% | **held** (0.10 GB) |

We gave the decisive outcome (BL-7) 12%. It happened, and it took 200 s where route 31's four
W = 324 pieces without cuts had taken 3,120 s.

## What it means

1. **Base 4, 3-smooth speeds: no local rule with W <= 380 in this menu** (CP-SAT with layer cuts;
   the four pieces cover every possible top, since the 3-smooth multiples of 4 above 216 and at
   most 380 are 256, 288 and 324). This closes the last window below Poliakova's rule doubled
   (W = 384). On its own it rests on the lemma and on the cap 216; route 34
   ([RESULTS_rules_bn.md](RESULTS_rules_bn.md)) answers the same question with Glucose and no cut
   at all, and agrees.
2. **The odd-part lemma's statement holds on four instances by exact computation**, including the
   one where a d-part has gain +1. The layer cuts built from it never cut the known rule: the
   doubled rule satisfied every cut (hint_ok) and was found at once.
3. **Layer cuts are worth having.** On the twin piece they cut conflicts by a factor 6.4. Route 33
   ([RESULTS_rules_bm.md](RESULTS_rules_bm.md)) uses them in base 2 with every speed allowed.

No new size of the shifted Lonely Runner Conjecture came from this route.

## Limits

- A negative here is about one menu (alphas in quarters, betas in halves up to 2, helpers up to
  8q, 3-smooth speeds, gain >= 1), not about every possible rule, and not about counterexamples
  that are not local rules.
- The cut results rest on the lemma (hand proof; machine-checked on four instances only) and on
  the cap W0 = 216; the twin N4w380_t256 and route 34 are the cut-free checks.
- The encoding code is unit-tested and reproduces the known rules at scales 1, 2, 3, 5 and 10,
  but it was written by AI agents and no human expert has read it.
- The work was carried out with AI agents working in MV2's name.
