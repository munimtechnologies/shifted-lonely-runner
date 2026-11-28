# Route 19h: two-ladder menus for gain 2 (pre-registration)

Written 2026-11-28 about 21:00 UTC, before any route-19h output was seen. MV2, Munim, Inc.
(mv2@munimtech.com). Made with AI agents working in MV2's name. Text CC BY 4.0, code Apache-2.0.

## Why

Route 19g ([PREREG_rules_v.md](PREREG_rules_v.md), [RESULTS_rules_v.md](RESULTS_rules_v.md))
restricts the exact fixed-N rule search to menus g(D), whose added odd speeds are the divisors of
one odd D. It decides tiers in seconds, re-found the n = 79 rule in 5 s, and ruled out D = 45 (the
n = 79 ladder: 3, 5, 9, 15, 45) and D = 81 (Callens's n = 63 ladder: 1, 3, 9, 27, 81) at all eleven
target bases, at gain 1 and gain 2.

The two known ladders were found at different bases (N = 80 and N = 64). A rule of gain 2 removes
two more runners than it adds; one natural way to get there is two ladders working side by side.
Route 19h asks whether a menu holding both ladders at once, D = lcm(45, 81) = 405, or the 5-heavy
ladders D = 225 and D = 2025 = lcm(81, 225), allows a rule of gain 2 at N = 80, 64, 96 (n = 78,
62, 94), or a rule of gain 1 at the 5-smooth bases where route 19g found nothing (N = 72, 60, 90,
75, 81; n = 71, 59, 89, 74, 80). All eight targets are in the open range 58..62, 64..78, 80..94.

## Menu and search

Exactly route 19g's (top_g.cegar_g, unchanged): touchable speeds (5-smooth multiples of 4 and the
top speed 2N) removed, untouched or rephased with s0 in {0, 1/2}; added speeds the divisors of D
up to 2N + 1 at s0 in {1/4, 3/4}; offsets in halves of delta = 1/(N+1) on [-2, 2]; the exact
fixed-N closed-cover test at the slack radius 128/(128(n+1)+1); any FOUND rule counts only after
four exact global checks at R = 1/(n+1). Each g(405) contains g(45) and g(81), so it contains both
known ladders and the n = 79 rule (test_top_h.py checks this). INFEASIBLE means only "no rule of
gain >= g in menu g(D) at that base"; it is never a statement about the conjecture.

Tiers (top_h.py, 25): sanity h80d405 (N = 80, gain 1, must come back FOUND); then for D = 405,
225, 2025 in that order, the bases (80, gain 2), (64, 2), (96, 2), (72, 1), (60, 1), (90, 1),
(75, 1), (81, 1). Fewest turns first. Implication as in route 19g: a directly decided INFEASIBLE
at D' settles D when the added set of D lies inside that of D' at the same base and gain (2025
covers 405 and 225); a certified FOUND skips the other D at that base and gain. Seeds: classes
from the gate caches of routes 19d/19e and from route 19g's tiers at the same base and gain.

Runs: gate probes H1, H2 (470 s each, cap 180 s per turn, sanity 150 s, 8 workers, cache
%TEMP%/mv2-slr-h1) and, if a machine is free, a long run (top_h.py main: cap 900 s per turn,
2 workers, up to 20 h, lowest CPU priority, memory-capped).

## Predictions

- **H-S1** h80d405 comes back FOUND and certified by the end of probe H1. Probability 85%.
- **Sanity rule.** If h80d405 ever comes back INFEASIBLE, that is a bug: every route-19h
  INFEASIBLE is void until it is found.
- **H-M** Mean CP-SAT time per iteration over all route-19h turns (SPEED line) is below 60 s at
  the end of probe H2. Probability 50%.
- **H-R1** At least one of the three gain-2 tiers at D = 405 (h80g2d405, h64g2d405, h96g2d405) is
  decided directly by the end of probe H2. Probability 45%.
- **H-R2** At least 12 of the 24 target tiers are decided (directly or by implication) by the end
  of the long run, if it runs. Probability 40%.
- **H-R3** Route 19h gives a certified rule for any new n. Probability 5%.

Results go to RESULTS_rules_w.md after probe H2 and again when the long run ends, each
prediction graded as written here.
