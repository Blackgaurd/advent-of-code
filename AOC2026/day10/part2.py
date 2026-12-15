import heapq
import sys
from collections import deque
from dataclasses import dataclass, field
from functools import reduce
from itertools import chain
from operator import mul
from typing import Literal

# one thing to try:
# graph where each node is the serialization of a region
# in traversal, a direction is invalid if the next serialization is the same
# as the current one
# terminate the first time we get to the serialization of all robots being in
# destination cells
# bfs works as all transitions are weight 1

type Cell = Literal["S", ".", "#", "@"]

D4 = ((1, 0), (0, 1), (-1, 0), (0, -1))


def serialize_positions(positions: list[tuple[int, int]]) -> bytes:
    # everything fits in u8s
    return bytes(chain.from_iterable(positions))


@dataclass
class Region:
    grid: list[list[Cell]]
    _heuristic_cache: list[list[int]] = field(default_factory=list)

    def find_positions(self, cell: Cell) -> list[tuple[int, int]]:
        positions = []
        for i, row in enumerate(self.grid):
            for j, c in enumerate(row):
                if c == cell:
                    positions.append((i, j))
        return positions

    def will_change(self, positions: list[tuple[int, int]], dx: int, dy: int) -> bool:
        for px, py in positions:
            if self.grid[px + dx][py + dy] != "#":
                return True
        return False

    def apply_move(
        self, positions: list[tuple[int, int]], dx: int, dy: int
    ) -> list[tuple[int, int]]:
        new_positions = []
        for px, py in positions:
            nx, ny = px + dx, py + dy
            if self.grid[nx][ny] == "#":
                new_positions.append((px, py))
            else:
                new_positions.append((nx, ny))
        return new_positions

    def set_up_heuristic(self):
        start = self.find_positions("S")
        q = deque(start)
        self._heuristic_cache = [
            [int(1e10) for _ in range(len(self.grid[0]))] for _ in range(len(self.grid))
        ]
        for x, y in start:
            self._heuristic_cache[x][y] = 0

        while q:
            cx, cy = q.popleft()
            for dx, dy in D4:
                nx, ny = cx + dx, cy + dy
                if nx < 0 or nx >= len(self.grid) or ny < 0 or ny >= len(self.grid[0]):
                    continue
                if self.grid[nx][ny] == "#":
                    continue
                if self._heuristic_cache[cx][cy] + 1 < self._heuristic_cache[nx][ny]:
                    self._heuristic_cache[nx][ny] = self._heuristic_cache[cx][cy] + 1
                    q.append((nx, ny))

    def heuristic(self, positions: list[tuple[int, int]]):
        return max(self._heuristic_cache[px][py] for px, py in positions)

    def traverse(self) -> int:
        # A* with consistent heuristic
        # heuristic is max of bfs distances per maze
        self.set_up_heuristic()

        end = self.find_positions("S")
        target_ser = serialize_positions(end)

        start = self.find_positions("@")
        q = [(0, start)]
        dis = {serialize_positions(start): 0}
        vis = set()
        while q:
            _, cur_positions = heapq.heappop(q)
            cur_ser = serialize_positions(cur_positions)
            if cur_ser in vis:
                continue
            vis.add(cur_ser)

            if cur_ser == target_ser:
                break

            for dx, dy in D4:
                if not self.will_change(cur_positions, dx, dy):
                    continue
                nxt_positions = self.apply_move(cur_positions, dx, dy)
                nxt_ser = serialize_positions(nxt_positions)
                dis.setdefault(nxt_ser, int(1e10))
                if dis[cur_ser] + 1 < dis[nxt_ser]:
                    dis[nxt_ser] = dis[cur_ser] + 1
                    heapq.heappush(
                        q, (dis[nxt_ser] + self.heuristic(nxt_positions), nxt_positions)
                    )

        return dis[target_ser]


def read_input() -> list[Region]:
    regions = [Region([])]
    for line in map(str.rstrip, sys.stdin.readlines()):
        if not line:
            regions.append(Region([]))
            continue
        regions[-1].grid.append(list(line))  # type: ignore

    if regions and not regions[-1].grid:
        regions.pop()
    return regions


def solve(regions: list[Region]) -> int:
    return reduce(mul, map(Region.traverse, regions))


if __name__ == "__main__":
    regions = read_input()
    ans = solve(regions)
    print(ans)
