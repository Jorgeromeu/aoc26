import math

from aocd.models import Puzzle


def parse_program(text: str) -> list[str]:
    return [a for a in text]


class Robot:
    idx: int
    seq: list["str"]

    def __init__(self, seq: list[str]) -> None:
        self.idx = 0
        self.seq = seq

    def _waypoint_at(self, idx: int):
        return self.seq[idx % len(self.seq)]

    def move_to_next(self, waypoint: str):
        next_idx = self.idx + 1
        while self._waypoint_at(next_idx) != waypoint:
            next_idx += 1

        self.idx = next_idx


def solve_part_1(input_data: str):
    prog = parse_program(input_data)

    seq = ["r", "o", "y", "g", "b", "v"]
    robot = Robot(seq)

    for waypoint in prog:
        robot.move_to_next(waypoint)

    print(robot.idx)


def calc_jump(current_idx: int, target_idx: int):

    return (target_idx - current_idx) % 6


def char2letter(char: str):
    seq = ["r", "o", "y", "g", "b", "v"]
    return seq.index(char)


def parse_prog(text: str):
    return [char2letter(c) for c in text]


def find_highest(items: list, key) -> tuple:
    idx = 0
    best_so_far = -math.inf
    for i, item in enumerate(items):
        if key(item) > best_so_far:
            idx = i
            best_so_far = item

    return items[idx], idx

# %%
print('a')



# if __name__ == "__main__":
#     puzzle = Puzzle(year=2026, day=2)
#     input_data = puzzle.input_data
#     input_data = "rrbbyy"
#
#     prog = parse_prog(input_data)
#
#     idx = 0
#
#     while prog:
#         best, idx = find_highest(prog, lambda x: x)
#
#
#
#         prog.pop(idx)
#
#
#
#
#     # exclude_mask = [False] * len(prog)
#     # while not all(exclude_mask):
#     #     best, idx = find_highest(prog, exclude_mask, key=lambda x: x)
#     #     exclude_mask[idx] = True
