# PREREG_rules_bx: route 43, MV2's six-for-five family with the top speed moved to c(n + 1)

Written 2026-12-14 (about 00:40 UTC), before any route-43 job ran anywhere. Written in a run with no
shell: fam_m.py is desk-checked only (a thin wrapper like fam_k.py; fam_g.py and gadget.py are
unchanged). Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has
checked it. Licence: CC BY 4.0 (text), Apache-2.0 (code).

## Why

Two shapes have produced covers in 58..94:

- MV2's **six-for-five family** (route 24, `gadget.py`): the even speeds 2..2(n + 1) without
  D = {4, 16, 20, 40, 96, 120}, plus A = {3, 5, 9, 15, 45}. It gave 79, 80, 82 and 83 and stalled at
  81, where two runners whose speeds add up to a multiple of n + 1 cross (README, "Why the per-size
  searches stall").
- **Moving the top speed to a multiple of n + 1** (routes 37, 39b): 65 (top 396 = 6 x 66) and 67
  (top 340 = 5 x 68), both in Zehao Ma's family V_n.

Routes 39b to 42 moved the top only within Ma's family; four of them found no new size
([RESULTS_rules_bw.md](RESULTS_rules_bw.md)). On 12 Dec 2026 the solved-conjectures tracker's worker
"c5-02" reported a cover for **n = 81** whose speed set is the six-for-five family for 81 with its
top 164 replaced by 492 = 6 x 82, with shifts found by an exact difference-constraint method
([issue 110](https://github.com/1337isnot1337/solved-conjectures/issues/110)). The same worker
reports that 1,017 further exact trials substituting larger multiples at high speeds gave no new
size, so this route is a long shot. It differs from theirs in method: a measure descent whose speed
moves can also change speeds other than the top. None of our routes ever combined the two shapes.
Route 43 does, on every open size it can:

    M_n = the six-for-five family for n with its largest speed replaced by c(n + 1)

(the largest speed is 2(n + 1) for n >= 60; for n = 59 it is 118, because D removes 120; n = 58 is
left out because D is not inside its evens). Shifts start from MV2's n = 83 cover
(`cover_n083.json`, itself a member of the family): a speed it has keeps its shift; the new top and
every even speed above 168 take the shift of 168, as `gadget.py` did when it found 83 from the 80
cover. Then the unchanged route-39b search (`fam_g.py` at 709c30d: md80 descent with shift and speed
moves, chain polish, kicks, vmax 600, R = 1/(n + 1 + e), e = 0.004 then 0.001), with exact
certification by md80.finish and both re-checks (`verify_cover.check_certificate`, `check65.check`)
on every file written.

New: `fam_m.py` saves each size's best configuration (speeds and float shifts) as `near_nNNN.json`,
so near misses can be finished exactly later; earlier routes only logged U.

## Jobs

All three: `boot_k.py` (as committed in 99313fd) and `fetch_h.py` (fetched by it at 709c30d) set
up the committed code and `ctl/cover_n083.json` from the main branch; then

`fam_m.py --c C --groups 81,86,88,90,92,94,60/78,76,74,72,70,68,59/85,87,89,91,93,62/77,75,73,71,69,61 --minutes 420 --per-size 30 --template ctl/cover_n083.json`

with 4 CPUs, 0.5 GB, any host:

- route 43a `slr-fam-m6-v1`: c = 6, seed 45
- route 43b `slr-fam-m5-v1`: c = 5, seed 46
- route 43c `slr-fam-m4-v1`: c = 4, seed 47

The 25 open sizes are 59..62, 68..78 and 85..94. **n = 81 is a positive control**: it is no longer
open, and at c = 6 M_81 is exactly the speed set of the tracker's 81 cover. c(n + 1) <= 6 x 95 =
570 <= 600 = vmax for every size. fam_m.py stops before searching if its self-check fails (the family
is defined for 59..94 and equals gadget.gadget_speeds; the template is a member of the family; M_81
has top c x 82, holds 162 and not 164).

## Predictions (graded in RESULTS_rules_bx.md)

- **BX-1** the self-check passes and all three jobs finish with exit 0 and no worker error. 85%.
- **BX-2** route 43a (c = 6) certifies n = 81 (the control). 55%.
- **BX-3** at least one of the three jobs certifies at least one of the 25 open sizes. 25%.
- **BX-4** on at least 8 of the 25 open sizes, the best U over routes 43a-c is below the best U
  over routes 39b, 40b, 41b, 42a and 42b ([RESULTS_rules_bw.md](RESULTS_rules_bw.md)). 40%.
- **BX-5** every `found_n*.json` the jobs write passes both in-job re-checks. 95%.
- **BX-6** every job writes a `near_nNNN.json` for each size it reached. 80%.

## How the answer will be read

A found open size is only a candidate. It is called a counterexample only after a standalone run of
`check65.py` on the published file and a kernel-only Lean check, as for 65 and 67, and only if no
one has published that size first (checked again at grading). If BX-2 fails while BX-1 holds, the
search cannot reach a cover that is known to exist in its own family from this start, and the next
step is an exact shift solver (difference constraints on the saved near misses) rather than more
descent.

## Limits

Same search code as routes 39b to 42; only the start family, template, sizes and seeds change.
Wall-clock slices are machine-dependent, so runs are not exactly reproducible. A miss says nothing
about whether a size has a counterexample.
