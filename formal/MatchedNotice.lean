import Std

/- Standalone binary specialization of Integrated.Archive.
   A pair encodes (latest is wrong, disclosed chain is wrong).
   Both versions are visible. The evaluator ignores release. -/
namespace MatchedNotice

def errors (e r t : Nat) : Bool × Bool :=
  let truth := decide (e < t)
  let chain := decide (e < t ∧ r < t)
  (true != truth, chain != truth)

theorem partition (e r t : Nat) :
    errors e r t = (decide (t ≤ e), decide (e < t ∧ t ≤ r)) := by
  by_cases he : e < t <;> by_cases hr : r < t <;>
    simp [errors, he, hr, Nat.not_le.mpr, ← Nat.not_lt]

def gain (e r t p : Nat) : Int :=
  let x := errors e r t
  (if x.1 then (p : Int) else 0) - (if x.2 then (p : Int) else 0)

theorem reversal (a b r t p : Nat) (ha : t ≤ a) (hb : b < t)
    (hidden : t ≤ r) (positive : 0 < p) :
    gain a r t p > 0 ∧ gain b r t p < 0 := by
  simp [gain, partition, ha, hb, hidden, Nat.not_lt.mpr ha, Nat.not_le.mpr hb, positive]

theorem restore (e r t p : Nat) (active : e < t) (visible : r < t) :
    gain e r t p = 0 := by
  simp [gain, partition, Nat.not_le.mpr active, Nat.not_le.mpr visible]

-- With no notice, changing only the latent date changes truth, not the observation.
def notice (e r t : Nat) : Option Nat := if r < t then some e else none

theorem hidden_limit (choose : Option Nat → Bool) (a b r t : Nat)
    (ha : t ≤ a) (hb : b < t) (hidden : t ≤ r) :
    choose (notice a r t) ≠ decide (a < t) ∨
    choose (notice b r t) ≠ decide (b < t) := by
  cases h : choose none <;> simp [notice, Nat.not_lt.mpr hidden, Nat.not_lt.mpr ha, hb, h]

end MatchedNotice
