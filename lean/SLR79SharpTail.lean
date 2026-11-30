/-
SPDX-License-Identifier: Apache-2.0
Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.

Sharpness tail for the 79-runner file (route 19x, PREREG_rules_aj.md). Appended to the generated
SLR79.lean (version 3, sha256 da77d97d...586d25) with
  cat SLR79.lean lean/SLR79SharpTail.lean > SLR79S.lean
so that it can use SLR79.runners and SLR79.cover. It proves that at t* = 6479/13122 every runner
is at least 82/6561 from every integer, hence (with cover) that the largest over t of the
smallest distance to an integer is exactly 82/6561.

Method: for a rational x with m = floor x, if x - m >= d and m + 1 - x >= d then every integer k
has |x - k| >= d (k <= m or k >= m + 1). sharpOk checks the two inequalities for each runner
with exact rationals; native_decide evaluates it.
-/

namespace SLR79

/-- For each runner (v, s): x = v t + s is at least d above floor x and at least d below
floor x + 1. -/
def sharpOk (rs : List (ℕ × ℚ)) (t d : ℚ) : Bool :=
  rs.all fun p => decide (d ≤ ((p.1 : ℚ) * t + p.2) - (⌊(p.1 : ℚ) * t + p.2⌋ : ℚ) ∧
    d ≤ (⌊(p.1 : ℚ) * t + p.2⌋ : ℚ) + 1 - ((p.1 : ℚ) * t + p.2))

theorem far_of_floor (x d : ℚ) (h1 : d ≤ x - (⌊x⌋ : ℚ)) (h2 : d ≤ (⌊x⌋ : ℚ) + 1 - x)
    (k : ℤ) : (d : ℝ) ≤ |(x : ℝ) - (k : ℝ)| := by
  rcases le_or_lt k ⌊x⌋ with hk | hk
  · have hkq : (k : ℚ) ≤ (⌊x⌋ : ℚ) := by exact_mod_cast hk
    have hq : d ≤ x - (k : ℚ) := by linarith
    have hr : (d : ℝ) ≤ (x : ℝ) - (k : ℝ) := by
      first
        | exact_mod_cast hq
        | (have h' := (Rat.cast_le (K := ℝ)).mpr hq; push_cast at h'; linarith)
    exact le_trans hr (le_abs_self _)
  · have hk1 : ⌊x⌋ + 1 ≤ k := by
      first
        | exact hk
        | omega
        | exact Int.add_one_le_iff.mpr hk
    have hkq : (⌊x⌋ : ℚ) + 1 ≤ (k : ℚ) := by exact_mod_cast hk1
    have hq : d ≤ (k : ℚ) - x := by linarith
    have hr : (d : ℝ) ≤ (k : ℝ) - (x : ℝ) := by
      first
        | exact_mod_cast hq
        | (have h' := (Rat.cast_le (K := ℝ)).mpr hq; push_cast at h'; linarith)
    have e : (k : ℝ) - (x : ℝ) = -((x : ℝ) - (k : ℝ)) := by ring
    rw [e] at hr
    exact le_trans hr (neg_le_abs _)

theorem sharp_sound (rs : List (ℕ × ℚ)) (t d : ℚ) (h : sharpOk rs t d = true) :
    ∀ p ∈ rs, ∀ k : ℤ, (d : ℝ) ≤ |(p.1 : ℝ) * (t : ℝ) + (p.2 : ℝ) - (k : ℝ)| := by
  intro p hp k
  have hp' : decide (d ≤ ((p.1 : ℚ) * t + p.2) - (⌊(p.1 : ℚ) * t + p.2⌋ : ℚ) ∧
      d ≤ (⌊(p.1 : ℚ) * t + p.2⌋ : ℚ) + 1 - ((p.1 : ℚ) * t + p.2)) = true := by
    first
      | exact List.all_eq_true.mp h p hp
      | (unfold sharpOk at h; exact List.all_eq_true.mp h p hp)
      | (simp only [sharpOk, List.all_eq_true] at h; exact h p hp)
  obtain ⟨h1, h2⟩ := of_decide_eq_true hp'
  have e : (p.1 : ℝ) * (t : ℝ) + (p.2 : ℝ) = ((((p.1 : ℚ) * t + p.2 : ℚ)) : ℝ) := by
    first
      | (push_cast; ring)
      | (push_cast; done)
      | norm_cast
      | simp
  rw [e]
  exact far_of_floor ((p.1 : ℚ) * t + p.2) d h1 h2 k

theorem sharp_ok : sharpOk runners (6479/13122 : ℚ) (82/6561 : ℚ) = true := by native_decide

/-- At t* = 6479/13122 every runner is at least 82/6561 from every integer. -/
theorem attained : ∀ p ∈ runners, ∀ k : ℤ,
    ((82/6561 : ℚ) : ℝ) ≤ |(p.1 : ℝ) * ((6479/13122 : ℚ) : ℝ) + (p.2 : ℝ) - (k : ℝ)| :=
  sharp_sound runners _ _ sharp_ok

/-- The loneliest moment of the 79 runners is exactly 82/6561: every time is covered at that
radius, and at t* no runner is closer. -/
theorem exact_gap :
    (∀ t : ℝ, ∃ p ∈ runners, ∃ k : ℤ,
      |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)| ≤ ((82/6561 : ℚ) : ℝ)) ∧
    (∃ t : ℝ, ∀ p ∈ runners, ∀ k : ℤ,
      ((82/6561 : ℚ) : ℝ) ≤ |(p.1 : ℝ) * t + (p.2 : ℝ) - (k : ℝ)|) :=
  ⟨cover, ⟨((6479/13122 : ℚ) : ℝ), attained⟩⟩

end SLR79

#print axioms SLR79.exact_gap
