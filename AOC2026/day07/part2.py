import re
import sys
from collections import defaultdict, deque
from dataclasses import dataclass

from sympy import Eq, Symbol, linsolve, sympify


@dataclass(frozen=True)
class Point:
    x: int
    y: int

    def add(self, other: "Point") -> "Point":
        return Point(self.x + other.x, self.y + other.y)

    def sub(self, other: "Point") -> "Point":
        return Point(self.x - other.x, self.y - other.y)

    def inverse(self) -> "Point":
        return Point(-self.x, -self.y)

    @staticmethod
    def middle(p1: "Point", p2: "Point") -> "Point":
        return Point((p1.x + p2.x) // 2, (p1.y + p2.y) // 2)

    @staticmethod
    def extend(p1: "Point", p2: "Point") -> "Point":
        delta = p2.sub(p1)
        return p1.add(delta).add(delta)

    def __str__(self):
        return f"{self.x},{self.y}"


@dataclass(frozen=True)
class At:
    point: Point


@dataclass(frozen=True)
class From:
    obj: str
    delta: Point


@dataclass(frozen=True)
class Between:
    obj1: str
    obj2: str


type Object = At | From | Between


def read_input() -> tuple[dict[str, list[Object]], dict[str, list[str]]]:
    objects = defaultdict(list)
    adj = defaultdict(list)
    for line in sys.stdin.readlines():
        if (groups := re.match(r"([A-Z]+) is at (\d+),(\d+)", line)) is not None:
            obj, x, y = groups.groups()
            objects[obj].append(At(Point(int(x), int(y))))
        elif (
            groups := re.match(
                r"([A-Z]+) is (\+|-)(\d+),(\+|-)(\d+) from ([A-Z]+)", line
            )
        ) is not None:
            source, sx, x, sy, y, from_ = groups.groups()
            x = int(x) if sx == "+" else -int(x)
            y = int(y) if sy == "+" else -int(y)
            objects[source].append(From(from_, Point(x, y)))
            adj[source].append(from_)
            adj[from_].append(source)
        elif (
            groups := re.match(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line)
        ) is not None:
            obj, obj1, obj2 = groups.groups()
            objects[obj].append(Between(obj1, obj2))
            adj[obj].extend([obj1, obj2])
            adj[obj1].extend([obj, obj2])
            adj[obj2].extend([obj, obj1])

    return objects, adj


def filter_unrelated(
    objects: dict[str, list[Object]], adj: dict[str, list[str]], start: str
) -> dict[str, list[Object]]:
    vis = {start}
    q = deque([start])
    while q:
        cur = q.popleft()
        for nxt in adj[cur]:
            if nxt not in vis:
                vis.add(nxt)
                q.append(nxt)

    return {k: v for k, v in objects.items() if k in vis}


def make_equations(objects: dict[str, list[Object]]) -> tuple[list[Symbol], list[Eq]]:
    equations = []
    for key, objs in objects.items():
        for obj in objs:
            match obj:
                case At(p):
                    equations.append(Eq(sympify(key + "_x"), sympify(p.x)))
                    equations.append(Eq(sympify(key + "_y"), sympify(p.y)))
                case From(other, delta):
                    equations.append(
                        Eq(sympify(f"{other}_x + {delta.x}"), sympify(key + "_x"))
                    )
                    equations.append(
                        Eq(sympify(f"{other}_y + {delta.y}"), sympify(key + "_y"))
                    )
                case Between(other1, other2):
                    equations.append(
                        Eq(sympify(f"{other1}_x + {other2}_x"), sympify(f"2 * {key}_x"))
                    )
                    equations.append(
                        Eq(sympify(f"{other1}_y + {other2}_y"), sympify(f"2 * {key}_y"))
                    )
    symbols = sorted(set().union(*[eq.free_symbols for eq in equations]), key=str)
    return symbols, equations


if __name__ == "__main__":
    objects, adj = read_input()
    objects = filter_unrelated(objects, adj, "X")
    symbols, equations = make_equations(objects)
    sols = linsolve(equations, symbols)
    sols_dict = dict(zip(symbols, next(iter(sols))))  # type: ignore
    print(f"{sols_dict[Symbol('X_x')]},{sols_dict[Symbol('X_y')]}")
