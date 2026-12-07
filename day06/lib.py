"""Day 6: unfold a tangled grid graph back into its square grid.

Idea: peel the grid like an onion. In a square grid graph the outer ring is
exactly the nodes with degree < 4 (corners have degree 2, edges degree 3).
Walk it from a corner to get the ring in order, write it to the perimeter of
the grid, delete it from the graph, and repeat on what is left. Each inner
ring must be rotated/flipped so it lines up with the ring outside it.
"""

import copy
from collections import defaultdict, deque
from dataclasses import dataclass

import numpy as np

Graph = dict[int, list[int]]


def parse_input(text: str) -> Graph:
    adj: defaultdict[int, list[int]] = defaultdict(list)
    for line in text.strip().splitlines():
        src, tgts = line.strip().split("-")
        src = int(src)
        for t in map(int, tgts.split(",")):
            adj[src].append(t)
            adj[t].append(src)
    return dict(adj)


def corners_of(graph: Graph) -> set[int]:
    return {n for n, nbrs in graph.items() if len(nbrs) == 2}


def trace_boundary(graph: Graph, start: int) -> list[int]:
    """Walk the outer ring from a corner, never stepping onto interior nodes."""
    on_boundary = {n for n, nbrs in graph.items() if len(nbrs) < 4}
    ring = [start]
    seen = {start}
    while True:
        nxt = [n for n in graph[ring[-1]] if n in on_boundary and n not in seen]
        if not nxt:
            return ring
        ring.append(nxt[0])
        seen.add(nxt[0])


def delete_nodes(graph: Graph, nodes: list[int]):
    gone = set(nodes)
    for n in gone:
        del graph[n]
    for n in graph:
        graph[n] = [m for m in graph[n] if m not in gone]


def ring_cells(size: int, level: int) -> list[tuple[int, int]]:
    """Perimeter cells of the `level`-th ring, clockwise from its top-left."""
    lo, hi = level, size - 1 - level
    if lo == hi:
        return [(lo, lo)]
    top = [(lo, c) for c in range(lo, hi)]
    right = [(r, hi) for r in range(lo, hi)]
    bottom = [(hi, c) for c in range(hi, lo, -1)]
    left = [(r, lo) for r in range(hi, lo, -1)]
    return top + right + bottom + left


@dataclass
class Ring:
    level: int
    corners: list[int]  # degree-2 nodes when this ring was the outside
    nodes: list[int]  # ring in placement order (aligned with the outer ring)
    cells: list[tuple[int, int]]  # where each node goes in the grid


def align_ring(
    ring: list[int], corners: set[int], graph: Graph, grid: np.ndarray, level: int
) -> list[int]:
    """Rotate/flip `ring` so its start and direction match the ring outside.

    `graph` is the original (full) graph, `grid` holds the outer rings.
    """
    above, left = grid[level - 1, level], grid[level, level - 1]
    top_left = [c for c in corners if {above, left} <= set(graph[c])]
    assert len(top_left) == 1, top_left
    d = deque(ring)
    d.rotate(-ring.index(top_left[0]))
    ring = list(d)
    # walking clockwise, the second node must sit under grid[level-1, level+1]
    if len(ring) > 1 and grid[level - 1, level + 1] not in graph[ring[1]]:
        ring = [ring[0]] + ring[:0:-1]
    return ring


def peel(graph: Graph) -> tuple[np.ndarray, list[Ring]]:
    """Unfold `graph` into its grid; also return the rings in peel order."""
    remaining = copy.deepcopy(graph)
    first_corner = min(corners_of(remaining))
    size = len(trace_boundary(remaining, first_corner)) // 4 + 1
    grid = np.zeros((size, size), dtype=int)

    rings = []
    level = 0
    while remaining:
        corners = corners_of(remaining)
        if len(remaining) == 1:  # the center
            ring = list(remaining)
        else:
            ring = trace_boundary(remaining, min(corners))
            if level > 0:
                ring = align_ring(ring, corners, graph, grid, level)

        cells = ring_cells(size, level)
        assert len(cells) == len(ring)
        for node, (r, c) in zip(ring, cells):
            grid[r, c] = node

        rings.append(Ring(level, sorted(corners), ring, cells))
        delete_nodes(remaining, ring)
        level += 1

    return grid, rings


def validate_grid(grid: np.ndarray, graph: Graph) -> bool:
    H, W = grid.shape
    for (i, j), node in np.ndenumerate(grid):
        found = {
            int(grid[i + di, j + dj])
            for di, dj in [(0, 1), (0, -1), (1, 0), (-1, 0)]
            if 0 <= i + di < H and 0 <= j + dj < W
        }
        if found != set(graph[int(node)]):
            return False
    return True


def center(grid: np.ndarray) -> int:
    c = grid.shape[0] // 2
    return int(grid[c, c])


def symmetries(grid: np.ndarray):
    """The 8 rotations/reflections of a square grid."""
    for g in (grid, grid.T):
        for k in range(4):
            yield np.rot90(g, k)


def orient(grid: np.ndarray, anchors: dict[int, tuple[int, int]]):
    """Find the symmetry + offset putting each anchor id at its coordinate.

    Returns a function mapping a light id to its (x, y) coordinate.
    """
    ids = list(anchors)
    target = np.array([anchors[i] for i in ids])
    for g in symmetries(grid):
        pos = np.array([np.argwhere(g == i)[0] for i in ids])
        offsets = target - pos
        if (offsets == offsets[0]).all():
            return lambda light: tuple(
                int(v) for v in np.argwhere(g == light)[0] + offsets[0]
            )
    raise ValueError("no orientation matches the anchors")
