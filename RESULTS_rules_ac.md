# Route 19h2 results: the n = 79 copy shape at N = 60, 75 and 90 (final, all 3 tiers decided)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Pre-registration: [PREREG_rules_ac.md](PREREG_rules_ac.md)
(committed 2026-11-29 17:40 UTC, release v0.39.0, before any route-19h2 output existed). Code:
focus_h.py, test_focus_h.py (release v0.40.0); everything exact is top_h.py unchanged.
Raw output: [runs/h2/progress.log](runs/h2/progress.log), [runs/h2/report.txt](runs/h2/report.txt)
and [runs/h2/state.json](runs/h2/state.json) (final; the job wrote done.txt at 2026-11-29 23:19:34 UTC).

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
  top_j.py is not installed there) and in the publish gate;
- end 2026-11-29 23:19:34 UTC, `END all decided` (4 h 6 min of the 44 h allowed).

## 2. Decisions (progress.log, as written by the job)

| Tier | Base N | n = N - 1 | Menu (added speeds up to 2N + 1) | Result | Turn | Seeded classes | CEGAR iterations in the turn | Solve time |
|---|---|---|---|---|---|---|---|---|
| h75d2025 | 75 | 74 | divisors of 2025: 1, 3, 5, 9, 15, 25, 27, 45, 75, 81, 135 | **INFEASIBLE** (19:37:53 UTC) | 2 | 113 | 1 | 1467 s |
| h60d405 | 60 | 59 | divisors of 405: 1, 3, 5, 9, 15, 27, 45, 81 | **INFEASIBLE** (19:48:05 UTC) | 3 | 101 | 1 | 606 s |
| h90d405 | 90 | 89 | divisors of 405: 1, 3, 5, 9, 15, 27, 45, 81, 135 | **INFEASIBLE** (23:19:34 UTC) | 3 | 132 | 1 | 12680 s |

report.txt (final): `HIT h60d405:I3/1686 h90d405:I3/13764 h75d2025:I2/2372`,
`SPEED iterations=8 solve_s=17783 per_it=2223.0`, `STATUS new_n=- INFEASIBLE=3 all decided`.
All three tiers were decided in the first CEGAR iteration of their long turn: the exact class
clauses route 19h had already collected were enough once a single CP-SAT solve could run long
enough (h90d405 needed 3 h 31 min for that one solve).

## 3. What this settles (via the identities checked in test_focus_h.py)

- **n = 59 (N = 60).** The copy factor is m = 5. Route 19j's copy menus there are j(9) = g(45),
  j(27) = g(135), j(45) = h(225) and j(81) = h(405). The first three were already INFEASIBLE
  (routes 19g, 19h); h60d405 closes j(81). **No copy-shape rule of gain 1 at N = 60.**
- **n = 74 (N = 75, m = 25).** j(27) and j(81) lie inside h(2025) and j(9) inside h(225), all
  INFEASIBLE; j(45), the only copy menu with the new runner 125, was decided INFEASIBLE by route
  19n ([RESULTS_rules_ad.md](RESULTS_rules_ad.md)). **No copy-shape rule of gain 1 at N = 75.**
- **n = 89 (N = 90, m = 5).** As at N = 60: j(9) = g(45), j(27) = g(135), j(45) = h(225) were
  INFEASIBLE, and h90d405 = j(81) is now INFEASIBLE. **No copy-shape rule of gain 1 at N = 90.**

So the n = 79 rule's copy shape (gain 1, the four ladders 9, 27, 45, 81) is now excluded at every
5-smooth open first base where its copy factor is 5 or 25. Together with route 19j (the 27 first
bases whose top speed 2N is not 7-smooth) and the identities at N = 72 and 81 (copy factor 1,
route 19g's menus), the copy menus hold no gain-1 rule at the first base of **32 of the 35 open
sizes**. The three left are n = 62, 69 and 83 (N = 63, 70, 84, multiples of 7, where the copy
shape is studied in route 19l's 7-copy menus, still partly undecided).

Route 19h's table (24 targets) now reads **13 INFEASIBLE, 11 UNKNOWN**.

## 4. Predictions, graded as written in PREREG_rules_ac.md

- **H2-S0** (85%) test_focus_h passes in the publish gate on the first try: **yes** (release v0.40.0).
- **H2-R1** (45%) h60d405 decided by the end of the run: **yes**, INFEASIBLE.
- **H2-R2** (45%) h90d405 decided by the end of the run: **yes**, INFEASIBLE.
- **H2-R3** (30%) h75d2025 decided by the end of the run: **yes**, INFEASIBLE.
- **H2-R4** (3%) a certified rule for a new n (59, 74 or 89): **no.**
- **H2-R5** (60%, given R1 or R2 INFEASIBLE) the decided tier needed more than one CEGAR iteration
  in its long turn: **no** (each of the three was decided in one iteration).

All three tiers were decided although we gave each only a 30-45% chance: the earlier 900-s turns
had in fact collected every clause needed, and only the solve time was missing.

## 5. Independent re-check

Route 19v ([PREREG_rules_ae.md](PREREG_rules_ae.md), [RESULTS_rules_ae.md](RESULTS_rules_ae.md))
re-solved h60d405 from its saved class ids with a separately written clause builder, CNF encoding
and CDCL SAT solvers: UNSAT (re-confirmed) in 109 s. h75d2025 was UNKNOWN after 150 s + 374 s of
SAT solving, and h90d405 had not been decided when the gate probes ran; both are queued for a long
re-check (long_v.py, [PREREG_rules_af.md](PREREG_rules_af.md)).

## 6. Limits

Finite menus only. Each INFEASIBLE rests on the exact class clauses and on CP-SAT's proof of
infeasibility; for h75d2025 and h90d405 no second solver has confirmed it yet. Nothing here is a
statement about the conjecture for n = 59, 74 or 89.
