# Route 19f results: a CDCL SAT backend for the exact rule search (graded, closed)

Graded 2026-11-28 about 21:00 UTC against [PREREG_rules_u.md](PREREG_rules_u.md). MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert has checked it.
Text CC BY 4.0, code Apache-2.0.

## What ran

Two gate probes, F1 and F2 (Dell publish gate, Windows, 8 CPUs, 470 s each, 28 Nov 17:00-17:15
UTC), with python-sat installed and the smoke instance answered correctly (SMOKE
unsat_instance=UNSAT). Probes F3 and F4 were filed later but never ran: the publisher stopped
after the earlier commits of that run, so the pre-registered "by the end of probe F4" is graded
at the end of F2 instead, and this route is closed here.

| tier | N | g | n | CNF vars / clauses | portfolio time | result |
|---|---|---|---|---|---|---|
| f64 (sanity, from scratch) | 64 | 1 | 63 | 2,493 / 6,715 | 82 s (cap 90 s) | UNKNOWN |
| f80 (sanity) | 80 | 1 | 79 | 4,350 / 16,956 | 131 s (cap 150 s) | UNKNOWN |
| f63 | 63 | 1 | 62 | 3,759 / 15,005 | 203 s | UNKNOWN |
| f70 | 70 | 1 | 69 | 3,989 / 15,412 | 222 s | UNKNOWN |
| f84 | 84 | 1 | 83 | 4,509 / 18,053 | 193 s | UNKNOWN |

The first commit of route 19f's code was refused because one line of test_sat_f.py was wrong:
the brute-force check that the CNF's models are exactly the rules the clauses allow passed for
every gain, but the test also asserted that its small toy model admits a gain-1 rule, and it does
not (every removal in the toy has to be paid for by the one added speed). The corrected test
(gain 0 feasible, gain 1 not) is committed with sat_f.py and sat_worker.py, the code that produced
the table above.

## Predictions, graded as written

- **F-S1** f64 FOUND (85%): **no.** UNKNOWN after 82 s of portfolio time; CP-SAT had found it in 48 s.
- **F-S2** f80 FOUND by the end of F4 (60%): **not met** (UNKNOWN after 131 s; F3, F4 never ran).
- **F-R1** a target CP-SAT left UNKNOWN is decided (45%): **no.** f63, f70 and f84 stayed UNKNOWN.
- **F-R2** a new n (5%): **no.**
- **F-R3** (only if F-R1): not applicable.

## What it means

On these instances, a portfolio of four CDCL SAT solvers on a straight CNF encoding was not
faster than CP-SAT; on the one instance both have answered (f64) it was slower. The bottleneck is
the size of the menu, not the solver: route 19g ([PREREG_rules_v.md](PREREG_rules_v.md),
[RESULTS_rules_v.md](RESULTS_rules_v.md)) kept CP-SAT and shrank the menu, and decided 25 target
tiers in two probes. Route 19f is closed.
