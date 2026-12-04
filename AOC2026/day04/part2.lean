partial def readInput : IO (Array Char) := do
  let stdin <- IO.getStdin
  let line <- stdin.readToEnd
  return (line.toList.filter (. != '\n')).toArray

def checkChar (s : Array Char) (ch : Char) (i : Nat) (l : Nat) (hl0 : 0 < l) (hls : l <= s.size) : Bool :=
  if hi : i >= s.size then true
  else
    if ch == '?' then
      if s[i] == '?' then checkChar s ch (i + l) l hl0 hls
      else checkChar s s[i] (i + l) l hl0 hls
    else if ch == s[i] || s[i] == '?' then checkChar s ch (i + l) l hl0 hls
    else false

def checkLen (s : Array Char) (l : Nat) (hl0 : 0 < l) (hls : l <= s.size) (i : Nat := 0) : Bool :=
  if i >= l then true
  else
    let hi : i < s.size := by sorry
    checkChar s s[i] i l hl0 hls && checkLen s l hl0 hls (i + 1)

def solve (s : Array Char) (l : Nat) (hl0 : 0 < l) : Nat :=
  if l >= s.size then l
  else
    if checkLen s l hl0 (by sorry) then l
    else solve s (l + 1) (by omega)

def main : IO Unit := do
  let line <- readInput
  let ans := solve line 1 (by simp)
  IO.println ans
