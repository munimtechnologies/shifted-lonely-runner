# PREREG_rules_bp: route 36, the every-speed base-2 climb toward W = 192, base 4 in eighths, and two more solvers

Written 2026-12-09 (about 20:00 UTC), after route 35 was graded
([RESULTS_rules_bo.md](RESULTS_rules_bo.md)) and before cnf_y.py ran anywhere. Written in a run
with no shell: desk-checked only; the solver code it calls is lrule.py v3 (f79a515), lrule_t.py
and cnf_check.py (5a80dfa) exactly as committed, fetched in the job with sha256 recorded. Made with
AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence:
CC BY 4.0 (text), Apache-2.0 (code).

## Why

Route 35 found, with Glucose on the cut-free CNF, that no local rule of positive gain lives on the
even base 2..W with W <= 56 when every speed may be touched or added, and that in 3-smooth base 6
nothing beats Poliakova's rule tripled (W = 576). Poliakova's own rule has W = 192. By her
Proposition 4 a base-2 rule with W <= 118 would give counterexamples for every open size 58..94 at
once, and one with W <= 190 at least n = 94. The open question for this construction is whether
anything below 192 exists when every speed is allowed.

Because the cap 56 is decided without cuts, the odd-part lemma
([LEMMA_odd_part.md](LEMMA_odd_part.md)) now gives sound layer cuts for every odd d >= 3 on every
W <= 168: the d-part of such a rule lives on a base up to 2 * floor(W / 6) <= 56 with added speeds
at most W / 3 <= 56, so it cannot gain, and

    #(removed speeds divisible by d) <= #(added speeds divisible by d)   for every odd d >= 3.

The whole gain must then come from removed powers of two. If this job decides W = 64 without cuts,
the cuts reach W <= 192, i.e. every W below Poliakova's rule.

## Method

cnf_y.py builds lrule.encode (f79a515) with lrule_t's top split (5a80dfa), writes it as plain CNF
through cnf_check.to_cnf (5a80dfa, unchanged) and, for the "c" checks, appends the layer cuts: an
exact indicator z_o for each added speed o and a sequential-counter at-most constraint
removed_d + (not z_o, d | o) <= #(added speeds divisible by d). Before cutting, every d is checked
against the premise max(W, Omax) <= cap * d (as lrule_u.check_premise does); a failing premise is
an error, not a silent cut. Four worker processes, each check with a wall-clock limit (TIME) and a
conflict budget (BUDGET); 450 minutes in all; job slr-cnf-y-v1 (4 CPUs, 5 GB). Menu as always:
alphas in quarters (eighths where noted), betas in halves within [-2, 2], helpers up to 8q,
gain >= 1, added speeds at most W.

Checks, in queue order: P4e_assumed (base 4, 3-smooth, eighths, W 384, rule doubled assumed);
P2c_assumed (base 2, every speed, W 192, Poliakova's rule assumed, cuts for every odd d, premise
not claimed: a sanity check that no cut excludes her rule); M22_S6w570_all and CD19_S6w570_all
(route 35's base-6 question by MiniSat 2.2 and CaDiCaL 1.9.5); M22_C2_L56_all and CD19_C2_L56_all
(the cap 56 by the same two); C2_L64_all (cut-free, 90 min); C2c_L64, C2c_L80, C2c_L96 (cuts on
cap 56, 60 min each); C2c_L118 (90 min); S4e_L380 (base 4, 3-smooth, eighths, the whole question
below the doubled rule, 60 min); C2c_L168 (90 min); C2_L64_t56, _t58, _t60, _t62, _t64 (cut-free
split by the top, 30 min each). If C2_L64_all or all five pieces come back UNSAT, two checks go to
the front of the queue: C2c_L190 (cuts on cap 64, 120 min) and C2_L72_all (cut-free, 90 min).

## Predictions (graded in RESULTS_rules_bp.md)

- **BP-1** P4e_assumed is SAT with assumed_rule_eval [true, null]. 85%.
- **BP-2** P2c_assumed is SAT (no layer cut excludes Poliakova's rule). 90%.
- **BP-3** MiniSat and CaDiCaL both return UNSAT on S6w570_all and on C2_L56_all (route 35
  confirmed by two more solvers). 70%.
- **BP-4** C2_L64_all or all five C2_L64 pieces UNSAT (cut-free cap 64). 45%.
- **BP-5** C2c_L64 UNSAT, with fewer conflicts than C2_L64_all if both are decided. 55%.
- **BP-6** C2c_L96 UNSAT. 30%.
- **BP-7** C2c_L118 UNSAT: no every-speed base-2 rule in this menu reaches all of 58..94 at once.
  20%.
- **BP-8** C2c_L168 UNSAT. 12%.
- **BP-9** C2c_L190 runs and is UNSAT: in this menu Poliakova's rule has the smallest W of any
  base-2 local rule with any speeds (resting on the lemma and the cut-free cap 64). 7%.
- **BP-10** S4e_L380 UNSAT: eighths add nothing below the doubled rule in 3-smooth base 4. 35%.
- **BP-11** some check finds a real new rule (SAT, local_ok true, nothing assumed). 2%. If so it
  goes to exact certificates, Lean and a second agent before any claim.
- **BP-12** test_cnf_y passes and no check records an error. 75%.

## How the answer will be read

- BP-1 or BP-2 fails: that encoding (or the cut code) does not hold the rule the question is about,
  and its UNSAT answers say nothing.
- BP-3: a disagreement between solvers stops every use of the disagreeing check until explained.
- UNSAT with cuts is a result that rests on the odd-part lemma (hand proof, a second agent's
  failed attempt to break it, exact checks on four rules) and on the cut-free cap; UNSAT without
  cuts rests on neither. Results are always labelled by which.
- TIME or BUDGET: undecided; the next split is by which powers of two are removed.

## Limits

One menu only. A negative says nothing about other shift grids, helpers beyond 8q, or
counterexamples that are not local rules in Poliakova's sense; the 32 open sizes stay open
whatever this route finds. All solvers run one encoding.
