from __future__ import annotations

import copy
import itertools
import sys
from collections import deque
from dataclasses import dataclass, field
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

    def as_directions(self) -> frozenset[Direction]:
        match self:
            case Tile.UpDown:
                return frozenset({Direction.Up, Direction.Down})
            case Tile.LeftRight:
                return frozenset({Direction.Left, Direction.Right})
            case Tile.UpRight:
                return frozenset({Direction.Up, Direction.Right})
            case Tile.UpLeft:
                return frozenset({Direction.Up, Direction.Left})
            case Tile.DownRight:
                return frozenset({Direction.Down, Direction.Right})
            case Tile.DownLeft:
                return frozenset({Direction.Down, Direction.Left})
            case Tile.Obstructed | Tile.Damaged:
                return frozenset()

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


type Edge = tuple[tuple[int, int], tuple[int, int]]


class EdgeStatus(Enum):
    Yes = auto()
    No = auto()
    Maybe = auto()


@dataclass
class Dsu:
    parent: dict[tuple[int, int], tuple[int, int]] = field(default_factory=dict)

    def find(self, row: int, col: int) -> tuple[int, int]:
        c = (row, col)
        self.parent.setdefault(c, c)
        if self.parent[c] != c:
            self.parent[c] = self.find(*self.parent[c])
        return self.parent[c]

    def union(self, c1: tuple[int, int], c2: tuple[int, int]):
        p1 = self.find(*c1)
        p2 = self.find(*c2)
        if p1 != p2:
            self.parent[p1] = p2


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


def deduce_tiles(grid: list[list[Tile]], edges: dict[Edge, EdgeStatus]) -> int:
    changed = 0
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            if grid[row][col] != Tile.Damaged:
                continue

            yes_directions = []
            maybe_directions = []
            for d in Direction:
                dx, dy = d.to_delta()
                nx, ny = row + dx, col + dy
                if nx < 0 or nx >= len(grid) or ny < 0 or ny >= len(grid[0]):
                    continue
                edge = make_edge(row, col, d)
                if edges[edge] == EdgeStatus.Yes:
                    yes_directions.append(d)
                elif edges[edge] == EdgeStatus.Maybe:
                    maybe_directions.append(d)

            if len(yes_directions) == 2:
                tile = Tile.from_two_directions(*yes_directions)
                grid[row][col] = tile
                changed += 1
            elif len(yes_directions) + len(maybe_directions) == 2:
                tile = Tile.from_two_directions(*(yes_directions + maybe_directions))
                grid[row][col] = tile
                changed += 1
    return changed


def make_edge(row: int, col: int, d: Direction) -> Edge:
    dx, dy = d.to_delta()
    a, b = (row, col), (row + dx, col + dy)
    return (a, b) if a < b else (b, a)


def deduce_edges(grid: list[list[Tile]], edges: dict[Edge, EdgeStatus]) -> bool:
    changed = False
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            if grid[row][col] == Tile.Damaged:
                continue

            yes_directions = grid[row][col].as_directions()
            no_directions = set(Direction).difference(yes_directions)
            for yd in yes_directions:
                edge = make_edge(row, col, yd)
                if edges[edge] != EdgeStatus.Yes:
                    edges[edge] = EdgeStatus.Yes
                    changed = True
            for nd in no_directions:
                edge = make_edge(row, col, nd)
                if edge not in edges:
                    # probably an edge that goes off the grid
                    continue
                if edges[edge] != EdgeStatus.No:
                    edges[edge] = EdgeStatus.No
                    changed = True
    return changed


def stop_early_loops(grid: list[list[Tile]], edges: dict[Edge, EdgeStatus]) -> bool:
    num_unobstructed = sum(tile != Tile.Obstructed for row in grid for tile in row)
    num_yes = sum(status == EdgeStatus.Yes for status in edges.values())
    if num_yes == num_unobstructed - 1:
        # closes the main loop, which is not an early loop
        return False

    dsu = Dsu()
    for edge, status in edges.items():
        if status == EdgeStatus.Yes:
            dsu.union(*edge)

    changed = False
    for edge, status in edges.items():
        if status == EdgeStatus.Maybe and dsu.find(*edge[0]) == dsu.find(*edge[1]):
            changed = True
            edges[edge] = EdgeStatus.No
    return changed


def all_maybe_edges() -> dict[Edge, EdgeStatus]:
    edges = {}
    for row, col in itertools.product(range(len(grid)), range(len(grid[0]))):
        if col + 1 < len(grid[0]):
            edges[make_edge(row, col, Direction.Right)] = EdgeStatus.Maybe
        if row + 1 < len(grid):
            edges[make_edge(row, col, Direction.Down)] = EdgeStatus.Maybe
    return edges


def grid_is_filled(grid: list[list[Tile]]) -> bool:
    q = deque()
    vis = set()
    num_obstructed = 0
    for row, col in itertools.product(range(len(grid)), range(len(grid[0]))):
        if grid[row][col] == Tile.Obstructed:
            num_obstructed += 1
            continue
        if grid[row][col] == Tile.Damaged:
            return False
        if not q:
            q.append((row, col))
            vis.add((row, col))

    while q:
        cx, cy = q.popleft()
        for d in grid[cx][cy].as_directions():
            dx, dy = d.to_delta()
            nx, ny = cx + dx, cy + dy
            if not (0 <= nx < len(grid) and 0 <= ny < len(grid[0])):
                return False
            if not grid[nx][ny].accepts_direction(d):
                return False
            if (nx, ny) not in vis:
                vis.add((nx, ny))
                q.append((nx, ny))

    return len(vis) + num_obstructed == len(grid) * len(grid[0])


def count_num_damaged(grid: list[list[Tile]]) -> int:
    return sum(
        1
        for row, col in itertools.product(range(len(grid)), range(len(grid[0])))
        if grid[row][col] == Tile.Damaged
    )


def fill_grid(
    grid: list[list[Tile]], edges: dict[Edge, EdgeStatus], num_damaged: int
) -> bool:
    old_grid = copy.deepcopy(grid)
    old_edges = copy.deepcopy(edges)
    old_num_damaged = num_damaged
    while True:
        edges_changed = deduce_edges(grid, edges)
        loops_stopped = stop_early_loops(grid, edges)
        tiles_changed = deduce_tiles(grid, edges)
        num_damaged -= tiles_changed
        if not edges_changed and not loops_stopped and tiles_changed == 0:
            break

    if num_damaged == 0:
        if grid_is_filled(grid):
            return True
        grid[:] = old_grid
        edges.clear()
        edges.update(old_edges)
        num_damaged = old_num_damaged
        return False

    # set Maybe edges to Yes and see what happens
    maybe_edges = [edge for edge, status in edges.items() if status == EdgeStatus.Maybe]
    for edge in maybe_edges:
        edges[edge] = EdgeStatus.Yes
        if fill_grid(grid, edges, num_damaged):
            return True
        edges[edge] = EdgeStatus.Maybe

    grid[:] = old_grid
    edges.clear()
    edges.update(old_edges)
    num_damaged = old_num_damaged
    return False


def solve(grid: list[list[Tile]]) -> int:
    assert fill_grid(grid, all_maybe_edges(), count_num_damaged(grid))
    cost = 0
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            cost += grid[row][col].cost(row, col)
    return cost


if __name__ == "__main__":
    grid = read_input()
    # print(print_grid(grid))
    ans = solve(grid)
    print(ans)
