import Std.Data.HashSet
open Std

inductive Button
| append (x : Nat)
| mult (x : Nat)
| div (x : Nat)
| replace (old : Nat) (new : Nat)
| oct
| bksp
deriving Repr

-- no regex :(
def Button.parse (s : String.Slice) : Button :=
  if s == "oct" then oct
  else if s == "bksp" then bksp
  else if s.startsWith '*' then mult (s.drop 1).toNat!
  else if s.startsWith '/' then div (s.drop 1).toNat!
  else if s.contains "->" then
    let nums := (s.split "->").toList.map fun s => s.toNat!
    let old := nums.head!
    let new := nums.tail!.head!
    replace old new
  else
    append s.toNat!

def readInput : IO (List Button) := do
  let stdin <- IO.getStdin
  let line <- stdin.getLine
  let toks := (line.trimAscii.split Char.isWhitespace).map fun s => (s.drop 1).dropEnd 1
  return toks.toList.map Button.parse

def toOct (x : Nat) : Nat :=
  if x = 0 then 0
  else
    let nxt := toOct (x / 8)
    nxt * 10 + (x % 8)

def replace (x : Nat) (old : Nat) (new : Nat) : Nat :=
  if x = 0 then 0
  else
    let ones := if x % 10 != old then x % 10 else new
    (replace (x / 10) old new) * 10 + ones

def applyButton (val : Nat) (button : Button) : Nat :=
  let newVal := match button with
  | .append x => val * 10 + x
  | .mult x => val * x
  | .div x => val / x
  | .replace old new => if val = 0 && old = 0 then new else replace val old new
  | .oct => toOct val
  | .bksp => val / 10
  if newVal < 10000 then newVal
  else val

partial def search (curVal : Nat) (buttons : List Button) (seen : HashSet Nat := {}) : HashSet Nat :=
  if seen.contains curVal then seen
  else
    let seen := seen.insert curVal
    buttons.foldl (fun hs but => search (applyButton curVal but) buttons hs) seen

def main : IO Unit := do
  let buttons <- readInput
  let nums := search 0 buttons
  IO.println nums.toList.sum
