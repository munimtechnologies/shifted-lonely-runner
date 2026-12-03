# RESULTS_rules_ay: gate probe Z12 graded (route 21, growing the polished 79 to 80 runners)

Graded 2026-12-03 ~04:45 UTC from the publish ledger entry of 2026-12-03T02:23:12Z (grow80 v1 on
anneal58 v3 and pair58 v1, standard library, 119 s). Predictions: PREREG_rules_ay.md. Made with AI
agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it. Licence: CC BY 4.0.

## The report's STATUS line (verbatim)

    STATUS S1=PASS S2=PASS P79=PASS Q79=PASS G=PASS H=PASS | m79 0.469030 exact>=0.459
    ratchet->0.469030 (0/6stall) base exact>=0.459 | gaps81 n=128 tot=4.617e-04 max=4.124e-05 |
    top 162,164,246,166,216,270 cov=0.488 | m80 add=-0.5310 pol=-0.5310 rat=-0.5310 pair=-0.5310
    pair_steps=0 single_steps=0 | FOUND80=NO

Candidate lines: the six added speeds 162, 164, 246, 166, 216 and 270 covered 48.8%, 42.3%, 40.0%,
35.8%, 31.2% and 30.3% of the gap measure at R = 1/81, and every one of them gave E80 = -0.5310
after adding, after chain polish and after the ratchet (0 steps, 0 speed changes). H (ratchet2 on
w = 162): 0 pair steps, 0 single steps, 4 pair calls, margin80 = -0.530970. The BASE79 line (shifts
of the polished 79 as numerators over 10^8, exact margin >= 0.459) was printed.

## Grades

| # | Prediction | Outcome | Held? |
|---|---|---|---|
| AY-1 | S1 PASS (95%) | PASS, 12 cases, 0 bad | yes |
| AY-2 | S2 PASS (98%) | PASS | yes |
| AY-3 | P79 = 0.469030, exact >= 0.459 (95%) | 0.469030, exact >= 0.459 | yes |
| AY-4a | Q79 at least one ratchet step (35%) | 0 steps of 6 tries | no |
| AY-4b | Q79 margin >= 0.5 (10%) | 0.469030 | no |
| AY-4c | Q79 stalls before its time runs out (70%) | stalled | yes |
| AY-5a | at least 10 gaps at 1/81 (75%) | 128 | yes |
| AY-5b | at least 100 gaps (35%) | 128 | yes |
| AY-5c | total gap measure below 0.01 (70%) | 4.617e-4 | yes |
| AY-6a | best added speed covers >= 25% of the gap measure (40%) | 48.8% | yes |
| AY-6b | ... >= 50% (15%) | 48.8% | no |
| AY-7 | G PASS (95%) | PASS | yes |
| AY-8a | best E80 above -0.48 (60%) | -0.5310 | no |
| AY-8b | best E80 >= -0.3 (25%) | -0.5310 | no |
| AY-8c | best E80 >= -0.1 (8%) | -0.5310 | no |
| AY-9a | H PASS (95%) | PASS | yes |
| AY-9b | at least one accepted pair step (30%) | 0 | no |
| AY-9c | final float E80 > 0 (3%) | no | no |
| AY-9d | FOUND80 (2%) | NO | no |
| AY-10 | a BASE79 line is printed (95%) | printed | yes |
| AY-11 | the probe ends within 400 s (90%) | 119 s | yes |

12 of 21 held. Every sanity check passed; every prediction of progress toward 80 failed.

## What it means

E80 sat at exactly the zero point, 0.469030 - 1, for all six added speeds and through every move.
This is not a weak search but a flat objective. gamma is the maximum over times t of the distance
to the nearest covering arc centre, and the chain-polished 79 reaches that maximum at many times
at once (the chain LP equalises them). An added runner covers about half of the gap measure at
1/81 but not every one of those critical times, so gamma, and with it E80, does not move; the
polish, the ratchet and the pair moves all judge a move by gamma and so never see an improvement.
The same holds for the iterated local search of long80 v1 (PREREG_rules_az.md), whose B phase
(the exact base79_polished.json) is still useful but whose 80-runner phases are expected to stay
at the zero point.

The fix is to judge moves by a quantity that does fall when an added runner helps: the measure of
the times left uncovered at a fixed radius just below 1/81. That is route 22, md80.py,
pre-registered in PREREG_rules_ba.md.
