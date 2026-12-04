import matplotlib.pyplot as plt
import numpy as np
from aocd.models import Puzzle
from matplotlib.patches import Circle
from tqdm import tqdm

from day03.lib import (
    all_points_in_grid,
    corner_offsets_from_top_left,
    parse_grid,
    points_key,
    valid_points_in_grid,
)
from day03.viz import SquareViz

if __name__ == "__main__":

    puzzle = Puzzle(year=2026, day=3)
    input_data = puzzle.examples[0].input_data
    input_data = """
    ..#...#
    ....#..
    .#....#
    ...#...
    #....#.
    ..#....
    ....#..
    """
    input_data = puzzle.input_data

    grid = parse_grid(input_data)

    h, w = grid.shape
    all_points = valid_points_in_grid(grid)


    viz = SquareViz()
    viz.log_grid(grid)

    visited = set()

    # for each unordered pair of valid points: b->a never needs checking once a->b
    # has been, since going round any square at least one edge goes from a lower
    # to a higher index, so every square is still found
    for i, query_point in enumerate(tqdm(all_points)):
        viz.log_query_point(query_point)
        for target_point in all_points[i + 1 :]:

            # find square form query->tgt
            dx = target_point - query_point
            corners = query_point + corner_offsets_from_top_left(dx)

            # unique key for square
            square = np.vstack([query_point, corners])
            square_key = points_key(square)

            # already seen this square from another pair of corners
            if square_key in visited:
                continue

            # if square is all true, mark as visited
            included = all_points_in_grid(grid, corners)
            if included:
                visited.add(square_key)
            viz.log_square(square, included)

    print(len(visited))
