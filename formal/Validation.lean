import FepSketches.finite_probability
import Mathlib.Tactic.Ring

namespace ValidationCaseLaw

theorem open_budget (initial used left : ℕ) (h : used + left = initial) (k : 0 < left) :
    used + 1 + (left - 1) = initial := by
  omega

#print axioms open_budget

theorem rule_cutoff (published effective cutoff : ℕ) :
    max published effective < cutoff ↔ published < cutoff ∧ effective < cutoff := by
  omega

#print axioms rule_cutoff

end ValidationCaseLaw
