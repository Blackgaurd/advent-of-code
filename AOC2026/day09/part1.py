from __future__ import annotations

import sys
from enum import Enum, auto


class Direction(Enum):
    Up = auto()
    Down = auto()
    Left = auto()
    Right = auto()

    def to_delta(self) -> tuple[int, int]:
        match self:
            case Direction.Up:
                return (-1, 0)
            case Direction.Down:
                return (1, 0)
            case Direction.Left:
                return (0, -1)
            case Direction.Right:
                return (0, 1)


class Tile(Enum):
    Obstructed = auto()
    Damaged = auto()

    UpDown = auto()
    LeftRight = auto()
    UpRight = auto()
    UpLeft = auto()
    DownRight = auto()
    DownLeft = auto()

    @classmethod
    def from_char(cls, char: str) -> Tile:
        return {
            "#": cls.Obstructed,
            ".": cls.Damaged,
            "|": cls.UpDown,
            "-": cls.LeftRight,
            "L": cls.UpRight,
            "J": cls.UpLeft,
            "F": cls.DownRight,
            "7": cls.DownLeft,
        }[char]

    @classmethod
    def from_two_directions(cls, d1: Direction, d2: Direction) -> Tile:
        return {
            frozenset({Direction.Up, Direction.Down}): cls.UpDown,
            frozenset({Direction.Left, Direction.Right}): cls.LeftRight,
            frozenset({Direction.Up, Direction.Right}): cls.UpRight,
            frozenset({Direction.Up, Direction.Left}): cls.UpLeft,
            frozenset({Direction.Down, Direction.Right}): cls.DownRight,
            frozenset({Direction.Down, Direction.Left}): cls.DownLeft,
        }[frozenset({d1, d2})]

    def accepts_direction(self, d: Direction) -> bool:
        match d:
            case Direction.Up:
                return self in {Tile.UpDown, Tile.DownRight, Tile.DownLeft}
            case Direction.Down:
                return self in {Tile.UpDown, Tile.UpRight, Tile.UpLeft}
            case Direction.Left:
                return self in {Tile.LeftRight, Tile.UpRight, Tile.DownRight}
            case Direction.Right:
                return self in {Tile.LeftRight, Tile.UpLeft, Tile.DownLeft}

    def cost(self, row: int, col: int) -> int:
        base = {
            Tile.Obstructed: 0,
            Tile.Damaged: 0,
            Tile.UpDown: 2,
            Tile.LeftRight: 3,
            Tile.DownRight: 5,
            Tile.DownLeft: 7,
            Tile.UpRight: 11,
            Tile.UpLeft: 13,
        }[self]
        return base * (1 + row + col * 1000)


def read_input() -> list[list[Tile]]:
    grid = []
    for line in sys.stdin.readlines():
        row = list(map(Tile.from_char, line.rstrip()))
        grid.append(row)
    return grid


def print_grid(grid: list[list[Tile]]) -> str:
    to_char = {
        Tile.Obstructed: "#",
        Tile.Damaged: ".",
        Tile.UpDown: "|",
        Tile.LeftRight: "-",
        Tile.UpRight: "L",
        Tile.UpLeft: "J",
        Tile.DownRight: "F",
        Tile.DownLeft: "7",
    }
    return "\n".join("".join(to_char[t] for t in row) for row in grid)


def deduce_tile(grid: list[list[Tile]], row: int, col: int) -> Tile | None:
    if grid[row][col] != Tile.Damaged:
        # dont need a new tile
        return None

    can_connect = []
    must_connect = []
    for d in Direction:
        dx, dy = d.to_delta()
        nx, ny = row + dx, col + dy
        if 0 <= nx < len(grid) and 0 <= ny < len(grid[0]):
            if grid[nx][ny] == Tile.Damaged:
                can_connect.append(d)
            elif grid[nx][ny].accepts_direction(d):
                must_connect.append(d)

    assert len(must_connect) <= 2, f"{row} {col}, {must_connect}\n{print_grid(grid)}"
    if len(must_connect) == 2:
        return Tile.from_two_directions(*must_connect)
    elif len(must_connect) == 1 and len(can_connect) == 1:
        return Tile.from_two_directions(must_connect[0], can_connect[0])
    elif len(must_connect) == 0 and len(can_connect) == 2:
        return Tile.from_two_directions(*can_connect)
    return None


def fill_grid(grid: list[list[Tile]]) -> list[list[Tile]]:
    changed = True
    while changed:
        changed = False
        for row in range(len(grid)):
            for col in range(len(grid[0])):
                tile = deduce_tile(grid, row, col)
                if tile is None:
                    continue
                changed = True
                grid[row][col] = tile
    return grid


def solve(grid: list[list[Tile]]) -> int:
    grid = fill_grid(grid)
    cost = 0
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            cost += grid[row][col].cost(row, col)
    return cost


if __name__ == "__main__":
    grid = read_input()
    ans = solve(grid)
    print(ans)
