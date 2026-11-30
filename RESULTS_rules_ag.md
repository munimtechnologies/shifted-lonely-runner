# Route 19x: interim results (Lean proof of the 79-runner counterexample)

Graded 2026-11-30 (interim) against [PREREG_rules_ag.md](PREREG_rules_ag.md) and its amendment
[PREREG_rules_ah.md](PREREG_rules_ah.md). MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents
working in MV2's name; no human expert has checked it. Text CC BY 4.0, code Apache-2.0.

## What ran

- 2026-11-30 04:00 UTC, publish gate (Windows): test_gen_lean_cover.py version 1. Nine small tests
  passed; the 79-runner test failed: at radius 1/81 the closed windows do not cover [0, 1), and the
  first hole starts right after t = 1/160 (report: covered False, first_uncovered_after 1/160). The
  code commit was refused, as test_first requires.
- 2026-11-30 05:34 UTC, hands on the Dell: the Lean install on Inspiron was **not attempted**. The
  hands session's shell refused its first commands (mkdir and ssh needed an approval nobody could
  give in a non-interactive session), so nothing was installed or run.

## Predictions, graded as written

- **X-S0** (85%) test_gen_lean_cover passes in the gate, including the cover at 1/81: **no.** The
  cover at 1/81 does not exist. Cause: 1/81 was our assumption; the certificate only promises an
  open cover at 1/80 (see PREREG_rules_ah.md). This is a wrong radius, not a wrong counterexample.
- **X-S1** (70%) toolchain and Mathlib install in the first hands try: **no** (not attempted; the
  hands shell was blocked). Re-filed with a fallback (type the same commands into a PowerShell
  window on the Dell, which worked for route 19n's hands on 2026-11-30).
- **X-R1**, **X-R2**: **open** (no Lean run yet).
- **X-R3** (must hold) if Lean and Python disagree, the Python certificate is not trusted until
  the cause is found: **holds** (no Lean run; the Python-side failure above was found and
  explained before any claim used the 1/81 radius).

## Next

Version 2 of the generator and of lean/SLRCover.lean (PREREG_rules_ah.md) computes the exact
loneliest moment and uses it as the radius. Gate probe X1 reports the exact value; the Lean run on
Inspiron follows.

## Limits

No Lean result exists yet. Nothing here changes the status of the 79-runner counterexample, which
rests on exact Python checks written by the same team.
