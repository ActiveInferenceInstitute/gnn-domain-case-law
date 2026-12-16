import FepSketches.finite_probability
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace PairedCaseLaw

/-- Changing a text version released at or after the query cannot alter the historical index entry. -/
theorem future_revision_irrelevant {α : Type} (original future₁ future₂ : α)
    (publication cutoff : ℕ) (h : cutoff ≤ publication) :
    (if publication < cutoff then future₁ else original) =
      (if publication < cutoff then future₂ else original) := by
  simp [Nat.not_lt.mpr h]

/-- The effective date independently blocks a supersession edge whose notice is already visible. -/
theorem publication_without_effective_edge (released effective cutoff : ℕ)
    (h : cutoff ≤ effective) :
    ¬ (released < cutoff ∧ effective < cutoff) := by
  omega

#print axioms future_revision_irrelevant
#print axioms publication_without_effective_edge

end PairedCaseLaw
