import Std.Data.HashSet
open Std

partial def readLines (h : IO.FS.Stream) (acc : List String := []) : IO (List String) :=
  h.getLine >>= fun line =>
    if line.isEmpty then
      return acc.reverse
    else
      readLines h (line.trimAscii.toString :: acc)

def readInput : IO (List (Nat × Nat)) := do
  let stdin <- IO.getStdin
  let lines <- readLines stdin
  let positions := lines.zipIdx.flatMap fun (line, row) =>
    line.toList.zipIdx.filterMap fun (ch, col) =>
      if ch == '#' then some (row, col) else none
  return positions

theorem map_ne_nil (f : α -> β) (lst : List α) (h : lst ≠ []) : lst.map f ≠ [] := by
  cases lst with
  | nil => contradiction
  | cons x xs =>
    rw [List.map_cons]
    intro h1
    cases h1

def getDim (trees : List (Nat × Nat)) : Nat :=
  if h : trees.isEmpty then 0
  else List.max (trees.map fun (a, b) => a.max b)
    (
      by cases trees with
      | nil => rw [List.map_nil]; contradiction
      | cons t ts => intro heq; cases heq
    )

def toHashSet (trees : List (Nat × Nat)) : HashSet (Nat × Nat) :=
  trees.foldl HashSet.insert {}

def isSquare (trees : HashSet (Nat × Nat)) (row : Nat) (col : Nat) (len : Nat) : Bool :=
  if len == 0 then false -- single squares dont count
  else
    trees.contains (row, col)
    && trees.contains (row + len, col)
    && trees.contains (row, col + len)
    && trees.contains (row + len, col + len)

def solveForLenHelper (trees : HashSet (Nat × Nat)) (dim : Nat) (len : Nat) (row : Nat) (col : Nat) (hRow : row <= dim) (hCol : col <= dim) : Nat :=
  if h1 : row = dim ∧ col = dim then 0
  else if h2 : col = dim then solveForLenHelper trees dim len (row + 1) 0 (by omega) (Nat.zero_le _)
  else solveForLenHelper trees dim len row (col + 1) hRow (by omega) + (isSquare trees row col len).toNat
termination_by (dim - row, dim - col)

def solveForLen (trees : HashSet (Nat × Nat)) (dim : Nat) (len : Nat) : Nat :=
  solveForLenHelper trees dim len 0 0 (Nat.zero_le _) (Nat.zero_le _)

def solve (trees : List (Nat × Nat)) : Nat :=
  let dim := getDim trees
  let trees := toHashSet trees
  ((List.range dim).map (fun l => solveForLen trees dim (l + 1))).sum

def main : IO Unit := do
  let trees <- readInput
  let ans := solve trees
  IO.println ans
