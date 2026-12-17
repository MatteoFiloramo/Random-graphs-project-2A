"""Create comparable SVG visualizations of sparse adjacency-list graphs.

Vertices are placed on a circle in decreasing-degree order, with vertex ID as
the tie-breaker. This keeps every vertex in the same position across samples
that share a degree sequence, making edge rewiring easier to compare. Nodes
are colored and sized by degree; edges are drawn faintly to limit clutter.

Running ``python CODE/graph_visualizer.py`` reads all
``graph_*_adjacency.json`` files from ``CODE/test_1_tau2_5/`` and writes one
SVG per graph to its ``test_1_graph_representation/`` subfolder.
"""

from __future__ import annotations

import argparse
import html
import json
import math
from collections import deque
from pathlib import Path
from typing import Iterable, Sequence


CODE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT_DIR = CODE_DIR / "test_1_tau2_5"


def _checked_rows(graph: Sequence[Iterable[int]]) -> list[tuple[int, ...]]:
    """Return integer adjacency rows after checking an undirected simple graph."""
    rows = [tuple(map(int, row)) for row in graph]
    neighbours = [set(row) for row in rows]
    for vertex, row in enumerate(neighbours):
        if vertex in row:
            raise ValueError("graph must not contain self-loops")
        if len(row) != len(rows[vertex]):
            raise ValueError("neighbor rows must not contain duplicates")
        for other in row:
            if not 0 <= other < len(rows):
                raise ValueError(f"neighbor {other} is not a graph vertex")
            if vertex not in neighbours[other]:
                raise ValueError("graph adjacency must be undirected and symmetric")
    return rows


def _component_sizes(rows: Sequence[Sequence[int]]) -> list[int]:
    unseen = set(range(len(rows)))
    sizes = []
    while unseen:
        root = min(unseen)
        unseen.remove(root)
        queue = deque([root])
        size = 0
        while queue:
            vertex = queue.popleft()
            size += 1
            for other in rows[vertex]:
                if other in unseen:
                    unseen.remove(other)
                    queue.append(other)
        sizes.append(size)
    return sorted(sizes, reverse=True)


def _degree_color(degree: int, max_degree: int) -> str:
    """Interpolate from blue for low-degree vertices to red for hubs."""
    scale = math.sqrt(degree / max_degree) if max_degree else 0.0
    start = (191, 219, 254)
    end = (185, 28, 28)
    rgb = tuple(round(a + scale * (b - a)) for a, b in zip(start, end))
    return "#" + "".join(f"{channel:02x}" for channel in rgb)


def graph_to_svg(
    graph: Sequence[Iterable[int]],
    graph_name: str = "graph",
    *,
    width: int = 1100,
    height: int = 1100,
) -> str:
    """Render one adjacency list as a self-contained, degree-colored SVG."""
    rows = _checked_rows(graph)
    n = len(rows)
    degrees = [len(row) for row in rows]
    edge_count = sum(degrees) // 2
    components = _component_sizes(rows)
    max_degree = max(degrees, default=0)
    cx, cy = width / 2, height / 2 + 15
    radius = min(width, height) * 0.405

    # Sorting by degree and then ID is stable for all samples with the same
    # degree sequence, so each vertex occupies the same circular position.
    order = sorted(range(n), key=lambda vertex: (-degrees[vertex], vertex))
    positions = {}
    for rank, vertex in enumerate(order):
        angle = -math.pi / 2 + 2 * math.pi * rank / max(n, 1)
        positions[vertex] = (
            cx + radius * math.cos(angle),
            cy + radius * math.sin(angle),
        )

    escaped_name = html.escape(graph_name)
    largest_component = components[0] if components else 0
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{cx:.1f}" y="32" text-anchor="middle" font-family="sans-serif" font-size="22" font-weight="bold" fill="#111827">{escaped_name}</text>',
        f'<text x="{cx:.1f}" y="57" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#374151">N={n} · E={edge_count} · components={len(components)} · largest={largest_component} · max degree={max_degree}</text>',
    ]

    for vertex, row in enumerate(rows):
        x1, y1 = positions[vertex]
        for other in row:
            if vertex < other:
                x2, y2 = positions[other]
                elements.append(
                    f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#64748b" stroke-opacity="0.18" stroke-width="0.8"/>'
                )

    for vertex in order:
        x, y = positions[vertex]
        degree = degrees[vertex]
        node_radius = 2.0 + 2.1 * math.sqrt(degree / max_degree) if max_degree else 2.0
        elements.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{node_radius:.2f}" fill="{_degree_color(degree, max_degree)}" stroke="#ffffff" stroke-width="0.45"><title>Vertex {vertex}; degree {degree}</title></circle>'
        )

    legend_x, legend_y = 70, height - 45
    elements.extend(
        [
            f'<circle cx="{legend_x}" cy="{legend_y}" r="5" fill="{_degree_color(0, max_degree)}"/>',
            f'<text x="{legend_x + 13}" y="{legend_y + 5}" font-family="sans-serif" font-size="13" fill="#374151">lower degree</text>',
            f'<circle cx="{legend_x + 135}" cy="{legend_y}" r="7" fill="{_degree_color(max_degree, max_degree)}"/>',
            f'<text x="{legend_x + 149}" y="{legend_y + 5}" font-family="sans-serif" font-size="13" fill="#374151">higher degree / hubs</text>',
            '<text x="1030" y="1050" text-anchor="end" font-family="sans-serif" font-size="12" fill="#6b7280">Vertices ordered by degree, then ID</text>',
            '</svg>',
        ]
    )
    return "\n".join(elements)


def save_graph_svg(
    graph: Sequence[Iterable[int]],
    path: str | Path,
    graph_name: str = "graph",
) -> Path:
    """Render ``graph`` and save the SVG at ``path``."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(graph_to_svg(graph, graph_name), encoding="utf-8")
    return destination


def visualize_batch(input_dir: Path, output_dir: Path) -> list[Path]:
    """Create an SVG for every adjacency JSON in ``input_dir``."""
    graph_files = sorted(input_dir.glob("graph_*_adjacency.json"))
    if not graph_files:
        raise FileNotFoundError(f"no graph_*_adjacency.json files found in {input_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for graph_file in graph_files:
        graph = json.loads(graph_file.read_text(encoding="utf-8"))
        graph_name = graph_file.stem.removesuffix("_adjacency")
        svg_path = output_dir / f"{graph_name}_representation.svg"
        save_graph_svg(graph, svg_path, graph_name)
        outputs.append(svg_path)
        print(f"{graph_file.name} -> {svg_path}")
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="defaults to INPUT_DIR/test_1_graph_representation",
    )
    args = parser.parse_args()
    output_dir = args.output_dir or args.input_dir / "test_1_graph_representation"
    visualize_batch(args.input_dir, output_dir)


if __name__ == "__main__":
    main()
