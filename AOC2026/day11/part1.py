# going to try some python hacks

import sys


def read_input() -> list[str]:
    lines = []
    for line in map(str.strip, sys.stdin.readlines()):
        if "if" in line:
            line += " else acc"
        lines.append(line)
    return lines


def eval_all(lines: list[str], start_acc: int):
    state = {"acc": start_acc}
    for line in lines:
        exec(line, {}, state)  # noqa: S102
    return state["acc"]


if __name__ == "__main__":
    lines = read_input()
    ans = eval_all(lines, 412)
    print(ans)
