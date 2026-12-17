"""Generate configuration-model multigraphs, then erase loops and parallel edges.

The degree sequence uses the same sampling and repair routine as
``graph_generator.py``. Conditional on that sequence, a uniform random
perfect matching of its stubs produces a configuration-model multigraph.
Self-loops are removed and each group of parallel non-loop edges is reduced
to one edge. The output adjacency lists are therefore simple graphs, while
per-sample files record how many initial edges were erased.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path
from typing import Sequence

try:  # Support both direct script execution and package-style imports.
    from .graph_generator import connected_components, sample_degree_sequence
    from .graph_visualizer import graph_to_svg
except ImportError:  # pragma: no cover - direct script execution
    from graph_generator import connected_components, sample_degree_sequence
    from graph_visualizer import graph_to_svg


def _erase_multigraph_edges(
    vertex_count: int,
    paired_stubs: Sequence[tuple[int, int]],
) -> tuple[dict[int, set[int]], dict[str, int | float]]:
    """Erase loops and collapse parallel edges, returning simple adjacency and counts.

    ``multiedges_erased`` counts excess copies (multiplicity minus one) for
    each unordered non-loop vertex pair. Loop edges are counted separately.
    Both fractions use the number of edges in the original stub matching.
    """
    multiplicities: Counter[tuple[int, int]] = Counter()
    self_loops_erased = 0
    for u, v in paired_stubs:
        if u == v:
            self_loops_erased += 1
        else:
            multiplicities[(min(u, v), max(u, v))] += 1

    graph = {vertex: set() for vertex in range(vertex_count)}
    multiedges_erased = 0
    for (u, v), multiplicity in multiplicities.items():
        graph[u].add(v)
        graph[v].add(u)
        multiedges_erased += multiplicity - 1

    initial_edge_count = len(paired_stubs)
    total_edges_erased = self_loops_erased + multiedges_erased
    denominator = initial_edge_count or 1
    stats: dict[str, int | float] = {
        "initial_edge_count": initial_edge_count,
        "self_loops_erased": self_loops_erased,
        "multiedges_erased": multiedges_erased,
        "total_edges_erased": total_edges_erased,
        "final_edge_count": sum(map(len, graph.values())) // 2,
        "self_loops_erased_fraction_initial_edges": self_loops_erased / denominator,
        "multiedges_erased_fraction_initial_edges": multiedges_erased / denominator,
        "total_erased_fraction_initial_edges": total_edges_erased / denominator,
    }
    return graph, stats


def _sample_configuration_model_graph(
    degrees: Sequence[int], rng: random.Random
) -> tuple[dict[int, set[int]], dict[str, int | float]]:
    """Pair all degree stubs uniformly, then erase loops and parallel edges."""
    stubs = [vertex for vertex, degree in enumerate(degrees) for _ in range(int(degree))]
    if len(stubs) % 2:
        raise ValueError("configuration-model stub count must be even")
    rng.shuffle(stubs)
    pairs = [(stubs[index], stubs[index + 1]) for index in range(0, len(stubs), 2)]
    return _erase_multigraph_edges(len(degrees), pairs)


def generate_graphs(
    tau: float,
    n: int,
    m: int,
    output_dir: str | Path | None = None,
    seed: int | None = None,
) -> dict:
    """Generate ``m`` uniform stub-matchings and optionally save graph data.

    The input signature, graph files, component summaries, visualization,
    metadata, and component CSV follow ``graph_generator.generate_graphs``.
    The degree sequence is sampled once and shared across the ``m`` graphs,
    as in that generator. Additional erasure counts and edge fractions are
    provided for every graph and in ``erasure_summary.csv``.
    """
    if n < 0 or m < 0:
        raise ValueError("n and m must be nonnegative")
    rng = random.Random(seed)
    degrees = sample_degree_sequence(n, tau, rng)
    edge_count = sum(degrees) // 2
    results = []
    for sample_number in range(1, m + 1):
        graph, erasure_stats = _sample_configuration_model_graph(degrees, rng)
        components = connected_components(graph)
        results.append(
            {
                "sample": sample_number,
                "adjacency": [sorted(graph[vertex]) for vertex in range(len(graph))],
                "component_sizes": [len(component) for component in components],
                "component_relative_sizes": [
                    len(component) / len(graph) if graph else 0.0 for component in components
                ],
                **erasure_stats,
            }
        )

    result = {
        "tau": tau,
        "requested_n": n,
        "graph_size": len(degrees),
        "sample_count": m,
        "seed": seed,
        "degree_sampling_method": "same sampled and graphicality-repaired sequence as graph_generator.py",
        "multigraph_sampling_method": "uniform random perfect matching of labeled stubs",
        "erasure_rule": (
            "remove every self-loop; for each unordered non-loop vertex pair, retain one edge "
            "and count multiplicity minus one as multiedges erased"
        ),
        "degrees": degrees,
        "edge_count": edge_count,
        "stub_count": 2 * edge_count,
        "initial_edge_count_per_graph": edge_count,
        "samples": results,
    }
    result["sample_erasure_stats"] = [
        {
            key: sample[key]
            for key in (
                "sample", "initial_edge_count", "self_loops_erased", "multiedges_erased",
                "total_edges_erased", "final_edge_count",
                "self_loops_erased_fraction_initial_edges",
                "multiedges_erased_fraction_initial_edges", "total_erased_fraction_initial_edges",
            )
        }
        for sample in results
    ]
    if output_dir is not None:
        directory = Path(output_dir)
        directory.mkdir(parents=True, exist_ok=True)
        for sample in results:
            index = sample["sample"]
            (directory / f"graph_{index:04d}_adjacency.json").write_text(
                json.dumps(sample["adjacency"], indent=2) + "\n", encoding="utf-8"
            )
            (directory / f"graph_{index:04d}_visualization.svg").write_text(
                graph_to_svg(sample["adjacency"], f"graph_{index:04d}"), encoding="utf-8"
            )
            graph_summary = {
                key: sample[key]
                for key in (
                    "component_sizes",
                    "component_relative_sizes",
                    "initial_edge_count",
                    "self_loops_erased",
                    "multiedges_erased",
                    "total_edges_erased",
                    "final_edge_count",
                    "self_loops_erased_fraction_initial_edges",
                    "multiedges_erased_fraction_initial_edges",
                    "total_erased_fraction_initial_edges",
                )
            }
            (directory / f"graph_{index:04d}_components.json").write_text(
                json.dumps(graph_summary, indent=2) + "\n", encoding="utf-8"
            )

        metadata = {key: value for key, value in result.items() if key != "samples"}
        (directory / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

        with (directory / "components.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(
                ["sample", "component", "size", "relative_size", "initial_edge_count",
                 "self_loops_erased", "multiedges_erased", "total_edges_erased",
                 "final_edge_count", "self_loops_erased_fraction_initial_edges",
                 "multiedges_erased_fraction_initial_edges", "total_erased_fraction_initial_edges"]
            )
            for sample in results:
                for component, size in enumerate(sample["component_sizes"], start=1):
                    writer.writerow(
                        [sample["sample"], component, size,
                         sample["component_relative_sizes"][component - 1],
                         *[sample[key] for key in (
                             "initial_edge_count", "self_loops_erased", "multiedges_erased",
                             "total_edges_erased", "final_edge_count",
                             "self_loops_erased_fraction_initial_edges",
                             "multiedges_erased_fraction_initial_edges",
                             "total_erased_fraction_initial_edges")]]
                    )

        with (directory / "erasure_summary.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            columns = (
                "sample", "initial_edge_count", "self_loops_erased", "multiedges_erased",
                "total_edges_erased", "final_edge_count",
                "self_loops_erased_fraction_initial_edges",
                "multiedges_erased_fraction_initial_edges", "total_erased_fraction_initial_edges",
            )
            writer.writerow(columns)
            for sample in results:
                writer.writerow([sample.get("sample", ""), *[sample[key] for key in columns[1:]]])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tau", type=float)
    parser.add_argument("n", type=int)
    parser.add_argument("m", type=int)
    parser.add_argument("--output-dir", default="graphs")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    summary = generate_graphs(args.tau, args.n, args.m, args.output_dir, args.seed)
    print(json.dumps({key: value for key, value in summary.items() if key != "samples"}, indent=2))
