# %%
import matplotlib.pyplot as plt
import numpy as np
from aocd.models import Puzzle
from einops import rearrange
from matplotlib.patches import Circle
from tqdm import tqdm

from day03.lib import (
    all_points_in_grid,
    corner_offsets_from_top_left,
    parse_grid,
    plot_grid,
    plot_points,
    plot_square,
    points_key,
    valid_points_in_grid,
)

puzzle = Puzzle(year=2026, day=3)


input_data = puzzle.examples[0].input_data

input_data = """
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
"""
input_data = puzzle.input_data

# %%
grid = parse_grid(input_data)

fig, ax = plt.subplots()
plot_grid(ax, grid)

h, w = grid.shape
all_points = valid_points_in_grid(grid)


# %% solving
fig, ax = plt.subplots()
plot_grid(ax, grid)


visited = set()

# for each pair of valid points
for query_point in tqdm(all_points):
    for target_point in all_points:

        # skip if same points
        if (query_point == target_point).all():
            continue

        # find square form query->tgt
        dx = target_point - query_point
        corners = query_point + corner_offsets_from_top_left(dx)

        # unique key for square
        square = np.vstack([query_point, corners])
        square_key = points_key(square)

        # if square is all true, mark as visited
        if all_points_in_grid(grid, corners) and square_key not in visited:
            visited.add(square_key)
            plot_square(ax, square)


ax.legend()
fig

# %%
len(visited)
