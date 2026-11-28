# Route 19f: the same exact rule search with a CDCL SAT backend (pre-registration)

Written 2026-11-28 about 17:20 UTC, before any route-19f output was seen. MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name. Text CC BY 4.0, code Apache-2.0.

## Why

Routes 19d and 19e ([PREREG_rules_r.md](PREREG_rules_r.md), [PREREG_rules_t.md](PREREG_rules_t.md))
search, at one fixed base N, for a rule of gain g in menu q that covers at the slack radius
(top_p.cegar_p: CP-SAT proposes, top_o.fixed_check tests exactly, failing classes are added).
They found the n = 79 cover ([RESULTS_n079.md](RESULTS_n079.md)), but every later solver call took
150-430 s and none was decided: after six gate probes of route 19e (T1-T6, 28 Nov 08:53-15:35 UTC)
every tier was UNKNOWN (t63 U3/879, t70 U4/881, t84 U3/881, t80 U2/439), and on Inspiron the
long-run driver (long_run.py, Addendum 1 of PREREG_rules_t.md) spent its first full hour
(3,556 s) on ONE solver call at N = 63 with 252 classes without an answer.

The model is purely Boolean: clauses, exactly-one groups, at-most-one groups and one
cardinality constraint. Dedicated CDCL SAT solvers are often much faster than CP-SAT on such
problems. Route 19f keeps the menus, the clauses, the exact checks and the certification
unchanged and swaps only the solver.

## What runs

`sat_f.py`: `build_cnf` writes top_p.solve_feas's model as CNF (sequential-counter encodings,
Sinz 2005; the equivalence argument is in the module docstring); `solve_portfolio` runs
python-sat's CaDiCaL 1.9.5, Glucose 4, MapleChrono and Lingeling in parallel processes, first
answer wins; `cegar_f` is cegar_p with that solver. `test_sat_f.py` checks the encodings by
brute force on small instances.

Gate probes (cap 470 s each, state in %TEMP%/mv2-slr-f1, seeded with the classes routes 19d/19e
collected at the same N, g and menu):

| tier | N | g | speeds | n | role | seeded from |
|---|---|---|---|---|---|---|
| f64 | 64 | 1 | 5-smooth | 63 | sanity, from scratch (CP-SAT: FOUND in 48 s) | - |
| f80 | 80 | 1 | 7-smooth | 79 | sanity, the n = 79 rule is in this menu (CP-SAT: U2/439) | t80 |
| f63, f70, f84 | 63, 70, 84 | 1 | 7-smooth | 62, 69, 83 | targets | t63, t70, t84 |
| f80g2 | 80 | 2 | 5-smooth | 78 | target | r80g2 |
| f60, f75, f90, f72, f81 | | 1 | 5-smooth | N - 1 | targets | r60 ... r81 |

Caps per turn: f64 90 s, f80 150 s, others 240 s; fewest turns first.

## Rules and predictions

- **F-S1** f64 FOUND (from scratch). Probability 85%.
- **F-S2** f80 FOUND by the end of probe F4. Probability 60%.
- **Sanity rule.** If f64 or f80 ever comes back INFEASIBLE, that is a bug: every route-19f
  INFEASIBLE is void until it is found. Any FOUND rule counts only after top_q.full_cert (three
  exact global checkers) and verify_cover.first_gap accept it at radius 1/(n+1).
- **F-R1 (the method question)** By the end of probe F4, route 19f decides (FOUND or INFEASIBLE)
  at least one target tier that CP-SAT left UNKNOWN after at least 440 s. Probability 45%.
- **F-R2** Any new n from route 19f by the end of probe F4. Probability 5%.
- **F-R3** If F-R1 holds, the first answer on the 252-class t63 instance takes under 600 s of
  portfolio time. Probability 35%.
- An INFEASIBLE target is a negative for menu q at that N and g only, never a statement about
  the conjecture.

Results go to RESULTS_rules_u.md after probe F4 or when every tier is decided, whichever is first,
with each prediction graded as written here.
