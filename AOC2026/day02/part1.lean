def path : List Char := "roygbv".toList

abbrev PathChar := {c : Char // path.contains c = true}

def PathChar.ofChar? (c : Char) : Option PathChar :=
  if h : path.contains c then some {val := c, property := h} else none

def stepDistance (cur : PathChar) (next : PathChar) : Nat :=
  let curIdx := (path.idxOf? cur.val).get (by simpa using cur.property)
  let nextIdx := (path.idxOf? next.val).get (by simpa using next.property);
  if nextIdx <= curIdx then nextIdx + path.length - curIdx
  else nextIdx - curIdx

def main : IO Unit := do
  let stdin <- IO.getStdin
  let line := (<- stdin.getLine).trimAscii.toString.toList
  let input := (PathChar.ofChar? 'r').get (by decide) :: List.filterMap (fun c => PathChar.ofChar? c) line
  let pairs := input.zip input.tail
  let distances := List.map (fun (cur, next) => stepDistance cur next) pairs
  let ans := distances.sum
  IO.println ans
