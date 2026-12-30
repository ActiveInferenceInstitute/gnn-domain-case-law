import Integrated
import MatchedNotice

namespace Integrated.Archive

theorem matched_errors (e r t : ℕ) :
    MatchedNotice.errors e r t =
      (true != target e t, observed e r t != target e t) := by
  rfl

theorem matched_costs (e r t : ℕ) (p : ℝ) :
    (cost true (target e t) p, cost (observed e r t) (target e t) p) =
    (if (MatchedNotice.errors e r t).1 then p else 0,
     if (MatchedNotice.errors e r t).2 then p else 0) := by
  rw [matched_errors]
  cases target e t <;> cases observed e r t <;> simp [cost]

theorem matched_reversal (a b r t : ℕ) (p : ℝ) (ha : t ≤ a)
    (hb : b < t) (hr : t ≤ r) (hp : 0 < p) :
    cost (observed a r t) (target a t) p < cost true (target a t) p ∧
    cost true (target b t) p < cost (observed b r t) (target b t) p := by
  refine ⟨?_, second_withheld b r t hb hr p hp⟩
  rw [(second_latest a t p hp).mpr ha]
  simp [cost, observed, target, Nat.not_lt.mpr ha, hp]

theorem matched_restore (e r t : ℕ) (p : ℝ) (he : e < t) (hr : r < t) :
    cost true (target e t) p = 0 ∧ cost (observed e r t) (target e t) p = 0 := by
  simp [cost, observed, target, he, hr]

#print axioms matched_costs
#print axioms matched_reversal
#print axioms matched_restore

end Integrated.Archive
