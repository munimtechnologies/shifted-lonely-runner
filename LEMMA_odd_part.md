# The odd-part lemma for local rules

Written 2026-12-08. Proved by hand below; the proof was written and read by AI agents working in
MV2's name (MV2, Munim, Inc.) and **no human expert has checked it**. An exact machine check of
the statement on Poliakova's rule at four scales is part of route 32 (`lrule_u.py`,
`lemma_check.json` in the job output, and `test_lrule_u.py`); it has not run yet. Licence:
CC BY 4.0 (text).

This is a structural fact about Poliakova-type local rules (D. Poliakova, *More (shifted)
runners, less loneliness*, [arXiv:2609.23952](https://arxiv.org/abs/2609.23952)). Her paper
scales rules UP by odd factors; we did not find the converse below in it. It finds no new
counterexample. It explains where the gain of a rule can come from, and it gives the exact
solver a sound extra constraint.

## Setting (as in lrule.py)

Base step b. The base is the runners b, 2b, ..., W at shift 0 (W a multiple of b). A rule
removes some base speeds, rephases some to a shift alpha + beta*delta, and adds speeds that are
not multiples of b at shifts alpha + beta*delta. Every alpha lies in (1/D)Z for a fixed D; the
betas are any real numbers. Gain = #removed - #added.

- A **duty** of a touched (removed or rephased) speed q = b*j is a residue k with gcd(k, j) = 1.
- A present runner w with shift (alpha, beta) is a **helper** of (q, k) if w*k/q + alpha is an
  integer; it then covers the interval {z in [-1, 1] : |w*z/q + beta| <= 1}.
- The rule is **local on the base b..W** if for every touched q and every duty k the helper
  intervals of the runners present at the base b..W cover [-1, 1].

A local rule of gain g on the base b..W gives E_n >= g for every n >= W/b - g (the argument of
Poliakova's Proposition 4; proof in the docstring of lrule.py).

## Lemma (odd-part restriction)

Let (R, S, A) be a local rule on the base b..W with alphas in (1/D)Z, and let d >= 2 be an
integer with gcd(d, b*D) = 1. The **d-part** of the rule keeps exactly the removed, rephased and
added speeds that are multiples of d, divides them by d, and keeps their shifts. Then the d-part
is a local rule on the base b..W_d, where W_d = b*floor(W/(b*d)).

**Proof.** *Well formed.* If d divides a base speed e then b*d divides e (d is prime to b), so
e/d is a base speed and e/d <= W_d. If d divides an added speed o then o/d is not a multiple of
b. So w' -> d*w' is a bijection from the runners present in the d-part (on the base b..W_d) onto
the runners of the original rule (on the base b..W) whose speed is a multiple of d, and it keeps
the state (untouched, rephased with the same shift, added with the same shift).

*Duties lift.* Let q' = b*j' be touched in the d-part and k' a duty of q', so gcd(k', j') = 1.
Put q = d*q' = b*(d*j'), touched in the original rule. Choose an integer t with k = k' + q'*t
prime to d*j': a prime p dividing j' divides q', so k = k' (mod p) is not 0; a prime p dividing d
but not j' does not divide q' = b*j' (d is prime to b), so one residue of t mod p is excluded;
the Chinese remainder theorem gives t. So (q, k) is a duty of the original rule and its helper
intervals cover [-1, 1].

*Every helper of (q, k) is a multiple of d.* If w*k/q + alpha is an integer with alpha in
(1/D)Z, then q divides D*w*k. As d divides q and d is prime to D and to k, d divides w.

*Helpers descend.* Write a helper as w = d*w'. Then w' is present in the d-part with the same
shift, and w'*k'/q' + alpha = w*k/q + alpha - w'*t is an integer, so w' is a helper of (q', k').
Its interval depends only on w'/q' = w/q and beta, so it is the same interval. Hence the helper
intervals of (q', k') in the d-part contain those of (q, k) and cover [-1, 1]. QED.

In words: a touched speed is only ever helped by speeds whose part prime to b*D is a multiple
of its own. With b and D powers of two that part is the odd part.

The same proof works inside a restricted menu, provided the menu is closed under dividing
speeds by d: P-smooth speeds, a fixed beta grid, helpers w <= c*q, added speeds at most W. The
menu of lrule.py is of this kind.

## Example: Poliakova's rule

Her 9 -> 8 rule (base 2, W = 192) is R = {8, 32, 192}, S = {12, 24, 48, 96 at (1/2, 1/2);
16, 64 at (0, -1)}, A = {3, 9 at (1/4, 0)}. Its 3-part, on the base 2..64, is

    R = {64},  S = {4, 8, 16, 32 at (1/2, 1/2)},  A = {1, 3 at (1/4, 0)}:

a tower in which 4 is helped by the two added runners (1 for duties k = 3 mod 4, 3 for
k = 1 mod 4), each of 8, 16, 32 by its half, and the removed 64 by 32. Its gain is 1 - 2 = -1.
The rule's gain of +1 is the two removed powers of two (8 and 32) minus this.

## Corollaries

**1. Layer cuts.** Suppose a menu closed under division has no rule of gain >= 1 on the base
b..W0. Then every rule of that menu on a base b..W, and every d >= 2 prime to b*D with
W <= d*W0, satisfies

    #(removed speeds divisible by d)  <=  #(added speeds divisible by d).

(The d-part is a menu rule on a base inside b..W0; a rule stays a rule on a longer base, because
more untouched runners only add helpers.)

**2. Where the gain is, for 3-smooth rules.** With b and D powers of two, speeds 3-smooth and
W <= 3*W0, the case d = 3 says the multiples of 3 have gain <= 0. So the gain of the whole rule
is at most (#removed powers of two) - (#added powers of two): **a rule of gain 1 must remove a
power of two, and at least two of them if it adds the speed 1 (or 2 in base 4).**

For base 4 the premise holds with W0 = 216 (route 30, RESULTS_rules_bj.md: CP-SAT INFEASIBLE; one
solver so far, route 31 re-checks it with Glucose). So in the 3-smooth base-4 menu the layer
cuts for d = 3, 9, 27, 81 hold for every W <= 648. Route 32 (PREREG_rules_bl.md) adds them to
the solver for the last open base-4 window, W <= 380.

**3. A bootstrap for all speeds.** The lemma does not need smooth speeds. If the all-speed menu
is decided negative up to W0, then on any base up to 3*W0 every odd d >= 3 gives a layer cut.
Each decided cap of the all-speed staircase (route 29) therefore tightens the next ones.

## What the lemma does not say

- It needs gcd(d, b*D) = 1. It says nothing about d = 2 in bases 2 and 4, about d = 3 in base 3
  or 6, or about rules with alphas in thirds when d = 3.
- The d-part of a rule can have gain 1: the 5-part of Poliakova's rule at scale 5 is the rule
  itself. The cuts need the premise of Corollary 1.
- A negative found with layer cuts is only as good as the decided cap it rests on.
