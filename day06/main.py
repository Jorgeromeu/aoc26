# %%
import copy
from collections import defaultdict, deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
from aocd.models import Puzzle


def parse_input(input_text: str) -> defaultdict[int, list[int]]:

    input_text = input_text.strip()

    adj = defaultdict(list)

    for line in input_text.split("\n"):
        # parse line
        src, tgts = line.split("-")
        tgts = tgts.split(",")
        src = int(src)
        tgts = [int(t) for t in tgts]

        # populate adjacency list
        adj[src] += tgts
        for t in tgts:
            adj[t].append(src)

    return adj


@dataclass
class NodesByTopology:
    corners: set[int]
    edges: set[int]
    interior: set[int]

    @classmethod
    def from_neighbors(cls, neighbors: Mapping[int, Sequence[int]]):
        corner_nodes = set()
        boundary_nodes = set()
        interior_nodes = set()
        for n in neighbors:
            n_neighbors = len(neighbors[n])

            bucket = interior_nodes
            if n_neighbors == 2:
                bucket = corner_nodes
            if n_neighbors == 3:
                bucket = boundary_nodes

            bucket.add(n)

        return NodesByTopology(corner_nodes, boundary_nodes, interior_nodes)


def build_boundary(
    neighbors: Mapping[int, Sequence[int]], nodes_by_topo: NodesByTopology
):

    seed_corner = next(iter(nodes_by_topo.corners))
    boundary = [seed_corner, neighbors[seed_corner][0]]

    def next_node() -> int | None:
        last = boundary[-1]
        candidate = [
            n
            for n in neighbors[last]
            if n not in boundary and n not in nodes_by_topo.interior
        ]
        if candidate:
            return candidate[0]
        else:
            return None

    while n := next_node():
        boundary = boundary + [n]

    return boundary


def delete_node(neighbors: defaultdict[int, list[int]], node: int):
    neighbors.pop(node)
    for n in neighbors:
        if node in neighbors[n]:
            neighbors[n].remove(node)


def find_center_node(neighbors: defaultdict[int, list[int]]):

    neighbors = copy.deepcopy(neighbors)

    while len(neighbors) > 1:
        nodes_by_topo = NodesByTopology.from_neighbors(neighbors)
        boundary = build_boundary(neighbors, nodes_by_topo)

        for n in boundary:
            delete_node(neighbors, n)

    return next(iter(neighbors))


def write_bnd(grid: np.ndarray, boundary: list[int], level=0):

    def shrink(arr, n):
        return arr[tuple(slice(n, s - n) for s in arr.shape)]

    grid_view = shrink(grid, level)
    h = grid_view.shape[0]

    assert len(boundary) == (h - 1) * 4, "Incompatible array and boundary lengths"

    idx = 0
    offset = idx * (h - 1)
    c0 = boundary[offset]
    e0 = boundary[offset + 1 : offset + h - 1]
    idx = 1
    offset = idx * (h - 1)
    c1 = boundary[offset]
    e1 = boundary[offset + 1 : offset + h - 1]
    idx = 2
    offset = idx * (h - 1)
    c2 = boundary[offset]
    e2 = boundary[offset + 1 : offset + h - 1]
    idx = 3
    offset = idx * (h - 1)
    c3 = boundary[offset]
    e3 = boundary[offset + 1 : offset + h - 1]

    # write corners & edges
    grid_view[0, 0] = c0
    grid_view[0, 1:-1] = e0
    grid_view[0, -1] = c1
    grid_view[1:-1, -1] = e1
    grid_view[-1, -1] = c2
    grid_view[-1, 1:-1] = e2[::-1]
    grid_view[-1, 0] = c3
    grid_view[1:-1, 0] = e3[::-1]


def rotate_to_tgt(lst: list[int], tgt_first: int):
    """rotate list to place tgt_first as first element"""
    d = deque(lst)
    d.rotate(-lst.index(tgt_first))
    return list(d)


def make_grid(neighbors):
    # build boundary and identify edges and
    nodes_by_topo = NodesByTopology.from_neighbors(neighbors)
    boundary = build_boundary(neighbors, nodes_by_topo)
    corner_indices = sorted([boundary.index(c) for c in nodes_by_topo.corners])
    e0 = boundary[1 : corner_indices[1]]
    h = len(e0) + 2
    grid = np.zeros((h, h), dtype=int)

    # make deepcopy as we will delete nodes
    neighbors_copy = copy.deepcopy(neighbors)

    level = 0
    while len(neighbors_copy) > 1:
        nodes_by_topo = NodesByTopology.from_neighbors(neighbors_copy)
        boundary = build_boundary(neighbors_copy, nodes_by_topo)

        # align boundary with previous level
        if level != 0:
            tgt_neighbors = {grid[level - 1, level], grid[level, level - 1]}
            valid_top_left_corner = [
                c for c in nodes_by_topo.corners if tgt_neighbors <= set(neighbors[c])
            ]
            assert len(valid_top_left_corner) == 1
            top_left_corner = valid_top_left_corner[0]
            boundary = rotate_to_tgt(boundary, top_left_corner)

            # fix direction: next node must sit under grid[level-1, level+1]
            if grid[level - 1, level + 1] not in neighbors[boundary[1]]:
                boundary = [boundary[0]] + boundary[1:][::-1]

        write_bnd(grid, boundary, level)

        # delete boundary
        for n in boundary:
            delete_node(neighbors_copy, n)
        level += 1

    # assign centerpoint
    center = next(iter(neighbors_copy.keys()))
    c = grid.shape[0] // 2
    grid[c, c] = center

    return grid


def validate_grid(grid, neighbors):
    H, W = grid.shape
    for (i, j), item in np.ndenumerate(grid):
        found = set()
        for di, dj in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            ni, nj = i + di, j + dj
            if 0 <= ni < H and 0 <= nj < W:
                found.add(int(grid[ni, nj]))
        expected = set(neighbors[int(item)])
        if found != expected:
            print(f"cell ({i},{j}) item={item}: grid has {found}, dict says {expected}")
            return False
    return True


puzzle = Puzzle(year=2026, day=6)
input_data = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
input_data = puzzle.input_data

neighbors = parse_input(input_data)
grid = make_grid(neighbors)

print(validate_grid(grid, neighbors))

grid
# %%
import math

import matplotlib.pyplot as plt

points_gt = np.array([[11, 20], [10, 22], [12, 20]]).astype(float)  # example
points_gt = np.array([[47, 30], [29, 59], [56, 35]]).astype(float)  # input

pos1 = np.where(grid == 1)
pos2 = np.where(grid == 2)
pos3 = np.where(grid == 3)
points = np.array([pos1, pos2, pos3]).reshape(3, 2).astype(float)

# alignment

centroid_gt = np.mean(points_gt, axis=0)
centroid = np.mean(points, axis=0)

points -= centroid
points_gt -= centroid_gt


def rotate(points: np.ndarray, angle):
    matrix = np.array(
        [[math.cos(angle), -math.sin(angle)], [math.sin(angle), math.cos(angle)]]
    ).T
    return points @ matrix


k = 3
angle = ((2 * math.pi) / 4) * k
points = rotate(points, angle)

plt.scatter(x=points_gt[:, 0], y=points_gt[:, 1])
plt.scatter(x=points[:, 0], y=points[:, 1], label="ours", marker="*")
plt.gca().axis("equal")

# %%
aligned_grid = np.rot90(grid, k=3)
gt = np.array([[47, 30], [29, 59], [56, 35]])

pts = np.array([np.argwhere(aligned_grid == v)[0] for v in (1, 2, 3)])
offsets = gt - pts
print(offsets)        # all three rows should be identical

offset = offsets[0]
print(np.argwhere(aligned_grid == 2026)[0] + offset)
