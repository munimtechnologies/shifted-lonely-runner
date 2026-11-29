# Route 19m pre-registration: fixed-base rules at modulus 6 (runners in halves and thirds)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this work. Text CC BY 4.0. Written and committed on 2026-11-29 (about 07:40 UTC)
before any route-19m solver output exists. Code: top_m.py, test_top_m.py.

**Scope.** Every INFEASIBLE this route reports says only that the finite menu m(45) holds no
fixed-base rule of gain >= 1 at that base. It is never a statement about the shifted Lonely
Runner Conjecture. A FOUND rule is only reported as a new case after the four exact global checks
(sweep, endpoints, distinct speeds, stand-alone) pass for n = N - 1 at R = 1/(n + 1).

## 1. Why this route

Every fixed-base search so far (routes 19, 19b-19l) and every known rule in the range (Callens's
n = 63, our n = 79, Poliakova's 9 -> 8 rule for n >= 95, arXiv:2609.23952) uses the even base
2, 4, ..., 2N: in the time scale of the base 1, ..., N each added runner has a speed a/2. Route 19j
(RESULTS_rules_y.md) has now closed the n = 79 rule's two-copy shape at all 27 bases whose top
speed is not 7-smooth (108 of 108 menus INFEASIBLE), and routes 19k and 19l are closing gain 2 and
the 7-copy. More menus of the same kind are unlikely to find 62, 78 or 94.

rules_m.py (this repository, 2026-11-25) proves the fixed-N criterion for any modulus m (base m,
2m, ..., mN; classes k in [0, q) with gcd(k, q/m) = 1) and a scaling lemma: multiplying every speed
of a rule by u gives a rule of modulus u m that passes iff the original does. So modulus 6 holds
every modulus-2 rule and in addition runners with speeds a/3 (thirds). No fixed-N search has used
a modulus other than 2: our earlier modulus-m work (rule_search_m.py) searched Poliakova-type
uniform rules, which must work for every N at once and cannot use the slack radius or the top
trick. Poliakova's own constructions use modulus 2 (her density 1/3 for scales coprime to 6 is
about which odd scales are admissible, not about the base).

## 2. Menu m(D) at base N, modulus 6 (top_m.menu_m), D = 45

- touchable: 3 x the touchable speeds of route 19j's menu j(45) at N (5-smooth multiples of 4 up
  to 2N, the copy m_of(N) 2^a 3^b with a >= 2, the top speed 2N), rephased with s0 in {0, 1/2};
- added, halves type: 3 x the added speeds of menu j(45) (divisors of 45 and m_of(N) times them,
  up to 2N + 1), s0 in {1/4, 3/4};
- added, thirds type (new): 2^k c for k >= 1 and c in {1, m_of(N)}, up to 6N + 3; these are the
  speeds 2^(k-1) c / 3 in the base-1 time scale, the 2-power ladder that mirrors the 3-power ladder
  of the halves; s0 in the sixths and quarters {0, 1/6, 1/4, 1/3, 1/2, 2/3, 3/4, 5/6};
- offsets: halves of delta on [-2, 2] for every runner, as in routes 19g-19l.

So menu m(45) contains 3 x menu j(45) exactly, plus the thirds. Exact fixed-N test:
top_m.fixed_check_m (top_o.fixed_check with base 6, ..., 6N and gcd(k, q/6) = 1); CEGAR loop,
CP-SAT model and the four global checks unchanged. Seeds: route 19j's collected classes for
j<N>d45, lifted to the three modulus-6 classes over each.

## 3. Tiers (36)

- Sanity m80 (N = 80): holds 3 x the n = 79 rule (test_top_m checks that it lies in the menu,
  passes fixed_check_m and the four global checks).
- Targets, gain 1, at every N = n + 1 for the 35 open n (58..62, 64..78, 80..94), in the order
  N = 63, 79, 95 (n = 62, 78, 94) first, then N = 93 down to 59.

## 4. Predictions (graded in RESULTS_rules_ab.md)

- **M-S0** (75%): test_top_m passes in the publish gate on the first try (the code was written
  without running it).
- **M-S1** (80%): sanity m80 FOUND and certified. If it is INFEASIBLE, every route-19m INFEASIBLE
  is void.
- **M-R1** (35%): at least 3 of the 35 targets decided by the end of gate probe M1.
- **M-R2** (40%): all 35 decided by the end of a long run (18 h, 4 workers).
- **M-R3** (3%): a certified rule for a new n.
- **M-R4** (90%, given a hit at one of the 27 route-19j bases): the hit adds at least one thirds-type
  speed. A hit with none would contradict route 19j's INFEASIBLE for j(45) at that base and is
  treated as a bug to find before anything is reported.

## 5. What a result would mean

A hit would be a new case of the shifted Lonely Runner counterexample family in the open range
58..94 (known: 5..57, 63, 79, and 95 up) and the first known fixed-N rule that needs speeds in
thirds. A full negative says that adding the 2-power thirds ladder to the n = 79 rule's own menu
does not help at any open size; it would go into the planned combined negative write-up.
