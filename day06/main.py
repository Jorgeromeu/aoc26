import sys

from aocd.models import Puzzle

from day06.lib import center, orient, parse_input, peel, validate_grid
from day06.viz import UnfoldViz

EXAMPLE = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
EXAMPLE_ANCHORS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

if __name__ == "__main__":
    # `python -m day06.main [--example] [--viz]`
    example = "--example" in sys.argv
    if example:
        input_data, anchors, query = EXAMPLE, EXAMPLE_ANCHORS, 7
    else:
        input_data, anchors, query = Puzzle(year=2026, day=6).input_data, ANCHORS, 2026

    graph = parse_input(input_data)
    grid, rings = peel(graph)
    assert validate_grid(grid, graph)

    print("part 1:", center(grid))
    print("part 2:", "{},{}".format(*orient(grid, anchors)(query)))

    if "--viz" in sys.argv:
        viz = UnfoldViz(graph, grid.shape[0])
        for ring in rings:
            viz.log_ring(ring, grid)
        print(
            "wrote",
            "day06/unfold.local.rrd",
            "- open with `rerun day06/unfold.local.rrd`",
        )
