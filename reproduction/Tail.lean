import Init

namespace Page
/-- On an integer reference distribution, use the ceiling of a half-rank threshold.
    This says nothing about whether that distribution models ties adequately. -/
theorem tail (twiceObserved score : Nat) :
    twiceObserved ≤ 2 * score ↔ (twiceObserved + 1) / 2 ≤ score := by omega
end Page

-- The six permutations of ranks (1,2,3) scored at weights (1,2,3).
def score (a b c : Nat) := a + 2*b + 3*c
def rows := [score 1 2 3, score 1 3 2, score 2 1 3, score 2 3 1, score 3 1 2, score 3 2 1]
def scores := rows.flatMap (fun x => rows.map (x + ·))

theorem page_example :
    scores.length = 36 ∧
    (scores.filter (fun x => 27 ≤ x)).length = 5 ∧
    (scores.filter (fun x => 55 ≤ 2*x)).length = 1 := by decide

#print axioms Page.tail
#print axioms page_example
