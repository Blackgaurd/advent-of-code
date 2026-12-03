import Std.Data.HashSet
open Std

partial def readLines (h : IO.FS.Stream) (acc : List String := []) : IO (List String) :=
  h.getLine >>= fun line =>
    if line.isEmpty then
      return acc.reverse
    else
      readLines h (line.trimAscii.toString :: acc)

def readInput : IO (List (Int × Int)) := do
  let stdin <- IO.getStdin
  let lines <- readLines stdin
  let positions := lines.zipIdx.flatMap fun (line, row) =>
    line.toList.zipIdx.filterMap fun (ch, col) =>
      if ch == '#' then some (row, col) else none
  return positions

def getDim (trees : List (Int × Int)) : Int :=
  if h : trees.isEmpty then 0
  else List.max (trees.map fun (a, b) => if a > b then a else b)
    (
      by cases trees with
      | nil => rw [List.map_nil]; contradiction
      | cons t ts => intro heq; cases heq
    )

def toHashSet (trees : List (Int × Int)) : HashSet (Int × Int) :=
  trees.foldl HashSet.insert {}

def List.product (lst1 : List α) (lst2 : List β) : List (α × β) :=
  lst1.flatMap fun x => lst2.map fun y => (x, y)

def isSquare (trees : HashSet (Int × Int)) (left : (Int × Int)) (right : (Int × Int)) (_ : trees.contains left ∧ trees.contains right) (_ : left.1 <= right.1) (_ : left.2 < right.2) : Bool :=
  let dx := right.1 - left.1
  let dy := right.2 - left.2
  if dx == 0 then trees.contains (left.1 + dy, left.2) && trees.contains (left.1 + dy, right.2)
  else
    let point3 := (left.1 - dy, left.2 + dx)
    let point4 := (right.1 - dy, right.2 + dx)
    trees.contains point3 && trees.contains point4

def findSquares (trees : List (Int × Int)) : Nat :=
  let pairs := (trees.product trees).filter (fun (p1, p2) => p1.1 <= p2.1 && p1.2 < p2.2)
  let trees := toHashSet trees
  let squares := pairs.map fun (p1, p2) =>
    isSquare trees p1 p2
      -- too lazy to prove
      (by sorry)
      (by sorry)
      (by sorry)
  (squares.map Bool.toNat).sum

def main : IO Unit := do
  let trees <- readInput
  let ans := findSquares trees
  IO.println ans
