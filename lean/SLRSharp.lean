/-
SPDX-License-Identifier: Apache-2.0
Copyright 2026 Munim, Inc. (MV2, mv2@munimtech.com). Made with AI agents working in MV2's name.

Generic part of the sharpness ("the loneliest moment is attained") check of a shifted Lonely
Runner certificate (route 19x step 2, PREREG_rules_aj.md; tail version 2, RESULTS_rules_ai.md).
gen_lean_cover.py version 4 with --sharp-core appends this text verbatim AFTER the version-3 file
(which already loads Mathlib and defines the instance), then the instance theorems
sharp_ok, attained and exact_gap.

Method: for a rational x with m = floor x, if x - m >= d and m + 1 - x >= d then every integer k
has |x - k| >= d (k <= m or k >= m + 1). sharpOk checks the two inequalities for each runner with
exact rationals; native_decide evaluates it.

Version 2 of the tail (2026-11-30). The only error Lean reported on version 1 (Lean 4.37.0-rc1,
Mathlib 22acaf03) was the lemma name `le_or_lt`, which this Mathlib no longer has. The case split
is now `by_cases` (no lemma name needed) and every library step has fallbacks. sharpOk and
sharp_sound are unchanged from version 1, where Lean accepted them.
-/

namespace SLRSharp

/-- For each runner (v, s): x = v t + s is at least d above floor x and at least d below
floor x + 1. -/
def sharpOk (rs : List (ℕ × ℚ)) (t d : ℚ) : Bool :=
  rs.all fun p => decide (d ≤ ((p.1 : ℚ) * t + p.2) - (⌊(p.1 : ℚ) * t + p.2⌋ : ℚ) ∧
    d ≤ (⌊(p.1 : ℚ) * t + p.2⌋ : ℚ) + 1 - ((p.1 : ℚ) * t + p.2))

theorem far_of_floor (x d : ℚ) (h1 : d ≤ x - (⌊x⌋ : ℚ)) (h2 : d ≤ (⌊x⌋ : ℚ) + 1 - x)
    (k : ℤ) : (d : ℝ) ≤ |(x : ℝ) - (k : ℝ)| := by
  by_cases hk : k ≤ ⌊x⌋
  · have hkq : (k : ℚ) ≤ (⌊x⌋ : ℚ) := by
      first
        | exact_mod_cast hk
        | exact Int.cast_le.mpr hk
    have hq : d ≤ x - (k : ℚ) := by linarith
    have hr : (d : ℝ) ≤ (x : ℝ) - (k : ℝ) := by
      first
        | exact_mod_cast hq
        | (have h' := (Rat.cast_le (K := ℝ)).mpr hq; push_cast at h'; linarith)
        | (have h' : ((d : ℚ) : ℝ) ≤ ((x - (k : ℚ) : ℚ) : ℝ) := Rat.cast_le.mpr hq
           push_cast at h'
           linarith)
    have ha : (x : ℝ) - (k : ℝ) ≤ |(x : ℝ) - (k : ℝ)| := le_abs_self _
    linarith
  · have hk1 : ⌊x⌋ + 1 ≤ k := by
      first
        | omega
        | exact not_le.mp hk
        | exact Int.add_one_le_iff.mpr (not_le.mp hk)
        | (push_neg at hk; omega)
        | (push_neg at hk; exact hk)
    have hkq : (⌊x⌋ : ℚ) + 1 ≤ (k : ℚ) := by
      first
        | exact_mod_cast hk1
        | (have h' : (((⌊x⌋ + 1 : ℤ)) : ℚ) ≤ (k : ℚ) := Int.cast_le.mpr hk1
           push_cast at h'
           linarith)
    have hq : d ≤ (k : ℚ) - x := by linarith
    have hr : (d : ℝ) ≤ (k : ℝ) - (x : ℝ) := by
      first
        | exact_mod_cast hq
        | (have h' := (Rat.cast_le (K := ℝ)).mpr hq; push_cast at h'; linarith)
        | (have h' : ((d : ℚ) : ℝ) ≤ (((k : ℚ) - x : ℚ) : ℝ) := Rat.cast_le.mpr hq
           push_cast at h'
           linarith)
    have ha : (k : ℝ) - (x : ℝ) ≤ |(x : ℝ) - (k : ℝ)| := by
      first
        | (rw [abs_sub_comm]; exact le_abs_self _)
        | (have h' := neg_abs_le ((x : ℝ) - (k : ℝ)); linarith)
        | (have h' := neg_le_abs ((x : ℝ) - (k : ℝ)); linarith)
    linarith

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

end SLRSharp
