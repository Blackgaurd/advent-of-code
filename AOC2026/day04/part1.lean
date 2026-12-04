import Std.Data.HashSet
open Std

partial def readLines (h : IO.FS.Stream) (acc : List String := []) : IO (List String) :=
  h.getLine >>= fun line =>
    if line.isEmpty then
      return acc.reverse
    else
      readLines h (line.trimAscii.toString :: acc)

def makeOccurs (s : Array Char) (l : Nat) (i : Nat := 0) (hl0 : 0 < l) (hl : l <= s.size) (hi : i <= s.size) : Vector (HashSet Char) l :=
  if hEq : i = s.size then Vector.replicate l {}
  else
    let v := makeOccurs s l (i + 1) hl0 hl (by sorry)
    let ch := s[i]
    let idx := i % l
    have hidx : idx < l := Nat.mod_lt i hl0
    if ch == '?' then v else v.set idx (v[idx].insert ch)
termination_by s.size - i

def makeCounts (s : Array Char) (l : Nat) (hl0 : 0 < l) (hl : l <= s.size) : Vector Nat l :=
  let occurs := makeOccurs s l 0 hl0 hl (by simp)
  occurs.map fun hs => hs.size

def checkLength (s : Array Char) (l : Nat) (hl0 : 0 < l) (hl : l <= s.size) : Bool :=
  let counts := makeCounts s l hl0 hl
  counts.all (. <= 1)

def checkAll (s : Array Char) (l : Nat := 1) (hl0 : 0 < l) : Nat :=
  if hl : l >= s.size then l
  else if checkLength s l hl0 (by sorry) then l
  else checkAll s (l + 1) (by omega)

def main : IO Unit := do
  let stdin <- IO.getStdin
  let linesString <- readLines stdin
  let linesArray := linesString.map fun s => s.toList.toArray
  let ans := (linesArray.map fun s => checkAll s 1 (by omega)).sum
  IO.println ans
