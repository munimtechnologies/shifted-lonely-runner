# The negative map: where the n = 79 rule's shape has been ruled out (status 2026-11-29 22:15 UTC)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked these results yet. Text CC BY 4.0. Data: [map_negative.csv](map_negative.csv) (one row
per route) and [map_by_n.csv](map_by_n.csv) (one row per open size n).

**Scope.** Every INFEASIBLE here says only that a stated finite menu holds no fixed-base rule of
the stated gain at the stated base, checked by an exact CP-SAT model over exact class clauses,
with sanity tiers that re-find and certify the known rules for n = 79 (ours) and n = 96
(Poliakova, arXiv:2609.23952). It is never a statement about the shifted Lonely Runner
Conjecture. The open sizes are n = 58..62, 64..78, 80..94 (35 cases; n = 63 is Callens's, n = 79
ours, n >= 95 Poliakova's; issue #110 of 1337isnot1337/solved-conjectures and web searches on
2026-11-29 show no claim for any of the 35).

## What a "rule" is

A fixed-base rule at base N starts from the runners 2, 4, ..., 2N (all at shift 0, loneliness
exactly 1/(N+1)), removes some, rephases some and adds odd runners at quarter shifts, so that the
runner set never gets lonelier than 1/(N+1) while the number of runners drops by the gain g. A
gain-g rule at base N gives a counterexample with n = N - g runners. Every known counterexample
with n >= 58 comes from such a rule: Poliakova's 9 -> 8 rule (needs N >= 96), Callens's
n = 63 rule (N = 64) and our n = 79 rule (N = 80).

## Status by route

| Route | Menus | Targets | No rule (INFEASIBLE) | Undecided | Results |
|---|---|---|---|---|---|
| 19g | single divisor ladders g(D), 9 ladders, gain 1 at the 8 first bases with 7-smooth top, gain 2 at N = 64, 80, 96 | 99 | 99 | 0 | [RESULTS_rules_v.md](RESULTS_rules_v.md) |
| 19i | g(45), g(81), g(135), gain 1 at the 27 other first bases | 81 | 81 | 0 | [RESULTS_rules_x.md](RESULTS_rules_x.md) |
| 19j | copy menus j(81), j(45), j(27), j(9), gain 1 at the 27 first bases with non-7-smooth top | 108 | 108 | 0 | [RESULTS_rules_y.md](RESULTS_rules_y.md) |
| 19k | copy menus, gain 2 at the 32 second bases N = n + 2 | 128 | 128 | 0 | [RESULTS_rules_z.md](RESULTS_rules_z.md) |
| 19h (+19h2) | two-ladder menus h(405), h(225), h(2025) at the 5-smooth bases | 24 | 12 | 12 | [RESULTS_rules_w.md](RESULTS_rules_w.md), [RESULTS_rules_ac.md](RESULTS_rules_ac.md) |
| 19n | copy menu j(45) at N = 75 | 1 | 1 | 0 | [RESULTS_rules_ad.md](RESULTS_rules_ad.md) |
| 19l | 7-copy menus at the open bases divisible by 7 | 32 | 6 | 26 | [RESULTS_rules_aa.md](RESULTS_rules_aa.md) |
| 19m | modulus-6 menu (runners in thirds) | 35 | 0 | 35 | [RESULTS_rules_ab.md](RESULTS_rules_ab.md) |

In all, 435 finite menus are decided and none holds a rule; 73 are undecided. No route has found
a rule for any open n.

## What is settled, in one sentence each

1. **Single ladders at the first base.** For all 35 open n there is no gain-1 rule at
   N = n + 1 in the divisor-ladder menus g(45), g(81), g(135) (and six more ladders at the 8 bases
   with 7-smooth top) (19g, 19i).
2. **The copy shape at the first base.** At the 27 first bases whose top speed 2N is not
   7-smooth, adding the m-copy of the n = 79 pattern (m = N without its factors 2 and 3) creates
   no gain-1 rule with ladder 81, 45, 27 or 9 (19j). At N = 72 and 81 (m = 1) the copy menus are
   route 19g's menus, so the same holds there. **The same now holds at N = 60 (n = 59, m = 5)
   and N = 75 (n = 74, m = 25)** (19h2, 19n; below).
3. **The copy shape at the second base.** At all 32 second bases N = n + 2 (and with single
   ladders at N = 64, 80, 96 for the other three n), no gain-2 rule (19k, 19g).

## Where the n = 79 shape is still undecided

Among the 5-smooth first bases, the n = 79 rule's copy shape is now closed everywhere except
N = 90 (n = 89):

- **N = 60: closed** (h60d405 INFEASIBLE, route 19h2, 29 Nov 19:48 UTC; j(9) = g(45),
  j(27) = g(135), j(45) = h(225) were already INFEASIBLE; identities checked by test_focus_h.py).
- **N = 75: closed.** j(9) lies in h(225) and j(27), j(81) in h(2025), all INFEASIBLE (19h, 19h2);
  j(45), whose only new runner is 125, was decided INFEASIBLE by route 19n on 29 Nov 20:31 UTC in
  one 12-s CP-SAT call over 113 class clauses collected by route 19h.
- **N = 90: j(81) = h(405) still UNKNOWN**, in a 4-hour turn on Inspiron (route 19h2).

The other undecided cells are the 7-copy menus at N = 63, 70, 91 (and gain 2 at 70, 77, 91), the
D = 45 7-copy menus at N = 77, 84 and 91, the remaining D = 405 and D = 2025 menus of route 19h,
and all of route 19m (whose long run on the Dell had given 11 of its 35 targets one 900-s turn
each by 21:42 UTC, all UNKNOWN).

## Independent re-check (route 19v, pre-registered)

[PREREG_rules_ae.md](PREREG_rules_ae.md): verify_v.py rebuilds the menus, z-intervals, clauses and
a CNF encoding with code separate from the original search, and re-solves j75d45, h60d405,
h75d2025 and route 19h's other direct INFEASIBLE tiers with CDCL SAT solvers instead of CP-SAT,
after a sanity tier that holds a known rule. Results will be in RESULTS_rules_ae.md.

## Limits

Finite menus only: a rule outside every menu tested here (other added speeds, other shifts or
offsets, other bases, gains above 2, or no fixed-base structure at all) is not excluded. The
INFEASIBLE results rest on CP-SAT's proofs over exact class clauses; the independent re-check of
route 19v has not reported yet. The work was carried out with AI agents working in MV2's name; no
human expert has checked it.
