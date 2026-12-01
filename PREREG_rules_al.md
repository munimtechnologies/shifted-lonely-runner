# Pre-registration, route 19y: deletion descent from the 79-runner certificate toward n = 78

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this. Text CC BY 4.0, code Apache-2.0. Written 2026-12-01 (~04:00 UTC), before any run
of [probe_y_lib.py](probe_y_lib.py). To be graded in RESULTS_rules_al.md.

## Why a new route

The open sizes of the shifted Lonely Runner Conjecture are n = 58..62, 64..78 and 80..94 (issue
#110 of 1337isnot1337/solved-conjectures, read 30 Nov 2026). Two kinds of search have been tried
in public, and both have stalled:

- **free annealing over shifts and speeds** (aadrianvv and tomdif, n = 18..57), which reached
  n = 57; attempts at n = 55 and n = 58 by plain or padded search failed (issue #110 comments,
  F1Justin 26 Nov);
- **fixed-base rules with shifts on small finite menus** (Poliakova n >= 95, Callens n = 63, ours
  n = 79). Our 436 decided menus hold no rule for any open n ([MAP_negative.md](MAP_negative.md)).

Nobody has, as far as we can find, combined the two: start from a structured certificate and
re-anneal its shifts **freely**, off the menus. This route does that, starting with the closest
open size to our own certificate, n = 78.

One counting fact makes n = 78 a fair target: n runners at radius 1/(n+1) cover total arc length
2n/(n+1), so deleting one runner of the 79-runner cover and widening the arcs from 1/80 to 1/79
changes the total arc length only from 158/80 = 1.9750 to 156/79 = 1.9747. The loss has to be
made up by moving shifts, not by adding length.

## What runs

[probe_y_lib.py](probe_y_lib.py), gate probe Y1 (about 450 s on the Dell, one CPU):

1. **Self-test.** Delete runner 45 from [cover_n079.json](cover_n079.json) at radius 1/80 and
   check that the scoring puts it back over every gap it left.
2. **Sanity tier.** Randomise the shifts of 3 random runners of the 79-runner certificate and
   anneal for 40 s at radius 1/80; success = an exact cover again.
3. **Main tier Y-78.** For each single deletion, count the uncovered components at radius 1/79
   with the original shifts (line DEL); take the 4 best deletions and anneal each for about
   95 s at radius 1/79. Shifts are j/K with K = 25920 = 2^6 3^4 5 (it contains every shift of the
   certificate); with probability 0.15 a move may also swap the runner's speed for an unused one
   (1..160 or 7-smooth up to 316). Cost: uncovered components + 3950 x uncovered measure.
   Heat-bath moves, beta from 8 to 40, then greedy for the last 15%.
4. Every float cover is checked in **exact rational arithmetic** (the sweep of verify_cover.py)
   before anything is reported as found. A 78-runner exact cover at radius 1/79 would be a
   counterexample for n = 78; 77 runners covering at 1/79 (one runner turned out redundant) would
   be one for n = 77.

## Predictions

- **Y-S0** (80%) test_probe_y_lib passes in the publish gate on the first try.
- **Y-S1** (75%) self-test: the deleted runner at its own shift covers all the components it
  left (full_at_own equals comps).
- **Y-S2** (60%) the sanity tier finds an exact 79-runner cover again within 40 s.
- **Y-D** (50%) the best single deletion leaves at most 10 uncovered components at radius 1/79
  with the original shifts.
- **Y-1** (5%) probe Y1 finds an exact 78-runner cover at radius 1/79 (FOUND78).
- **Y-2** (25%) the best restart ends with at most 3 uncovered components at radius 1/79.
- **Y-3** (1%) a redundant runner gives an exact 77-runner cover at radius 1/79 (FOUND77).

If Y-1 fails but Y-2 holds, the next step is a longer run of the best restarts (warm start from
the BEST78 line). If Y-2 fails, the result is a negative data point: free shifts near the
79-runner structure do not get close, and the next candidates are a descent from Poliakova's
95-runner configuration and from Callens's n = 63 certificate.

## Limits

A failed search is not evidence about the conjecture: it says only that this annealer, from these
starts and in this time, found no cover. Grid shifts j/K miss covers that need other shifts.
Nothing here is about sizes other than n = 77, 78.
