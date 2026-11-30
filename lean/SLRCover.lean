/-
SPDX-License-Identifier: Apache-2.0
Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.

Generic part of the Lean check of a shifted Lonely Runner covering certificate (route 19x,
PREREG_rules_ag.md, amended in PREREG_rules_ah.md and PREREG_rules_ai.md). gen_lean_cover.py copies
this text verbatim to the top of the generated file and appends the instance (runners, segments)
and the final theorems.

A runner is a pair (v, s) of a speed v : ℕ and a shift s : ℚ; its position at time t is v t + s.
A segment ⟨a, b, v, s, k⟩ claims: for every t in [a, b], |v t + s - k| ≤ δ. Since v t + s - k is
monotone in t (v ≥ 0), checking the two endpoints suffices (seg_sound). chainOk walks a list of
segments and keeps cur, the point up to which [0, cur) is already covered; each new segment must
start at or before cur. At the end cur ≥ 1, so [0, 1) is covered (chain_sound); integer speeds
make the covering periodic with period 1 (covered_shift), so every real t is covered
(covered_all).

Version 3 (2026-11-30): the only error Lean reported on version 2 (Lean 4.37.0-rc1, Mathlib
master 22acaf03) was the lemma name `le_of_not_lt`, which this Mathlib no longer has; the step
now uses `not_lt.mp` with fallbacks. The two linters that flagged unused fallback tactics are
switched off so that the log shows only real messages.
-/
import Mathlib

set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace SLRCover

/-- On [a, b] the runner (v, s) stays within δ of the integer k. -/
structure Seg where
  a : ℚ
  b : ℚ
  v : ℕ
  s : ℚ
  k : ℤ

/-- Exact rational check of one segment (both endpoints, membership of the runner). -/
def segOk (rs : List (ℕ × ℚ)) (δ : ℚ) (g : Seg) : Bool :=
  decide (g.a ≤ g.b ∧ (g.v, g.s) ∈ rs ∧
    (g.k : ℚ) - δ ≤ (g.v : ℚ) * g.a + g.s ∧ (g.v : ℚ) * g.a + g.s ≤ (g.k : ℚ) + δ ∧
    (g.k : ℚ) - δ ≤ (g.v : ℚ) * g.b + g.s ∧ (g.v : ℚ) * g.b + g.s ≤ (g.k : ℚ) + δ)

/-- [0, cur) is covered so far; every segment must start at or before cur. -/
def chainOk (rs : List (ℕ × ℚ)) (δ : ℚ) : ℚ → List Seg → Bool
  | cur, [] => decide (1 ≤ cur)
  | cur, g :: gs => (decide (g.a ≤ cur) && segOk rs δ g) && chainOk rs δ (max cur g.b) gs

/-- At time t some runner of rs is within δ of an integer. -/
def Covered (rs : List (ℕ × ℚ)) (δ : ℝ) (t : ℝ) : Prop :=
  ∃ p ∈ rs, ∃ k : ℤ, |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| ≤ δ

theorem segOk_spec {rs : List (ℕ × ℚ)} {δ : ℚ} {g : Seg} (h : segOk rs δ g = true) :
    g.a ≤ g.b ∧ (g.v, g.s) ∈ rs ∧
    (g.k : ℚ) - δ ≤ (g.v : ℚ) * g.a + g.s ∧ (g.v : ℚ) * g.a + g.s ≤ (g.k : ℚ) + δ ∧
    (g.k : ℚ) - δ ≤ (g.v : ℚ) * g.b + g.s ∧ (g.v : ℚ) * g.b + g.s ≤ (g.k : ℚ) + δ := by
  first
    | exact of_decide_eq_true h
    | (unfold segOk at h; exact of_decide_eq_true h)
    | simpa [segOk] using h

theorem chainOk_nil {rs : List (ℕ × ℚ)} {δ cur : ℚ} (h : chainOk rs δ cur [] = true) :
    1 ≤ cur := by
  first
    | exact of_decide_eq_true h
    | simpa [chainOk] using h

theorem chainOk_cons {rs : List (ℕ × ℚ)} {δ cur : ℚ} {g : Seg} {gs : List Seg}
    (h : chainOk rs δ cur (g :: gs) = true) :
    g.a ≤ cur ∧ segOk rs δ g = true ∧ chainOk rs δ (max cur g.b) gs = true := by
  have h' : ((decide (g.a ≤ cur) && segOk rs δ g) && chainOk rs δ (max cur g.b) gs) = true := by
    first
      | exact h
      | simpa only [chainOk] using h
  have h2 : (decide (g.a ≤ cur) = true ∧ segOk rs δ g = true) ∧
      chainOk rs δ (max cur g.b) gs = true := by
    first
      | (rw [Bool.and_eq_true, Bool.and_eq_true] at h'; exact h')
      | (simp only [Bool.and_eq_true] at h'; exact h')
  obtain ⟨⟨hac, hseg⟩, hrest⟩ := h2
  exact ⟨of_decide_eq_true hac, hseg, hrest⟩

theorem seg_sound (rs : List (ℕ × ℚ)) (δ : ℚ) (g : Seg) (h : segOk rs δ g = true)
    (t : ℝ) (ha : (g.a : ℝ) ≤ t) (hb : t ≤ (g.b : ℝ)) : Covered rs (δ : ℝ) t := by
  obtain ⟨_hab, hmem, h1, _h2, _h3, h4⟩ := segOk_spec h
  have r1 : (g.k : ℝ) - (δ : ℝ) ≤ (g.v : ℝ) * (g.a : ℝ) + (g.s : ℝ) := by
    first
      | exact_mod_cast h1
      | (have h1' := (Rat.cast_le (K := ℝ)).mpr h1; push_cast at h1'; linarith)
  have r4 : (g.v : ℝ) * (g.b : ℝ) + (g.s : ℝ) ≤ (g.k : ℝ) + (δ : ℝ) := by
    first
      | exact_mod_cast h4
      | (have h4' := (Rat.cast_le (K := ℝ)).mpr h4; push_cast at h4'; linarith)
  have hv : (0 : ℝ) ≤ (g.v : ℝ) := Nat.cast_nonneg _
  have m1 : (g.v : ℝ) * (g.a : ℝ) ≤ (g.v : ℝ) * t := mul_le_mul_of_nonneg_left ha hv
  have m2 : (g.v : ℝ) * t ≤ (g.v : ℝ) * (g.b : ℝ) := mul_le_mul_of_nonneg_left hb hv
  have key : |(g.v : ℝ) * t + (g.s : ℝ) - (g.k : ℝ)| ≤ (δ : ℝ) := by
    rw [abs_le]
    constructor <;> linarith
  unfold Covered
  exact ⟨(g.v, g.s), hmem, g.k, key⟩

theorem chain_sound (rs : List (ℕ × ℚ)) (δ : ℚ) :
    ∀ (gs : List Seg) (cur : ℚ), chainOk rs δ cur gs = true →
      (∀ t : ℝ, 0 ≤ t → t < (cur : ℝ) → Covered rs (δ : ℝ) t) →
      ∀ t : ℝ, 0 ≤ t → t < 1 → Covered rs (δ : ℝ) t := by
  intro gs
  induction gs with
  | nil =>
    intro cur h hc t h0 h1
    have h' : (1 : ℝ) ≤ (cur : ℝ) := by exact_mod_cast chainOk_nil h
    exact hc t h0 (by linarith)
  | cons g gs ih =>
    intro cur h hc
    obtain ⟨hac, hseg, hrest⟩ := chainOk_cons h
    refine ih (max cur g.b) hrest ?_
    intro t h0 ht
    by_cases htc : t < (cur : ℝ)
    · exact hc t h0 htc
    · have htc' : (cur : ℝ) ≤ t := by
        first
          | exact not_lt.mp htc
          | exact le_of_not_gt htc
          | (push_neg at htc; exact htc)
          | linarith
      have hac' : (g.a : ℝ) ≤ (cur : ℝ) := by exact_mod_cast hac
      rcases le_total cur g.b with hcb | hbc
      · have hm : max cur g.b = g.b := max_eq_right hcb
        rw [hm] at ht
        exact seg_sound rs δ g hseg t (le_trans hac' htc') ht.le
      · have hm : max cur g.b = cur := max_eq_left hbc
        rw [hm] at ht
        exact absurd ht htc

theorem covered_shift (rs : List (ℕ × ℚ)) (δ : ℝ) (t : ℝ) (m : ℤ)
    (h : Covered rs δ t) : Covered rs δ (t + m) := by
  unfold Covered at h ⊢
  obtain ⟨p, hp, k, hk⟩ := h
  refine ⟨p, hp, k + (p.1 : ℤ) * m, ?_⟩
  have e : (p.1 : ℝ) * (t + (m : ℝ)) + (p.2 : ℝ) - (((k + (p.1 : ℤ) * m : ℤ)) : ℝ)
      = (p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ) := by
    push_cast
    ring
  first
    | (rw [e]; exact hk)
    | (rw [← e] at hk; exact hk)
    | (convert hk using 2; push_cast; ring)

theorem covered_all (rs : List (ℕ × ℚ)) (δ : ℚ) (gs : List Seg)
    (h : chainOk rs δ 0 gs = true) : ∀ t : ℝ, Covered rs (δ : ℝ) t := by
  intro t
  have hf : ((⌊t⌋ : ℤ) : ℝ) ≤ t := Int.floor_le t
  have hl : t < ((⌊t⌋ : ℤ) : ℝ) + 1 := Int.lt_floor_add_one t
  have h0 : (0 : ℝ) ≤ t - ⌊t⌋ := by linarith
  have h1 : t - ⌊t⌋ < 1 := by linarith
  have base : ∀ u : ℝ, 0 ≤ u → u < ((0 : ℚ) : ℝ) → Covered rs (δ : ℝ) u := by
    intro u hu hu'
    have hz : ((0 : ℚ) : ℝ) = 0 := Rat.cast_zero
    rw [hz] at hu'
    exact absurd hu (not_le.mpr hu')
  have hc := chain_sound rs δ gs 0 h base (t - ⌊t⌋) h0 h1
  have hs := covered_shift rs (δ : ℝ) (t - ⌊t⌋) ⌊t⌋ hc
  rwa [sub_add_cancel] at hs

end SLRCover
