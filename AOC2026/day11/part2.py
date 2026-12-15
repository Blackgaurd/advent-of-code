import itertools
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from typing import Literal


@dataclass
class Add:
    r: int


@dataclass
class Sub:
    l: int


@dataclass
class If:
    comp: Literal[">", "<"]
    cond: int
    expr: Add | Sub


type Expr = Add | Sub | If


@dataclass
class Range:
    # inclusive
    low: int
    high: int

    def size(self):
        return self.high - self.low + 1


def read_input() -> list[Expr]:
    exprs = []
    for line in map(str.strip, sys.stdin.readlines()):
        expr = None
        if (match := re.match(r"^acc = (-?\d+) - acc", line)) is not None:
            num = match.groups()[0]
            expr = Sub(int(num))
        elif (match := re.match(r"^acc = acc \+ (-?\d+)", line)) is not None:
            num = match.groups()[0]
            expr = Add(int(num))

        if (match := re.search(r"if acc (<|>) (-?\d+)$", line)) is not None:
            comp, cond = match.groups()
            expr = If(comp, int(cond), expr)  # type: ignore

        exprs.append(expr)  # type: ignore
    return exprs


def apply_on_range(range: Range, expr: Expr) -> list[Range]:
    match expr:
        case Add(r):
            return [Range(range.low + r, range.high + r)]
        case Sub(l):
            return [Range(l - range.high, l - range.low)]
        case If("<", cond, sub_expr) if range.high < cond:
            # all meet condition
            return apply_on_range(range, sub_expr)
        case If("<", cond, sub_expr) if range.low >= cond:
            # none meet condition
            return [range]
        case If("<", cond, sub_expr):
            # some meet condition
            lower = Range(range.low, cond - 1)
            higher = Range(cond, range.high)
            return [*apply_on_range(lower, sub_expr), higher]
        case If(">", cond, sub_expr) if range.low > cond:
            # all meet condition
            return apply_on_range(range, sub_expr)
        case If(">", cond, sub_expr) if range.high <= cond:
            # none meet condition
            return [range]
        case If(">", cond, sub_expr):
            # some meet condition
            lower = Range(range.low, cond)
            higher = Range(cond + 1, range.high)
            return [lower, *apply_on_range(higher, sub_expr)]
    raise ValueError("invalid expr")


def apply_all_ranges(
    ranges: list[tuple[Range, int]], expr: Expr
) -> list[tuple[Range, int]]:
    new_ranges = []
    for r, c in ranges:
        new_ranges.extend([(nr, c) for nr in apply_on_range(r, expr)])
    return new_ranges


def merge_ranges(ranges: list[tuple[Range, int]]) -> list[tuple[Range, int]]:
    psa = defaultdict(int)
    for r, c in ranges:
        psa[r.low] += c
        psa[r.high + 1] -= c

    ans = []
    keys = sorted(psa.keys())
    total = 0
    for prev, cur in itertools.pairwise(keys):
        total += psa[prev]
        if total != 0:
            ans.append((Range(prev, cur - 1), total))
    return ans


def solve(exprs: list[Expr], start_low: int, start_high: int, target: int) -> int:
    ranges = [(Range(start_low, start_high), 1)]
    for i, expr in enumerate(exprs):
        ranges = apply_all_ranges(ranges, expr)
        ranges = merge_ranges(ranges)
    for r, c in ranges:
        if r.low <= target <= r.high:
            return c
    return -1


if __name__ == "__main__":
    exprs = read_input()
    ans = solve(exprs, -int(1e18), int(1e18), 2026)
    print(ans)
