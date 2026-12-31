/-!
# Statements of docs/attempt.md, for a proof assistant

Lean 4, no libraries beyond the core. This file STATES the results; it proves none of them.
Each statement is a definition of type `Prop`, so the file compiles without `sorry`, and what
compiling shows is only that the statements are well formed. At the end a few of them are
tried on short runs with `#eval`, which is a simulation and not a proof.

Conventions as in the repository: the ant starts in cell (0, 0) heading up; y grows downward;
heading 0 up, 1 right, 2 down, 3 left; a cell of colour c turns by letter c of the rule, is
recoloured c + 1 (mod the length of the rule), and the ant moves one cell.
-/
namespace SlowAnts

inductive Letter where
  | L | R
  deriving DecidableEq, Repr

abbrev Rule := List Letter

structure State where
  x : Int
  y : Int
  h : Nat
  board : Int → Int → Nat

def letter (rule : Rule) (c : Nat) : Letter := rule.getD c Letter.R

def step (rule : Rule) (s : State) : State :=
  let c := s.board s.x s.y
  let h := match letter rule c with
    | Letter.R => (s.h + 1) % 4
    | Letter.L => (s.h + 3) % 4
  let dx : Int := if h = 1 then 1 else if h = 3 then -1 else 0
  let dy : Int := if h = 0 then -1 else if h = 2 then 1 else 0
  { x := s.x + dx, y := s.y + dy, h := h,
    board := fun a b => if a = s.x ∧ b = s.y then (c + 1) % rule.length else s.board a b }

def blank : State := { x := 0, y := 0, h := 0, board := fun _ _ => 0 }

/-- The state after `t` steps from the blank board. -/
def run (rule : Rule) : Nat → State
  | 0 => blank
  | t + 1 => step rule (run rule t)

/-- The letters come in pairs from the first letter on, the first letter is R, both letters occur. -/
def InPairs (rule : Rule) : Prop :=
  rule.length % 2 = 0 ∧ letter rule 0 = Letter.R ∧ Letter.L ∈ rule ∧
  ∀ i, 2 * i + 1 < rule.length → letter rule (2 * i) = letter rule (2 * i + 1)

def rights (rule : Rule) : Nat := (rule.filter (· = Letter.R)).length
def lefts (rule : Rule) : Nat := (rule.filter (· = Letter.L)).length

/-- Step `t` crosses the mirror line (the bottom of row 0) downward. -/
def comesDown (rule : Rule) (t : Nat) : Bool :=
  (run rule t).y == 0 && (run rule (t + 1)).y == 1

/-- The columns at which the steps before `S` cross the mirror line downward, in order. -/
def downs (rule : Rule) (S : Nat) : List Int :=
  ((List.range S).filter (comesDown rule)).map (fun t => (run rule t).x)

/-- Proposition 1: loops 2k + 1 and 2k + 2 come down through the same side of the line. -/
def LoopsComeInPairs (rule : Rule) : Prop :=
  ∀ S k, 2 * k + 1 < (downs rule S).length →
    (downs rule S).getD (2 * k) 0 = (downs rule S).getD (2 * k + 1) 0

/-- Loops so far that came down right of home, less those that came down left of it. -/
def net (rule : Rule) (S : Nat) : Int :=
  (((downs rule S).filter (· > 0)).length : Int) - (((downs rule S).filter (· < 0)).length : Int)

/-- The farthest the ant has been from its start in the first `S` steps, in either coordinate. -/
def far (rule : Rule) (S : Nat) : Nat :=
  (List.range (S + 1)).foldl (fun m t => max m (max (run rule t).x.natAbs (run rule t).y.natAbs)) 0

/-- Theorem 10, first part: the ant stays within a constant times log S of its start. -/
def StaysNearHome (rule : Rule) : Prop :=
  ∃ C : Nat, ∀ S, far rule S ≤ C * (Nat.log2 S + 1)

/-- Corollary 7 with Theorem 10: (right - left) / S tends to (2ρ - 1) / 4, where
(2ρ - 1) = (rights - lefts) / length; the error is at most C (log S)² / S. -/
def NetLoopsFollowTheLetters (rule : Rule) : Prop :=
  ∃ C : Nat, ∀ S,
    (4 * (rule.length : Int) * net rule S - ((rights rule : Int) - (lefts rule : Int)) * (S : Int)).natAbs
      ≤ C * (Nat.log2 S + 1) ^ 2

/-- Three of the theorems of docs/attempt.md (Proposition 1, the distance in Theorem 10, the rate of
Corollary 7), as one statement. They are proved there on paper, by instances of Claude, and have been
checked by no person and by no proof assistant. Not stated here: Theorem 5, the bounds on cells and
loops, Proposition 11, Theorem 12, and anything about the count. -/
def Theorems : Prop :=
  ∀ rule : Rule, InPairs rule →
    LoopsComeInPairs rule ∧
    (rights rule ≠ lefts rule → StaysNearHome rule ∧ NetLoopsFollowTheLetters rule)

/-- Steps before `S` that begin at one of the four poses circling home. -/
def homeSteps (rule : Rule) (S : Nat) : Nat :=
  ((List.range S).filter (fun t =>
    let s := run rule t
    (s.x == 0 && s.y == 0 && s.h == 0) || (s.x == 1 && s.y == 0 && s.h == 1) ||
    (s.x == 1 && s.y == 1 && s.h == 2) || (s.x == 0 && s.y == 1 && s.h == 3))).length

/-- The weakest form of the open question: the share of time at home has a limit.
(|H(S)/S - H(T)/T| ≤ 1/m for all large S and T, written without fractions.) That the limit is
the count's is the guess of docs/attempt.md; the count is not defined in this file. -/
def HomeShareConverges (rule : Rule) : Prop :=
  ∀ m : Nat, m > 0 → ∃ S₀, ∀ S T, S ≥ S₀ → T ≥ S₀ →
    m * ((homeSteps rule S * T : Int) - (homeSteps rule T * S : Int)).natAbs ≤ S * T

def OpenQuestion : Prop :=
  ∀ rule : Rule, InPairs rule → rights rule ≠ lefts rule → HomeShareConverges rule

/-! ## Short runs (simulation, not proof) -/

def ofString (s : String) : Rule := s.toList.map (fun c => if c = 'L' then Letter.L else Letter.R)

def pairsUpTo (rule : Rule) (S : Nat) : Bool :=
  let d := downs rule S
  (List.range (d.length / 2)).all (fun k => d.getD (2 * k) 0 == d.getD (2 * k + 1) 0)

#eval downs (ofString "RRRRLL") 60
#eval (pairsUpTo (ofString "RRRRLL") 400, pairsUpTo (ofString "RRLLRR") 400, pairsUpTo (ofString "RRLLRRLLLL") 400)
#eval pairsUpTo (ofString "RRRLL") 400
#eval (net (ofString "RRRRLL") 600, far (ofString "RRRRLL") 600, homeSteps (ofString "RRRRLL") 600)

end SlowAnts
