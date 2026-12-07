from pathlib import Path

import matplotlib
import numpy as np
import rerun as rr
import rerun.blueprint as rrb

from day06.lib import Graph, Ring

DEFAULT_RRD = Path(__file__).parent / "unfold.local.rrd"

GREY = (120, 120, 120)
EDGE_GREY = (70, 70, 70)
YELLOW = (255, 210, 0)
ORANGE = (255, 140, 30)
MAGENTA = (230, 60, 230)


def _rgb(color) -> tuple[int, int, int]:
    return tuple(int(255 * v) for v in color[:3])


class UnfoldViz:
    """Rerun animation of the onion-peel unfolding.

    Left: the tangled graph (random layout). Right: the grid being filled.
    Every ring goes through: corners -> trace -> (anchor) -> fly into grid.
    Scrub the `step` timeline to follow along.
    """

    def __init__(
        self,
        graph: Graph,
        size: int,
        app_id: str = "aoc26_day06",
        path: Path = DEFAULT_RRD,
        seed: int = 0,
    ):
        rr.init(app_id)
        rr.save(path)
        blueprint = rrb.Blueprint(
            rrb.Horizontal(
                rrb.Spatial2DView(origin="scene", name="unfold"),
                rrb.TextLogView(origin="log", name="log"),
                column_shares=[4, 1],
            ),
            collapse_panels=True,
        )
        rr.send_blueprint(blueprint, make_active=True)

        self.ids = sorted(graph)
        self.idx = {n: i for i, n in enumerate(self.ids)}
        self.edges = np.array(
            [(self.idx[a], self.idx[b]) for a in graph for b in graph[a] if a < b]
        )
        rng = np.random.default_rng(seed)
        # tangled layout: same footprint as the grid, to its left
        self.pos = rng.uniform(0, size, (len(self.ids), 2)) - [size * 1.4, 0]
        self.size = size
        self.n_levels = (size + 1) // 2
        self.placed = np.zeros(len(self.ids), dtype=bool)
        self.node_colors = np.tile(GREY, (len(self.ids), 1))
        self.step = 0

        self._frame(f"tangled graph: {len(self.ids)} lights, {len(self.edges)} wires")

    # ---- helpers -------------------------------------------------------

    def _level_color(self, level: int):
        return _rgb(matplotlib.colormaps["viridis"](level / max(1, self.n_levels - 1)))

    def _frame(self, msg: str | None = None, highlight=None, ring=None):
        """Log one step: all nodes + all edges at their current positions."""
        rr.set_time("step", sequence=self.step)
        self.step += 1

        colors = self.node_colors.copy()
        radii = np.where(self.placed, 0.3, 0.15)
        if highlight is not None:
            nodes, color = highlight
            colors[nodes] = color
            radii[nodes] = 0.45
        rr.log(
            "scene/nodes",
            rr.Points2D(self.pos, colors=colors, radii=radii, draw_order=20),
        )

        a, b = self.edges[:, 0], self.edges[:, 1]
        edge_colors = np.tile(EDGE_GREY, (len(self.edges), 1))
        edge_radii = np.full(len(self.edges), 0.02)
        both_placed = self.placed[a] & self.placed[b]
        edge_colors[both_placed] = self.node_colors[a[both_placed]]
        edge_radii[both_placed] = 0.06
        if ring is not None:
            in_ring = np.zeros(len(self.ids), dtype=bool)
            in_ring[ring] = True
            on_ring = in_ring[a] & in_ring[b]
            edge_colors[on_ring] = ORANGE
            edge_radii[on_ring] = 0.08
        rr.log(
            "scene/edges",
            rr.LineStrips2D(
                np.stack([self.pos[a], self.pos[b]], axis=1),
                colors=edge_colors,
                radii=edge_radii,
                draw_order=10,
            ),
        )
        if msg:
            rr.log("log", rr.TextLog(msg))

    def _cell_xy(self, cells) -> np.ndarray:
        rc = np.array(cells, dtype=float)
        return rc[:, ::-1]  # (row, col) -> (x, y), y pointing down

    # ---- public --------------------------------------------------------

    def log_ring(self, ring: Ring, grid: np.ndarray, trace_frames=8, fly_frames=12):
        nodes = [self.idx[n] for n in ring.nodes]
        corners = [self.idx[n] for n in ring.corners]
        lvl = ring.level

        if len(nodes) == 1:
            self._frame(
                f"level {lvl}: one light left -> center {ring.nodes[0]}",
                highlight=(nodes, MAGENTA),
            )
        else:
            self._frame(
                f"level {lvl}: {len(corners)} corners (degree 2)",
                highlight=(corners, YELLOW),
            )
            # trace the boundary progressively along the walk
            for k in range(1, trace_frames + 1):
                upto = nodes[: max(2, len(nodes) * k // trace_frames)]
                self._frame(
                    f"level {lvl}: trace ring, {len(nodes)} lights"
                    if k == trace_frames
                    else None,
                    highlight=(upto, ORANGE),
                    ring=upto,
                )
            if lvl > 0:
                r, c = lvl, lvl
                anchors = [self.idx[int(grid[r - 1, c])], self.idx[int(grid[r, c - 1])]]
                self._frame(
                    f"level {lvl}: align - top-left is the corner touching "
                    f"{self.ids[anchors[0]]} and {self.ids[anchors[1]]}",
                    highlight=(nodes[:1] + anchors, MAGENTA),
                    ring=nodes,
                )

        # fly the ring into its cells (smoothstep)
        start = self.pos[nodes].copy()
        end = self._cell_xy(ring.cells)
        self.node_colors[nodes] = self._level_color(lvl)
        for k in range(1, fly_frames + 1):
            t = k / fly_frames
            t = t * t * (3 - 2 * t)
            self.pos[nodes] = (1 - t) * start + t * end
            self._frame(highlight=(nodes, ORANGE), ring=nodes)

        self.placed[nodes] = True
        self._frame(f"level {lvl}: placed, delete from graph")
