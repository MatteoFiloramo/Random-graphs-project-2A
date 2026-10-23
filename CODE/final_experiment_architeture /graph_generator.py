"""Generate simple graphs with sampled power-law degrees and edge swaps.

Degrees are sampled as ``2 + floor(U**(-1/(tau-1)))``. Values above
``N - 1`` are discarded, then an Erdos-Gallai check is used while reducing
the degree sequence from its smallest entries upward. A Havel-Hakimi graph
starts a degree-preserving simple-graph edge-switch chain. Samples and
component summaries can be saved as JSON files. Adjacency is serialized as a
JSON array of neighbor arrays so the SIRS simulator can consume it directly.
The requested 5|E| length is counted in attempted Markov-chain transitions,
with invalid switches treated as self-transitions. When an output directory is
provided, each graph's adjacency, component summary, and visualization SVG are
saved there.
"""

from __future__ import annotations

import csv
import json
import math
import random
from collections import deque
from pathlib import Path
from typing import Iterable, Mapping, Sequence

try:  # Support both direct script execution and package-style imports.
    from .graph_visualizer import graph_to_svg
except ImportError:  # pragma: no cover - exercised by direct script execution
    from graph_visualizer import graph_to_svg

Adjacency = dict[int, set[int]]


def is_graphical(degrees: Sequence[int]) -> bool:
    """Return whether ``degrees`` is a simple-graph degree sequence.

    Uses the Erdos-Gallai inequalities, including nonnegativity and even-sum
    checks. The input is not modified.
    """
    values = [int(d) for d in degrees]
    n = len(values)
    if any(d < 0 or d >= n for d in values) or sum(values) % 2:
        return False
    ordered = sorted(values, reverse=True)
    prefix = [0]
    for d in ordered:
        prefix.append(prefix[-1] + d)
    for k in range(1, n + 1):
        rhs = k * (k - 1)
        rhs += sum(min(d, k) for d in ordered[k:])
        if prefix[k] > rhs:
            return False
    return True


def adjust_degree_sequence(degrees: Sequence[int], n_bound: int) -> list[int]:
    """Discard oversized values and repair the remaining sequence.

    Oversized degrees are removed first. If needed, decrement the smallest
    surviving degree one unit at a time, finishing its descent to 2 before
    moving to the next-smallest original entry. Graphicality is checked after
    every decrement. Entries are never reduced below 2.
    """
    if n_bound < 0:
        raise ValueError("n_bound must be nonnegative")
    values = [int(d) for d in degrees if int(d) <= n_bound]
    if any(d < 0 for d in values):
        raise ValueError("degrees must be nonnegative integers")
    if is_graphical(values):
        return values

    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    for index in order:
        while values[index] > 2:
            values[index] -= 1
            if is_graphical(values):
                return values
    if is_graphical(values):
        return values
    raise ValueError(
        "degree sequence cannot be repaired while keeping every degree at least 2; "
        "at least three retained vertices are required"
    )


def sample_degree_sequence(
    n: int, tau: float, rng: random.Random | None = None
) -> list[int]:
    """Sample and repair a power-law degree list for at most ``n`` vertices.

    The stated inverse-transform law has minimum degree 3 for a continuous
    uniform draw. Samples above ``n - 1`` are removed, as requested.
    """
    if n < 0:
        raise ValueError("n must be nonnegative")
    if not math.isfinite(tau) or tau <= 1:
        raise ValueError("tau must be a finite value greater than 1")
    if n == 0:
        return []
    source = rng or random.Random()
    raw: list[int] = []
    # Compare in log space so very small uniforms cannot overflow exponentiation.
    for _ in range(n):
        u = source.random()
        while u <= 0.0:
            u = source.random()
        log_x = -math.log(u) / (tau - 1)
        if n <= 3 or log_x >= math.log(n - 2):
            continue
        raw.append(2 + math.floor(math.exp(log_x)))
    return adjust_degree_sequence(raw, n - 1)


def havel_hakimi(degrees: Sequence[int]) -> Adjacency:
    """Construct a simple graph realizing a graphical degree sequence."""
    values = [int(d) for d in degrees]
    if not is_graphical(values):
        raise ValueError("degree sequence is not graphical")
    graph: Adjacency = {i: set() for i in range(len(values))}
    remaining = values[:]
    while True:
        vertices = [i for i, d in enumerate(remaining) if d > 0]
        if not vertices:
            break
        vertex = max(vertices, key=lambda i: (remaining[i], -i))
        degree = remaining[vertex]
        remaining[vertex] = 0
        candidates = sorted(
            (i for i in range(len(values)) if i != vertex and remaining[i] > 0),
            key=lambda i: (-remaining[i], i),
        )
        if degree > len(candidates):
            raise RuntimeError("Havel-Hakimi construction failed on a graphical sequence")
        for other in candidates[:degree]:
            graph[vertex].add(other)
            graph[other].add(vertex)
            remaining[other] -= 1
            if remaining[other] < 0:
                raise RuntimeError("Havel-Hakimi produced a negative residual degree")
    return graph


def _edge_list(graph: Mapping[int, Iterable[int]]) -> list[tuple[int, int]]:
    return [(u, v) for u in graph for v in graph[u] if u < v]


def edge_switch_chain(
    graph: Mapping[int, Iterable[int]],
    steps: int | None = None,
    rng: random.Random | None = None,
    *,
    return_stats: bool = False,
) -> Adjacency | tuple[Adjacency, dict[str, int]]:
    """Run ``steps`` proposals of the degree-preserving edge-switch chain.

    Each proposal selects two distinct edges uniformly, then one of the two
    cross-pairings uniformly. Proposals creating loops or duplicate edges are
    rejected as self-transitions and do count toward ``steps``. Thus, if
    ``steps`` is omitted, the function performs 5|E| Markov-chain transitions.
    This matches the degree-distribution-preserving double-edge-switch
    convention used for the 5|E| empirical result in Ray, Pinar, and Seshadhri.

    Set ``return_stats=True`` to also receive proposal, accepted-swap, and
    rejected-proposal counts. Degree sequence and simplicity are preserved.
    """
    current: Adjacency = {int(u): set(map(int, neighbours)) for u, neighbours in graph.items()}
    for u, neighbours in current.items():
        if u in neighbours or any(u not in current.get(v, set()) for v in neighbours):
            raise ValueError("input graph must be undirected and loop-free")
    edges = _edge_list(current)
    m = len(edges)
    if steps is None:
        steps = 5 * m
    if steps < 0:
        raise ValueError("steps must be nonnegative")
    source = rng or random.Random()
    accepted = 0
    for _ in range(steps):
        # With fewer than two edges no switching proposal is possible; these
        # transitions leave the unique current state unchanged.
        if m < 2:
            continue
        i, j = source.sample(range(m), 2)
        a, b = edges[i]
        c, d = edges[j]
        if len({a, b, c, d}) < 4:
            continue
        if source.getrandbits(1):
            new_edges = ((a, d), (c, b))
        else:
            new_edges = ((a, c), (b, d))
        x, y = new_edges[0]
        z, w = new_edges[1]
        if x == y or z == w:
            continue
        if y in current[x] or w in current[z]:
            continue
        current[a].remove(b)
        current[b].remove(a)
        current[c].remove(d)
        current[d].remove(c)
        current[x].add(y)
        current[y].add(x)
        current[z].add(w)
        current[w].add(z)
        edges[i], edges[j] = (min(x, y), max(x, y)), (min(z, w), max(z, w))
        accepted += 1
    stats = {
        "accepted_swaps": accepted,
        "proposal_attempts": steps,
        "rejected_proposals": steps - accepted,
    }
    return (current, stats) if return_stats else current


def connected_components(graph: Mapping[int, Iterable[int]]) -> list[list[int]]:
    """Return connected components, ordered from largest to smallest."""
    unseen = set(graph)
    components: list[list[int]] = []
    while unseen:
        root = min(unseen)
        unseen.remove(root)
        queue = deque([root])
        component = []
        while queue:
            vertex = queue.popleft()
            component.append(vertex)
            for neighbour in graph[vertex]:
                if neighbour in unseen:
                    unseen.remove(neighbour)
                    queue.append(neighbour)
        components.append(sorted(component))
    return sorted(components, key=lambda part: (-len(part), part[0] if part else -1))


def generate_graphs(
    tau: float,
    n: int,
    m: int,
    output_dir: str | Path | None = None,
    seed: int | None = None,
) -> dict:
    """Generate ``m`` successive MCMC samples and optionally save their data.

    The Havel-Hakimi realization is G0. Each returned graph G1,...,GM starts
    from its predecessor and receives exactly ``5 * |E|`` Markov-chain
    proposals, including invalid proposals as self-transitions.
    The result includes the adjusted degrees, all adjacency lists, and
    component sizes in vertices and as fractions of the graph size. If
    ``output_dir`` is given, a visualization SVG is also saved beside each
    graph's adjacency JSON and component summary.
    """
    if n < 0 or m < 0:
        raise ValueError("n and m must be nonnegative")
    rng = random.Random(seed)
    degrees = sample_degree_sequence(n, tau, rng)
    graph = havel_hakimi(degrees)
    edge_count = sum(map(len, graph.values())) // 2
    results = []
    for sample_number in range(1, m + 1):
        graph, chain_stats = edge_switch_chain(
            graph, steps=5 * edge_count, rng=rng, return_stats=True
        )
        components = connected_components(graph)
        results.append(
            {
                "sample": sample_number,
                # JSON array-of-arrays is the canonical adjacency-list format
                # consumed directly by epidemy_simulator.py.
                "adjacency": [sorted(graph[u]) for u in range(len(graph))],
                "component_sizes": [len(component) for component in components],
                "component_relative_sizes": [
                    len(component) / len(graph) if graph else 0.0
                    for component in components
                ],
                **chain_stats,
            }
        )

    result = {
        "tau": tau,
        "requested_n": n,
        "graph_size": len(degrees),
        "sample_count": m,
        "seed": seed,
        "degrees": degrees,
        "edge_count": edge_count,
        "samples": results,
    }
    if output_dir is not None:
        directory = Path(output_dir)
        directory.mkdir(parents=True, exist_ok=True)
        for sample in results:
            index = sample["sample"]
            (directory / f"graph_{index:04d}_adjacency.json").write_text(
                json.dumps(sample["adjacency"], indent=2) + "\n", encoding="utf-8"
            )
            (directory / f"graph_{index:04d}_visualization.svg").write_text(
                graph_to_svg(sample["adjacency"], f"graph_{index:04d}"),
                encoding="utf-8",
            )
            (directory / f"graph_{index:04d}_components.json").write_text(
                json.dumps(
                    {
                        "component_sizes": sample["component_sizes"],
                        "component_relative_sizes": sample["component_relative_sizes"],
                        "accepted_swaps": sample["accepted_swaps"],
                        "proposal_attempts": sample["proposal_attempts"],
                        "rejected_proposals": sample["rejected_proposals"],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
        (directory / "metadata.json").write_text(
            json.dumps({key: value for key, value in result.items() if key != "samples"}, indent=2)
            + "\n",
            encoding="utf-8",
        )
        with (directory / "components.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["sample", "component", "size", "relative_size"])
            for sample in results:
                for component, size in enumerate(sample["component_sizes"], start=1):
                    writer.writerow(
                        [sample["sample"], component, size, sample["component_relative_sizes"][component - 1]]
                    )
    return result


def save_graph_batch(
    batch: Mapping,
    output_dir: str | Path,
    *,
    role: str,
    model_id: str,
    seed: int,
    render_png: bool,
) -> dict:
    """Write one generated graph batch and its metadata to the run folder."""
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    disconnected = []
    for sample in batch["samples"]:
        graph_id = f"graph_{int(sample['sample']):04d}"
        adjacency = sample["adjacency"]
        (directory / f"{graph_id}.json").write_text(
            json.dumps({"graph_id": graph_id, "role": role, "model_id": model_id,
                        "tau": batch["tau"], "adjacency": adjacency}, indent=2) + "\n",
            encoding="utf-8",
        )
        (directory / f"{graph_id}_components.json").write_text(
            json.dumps({key: sample[key] for key in (
                "component_sizes", "component_relative_sizes", "accepted_swaps",
                "proposal_attempts", "rejected_proposals",
            )}, indent=2) + "\n",
            encoding="utf-8",
        )
        if len(sample["component_sizes"]) > 1:
            disconnected.append({"graph_id": graph_id, "component_sizes": sample["component_sizes"]})
        if render_png:
            _save_graph_png(directory / f"{graph_id}.png", adjacency, graph_id)

    summary = {
        "schema_version": 1, "role": role, "model_id": model_id,
        "tau": batch["tau"], "requested_nodes_per_graph": batch["requested_n"],
        "graph_size": batch["graph_size"], "graph_count": batch["sample_count"],
        "edge_count": batch["edge_count"],
        "mean_degree": 2 * batch["edge_count"] / batch["graph_size"] if batch["graph_size"] else 0,
        "degree_sequence": batch["degrees"], "generation_seed": seed,
        "graph_generation_method": "sample/repair degree sequence; Havel-Hakimi; degree-preserving edge-switch chain",
        "chain_proposals_per_graph": 5 * batch["edge_count"],
        "disconnected_graphs": disconnected,
        "disconnected_count": len(disconnected),
        "rendered_png": render_png,
    }
    (directory / "metadata.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    with (directory / "components.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["sample", "component", "size", "relative_size"])
        for sample in batch["samples"]:
            for component, size in enumerate(sample["component_sizes"], start=1):
                writer.writerow([sample["sample"], component, size,
                                 sample["component_relative_sizes"][component - 1]])
    return summary


def _save_graph_png(path: Path, adjacency: Sequence[Sequence[int]], graph_id: str) -> None:
    """Render a graph layout directly to PNG with Matplotlib."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib.collections import LineCollection
    import matplotlib.pyplot as plt

    size = len(adjacency)
    points = [(math.cos(2 * math.pi * vertex / max(size, 1)),
               math.sin(2 * math.pi * vertex / max(size, 1))) for vertex in range(size)]
    figure, axis = plt.subplots(figsize=(8, 8), constrained_layout=True)
    edges = [(points[vertex], points[neighbour])
             for vertex, row in enumerate(adjacency) for neighbour in row if neighbour > vertex]
    axis.add_collection(LineCollection(edges, colors="#cbd3da", linewidths=0.35, zorder=1))
    axis.scatter([x for x, _ in points], [y for _, y in points], s=4, color="#2468b4", zorder=2)
    axis.set(title=f"{graph_id}: {size} vertices", aspect="equal")
    axis.axis("off")
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=140)
    plt.close(figure)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tau", type=float)
    parser.add_argument("n", type=int)
    parser.add_argument("m", type=int)
    parser.add_argument("--output-dir", default="graphs")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    summary = generate_graphs(args.tau, args.n, args.m, args.output_dir, args.seed)
    print(json.dumps({key: value for key, value in summary.items() if key != "samples"}, indent=2))
