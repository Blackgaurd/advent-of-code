import re
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    x: int
    y: int

    def add(self, other: "Point") -> "Point":
        return Point(self.x + other.x, self.y + other.y)

    @staticmethod
    def middle(p1: "Point", p2: "Point") -> "Point":
        return Point((p1.x + p2.x) // 2, (p1.y + p2.y) // 2)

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


def read_input() -> dict[str, Object]:
    objects = {}
    for line in sys.stdin.readlines():
        if (groups := re.match(r"([A-Z]+) is at (\d+),(\d+)", line)) is not None:
            obj, x, y = groups.groups()
            objects[obj] = At(Point(int(x), int(y)))
        elif (
            groups := re.match(
                r"([A-Z]+) is (\+|-)(\d+),(\+|-)(\d+) from ([A-Z]+)", line
            )
        ) is not None:
            source, sx, x, sy, y, from_ = groups.groups()
            x = int(x) if sx == "+" else -int(x)
            y = int(y) if sy == "+" else -int(y)
            objects[source] = From(from_, Point(x, y))
        elif (
            groups := re.match(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line)
        ) is not None:
            obj, obj1, obj2 = groups.groups()
            objects[obj] = Between(obj1, obj2)
    return objects


def get_coordinates(
    obj: str, key: dict[str, Object], memo: dict[str, Point | None]
) -> Point | None:
    if obj in memo:
        return memo[obj]

    memo[obj] = None
    match key[obj]:
        case At(p):
            memo[obj] = p
        case From(other, delta):
            other_coord = get_coordinates(other, key, memo)
            if other_coord is not None:
                memo[obj] = other_coord.add(delta)
        case Between(other1, other2):
            other1_coord = get_coordinates(other1, key, memo)
            other2_coord = get_coordinates(other2, key, memo)
            if other1_coord is not None and other2_coord is not None:
                memo[obj] = Point.middle(other1_coord, other2_coord)
    return memo[obj]


if __name__ == "__main__":
    key = read_input()
    ans = get_coordinates("SHOVEL", key, {})
    print(ans)
