def read_input() -> tuple[str, int, int]:
    seed = input().split(":")[-1].strip()
    start = int(input().split(":")[-1].strip())
    length = int(input().split(":")[-1].strip())
    return seed, start, length


def length_at_step(seed_len: int, step: int) -> int:
    return seed_len + step * (step + 1) // 2


def get_from_step(seed_len: int, pos: int) -> int:
    # this can be a binary search but im lazy, and it still runs in time
    step = 0
    while pos >= length_at_step(seed_len, step):
        step += 1
    return step


def char_at(seed: str, pos: int) -> str:
    from_step = get_from_step(len(seed), pos)
    if from_step == 0:
        return seed[pos]

    prev_step_length = length_at_step(len(seed), from_step - 1)
    step_idx = pos - prev_step_length
    equiv_pos = (from_step - 1) * 2 - step_idx
    return char_at(seed, equiv_pos)


if __name__ == "__main__":
    seed, start, length = read_input()
    for d in range(length):
        pos = start + d - 1 + 100000000000000
        print(end=char_at(seed, pos))
    print()
