# RESULTS_rules_ax: gate probe Z11 graded (the pair move; route 20, toward n = 58)

Graded 2026-12-03 ~02:20 UTC against PREREG_rules_ax.md (committed bf9bd0c before the probe ran).
Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0.

## What ran

pair58 v1 passed its unit tests in the publish gate on 2026-12-03 at 00:44 UTC and was committed
(93ba775, release v0.75.0). Gate probe Z11 ran at 00:46 UTC (standard library, 99 s). Its full
report, as kept in the publish ledger:

```
REPORT Z11 pair58 v1 on anneal58 v3, stdlib
S1 split=[2, 4, 0.4799] impossible=None -> PASS
S2 n=12 ratchet2 bad=0 pair_steps=6 -> PASS
N1 n57 margin 0.111155 -> 0.112788 sec=4 -> PASS
R1 single steps=0 tries=6 stall=True speed_changes=0 sec=2 -> PASS
R2 pair_steps=0 single_steps=0 pair_calls=4 tested=0 speed_changes=0 stall=True last=[] sec=77 -> PASS
elapsed=99
STATUS S1=PASS S2=PASS N1=PASS R1=PASS R2=PASS | m57 0.1112->0.1128 | single->0.1128 (0/6stall) | pair->0.1128 exact>=0.11 pair_steps=0 single_steps=0 pair_calls=4 speed_changes=0 stall=True
```

A reporting flaw: in ratchet2 the counter `tested` is only increased when a pair move is returned,
so `tested=0` says nothing about how many runner-1 shifts were tried. The four pair calls (one per
eps) took about 75 s in all, well under their 60 s caps each, so each call went through all of its
pairs (at most 60) and found no move.

## Grades

| id | prediction | outcome | grade |
|---|---|---|---|
| AX-1 | S1 PASS: split case solved, impossible case refused (95%) | split with speeds 2 and 4, slack 0.48; impossible refused | true |
| AX-2 | S2 PASS on 3 random 12-runner configurations (90%) | bad = 0 | true |
| AX-2b | at least one pair step among the three (60%) | 6 pair steps | true |
| AX-3 | N1 PASS (95%) | 0.111155 -> 0.112788 | true |
| AX-3b | polished margin above 0.1125 (85%) | 0.112788 | true |
| AX-4 | R1 PASS (95%) | PASS | true |
| AX-4b | R1 stalls before 70 s (50%) | stalled at once (6 tries, 2 s) | true |
| AX-5a | R2: at least one accepted pair step (50%) | 0 | false |
| AX-5b | a pair step brings in a new speed (30%) | none | false |
| AX-5c | final margin at least 0.02 above R1's (25%) | +0 | false |
| AX-5d | final margin at least 0.3 (8%) | 0.1128 | false |
| AX-5e | at least 0.5 (2%) | 0.1128 | false |
| AX-5f | stalls (no pair step at any eps) before the time runs out (35%) | stalled after 4 pair calls | true |
| AX-6 | R2 PASS: exact margin bound for the final 57 (90%) | exact >= 0.11 | true |
| AX-7 | ends within 400 s (90%) | 99 s | true |

Ten true, five false. As in Z10, the machinery works on small random cases (six pair steps there)
and does nothing on the published 57.

## What we learned

- **No sampled pair move improves the published 57 at any of the four radii.** The search is
  exact over runner 2 (every speed, every shift) but samples runner 1's shift (48 anchored shifts
  per speed, 26 speeds), so this is NOT a proof that no two-runner change exists.
- With Z10, this closes route 20 as planned: the 57's tight set needs three or more runners to
  move together, or a different base. The many-runner CP-SAT move (lns19z.py) pointed at the 57 is
  the remaining tool there, after the Inspiron runs Z1i and Z6 end.
- Meanwhile Z10 showed that MV2's own 79-runner cover has margin 0.469 after polishing, close to the
  strong-base level of about 0.5. Route 21 (PREREG_rules_ay.md) uses it as a base for 80.
