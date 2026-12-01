from collections import Counter
from math import prod

from aocd.models import Puzzle


def parse(text: str) -> list[int]:
    return [int(x) for x in text.split()]

def solve(text: str):
    numbers = parse(text)
    # sort by frequency
    counts = Counter(numbers)
    most_common_nums = sorted(counts.keys(), key=lambda k: counts[k], reverse=True)
    # print results
    top_3 = most_common_nums[:3]
    bot_3 = most_common_nums[-3:]
    print('top_3_prod', prod(top_3))
    print('bot_3_prod', prod(bot_3))


if __name__ == "__main__":
    puzzle = Puzzle(year=2026, day=1)
    input_data = puzzle.input_data
    # input_data = puzzle.examples[0].input_data
    solve(input_data)
