import numpy as np
from einops.einops import rearrange


def parse_grid(text: str) -> np.ndarray:
    lines = [line.strip() for line in text.strip().split("\n")]
    lines = np.array([[c == "#" for c in line] for line in lines])
    return lines


def corner_offsets_from_top_left(dx: np.ndarray):
    dy = np.array([dx[1], -dx[0]])
    offsets = np.array([dx, dy, dx + dy])
    return offsets


def all_points_in_grid(grid: np.ndarray, points: np.ndarray):

    # if any out of bounds no
    if np.any(points >= grid.shape) or np.any(points < 0):
        return False

    return grid[points[:, 0], points[:, 1]].all()


def valid_points_in_grid(grid: np.ndarray):
    h, w = grid.shape
    xs = np.arange(w)
    ys = np.arange(h)
    X, Y = np.meshgrid(xs, ys)
    all_points = np.array([X, Y])
    all_points = rearrange(all_points, "d h w -> (h w) d")
    valid_points = grid[all_points[:, 0], all_points[:, 1]]
    return all_points[valid_points]


def points_key(points: np.ndarray):

    return tuple(sorted(map(tuple, points)))
