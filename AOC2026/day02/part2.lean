-- helpers
def insertAll {α : Type} (lst : List α) (x : α) : List (List α) :=
  match lst with
  | [] => [[x]]
  | all@(y :: ys) => (x :: all) :: List.map (y :: .) (insertAll ys x)

def permutations {α : Type} (lst : List α) : List (List α) :=
  match lst with
  | [] => [[]]
  | x :: xs => List.flatMap (insertAll . x) (permutations xs)

theorem insertAll_ne_nil {α : Type} (lst : List α) (x : α) : (insertAll lst x).isEmpty = false := by
  cases lst with
  | nil =>
    rw [insertAll]
    show [[x]].isEmpty = false
    show false = false
    rfl
  | cons y ys =>
    rw [insertAll]
    show ((x :: _) :: _).isEmpty = false
    show false = false
    rfl

theorem permutations_ne_nil {α : Type} (lst : List α) : (permutations lst).isEmpty = false := by
  induction lst with
  | nil =>
    rw [permutations]
    show [[]].isEmpty = false
    show false = false
    rfl
  | cons x xs ih =>
    rw [permutations]
    cases hp : permutations xs with
    | nil =>
      rw [hp] at ih
      change true = false at ih
      contradiction
    | cons y ys =>
      rw [List.flatMap_cons]
      have h := insertAll_ne_nil y x
      cases hi : insertAll y x with
      | nil =>
        rw [hi] at h
        change true = false at h
        contradiction
      | cons z zs =>
        rfl -- appending a non-empty list to another list is non empty

-- solve
def path : List Char := "roygbv".toList

abbrev PathChar := {c : Char // path.contains c = true}

def PathChar.ofChar? (c : Char) : Option PathChar :=
  if h : path.contains c then some {val := c, property := h} else none

def PathChar.pathIdxOf (c : PathChar) : Nat :=
  (path.idxOf? c.val).get (by simpa using c.property)

def startChar := (PathChar.ofChar? 'r').get (by decide)

def stepDistance (cur : PathChar) (next : PathChar) : Nat :=
  let curIdx := cur.pathIdxOf
  let nextIdx := next.pathIdxOf
  if nextIdx <= curIdx then nextIdx + path.length - curIdx
  else nextIdx - curIdx

def solve (input : List PathChar) : Nat :=
  let pairs := input.zip input.tail
  let distances := List.map (fun (cur, next) => stepDistance cur next) pairs
  distances.sum

def solveByPermutation (input : List PathChar) (perm : List PathChar) : Nat :=
  let seq := startChar :: (input.mergeSort (fun a b => (perm.idxOf? a).get! < (perm.idxOf? b).get!))
  solve seq

def main : IO Unit := do
  let stdin <- IO.getStdin
  let line := (<- stdin.getLine).trimAscii.toString.toList
  let linePathChar := line.filterMap PathChar.ofChar?

  let startChar := (PathChar.ofChar? 'r').get (by decide)
  let perms := permutations (path.filterMap PathChar.ofChar?)
  let distances := perms.map (solveByPermutation linePathChar)
  let distances_ne_nil : distances.isEmpty = false := by
    show (perms.map _).isEmpty = false
    rw [List.isEmpty_map]
    show (permutations _).isEmpty = false
    rw [permutations_ne_nil]

  let ans := distances.max (by intro h; rw [h] at distances_ne_nil; change true = false at distances_ne_nil; contradiction)

  IO.println ans
