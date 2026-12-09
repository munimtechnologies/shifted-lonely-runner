# PREREG_rules_bo: route 35, Glucose with no cuts on the two open staircases (all-speed base 2; 3-smooth base 6)

Written 2026-12-09 (about 04:30 UTC), after routes 32, 33, 33b and 34 were graded
([RESULTS_rules_bl.md](RESULTS_rules_bl.md), [RESULTS_rules_bm.md](RESULTS_rules_bm.md),
[RESULTS_rules_bn.md](RESULTS_rules_bn.md)) and before cnf_x.py ran anywhere. Written in a run
with no shell: desk-checked only; the solver code it calls is lrule.py v3 (f79a515), lrule_t.py and
cnf_check.py (5a80dfa) exactly as committed, fetched in the job with sha256 recorded. Made with AI
agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0
(text), Apache-2.0 (code).

## Why

Base 4 is decided: in our menu no 3-smooth local rule has W < 384
([RESULTS_rules_bn.md](RESULTS_rules_bn.md)). Two staircases stay open.

**Every speed, base 2.** Route 33 decided W <= 48 with CP-SAT and layer cuts that rest on the
odd-part lemma; W = 56..118 stayed UNKNOWN. A rule with W <= 118 would settle every open size
58..94 at once; W <= 190 would give at least n = 94. Glucose on the cut-free CNF decided W = 40 in
0.5 s where CP-SAT had needed 86 s, so it may decide 48 (making the new cap lemma-free) and 56.
W = 56 is also split by the top (every even speed 50..56 forced as the largest touched speed, or
top <= 48 with the helpers 50..56 present), the split that decided base 4.

**3-smooth, base 6.** Route 30 left S6_L324, S6_L432 and S6_L486 UNKNOWN after 15 to 36 minutes
of CP-SAT each. Poliakova's rule tripled lives on the base 6..576. The 3-smooth multiples of 6 above
324 and below 576 are 384, 432 and 486 only (tested in test_cnf_x.py), so W = 570 split by the top
(<= 324, 384, 432, 486) is the whole question below the tripled rule. The odd-part lemma gives no
cut here (3 divides the base), so the cut-free solver is the natural one. A base-6 rule with
W <= 570 would give counterexamples for every n >= 94 or lower.

## Method

cnf_x.py writes lrule.encode (f79a515) with lrule_t's top split (5a80dfa; the list form
[P, top, base, forced] with P = None meaning every speed) as plain CNF through cnf_check.to_cnf
(5a80dfa, unchanged; every cut left out) and runs Glucose 4.1 (PySAT) with a conflict budget. Job
slr-cnf-x-v1: 1 CPU, 1.5 GB, 330 minutes; budgets 2 M conflicts for the two sanity checks, 15 to
40 M for the others; each result is written as soon as it is known. Menu as always: alphas in
quarters, betas in halves within [-2, 2], helpers up to 8q, gain >= 1, added speeds at most W.

Checks in order: P2all_assumed (base 2, every speed, W 192, Poliakova's rule assumed), C2_L48,
C2_L56_all, P6_assumed (base 6, W 576, the rule tripled assumed), S6_L324, S6w570_t324, _t384,
_t432, _t486, S6w570_all, C2_L56_t48, _t50, _t52, _t54, _t56.

## Predictions (graded in RESULTS_rules_bo.md)

- **BO-1** P2all_assumed is SAT with assumed_rule_eval [true, null]. 90%.
- **BO-2** C2_L48 is UNSAT within 30 M conflicts (route 33's cap 48 confirmed cut-free). 55%.
- **BO-3** C2_L56_all is UNSAT within 40 M. 25%.
- **BO-4** P6_assumed is SAT with assumed_rule_eval [true, null]. 85%.
- **BO-5** S6_L324 is UNSAT within 30 M. 50%.
- **BO-6** all four S6w570 pieces are UNSAT (base 6 decided below the tripled rule). 25%.
- **BO-7** S6w570_all is UNSAT within 30 M. 20%.
- **BO-8** some answer is SAT with local_ok true (a real rule). 3%. If so it goes to exact
  certificates, Lean and a second agent before any claim.
- **BO-9** all five C2_L56 pieces are UNSAT (the all-speed cap rises to 56, cut-free). 20%.
- **BO-10** test_cnf_x passes and no check records an error. 80%.

## How the answer will be read

- BO-1 or BO-4 fails: that encoding does not hold the rule the question is about; its checks say
  nothing.
- BO-6 (or BO-7) holds: in this menu Poliakova's rule tripled is the smallest 3-smooth local rule
  in base 6, by one solver (Glucose); CP-SAT on the same pieces would make it two.
- BO-2 holds: the all-speed base-2 cap 48 rests on two solvers, one of them cut-free.
- BO-9 (or BO-3) holds: the all-speed cap is 56; the next tiers (64, 80, 96, 118) go to Glucose
  split by the top, with the lemma's cuts for CP-SAT bootstrapped from 56.
- BUDGET: undecided by this solver; the piece is split further (by which powers of two are
  removed, which the lemma says must happen in base 2 and base 4; or by top in base 6).

## Limits

One menu only. A negative says nothing about wider betas, other alpha grids, helpers beyond 8q,
or rules that are not local in Poliakova's sense. Glucose and CP-SAT solve one and the same
encoding.
