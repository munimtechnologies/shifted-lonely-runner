# Route 19h2 results: the n = 79 copy shape at N = 60, 90 and 75 (interim, 2 of 3 tiers decided)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_ac.md](PREREG_rules_ac.md)
(committed 2026-11-29 17:40 UTC, release v0.39.0, before any route-19h2 output existed). Code:
focus_h.py, test_focus_h.py (release v0.40.0); everything exact is top_h.py unchanged.
Raw output: [runs/h2/progress.log](runs/h2/progress.log), [runs/h2/report.txt](runs/h2/report.txt)
and [runs/h2/state.json](runs/h2/state.json) (a snapshot of the running job, mirrored from Inspiron).

**Scope.** Every INFEASIBLE below says only that a finite menu holds no fixed-base rule of gain
>= 1 at that base, checked by an exact CP-SAT model over exact class clauses. It is never a
statement about the shifted Lonely Runner Conjecture.

## 1. What ran

Route 19h's own long run on Inspiron (top_h.py, started 2026-11-28 22:49 UTC) stopped early: its
last log line is at 2026-11-29 01:49 UTC and Inspiron rebooted at 02:23 UTC, so it never wrote
done.txt. Route 19h2 resumed the three focus tiers from that run's last saved state:

- start 2026-11-29 19:13 UTC on Inspiron, `focus_h.py --hours 44 --cap 14400 --workers 4`, nice 19,
  4 GB memory cap; START line `ortools=True preinstalled ext=29 g1=63 tiers=3`;
- the test file test_focus_h.py passed on Inspiron before the start (5 tests, 1 skipped because
  top_j.py is not installed there) and in the publish gate.

## 2. Decisions so far (progress.log, as written by the job)

| Tier | Base N | n = N - 1 | Menu (added speeds up to 2N + 1) | Result | Turn | Seeded classes | CEGAR iterations in the turn | Solve time |
|---|---|---|---|---|---|---|---|---|
| h75d2025 | 75 | 74 | divisors of 2025: 1, 3, 5, 9, 15, 25, 27, 45, 75, 81, 135 | **INFEASIBLE** (19:37:53 UTC) | 2 | 113 | 1 | 1467 s |
| h60d405 | 60 | 59 | divisors of 405: 1, 3, 5, 9, 15, 27, 45, 81 | **INFEASIBLE** (19:48:05 UTC) | 3 | 101 | 1 | 606 s |
| h90d405 | 90 | 89 | divisors of 405: 1, 3, 5, 9, 15, 27, 45, 81, 135 | UNKNOWN, third turn running (cap 4 h) | - | - | - | - |

report.txt at 20:11 UTC: `HIT h60d405:I3/1686 h90d405:U2/1075 h75d2025:I2/2372`,
`STATUS new_n=- INFEASIBLE=2 UNKNOWN=1`. Both INFEASIBLE tiers were decided in the first CEGAR
iteration of their long turn: the exact class clauses route 19h had already collected were enough
once a single CP-SAT solve was allowed to run longer than 900 s (h75d2025) or ran again on the
saved clauses (h60d405).

## 3. What this settles (via the identities checked in test_focus_h.py)

- **n = 59 (N = 60).** The n = 79 rule's copy factor is m = 5, and N = 60 is one of the two open
  first bases with the same factor and a 5-smooth top speed. Route 19j's copy menus there are
  j(9) = g(45), j(27) = g(135), j(45) = h(225) and j(81) = h(405). The first three were already
  INFEASIBLE (routes 19g, 19h); h60d405 now closes j(81). So **no copy-shape rule of gain 1 at
  N = 60 in any of the four ladders.**
- **n = 74 (N = 75, m = 25).** j(27) and j(81) lie inside h(2025) and j(9) inside h(225), so all
  three are now INFEASIBLE by containment (same touchable and fixed sets at this base). The only
  copy menu left at N = 75 is **j(45)**, which adds the speed 125 that no tested menu has; it is
  pre-registered as route 19n ([PREREG_rules_ad.md](PREREG_rules_ad.md)). j(45)'s other added
  speeds (1, 3, 5, 9, 15, 25, 45, 75) are exactly those of h(225), INFEASIBLE at N = 75 in route
  19h, so any rule in j(45) at N = 75 must add the runner 125.
- **n = 89 (N = 90).** Still open: j(81) = h90d405 is in its third turn.

Route 19h's table (24 targets) now reads 12 INFEASIBLE, 12 UNKNOWN.

## 4. Predictions graded so far (as written in PREREG_rules_ac.md)

- **H2-S0** (85%) test_focus_h passes in the publish gate on the first try: **yes** (code commit
  2026-11-29 17:40 UTC, release v0.40.0).
- **H2-R1** (45%) h60d405 decided by the end of the run: **yes**, INFEASIBLE.
- **H2-R2** (45%) h90d405 decided by the end of the run: pending.
- **H2-R3** (30%) h75d2025 decided by the end of the run: **yes**, INFEASIBLE.
- **H2-R4** (3%) a certified rule for a new n: **no** for n = 59 and n = 74 (both tiers
  INFEASIBLE); n = 89 pending.
- **H2-R5** (60%, given R1 or R2 INFEASIBLE) the decided tier needed more than one CEGAR iteration
  in its long turn: **no** (h60d405 and h75d2025 were each decided in one iteration).

Route 19h's own prediction H-R2 (at least 12 of 24 targets decided by the end of its long run,
RESULTS_rules_w.md): **no** for route 19h's run itself, which ended at 10 of 24 when Inspiron
rebooted; route 19h2, a separate pre-registered continuation, has since brought the table to 12.

## 5. Limits

Finite menus only. An INFEASIBLE rests on the exact class clauses and on CP-SAT's proof of
infeasibility; no independent solver has re-checked these two proofs yet. Nothing here is a
statement about the conjecture for n = 59, 74 or 89.
