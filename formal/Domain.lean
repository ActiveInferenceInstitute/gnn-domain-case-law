import FepSketches.finite_probability
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity

/-! The positive BM25 inverse-document-frequency term. The ranking result is
restricted to equal length and matching term-frequency factors. -/
namespace GnnPrecedentDomain

open FEP

noncomputable def idf (size frequency : ℝ) : ℝ :=
  Real.log ((size + 1) / (frequency + 1 / 2))

/-- With positive, equal saturation factors, the lower document frequency
gives the greater BM25 score for documents matching disjoint single terms. -/
theorem score_order (size frequencyA frequencyB saturation : ℝ)
    (hsize : 0 ≤ size) (hA : 0 ≤ frequencyA)
    (horder : frequencyA < frequencyB) (hp : 0 < saturation) :
    saturation * idf size frequencyB < saturation * idf size frequencyA := by
  apply mul_lt_mul_of_pos_left _ hp
  unfold idf
  have hsize' : 0 < size + 1 := by linarith
  have hA' : 0 < frequencyA + 1 / 2 := by linarith
  have hB' : 0 < frequencyB + 1 / 2 := by linarith
  apply Real.strictMonoOn_log (div_pos hsize' hB') (div_pos hsize' hA')
  exact div_lt_div_of_pos_left hsize' hA' (by linarith)

/-- If a statistics-only addition reverses the frequency ordering, the scores
of the same two eligible candidates reverse at the new common saturation. -/
theorem statistics_can_reverse_order
    (oldSize newSize frequencyA frequencyB changedA changedB oldSat newSat : ℝ)
    (oldSizeNonneg : 0 ≤ oldSize) (newSizeNonneg : 0 ≤ newSize)
    (hA : 0 ≤ frequencyA) (hB : 0 ≤ changedB)
    (oldOrder : frequencyA < frequencyB) (newOrder : changedB < changedA)
    (oldPositive : 0 < oldSat) (newPositive : 0 < newSat) :
    oldSat * idf oldSize frequencyB < oldSat * idf oldSize frequencyA ∧
      newSat * idf newSize changedA < newSat * idf newSize changedB :=
  ⟨score_order oldSize frequencyA frequencyB oldSat oldSizeNonneg hA oldOrder oldPositive,
    score_order newSize changedB changedA newSat newSizeNonneg hB newOrder newPositive⟩

/-- Adding rows first available at the cutoff or later preserves the strict-before
snapshot projected from the publication dates. -/
theorem same_day_and_future_hidden {Opinion : Type} (published : Opinion → ℕ)
    (cutoff : ℕ) (before added : List Opinion)
    (unavailable : ∀ opinion ∈ added, cutoff ≤ published opinion) :
    (before ++ added).filter (fun opinion => decide (published opinion < cutoff)) =
      before.filter (fun opinion => decide (published opinion < cutoff)) := by
  have hidden : added.filter (fun opinion => decide (published opinion < cutoff)) = [] :=
    List.filter_eq_nil_iff.mpr fun opinion member => by
      simp [not_lt.mpr (unavailable opinion member)]
  rw [List.filter_append, hidden, List.append_nil]

/-- A selection over an identical finite historical view emits the same law
regardless of the history used to create that view. -/
theorem fixed_view_same_ranking {Snapshot Rank : Type*}
    [Fintype Snapshot] [Fintype Rank] [DecidableEq Rank]
    (ranking : Snapshot → Rank) {existing augmented : FiniteLaw Snapshot}
    (sameHistoricalView : existing = augmented) :
    FiniteLaw.map ranking existing = FiniteLaw.map ranking augmented := by
  rw [sameHistoricalView]

#print axioms score_order
#print axioms statistics_can_reverse_order
#print axioms same_day_and_future_hidden
#print axioms fixed_view_same_ranking

/-- A visible revision must satisfy both clocks. -/
def visibleVersions {Version : Type} (published revised : Version → ℕ)
    (cutoff : ℕ) (versions : List Version) : List Version :=
  versions.filter (fun version => decide (published version < cutoff ∧ revised version < cutoff))

/-- Same-day or later revisions never change the inputs of a historical
version selector, even when the original publication was historical. -/
theorem version_selection_invariant {Version Index : Type}
    (published revised : Version → ℕ) (cutoff : ℕ) (before added : List Version)
    (selector : List Version → Index)
    (hidden : ∀ version ∈ added, cutoff ≤ revised version) :
    selector (visibleVersions published revised cutoff (before ++ added)) =
      selector (visibleVersions published revised cutoff before) := by
  apply congrArg selector
  unfold visibleVersions
  rw [List.filter_append]
  have h : added.filter (fun version =>
      decide (published version < cutoff ∧ revised version < cutoff)) = [] :=
    List.filter_eq_nil_iff.mpr fun version member => by
      simp [not_lt.mpr (hidden version member)]
  rw [h, List.append_nil]

/-- When a disclosed link unlocks a cheaper route to the same opinion, it
strictly increases net value at any given posterior and reward. -/
theorem disclosed_link_improves_value (hit reward direct follow : ℝ)
    (cheaper : follow < direct) :
    reward * hit - direct < reward * hit - follow := by
  linarith

/-- A cheaper follow can be strictly useful while the same direct open
ties or loses to stopping. This half-open interval includes the direct tie. -/
theorem follow_only_interval (hit reward direct follow : ℝ) :
    (0 < reward * hit - follow ∧ reward * hit - direct ≤ 0) ↔
      follow < reward * hit ∧ reward * hit ≤ direct := by
  constructor
  · intro h
    exact ⟨by linarith [h.1], by linarith [h.2]⟩
  · intro h
    exact ⟨by linarith [h.1], by linarith [h.2]⟩

#print axioms version_selection_invariant
#print axioms disclosed_link_improves_value
#print axioms follow_only_interval

end GnnPrecedentDomain
