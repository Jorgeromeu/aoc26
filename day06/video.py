"""ManimGX explainer for day 6: peel the tangled graph into a grid, ring by ring.

Render with ./day06/render.sh (see there). Environment knobs:

    DAY06_INPUT  real (default) | example | N   (N: shuffled N x N grid, N odd)
    DAY06_FROM   chapter to start at; earlier chapters fast-forward (1 frame/play)
    DAY06_UNTIL  last chapter to render

Chapters: intro, first, align, repeat, center.
"""

import itertools
import os
import sys
from pathlib import Path

import manimgx as m
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from day06.lib import Graph, Ring, parse_input, peel

CHAPTERS = ["intro", "first", "align", "repeat", "center"]
DEGREE_COLORS = {2: m.YELLOW, 3: m.BLUE, 4: m.GREY_B}
TRACE = m.GREEN
WRONG = m.RED
PLACED = m.WHITE
FAST_TOTAL = 6.0  # seconds for all the rings after the aligned one


def synthetic(n: int, seed: int = 0) -> Graph:
    """An n x n grid graph with shuffled node ids."""
    grid = (np.random.default_rng(seed).permutation(n * n) + 1).reshape(n, n)
    graph: Graph = {int(i): [] for i in grid.flat}
    for (r, c), a in np.ndenumerate(grid):
        for b in (
            grid[r, c + 1] if c + 1 < n else None,
            grid[r + 1, c] if r + 1 < n else None,
        ):
            if b is not None:
                graph[int(a)].append(int(b))
                graph[int(b)].append(int(a))
    return graph


def load_graph() -> Graph:
    which = os.environ.get("DAY06_INPUT", "real")
    if which == "example":
        from day06.main import EXAMPLE

        return parse_input(EXAMPLE)
    if which.isdigit():
        return synthetic(int(which))
    from aocd.models import Puzzle

    return parse_input(Puzzle(year=2026, day=6).input_data)


def scattered(nodes, radius: float, seed: int = 0) -> dict:
    """Uniform random positions in a disk: no hint of the grid underneath."""
    rng = np.random.default_rng(seed)
    r = radius * np.sqrt(rng.uniform(size=len(nodes)))
    t = rng.uniform(0, 2 * np.pi, size=len(nodes))
    return {
        v: np.array([x, y, 0.0]) for v, x, y in zip(nodes, r * np.cos(t), r * np.sin(t))
    }


class Unfold(m.Scene):
    # ---- chapter fast-forwarding ---------------------------------------------

    skip = False

    def chapter(self, name: str) -> bool:
        """Enter a chapter; False once past DAY06_UNTIL (stop rendering)."""
        i = CHAPTERS.index(name)
        self.skip = i < CHAPTERS.index(os.environ.get("DAY06_FROM", CHAPTERS[0]))
        return i <= CHAPTERS.index(os.environ.get("DAY06_UNTIL", CHAPTERS[-1]))

    def play(self, *animations, **options):
        if self.skip:
            options["run_time"] = 0.1
        super().play(*animations, **options)

    def wait(self, duration: float = 1.0, *args, **kwargs):
        if not self.skip:
            super().wait(duration, *args, **kwargs)

    # ---- the film -------------------------------------------------------------

    def construct(self):
        self.graph = graph = load_graph()
        grid, rings = peel(graph)
        self.grid = grid
        size = grid.shape[0]
        big = len(graph) > 200
        self.w_mess = 0.35 if big else 1.2  # edges in the tangle, and tethers to it
        self.w_grid = 1.0 if big else 2.5  # edges between placed nodes

        edges = [(a, b) for a in graph for b in graph[a] if a < b]
        self.g = g = m.Graph(
            list(graph),
            edges,
            layout=scattered(list(graph), 2.7),
            vertex_config={"radius": 0.012 if big else 0.05, "color": m.GREY_B},
            edge_config={"stroke_width": self.w_mess, "color": m.GREY_C},
        )
        g.move_to(m.LEFT * 3.2 + m.DOWN * 0.3)
        for d in g.vertices.values():
            d.set_z_index(1)

        span = 5.8
        step = span / (size - 1)
        top_left = m.RIGHT * 3.6 + m.DOWN * 0.4 + np.array([-span / 2, span / 2, 0])
        self.cell = lambda r, c: top_left + np.array([c * step, -r * step, 0])
        self.step = step
        frame = m.Square(side_length=span + step, stroke_width=1, color=m.GREY_D)
        frame.move_to(top_left + np.array([span / 2, -span / 2, 0]))

        self.caption = m.Text(" ", font_size=26).to_edge(m.UP, buff=0.3)
        self.add(self.caption)
        self.remaining = {k: list(v) for k, v in graph.items()}  # unplaced subgraph
        self.at: dict[int, tuple[int, int]] = {}  # placed node -> grid cell

        first, *inner, center = rings
        second, rest = (inner[0], inner[1:]) if inner else (None, [])

        if self.chapter("intro"):
            self.say(f"Input: {len(graph)} nodes and {len(edges)} edges")
            self.play(
                m.Create(m.VGroup(*g.edges.values())),
                m.FadeIn(m.VGroup(*g.vertices.values())),
                run_time=3,
            )
            self.add(g)  # from now on its updater keeps edges on their nodes
            self.play(m.Create(frame))
            self.wait(1.5)
            self.say("Color each node by its degree")
            self.play(
                *self.recolor(self.remaining), m.FadeIn(self.legend()), run_time=1.5
            )
            self.wait(2)
            self.say("In a grid, only boundary nodes have degree < 4")
            self.wait(2)

        if self.chapter("first"):
            self.trace(first, narrate=True)
            self.say("We found the boundary of the grid")
            self.move(first, first.nodes, run_time=2.5)
            self.settle(first)
            self.say("Repeat on the subgraph excluding these nodes")
            self.play(*self.recolor(self.touched(first)), run_time=1)
            self.wait(1.5)

        if second and self.chapter("align"):
            self.align(second)

        if self.chapter("repeat") and rest:
            self.say("Repeat for the remaining rings")
            per_ring = min(1.0, FAST_TOTAL / len(rest))
            for ring in rest:
                self.play(*self.highlight(ring), run_time=per_ring / 3)
                self.move(ring, ring.nodes, run_time=per_ring * 2 / 3, recolor=True)
                self.settle(ring)

        if self.chapter("center"):
            c = center.nodes[0]
            self.say(f"Last remaining node: the center, {c}")
            self.play(m.Indicate(g.vertices[c], color=TRACE, scale_factor=3))
            self.move(center, center.nodes, run_time=1.5)
            self.settle(center)
            self.play(m.Circumscribe(g.vertices[c], color=TRACE, buff=0.15))
            self.wait(4)  # padding at the end

    # ---- chapters with a story --------------------------------------------------

    def trace(self, ring: Ring, narrate: bool):
        """Seed at a corner and walk boundary nodes until the loop closes."""
        g = self.g
        seed = ring.nodes[0]
        if narrate:
            self.say("Start at a corner (degree 2)")
        self.play(
            m.Flash(g.vertices[seed], color=TRACE),
            g.vertices[seed].animate.set_color(TRACE),
        )
        if narrate:
            self.say("Walk to neighbors with degree < 4 until the loop closes")
        steps = [
            m.AnimationGroup(
                self.edge(a, b).animate.set_stroke(color=TRACE, width=self.w_mess * 4),
                g.vertices[b].animate.set_color(TRACE),
            )
            for a, b in itertools.pairwise(ring.nodes + ring.nodes[:1])
        ]
        run_time = min(3, max(1.5, 0.04 * len(steps))) if narrate else 1.5
        self.play(m.LaggedStart(*steps, lag_ratio=0.6), run_time=run_time)
        if narrate:
            self.wait(1)

    def align(self, ring: Ring):
        """Second ring: place it naively, then rotate/flip it until it fits."""
        g, lvl = self.g, ring.level
        self.trace(ring, narrate=False)

        # naive placement: start at another corner and walk the other way round, so the
        # ring needs both a slide and a flip (any corner is a fair naive choice)
        n = len(ring.nodes)
        raw = [ring.nodes[(n // 4 - i) % n] for i in range(n)]
        self.say("Found the first inner ring")
        self.move(ring, raw, run_time=2)
        self.settle(ring)
        wrong = self.misfits(ring)
        self.say("But its edges don't necessarily line up")
        if wrong:
            self.play(
                *[
                    self.edge(*e).animate.set_stroke(color=WRONG, width=self.w_grid)
                    for e in wrong
                ]
            )
        self.wait(1.5)

        # from here on, color each ring-to-outer edge by its length: red unless 1 step
        cross = [
            (u, v)
            for v in ring.nodes
            for u in self.graph[v]
            if u in self.at and u not in ring.nodes
        ]

        def check(_):
            for u, v in cross:
                d = np.linalg.norm(
                    g.vertices[u].get_center() - g.vertices[v].get_center()
                )
                fits = abs(d - self.step) < 0.02 * self.step
                self.edge(u, v).set_stroke(
                    color=m.GREY_B if fits else WRONG, width=self.w_grid
                )

        checker = m.VectorizedPoint()
        checker.add_updater(check)
        self.add(checker)

        # anchor: the corner adjacent to the outer ring's nodes at (l-1, l) and (l, l-1)
        anchor = ring.nodes[0]
        above, left = int(self.grid[lvl - 1, lvl]), int(self.grid[lvl, lvl - 1])
        target = m.Square(side_length=self.step * 0.9, color=m.YELLOW, stroke_width=3)
        target.move_to(self.cell(lvl, lvl))
        self.say("Rotate/flip the ring to align with the previous ring")
        self.play(
            m.Indicate(g.vertices[above], color=m.YELLOW, scale_factor=3),
            m.Indicate(g.vertices[left], color=m.YELLOW, scale_factor=3),
            m.Create(target),
        )
        self.play(
            m.Flash(g.vertices[anchor], color=m.YELLOW),
            g.vertices[anchor].animate.set_color(m.YELLOW).scale(2.5),
        )

        # rotate: slide every node along the ring until the anchor is top-left
        cells = ring.cells

        def along(x: float) -> np.ndarray:
            i, f = int(np.floor(x)) % n, x - np.floor(x)
            return (1 - f) * self.cell(*cells[i]) + f * self.cell(*cells[(i + 1) % n])

        a = raw.index(anchor)
        total = a if a <= n // 2 else a - n
        order = raw[a:] + raw[:a]
        if total:
            self.play(
                *[
                    m.UpdateFromAlphaFunc(
                        g.vertices[v],
                        lambda mob, t, j=j: mob.move_to(along(j - total * t)),
                    )
                    for j, v in enumerate(raw)
                ],
                run_time=min(2, 0.6 + 0.05 * abs(total)),
                rate_func=m.smooth,
            )
        # flip: keep the anchor, reverse the direction (a mirror in the diagonal)
        if order != ring.nodes:
            order = [order[0]] + order[:0:-1]
            self.play(
                *[
                    g.vertices[v].animate.move_to(self.cell(*rc))
                    for v, rc in zip(order, cells)
                ],
                run_time=0.8,
            )
        assert order == ring.nodes
        for v, rc in zip(order, cells):
            self.at[v] = rc
        checker.clear_updaters()
        self.remove(checker)
        self.settle(ring)
        self.play(
            g.vertices[anchor].animate.set_color(PLACED).scale(1 / 2.5),
            m.FadeOut(target),
        )
        self.play(*self.recolor(self.touched(ring)), run_time=1)
        self.wait(1.5)

    # ---- building blocks ----------------------------------------------------------

    def say(self, text: str):
        new = m.Text(text, font_size=26).to_edge(m.UP, buff=0.3)
        self.play(m.Transform(self.caption, new), run_time=0.6)

    def legend(self):
        names = {2: "degree 2 (corner)", 3: "degree 3 (side)", 4: "degree 4 (interior)"}
        rows = [
            m.VGroup(
                m.Dot(radius=0.08, color=DEGREE_COLORS[d]),
                m.Text(names[d], font_size=18),
            ).arrange(m.RIGHT, buff=0.15)
            for d in names
        ]
        return (
            m.VGroup(*rows)
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12)
            .to_corner(m.DL, buff=0.3)
        )

    def edge(self, a: int, b: int):
        return self.g.edges.get((a, b)) or self.g.edges[(b, a)]

    def recolor(self, nodes):
        return [
            self.g.vertices[v].animate.set_color(
                DEGREE_COLORS[min(4, max(2, len(self.remaining[v])))]
            )
            for v in nodes
        ]

    def highlight(self, ring: Ring):
        g = self.g
        loop = (
            itertools.pairwise(ring.nodes + ring.nodes[:1])
            if len(ring.nodes) > 1
            else []
        )
        return [g.vertices[v].animate.set_color(TRACE) for v in ring.nodes] + [
            self.edge(a, b).animate.set_stroke(color=TRACE, width=self.w_mess * 4)
            for a, b in loop
        ]

    def move(
        self, ring: Ring, order: list[int], run_time: float, settle=True, recolor=False
    ):
        """Move the ring's nodes (edges follow) so order[i] lands on ring.cells[i]."""
        anims = [
            self.g.vertices[v].animate.move_to(self.cell(*rc)).set_color(PLACED)
            for v, rc in zip(order, ring.cells)
        ]
        for v, rc in zip(order, ring.cells):
            self.at[v] = rc
        if settle:
            for v in ring.nodes:
                self.remaining.pop(v, None)
            for v, nbrs in self.remaining.items():
                self.remaining[v] = [u for u in nbrs if u in self.remaining]
        if recolor:
            anims += self.recolor(self.touched(ring))
        self.play(*anims, run_time=run_time)

    def settle(self, ring: Ring):
        """Restyle the ring's edges: grid edges between placed nodes, thin tethers
        to the nodes still in the tangle."""
        for v in ring.nodes:
            for u in self.graph[v]:
                if u in self.at:
                    self.edge(u, v).set_stroke(color=m.GREY_B, width=self.w_grid)
                else:
                    self.edge(u, v).set_stroke(color=m.GREY_C, width=self.w_mess)

    def touched(self, ring: Ring):
        return {u for v in ring.nodes for u in self.graph[v] if u in self.remaining}

    def misfits(self, ring: Ring):
        """Edges from the ring to placed nodes that are not one grid step long."""
        bad = []
        for v in ring.nodes:
            for u in self.graph[v]:
                if u in self.at and u not in ring.nodes:
                    (r1, c1), (r2, c2) = self.at[u], self.at[v]
                    if abs(r1 - r2) + abs(c1 - c2) != 1:
                        bad.append((u, v))
        return bad
