# Pre-registration, gate probe Z4: route 19v re-decided (n = 80) and route 19d (n = 78)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-02 (~18:40 UTC), before any
run of the code. Graded in RESULTS_rules_ar.md.

## Status when written

Open sizes for the shifted Lonely Runner Conjecture: 58..62, 64..78, 80..94 (known: 5..57, 63
by Callens, 79 by us in [cover_n079.json](cover_n079.json), Lean kernel-checked, and n >= 95 by
Poliakova, arXiv 2609.23952). Gate probe Z2 ([RESULTS_rules_ap.md](RESULTS_rules_ap.md)) showed that
no single added runner extends cover_n079 to n = 80 and that the best such extension has largest
gap exactly 1/81. Gate probe Z3 ([RESULTS_rules_aq.md](RESULTS_rules_aq.md)) was UNDECIDED: its one
cell stopped on the node budget, although a two-cycle 10 -> 152 -> 10 was printed.

## Part B: route 19v re-decided

Same question and the same toys S3a-S3c as PREREG_rules_aq.md, with the ordering decided by
`order_fix2` in [probe_z4_lib.py](probe_z4_lib.py): choose for every touching point one pair
(a, b) in A_p x B_p and require the chosen edges a -> b to be acyclic (equivalent to the existence
of the order; complete search that skips constraints already implied by a path and never closes a
cycle; tested against brute force over all orders). The report also prints the touching times of
every edge of the M0 cycle.

## Part C: route 19d, delete two runners and add one, n = 78 at radius 1/79

Question: do two runners a, b of cover_n079 and one new runner (v, s) exist such that the 77 kept
runners plus (v, s) cover the circle with open arcs of radius 1/79? That is a 78-runner
counterexample, a size open today. v may be any speed not among the kept 77 (so a deleted speed at
a new shift counts too); the other 77 shifts stay fixed.

Method (exact, complete over all 3,081 pairs): C_u = closed uncovered set of the 78 runners other
than u at 1/79; W_u(v) = open arc of shifts with which speed v covers every component of C_u (Z2
method). C_a and C_b lie inside U_ab, so (a, b, v) can work only if W_a(v) and W_b(v) meet, and v
is bounded by v L < 2R for the longest component. Only those triples get the exact computation on
U_ab, and any non-empty arc is re-checked by an independent exact sweep of all 78 runners. A
runner whose deletion alone leaves no gap would already give n = 78 and is reported.

Sanity tiers, which must pass before a negative counts:
- **S4** (cover by construction): speeds 1, 2, 3 at shift 0 plus speeds 5, 6 at shifts 1/3, 1/5,
  at radius 1/4 - 1/1000; deleting 5 and 6 and adding speed 4 must be found and verified.
- **S5** (brute force): on that toy and 20 random 5-runner toys, the pruned scan must give exactly
  the same set of (a, b, v) as a direct computation on every pair and speed up to 12, with at least
  one positive and every found shift verified by the sweep.

Run: gate probe Z4 (test_probe_z4.py, budget 420 s), reported through the publish ledger; library
tests (test_probe_z4_lib.py) gate the library commit.

## Predictions

| id | prediction | prob. |
|---|---|---|
| AR-S0 | test_probe_z4_lib.py passes in the gate on the first try | 65% |
| AR-S3 | S3a-S3c pass with order_fix2 | 90% |
| AR-S45 | S4 and S5 pass | 80% |
| AR-B | part B: NONE80-first-order (complete, no budget stop), cycle 10 -> 152 -> 10 shown | 85% |
| AR-B2 | the two M0 cycle edges sit at mirror times t and 1 - t | 75% |
| AR-C0 | no single runner of cover_n079 is redundant at 1/79 | 95% |
| AR-C1 | FOUND78: an exactly verified 78-runner cover at 1/79 | 3% |
| AR-C2 | part C completes within the budget with no capped pairs | 70% |
| AR-C3 | fewer than 100 triples pass the necessary filter | 55% |

Grading rules. A part C negative counts only if S4 and S5 pass, the scan is complete and no pair
is capped; it is then an exact statement about this one move type on this one configuration. A
FOUND78 is re-checked by verify_cover.py, then by Lean's kernel (gen_lean_cover.py version 5), and
the closest records are read in full before any public claim. Nothing about the original Lonely
Runner Conjecture follows either way.

## Limits

One fixed 79-runner configuration. Part B allows only infinitesimal moves; part C keeps 77 shifts
fixed and adds one runner. Neither says anything about other 78- or 80-runner shapes; the compute
search Z1 (PREREG_rules_ao.md, still queued) explores wider moves heuristically.
