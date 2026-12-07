"""
A small diagram builder for the figures of the vocabulary and data-model pages.

A figure is a list of nodes and edges. Nodes are boxes (classes, OWL terms,
files), ovals (instances) or class cards (a header and one row per property).
An edge runs from a point on the side of one node to a point on the side of
another, straight or with one bend; its label is a chip, amber, centred on the
middle of the arrow and never beside it.

Everything is positioned by the caller and measured here, so ``problems()`` can
say what a reader would see at once: two things on top of each other, a chip on
another arrow, something outside the picture. The figures are tested with it.

The SVG uses literal colours and has its own white ground, so that the file
downloaded from the page, the figure on the page in light or dark mode, and the
PNG that the browser draws from it are the same picture. Colours follow the
house scheme: dark orange classes, white OWL terms, dark purple terms of our
own, dark green real objects, grey instances, amber property chips.

Nothing here reads the clock; two runs give the same bytes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from html import escape

FONT = "Roboto, Arial, Helvetica, sans-serif"
MONO = "Roboto Mono, Consolas, Menlo, monospace"
INK = "#475569"
MONO_WIDTH = 7.3  # width of one character of 12 px monospace text, rounded up
CHAR = 7.4  # width of one character of 13 px text, rounded up
ROW = 18  # height of one row of a card
HEAD = 40  # height of the header of a card

#: kind -> (fill, text, stroke)
KINDS = {
    "class": ("#9a3412", "#ffffff", "#000000"),
    "owl": ("#ffffff", "#000000", "#000000"),
    "term": ("#4c1d95", "#ffffff", "#000000"),
    "real": ("#166534", "#ffffff", "#000000"),
    "thing": ("#e2e8f0", "#000000", "#000000"),
    "literal": ("#ffffff", "#000000", "#64748b"),
}


def num(value: float) -> str:
    """A coordinate with at most one decimal, without a trailing zero."""
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def text_width(text: str, size: float = 13) -> float:
    return CHAR * size / 13 * len(text)


@dataclass
class Node:
    id: str
    x: float
    y: float
    w: float
    h: float
    text: str
    kind: str
    sub: tuple[str, ...] = ()
    rows: tuple[tuple[str, str], ...] = ()
    shape: str = "box"

    def anchor(self, side: str, at: float = 0.5) -> tuple[float, float]:
        if side == "t":
            return self.x + self.w * at, self.y
        if side == "b":
            return self.x + self.w * at, self.y + self.h
        if side == "l":
            return self.x, self.y + self.h * at
        return self.x + self.w, self.y + self.h * at

    def rect(self) -> tuple[float, float, float, float]:
        return self.x, self.y, self.x + self.w, self.y + self.h


@dataclass
class Edge:
    a: str
    b: str
    label: str
    points: list[tuple[float, float]]
    dashed: bool = False
    chip: tuple[float, float, float, float] | None = field(default=None)

    def length(self) -> float:
        return sum(
            abs(q[0] - p[0]) + abs(q[1] - p[1]) if p[0] == q[0] or p[1] == q[1] else ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** 0.5
            for p, q in zip(self.points, self.points[1:])
        )


def _middle(points: list[tuple[float, float]]) -> tuple[float, float]:
    """The point halfway along a polyline."""
    def span(p, q):
        return abs(q[0] - p[0]) + abs(q[1] - p[1]) if p[0] == q[0] or p[1] == q[1] else ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** 0.5

    half = sum(span(p, q) for p, q in zip(points, points[1:])) / 2
    for p, q in zip(points, points[1:]):
        d = span(p, q)
        if half <= d:
            t = half / d if d else 0
            return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        half -= d
    return points[-1]


class Diagram:
    def __init__(self, width: float, height: float, title: str, description: str):
        self.width, self.height = width, height
        self.title, self.description = title, description
        self.nodes: dict[str, Node] = {}
        self.edges: list[Edge] = []

    # -- building -----------------------------------------------------------
    def node(
        self, id: str, x: float, y: float, text: str, kind: str, *, w: float | None = None, h: float | None = None,
        sub: tuple[str, ...] = (), rows: tuple[tuple[str, str], ...] = (), shape: str = "box",
    ) -> Node:
        widest = max([text_width(text) * 1.08 + 32, *[text_width(s, 11) + 32 for s in sub]])
        if rows:
            widest = max(widest, *[MONO_WIDTH * len(a) + text_width(b, 12) + 56 for a, b in rows])
        width = w if w is not None else max(100, math.ceil(widest / 10) * 10)
        if h is None:
            h = HEAD + ROW * len(rows) + (10 if rows else 0) if rows else (44 if not sub else 32 + 16 * len(sub))
        node = Node(id, x, y, width, h, text, kind, tuple(sub), tuple(rows), shape)
        self.nodes[id] = node
        return node

    def edge(
        self, a: str, b: str, label: str = "", *, a_at: tuple[str, float] = ("r", 0.5), b_at: tuple[str, float] = ("l", 0.5),
        route: str = "straight", bend: float | None = None, dashed: bool = False,
    ) -> Edge:
        p = self.nodes[a].anchor(*a_at)
        q = self.nodes[b].anchor(*b_at)
        points = [p, q]
        if route == "vhv" and p[0] != q[0]:
            y = bend if bend is not None else (p[1] + q[1]) / 2
            points = [p, (p[0], y), (q[0], y), q]
        elif route == "hvh" and p[1] != q[1]:
            x = bend if bend is not None else (p[0] + q[0]) / 2
            points = [p, (x, p[1]), (x, q[1]), q]
        edge = Edge(a, b, label, points, dashed)
        if label:
            cx, cy = _middle(points)
            w = text_width(label) + 18
            edge.chip = (cx - w / 2, cy - 11, cx + w / 2, cy + 11)
        self.edges.append(edge)
        return edge

    # -- checking -----------------------------------------------------------
    def problems(self) -> list[str]:
        """What would look wrong: overlaps, chips on foreign arrows, things outside the picture."""
        found: list[str] = []
        things: list[tuple[str, tuple[float, float, float, float]]] = [(f"node {n.id}", n.rect()) for n in self.nodes.values()]
        things += [(f"chip {e.label}", e.chip) for e in self.edges if e.chip]
        for name, (x0, y0, x1, y1) in things:
            if x0 < 0 or y0 < 0 or x1 > self.width or y1 > self.height:
                found.append(f"{name} leaves the picture")
        for i, (n1, r1) in enumerate(things):
            for n2, r2 in things[i + 1:]:
                if r1[0] < r2[2] and r2[0] < r1[2] and r1[1] < r2[3] and r2[1] < r1[3]:
                    found.append(f"{n1} overlaps {n2}")
        for edge in self.edges:
            for other_name, rect in things:
                # an arrow may touch its own two nodes and its own chip
                if other_name in (f"node {edge.a}", f"node {edge.b}") or (edge.chip and rect == edge.chip):
                    continue
                if _crosses(edge.points, rect):
                    found.append(f"arrow {edge.a}->{edge.b} runs through {other_name}")
        return found

    # -- drawing ------------------------------------------------------------
    def svg(self) -> str:
        w, h = num(self.width), num(self.height)
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="t d" font-family="{FONT}" font-size="13">',
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.description)}</desc>',
            f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
            f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker></defs>',
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
        ]
        for edge in self.edges:
            d = "M" + " L".join(f"{num(x)} {num(y)}" for x, y in edge.points)
            dash = ' stroke-dasharray="6 4"' if edge.dashed else ""
            out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2"{dash} marker-end="url(#arrow)"/>')
        for node in self.nodes.values():
            out.append(self._draw(node))
        for edge in self.edges:  # chips last, so that nothing covers a label
            if edge.chip:
                x0, y0, x1, y1 = edge.chip
                out.append(
                    f'<rect x="{num(x0)}" y="{num(y0)}" width="{num(x1 - x0)}" height="22" rx="5" fill="#fbbf24" '
                    f'stroke="#92400e" stroke-width="1"/>'
                    f'<text x="{num((x0 + x1) / 2)}" y="{num(y0 + 15)}" text-anchor="middle" fill="#000000">{escape(edge.label)}</text>'
                )
        out.append("</svg>")
        return "\n".join(out) + "\n"

    @staticmethod
    def _draw(n: Node) -> str:
        fill, ink, stroke = KINDS[n.kind]
        cx = n.x + n.w / 2
        if n.rows:
            body = (
                f'<rect x="{num(n.x)}" y="{num(n.y)}" width="{num(n.w)}" height="{num(n.h)}" rx="8" fill="#ffffff" '
                f'stroke="{stroke}" stroke-width="1.2"/>'
                f'<path d="M{num(n.x)} {num(n.y + HEAD)} V{num(n.y + 8)} a8 8 0 0 1 8 -8 H{num(n.x + n.w - 8)} a8 8 0 0 1 8 8 '
                f'V{num(n.y + HEAD)} z" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
                f'<text x="{num(cx)}" y="{num(n.y + 25)}" text-anchor="middle" fill="{ink}" font-weight="500">{escape(n.text)}</text>'
            )
            for i, (left, right) in enumerate(n.rows):
                y = n.y + HEAD + 17 + ROW * i
                body += (
                    f'<text x="{num(n.x + 14)}" y="{num(y)}" font-size="12" font-family="{MONO}" fill="#000000">{escape(left)}</text>'
                    f'<text x="{num(n.x + n.w - 14)}" y="{num(y)}" font-size="12" text-anchor="end" fill="#475569">{escape(right)}</text>'
                )
            return body
        if n.shape == "oval":
            shape = (
                f'<ellipse cx="{num(cx)}" cy="{num(n.y + n.h / 2)}" rx="{num(n.w / 2)}" ry="{num(n.h / 2)}" fill="{fill}" '
                f'stroke="{stroke}" stroke-width="1.2"/>'
            )
        else:
            radius = 3 if n.kind == "literal" else 8
            shape = (
                f'<rect x="{num(n.x)}" y="{num(n.y)}" width="{num(n.w)}" height="{num(n.h)}" rx="{radius}" fill="{fill}" '
                f'stroke="{stroke}" stroke-width="1.2"/>'
            )
        lines = 1 + len(n.sub)
        top = n.y + n.h / 2 - (lines - 1) * 8 + 5 - (3 if n.sub else 0)
        label = f'<text x="{num(cx)}" y="{num(top)}" text-anchor="middle" fill="{ink}" font-weight="500">{escape(n.text)}</text>'
        for i, line in enumerate(n.sub):
            label += (
                f'<text x="{num(cx)}" y="{num(top + 17 + 16 * i)}" text-anchor="middle" font-size="11" fill="{ink}" '
                f'fill-opacity=".85">{escape(line)}</text>'
            )
        return shape + label


def _crosses(points: list[tuple[float, float]], rect: tuple[float, float, float, float], pad: float = 2) -> bool:
    """Whether a polyline passes through a rectangle (sampled every two pixels, ends excluded)."""
    x0, y0, x1, y1 = rect
    for p, q in zip(points, points[1:]):
        length = max(abs(q[0] - p[0]), abs(q[1] - p[1]))
        steps = max(int(length // 2), 1)
        for i in range(1, steps):
            t = i / steps
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            if x0 + pad < x < x1 - pad and y0 + pad < y < y1 - pad:
                return True
    return False
