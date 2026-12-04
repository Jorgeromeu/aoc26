from pathlib import Path

import numpy as np
import rerun as rr
import rerun.blueprint as rrb

DEFAULT_RRD = Path(__file__).parent / "squares.local.rrd"

RED = (230, 50, 50)
GREEN = (50, 220, 80)
YELLOW = (255, 210, 0)


def sort_square_corners(p: np.ndarray) -> np.ndarray:
    """Order corners by angle around the center so they trace the perimeter."""
    center = p.mean(axis=0)
    angles = np.arctan2(p[:, 0] - center[0], p[:, 1] - center[1])
    return p[np.argsort(angles)]


class SquareViz:
    """Rerun wrapper for day 3: everything rerun-specific lives in here.

    Points are (row, col) grid indices; rerun's 2D space is (x, y) with pixel
    centers at +0.5, so `_to_xy` handles the conversion.
    """

    def __init__(self, app_id: str = "aoc26_day03", path: Path = DEFAULT_RRD):
        """Record to a fixed .rrd file, overwritten on every run."""
        rr.init(app_id)
        # one 2D view rooted at `grid`, so the image and squares share it
        blueprint = rrb.Blueprint(
            rrb.Spatial2DView(origin="grid", name="grid"),
            collapse_panels=True,
        )
        rr.save(path)
        # make_active: override any layout the viewer cached for this app id
        rr.send_blueprint(blueprint, make_active=True)
        self.step = 0
        self.n_accepted = 0

    @staticmethod
    def _to_xy(points: np.ndarray) -> np.ndarray:
        return points[:, ::-1] + 0.5

    def _closed_strip(self, square: np.ndarray) -> np.ndarray:
        xy = self._to_xy(sort_square_corners(square))
        return np.vstack([xy, xy[:1]])

    def log_grid(self, grid: np.ndarray):
        rr.log("grid/image", rr.Image(grid.astype(np.uint8) * 255), static=True)

    def log_query_point(self, point: np.ndarray):
        """Highlight the current query point; stays until the next query."""
        rr.set_time("step", sequence=self.step)
        rr.log(
            "grid/query",
            rr.Points2D(
                self._to_xy(point[None]), colors=[YELLOW], radii=0.35, draw_order=30
            ),
        )

    def log_square(self, square: np.ndarray, included: bool):
        """Show one candidate square: green if included, red if rejected.

        Each call advances the `step` timeline; included squares also stay
        on screen under `grid/accepted`.
        """
        rr.set_time("step", sequence=self.step)
        self.step += 1

        color = GREEN if included else RED
        strip = self._closed_strip(square)
        rr.log(
            "grid/candidate",
            rr.LineStrips2D([strip], colors=[color], radii=0.08, draw_order=20),
        )
        rr.log(
            "grid/candidate_corners",
            rr.Points2D(self._to_xy(square), colors=[color], radii=0.2, draw_order=21),
        )

        if included:
            rr.log(
                f"grid/accepted/{self.n_accepted}",
                rr.LineStrips2D([strip], colors=[GREEN], radii=0.04, draw_order=10),
            )
            self.n_accepted += 1
