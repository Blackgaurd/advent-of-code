import Std.Data.HashMap
open Std

partial def readLines (h : IO.FS.Stream) (acc : Array String) : IO (Array String) :=
  h.getLine >>= fun line => if line.isEmpty then return acc else readLines h (acc.push line.trimAscii.toString)

partial def countFreq {α : Type} [BEq α] [Hashable α] (arr : Array α) : HashMap α Nat :=
  Array.foldl (fun counter el => HashMap.insert counter el ((HashMap.getD counter el 0) + 1)) {} arr

def topThree (counter : HashMap String Nat) : Nat :=
  let pairs := Array.map (fun x => (String.toNat! x.1, x.2)) (HashMap.toArray counter)
  let sortedPairs := Array.qsort pairs (fun a b => a.2 > b.2);
  sortedPairs[0]!.1 * sortedPairs[1]!.1 * sortedPairs[2]!.1

def main : IO Unit := do
  let stdin <- IO.getStdin
  let lines <- readLines stdin Array.empty
  let freq := countFreq lines
  let ans := topThree freq
  IO.println ans
