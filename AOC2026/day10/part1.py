import sys
from collections import deque
from dataclasses import dataclass
from functools import reduce
from operator import mul
from typing import Literal

type Cell = Literal["S", ".", "#", "@"]

D4 = ((1, 0), (0, 1), (-1, 0), (0, -1))


@dataclass
class Region:
    grid: list[list[Cell]]

    def find_positions(self, cell: Cell) -> list[tuple[int, int]]:
        positions = []
        for i, row in enumerate(self.grid):
            for j, c in enumerate(row):
                if c == cell:
                    positions.append((i, j))
        return positions

    def traverse(self) -> int:
        q = deque(self.find_positions("@"))
        dis = {c: 0 for c in q}
        while q:
            cx, cy = q.popleft()
            for dx, dy in D4:
                nx, ny = cx + dx, cy + dy
                if self.grid[nx][ny] == "#":
                    continue
                if (nx, ny) not in dis:
                    dis[nx, ny] = dis[cx, cy] + 1
                    q.append((nx, ny))

        return sum(dis[end] for end in self.find_positions("S"))


def read_input() -> list[Region]:
    regions = [Region([])]
    for line in map(str.rstrip, sys.stdin.readlines()):
        if not line:
            regions.append(Region([]))
        regions[-1].grid.append(list(line))  # type: ignore
    return regions


def solve(regions: list[Region]) -> int:
    return reduce(mul, map(Region.traverse, regions))


if __name__ == "__main__":
    regions = read_input()
    ans = solve(regions)
    print(ans)
