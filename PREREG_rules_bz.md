# Pre-registration, route 45: downward from Poliakova's 95-runner cover

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-15 (about 18:30 UTC), before
any run of [pdown.py](pdown.py). To be graded in RESULTS_rules_bz.md.

## Status when written

- Open sizes of the shifted Lonely Runner Conjecture: **58..62, 68..78, 85..94 (26)**. Issue 110 of
  1337isnot1337/solved-conjectures read 2026-12-15 ~17:45 UTC: newest comment 2026-12-12 18:48 UTC
  (the c5-02 worker releases its claim; 81 and 84 kept; the 26 sizes "remain unresolved"). Zenodo
  "shifted lonely runner", newest first: our v0.97.0 (15 Dec), Ma 64/66 (9 Dec), nothing newer.
- Route 44 (`lpnear.py`, [PREREG_rules_by.md](PREREG_rules_by.md)) is running or queued and not
  graded. Route 45 does not depend on it.

## The idea

Poliakova (arXiv:2609.23952) proves E_n >= 1 for every n >= 95: her 9 -> 8 rule applied once to the
base 2, 4, ..., 192 at shift 0 (N = 96, delta = 1/97; remove 8, 32, 192; rephase 12, 24, 48, 96 to
(1 + delta)/2 and 16, 64 to -delta; add 3 and 9 at 1/4) gives 95 runners whose closed arcs of
radius 1/97 cover the circle. That is a whole unit of slack: a counterexample for n = 95 only needs
open arcs of radius 1/96.

Every route into the open sizes so far has gone **up** from smaller shapes (Ma's family V_n, our
six-for-five family) or asked for a **rule** (aadrianvv's SAT on issue 110: no Poliakova-type rule
reaches below 95; n = 94 UNSAT in his menu). Route 45 tries to **spend** the slack: delete one runner
(94 runners, target radius 1/95), re-optimise all shifts with the exact-for-the-chain LP
(`lpshift.descend`, route 38), then search with route 44's moves (LP kicks; speed moves aimed at the
binding cycle, including the top speed to multiples of n + 1, the move behind 65, 67, 81 and 84),
then delete once more (93).

**Closest earlier attempts (ours):** route 15 (27 Nov, `descent_j.py`) asked CP-SAT for a grid
re-tuning of "Poliakova minus one" at 94 and 93: UNKNOWN. Route 16 (27 Nov, `descent_k.py`) deleted
only 190 and moved shifts by best response: it stopped at a chain that touches with margin exactly
0 at radius 1/95 ([RESULTS_rules_k.md](RESULTS_rules_k.md)). Neither had the chain LP, speed moves,
the other 94 deletions or the second shift variant. Nobody else has reported a downward search from
Poliakova's cover (issue 110, Zenodo and arXiv, checked 15 Dec).

## What runs (`pdown.py`, one compete job, 4 processes, 400 minutes)

- **C0** (exact): P95 (variant 0 as above; variant 1, Table 1 of the paper: 48 and 96 at
  (1 - delta)/2, 64 at +delta) checked by `verify_cover.py` and `lpnear.own_check` at radius 1/96,
  and by `own_check` at 2/193 (between 1/97 and 1/96); speeds 1..94 at shift 0 must be rejected at
  1/95. If the negative control fails, nothing else runs.
- **C1** (pipeline control): the same rule at N = 97 (96 runners, delta = 1/98) minus speed 194 has
  exactly P95's speeds. It must be finished (descent, then up to 300 s of search) and certified at
  n = 95.
- **A**: all 95 single deletions of both variants (190 starts) at n = 94: float loneliness, descent,
  E = 1/r - 95. Top speeds first; tasks not started by +120 min are skipped.
- **A2**: the 12 best deletions with the top speed moved to 285, 380, 475 or 570 (3..6 x 95).
- **B**: until +280 min, `lpnear.run_size` at n = 94 from the 8 best states (2 per worker, distinct
  speed sets first).
- **C**: each worker deletes once more from its best n = 94 state (shuffled order, 40% of the time
  left), then searches its 3 best n = 93 states to the end.
- Any float configuration below 1/(n + 1) is certified by rationalising the shifts and must pass both
  exact checks at exactly 1/(n + 1); every found file is re-checked from disk at the end.

## Predictions

| id | prediction | probability |
|---|---|---|
| BZ-1 | C0 passes (P95 variant 0 accepted by both checkers at 1/96 and by own_check at 2/193; speeds 1..94 rejected) | 85% |
| BZ-2 | P95 variant 1 is also accepted at 1/96 | 60% |
| BZ-3 | C1 certifies the 95-runner control | 85% |
| BZ-4 | phase A finishes at least 150 of its 190 deletions | 70% |
| BZ-5 | the best phase-A E at n = 94 is at least -1e-6 (a touching chain or better, as route 16 found for 190) | 70% |
| BZ-6 | the best phase-A deletion is a speed >= 150 | 50% |
| BZ-7 | at least one accepted speed move in phase B on 3 of the 4 workers | 75% |
| BZ-8 | a certified 94-runner cover (a new size) | 7% |
| BZ-9 | a certified 93-runner cover (a new size) | 2% |
| BZ-10 | every found file passes both exact checks on the final re-check (graded only if one exists) | 95% |

## How results will be read

- BZ-1 failing on variant 0 means our reading of the rule (or the code) is wrong. The deletions
  are then deletions from a structured configuration that is not Poliakova's cover, and the route
  says nothing about her slack. The negative control failing stops the job.
- A phase-A table of E after deletion is a measurement of what one deletion costs in this shape.
  It is not a statement about the conjecture at 94.
- If the best E stays at a touching chain (E within 1e-9 of 0), the obstruction is rigid in the
  sense of route 18's lemma. The next route should then look at the binding pair, not run longer.
- A found size counts only after the standalone checker (`check65.py` pattern), a prior-art check
  (issue 110, Zenodo, arXiv) and a kernel-only Lean check, as for 65 and 67.

## Limits

One construction, one deletion depth with search (two for 93), float search with exact
certification. Negative results here are negatives for these starts and this budget only.
