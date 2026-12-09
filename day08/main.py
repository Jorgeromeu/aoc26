# %%
from __future__ import annotations

from aocd.models import Puzzle

puzzle = Puzzle(year=2026, day=8)
# input_data = puzzle.input_data


seed = "rqfdhsgw"
pw_start = 1298
pw_length = 16

# part_2_bs = 100000000000000
# pw_start = pw_start + part_2_bs

text = [c for c in seed]

n = 1
# while len(text) <= pw_start + pw_length:
while len(text) <= 10000:
    # n letters that start from the nth letter
    chunk = text[n - 1 : (n - 1) + n]

    # copy in reverse order to the end of string
    text = text + list(reversed(chunk))

    n += 1

pw = "".join(text[pw_start - 1 : pw_start - 1 + pw_length])
pw
