def read_input() -> tuple[str, int, int]:
    seed = input().split(":")[-1].strip()
    start = int(input().split(":")[-1].strip())
    length = int(input().split(":")[-1].strip())
    return seed, start, length


def step(seed: str, n: int) -> str:
    sub = seed[n - 1 : n - 1 + n]
    return seed + sub[::-1]


def solve(seed: str, start: int, length: int) -> str:
    req_length = start + length
    n = 1
    while len(seed) < req_length:
        seed = step(seed, n)
        n += 1
    return seed[start - 1 : start - 1 + length]


if __name__ == "__main__":
    seed, start, length = read_input()
    ans = solve(seed, start, length)
    print(ans)
