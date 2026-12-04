# RESULTS_rules_bc: route 24 (gadget.py), gate probe Z15 graded; the long run's first hit

Graded 2026-12-04 ~03:00 UTC against PREREG_rules_bc.md (written before gadget.py ran anywhere).
Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked it.
Licence: CC BY 4.0 (text).

## Headline

**Two new sizes, 82 and 83, both with the pure route-24 shape and no speed changes.** The speeds
are the even numbers 2, 4, ..., 2(n + 1) without D = {4, 16, 20, 40, 96, 120}, plus
A = {3, 5, 9, 15, 45}, the same six-for-five swap as MV2's 79 and 80. Only the starting points
(shifts) were re-chosen by md80's measure descent.

| n | certificate | found by | exact check | exact margin bound | Lean |
|---|---|---|---|---|---|
| 82 | cover_n082.json | gadget long run on MV2's Dell, worker 2, 2026-12-04 02:42:46 UTC, 160 s after the start | verify_cover at 1/83 (md80.finish) | covers at 1/83.613 | queued on Inspiron |
| 83 | cover_n083.json | gate probe Z15, publish gate on MV2's Dell, 2026-12-03 22:26 UTC | verify_cover at 1/84 (md80.finish) | covers at 1/84.386 | queued on Inspiron |

test_covers.py re-checks both with verify_cover and with a second, independently written pointwise
method, at radius 1/(n + 1) and at the weaker margins 1/83.6 and 1/84.38, and checks the shape.
The 83's shifts are close to a simple pattern (most evens near 0, speeds 12, 24, 48 and 60 near
1/2, the five odd runners near 1/4), which suggests a rigid rule may exist behind the family.

Scoop check 2026-12-04 ~02:55 UTC: issue 110 of github.com/1337isnot1337/solved-conjectures still
says 58..94 remain open (newest comments 26 Nov 2026) and never mentions 81, 82 or 83; a web
search for shifted lonely runner counterexamples with 82 or 83 runners finds nothing.

## Gate probe Z15 (ran 2026-12-03 22:24-22:26 UTC; report kept in the publish ledger)

Report: `S1=PASS S2=PASS | scanned=34/34 zero=1 found=1 | best_up n=83 U=0.0e+00 |
best_dn n=69 U=1.4e-06 | FOUND=83 | elapsed=116`.

Uncovered measure per size before -> after about 5 s of descent at e = 0.002 (no speed changed
at any size):

| n | U0 | U | n | U0 | U |
|---|---|---|---|---|---|
| 81 | 2.0e-04 | 9.4e-06 | 78 | 2.9e-03 | 6.5e-04 |
| 82 | 2.9e-04 | 2.3e-06 | 77 | 3.0e-03 | 7.9e-04 |
| 83 | 7.2e-04 | **0** | 76 | 2.9e-03 | 6.7e-04 |
| 84 | 1.1e-03 | 4.0e-06 | 75 | 3.0e-03 | 6.0e-04 |
| 85 | 1.7e-03 | 2.0e-05 | 74 | 2.7e-03 | 6.7e-04 |
| 86 | 2.4e-03 | 8.4e-06 | 73 | 2.7e-03 | 5.4e-04 |
| 87 | 3.2e-03 | 7.8e-05 | 72 | 2.5e-03 | 4.3e-04 |
| 88 | 3.5e-03 | 1.2e-05 | 71 | 3.0e-03 | 5.1e-04 |
| 89 | 4.6e-03 | 3.0e-05 | 70 | 2.7e-03 | 2.9e-04 |
| 90 | 5.1e-03 | 4.5e-05 | 69 | 3.1e-03 | 1.4e-06 |
| 91 | 6.2e-03 | 4.1e-05 | 68 | 2.6e-03 | 4.4e-04 |
| 92 | 7.3e-03 | 4.1e-05 | 67 | 2.8e-03 | 5.6e-04 |
| 93 | 8.4e-03 | 7.8e-05 | 66 | 2.5e-03 | 4.4e-04 |
| 94 | 9.3e-03 | 1.3e-04 | 65 | 3.1e-03 | 6.6e-04 |
| | | | 64 | 2.6e-03 | 5.4e-04 |
| | | | 62 | 2.3e-03 | 3.6e-04 |
| | | | 61 | 2.5e-03 | 5.2e-04 |
| | | | 60 | 1.9e-03 | 3.5e-04 |
| | | | 59 | 2.6e-03 | 6.4e-04 |
| | | | 58 | 3.0e-03 | 1.0e-03 |

| id | prediction | prob. | outcome |
|---|---|---|---|
| BC-1 | S1 PASS | 97% | held |
| BC-2 | S2 PASS | 95% | held |
| BC-3 | all 34 sizes scanned | 65% | held (34/34 in 116 s) |
| BC-4 | an exact 78 in the probe | 30% | failed (U = 6.5e-04) |
| BC-5 | an exact 81 in the probe | 10% | failed (U = 9.4e-06) |
| BC-6 | at least one new size in the probe | 35% | held (83); three or more (10%): failed |
| BC-7 | some size other than 79, 80 has U0 = 0 | 10% | failed (smallest U0: 81, 2.0e-04) |
| BC-8 | smallest U in 81..94 below that in 58..78 | 50% | held (0 at 83 vs 1.4e-06 at 69) |
| BC-9 | ends within 420 s | 85% | held (116 s) |

Six of nine held. What we learned: above 80 the shape is close everywhere up to 94 (U below 1e-4
after 5 s at every size 81..93), and below 79 it is clearly farther (U about 3e-4 to 1e-3) with
one striking exception, 69 (1.4e-06). The 81 stays the hardest size above 80 relative to its
start (route 23's wall at 1/82 again).

## The long run (gadget v1 on the Dell, 4 workers, seed 24, 240 min from 2026-12-04 02:40 UTC)

Graded so far (the run ends ~06:40 UTC; the rest is graded by the next run):

- BC-10 (tests pass before the run, 85%): test_gadget and test_cover_n080 passed (15 tests, exit 0,
  02:38 UTC); test_chain was not run in that step. Held for what ran.
- BC-11 (at least one new size, 45%): **held** already: 82 (found_n082_w2.json, the first size
  worker 2 tried). Five or more (15%) and all 34 (2%): pending.
- BC-12 to BC-15: pending.
