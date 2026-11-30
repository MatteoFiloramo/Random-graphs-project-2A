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
saved there. Batch metadata include switch acceptance and consecutive-sample
edge-overlap diagnostics.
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


def _edge_set_from_adjacency(adjacency: Sequence[Sequence[int]]) -> set[tuple[int, int]]:
    """Return each undirected edge once from array-of-neighbours adjacency."""
    return {
        (u, int(v))
        for u, neighbours in enumerate(adjacency)
        for v in neighbours
        if u < int(v)
    }


def _sample_lag1_autocorrelation(values: Sequence[float]) -> float | None:
    """Compute the sample lag-one ACF, normalized by the full-series variance."""
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    denominator = sum((value - mean) ** 2 for value in values)
    if denominator == 0.0:
        return None
    numerator = sum(
        (values[index] - mean) * (values[index + 1] - mean)
        for index in range(len(values) - 1)
    )
    return numerator / denominator


def _sampling_diagnostics(samples: Sequence[dict], edge_count: int) -> dict:
    """Attach per-sample switch and overlap diagnostics and summarize the batch."""
    overlaps: list[float] = []
    previous_edges: set[tuple[int, int]] | None = None
    for sample in samples:
        attempts = int(sample["proposal_attempts"])
        accepted = int(sample["accepted_swaps"])
        sample["switch_acceptance_rate"] = accepted / attempts if attempts else None
        current_edges = _edge_set_from_adjacency(sample["adjacency"])
        if previous_edges is None:
            sample["shared_edge_count_with_previous_saved_graph"] = None
            sample["shared_edge_fraction_with_previous_saved_graph"] = None
        else:
            shared = len(previous_edges & current_edges)
            fraction = shared / edge_count if edge_count else None
            sample["shared_edge_count_with_previous_saved_graph"] = shared
            sample["shared_edge_fraction_with_previous_saved_graph"] = fraction
            if fraction is not None:
                overlaps.append(fraction)
        previous_edges = current_edges

    attempts = sum(int(sample["proposal_attempts"]) for sample in samples)
    accepted = sum(int(sample["accepted_swaps"]) for sample in samples)
    rejected = attempts - accepted
    return {
        "sample_count": len(samples),
        "proposal_attempts": attempts,
        "accepted_swaps": accepted,
        "rejected_proposals": rejected,
        "switch_acceptance_rate": accepted / attempts if attempts else None,
        "consecutive_saved_graph_pairs": len(overlaps),
        "mean_fraction_shared_edges_between_consecutive_saved_graphs": (
            sum(overlaps) / len(overlaps) if overlaps else None
        ),
        "lag1_autocorrelation_of_shared_edge_fraction": _sample_lag1_autocorrelation(overlaps),
        "lag1_autocorrelation_sample_size": len(overlaps),
        "edge_overlap_definition": (
            "For each adjacent saved pair, shared undirected edges divided by the fixed edge count; "
            "the mean is over adjacent pairs and the lag-one ACF is computed on that overlap series, "
            "centered by its full-series mean and normalized by its full-series sum of squared deviations."
        ),
    }


def _sampling_procedure(edge_count: int) -> dict:
    proposals = 5 * edge_count
    return {
        "initial_realization": "Havel-Hakimi",
        "initialization_graph_saved_as_graph_0000": False,
        "proposals_before_graph_0001": proposals,
        "additional_burn_in_proposals": 0,
        "proposals_between_saved_graphs": proposals,
        "edge_selection_rule": (
            "Select two distinct undirected edges uniformly without replacement."
        ),
        "cross_pairing_rule": "Select one of the two cross-pairings with probability 1/2.",
        "invalid_proposal_rule": (
            "Proposals with shared endpoints, self-loops, or duplicate edges are rejected "
            "as self-transitions and remain included in the proposal count."
        ),
        "degree_sequence_preserved": True,
    }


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

    sampling_diagnostics = _sampling_diagnostics(results, edge_count)
    sampling_procedure = _sampling_procedure(edge_count)
    result = {
        "tau": tau,
        "requested_n": n,
        "graph_size": len(degrees),
        "sample_count": m,
        "seed": seed,
        "degrees": degrees,
        "edge_count": edge_count,
        "sampling_procedure": sampling_procedure,
        "sampling_diagnostics": sampling_diagnostics,
        "connectivity_summary": {
            "connected_graph_count": sum(
                len(sample["component_sizes"]) == 1 for sample in results
            ),
            "disconnected_graph_count": sum(
                len(sample["component_sizes"]) > 1 for sample in results
            ),
            "disconnected_graph_ids": [
                f"graph_{int(sample['sample']):04d}"
                for sample in results
                if len(sample["component_sizes"]) > 1
            ],
        },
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
                        "switch_acceptance_rate": sample["switch_acceptance_rate"],
                        "shared_edge_count_with_previous_saved_graph": sample[
                            "shared_edge_count_with_previous_saved_graph"
                        ],
                        "shared_edge_fraction_with_previous_saved_graph": sample[
                            "shared_edge_fraction_with_previous_saved_graph"
                        ],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
        metadata = {key: value for key, value in result.items() if key != "samples"}
        (directory / "metadata.json").write_text(
            json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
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
    sampling_diagnostics = batch.get("sampling_diagnostics")
    if sampling_diagnostics is None:
        sampling_diagnostics = _sampling_diagnostics(
            batch["samples"], int(batch["edge_count"])
        )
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
            "proposal_attempts", "rejected_proposals", "switch_acceptance_rate",
            "shared_edge_count_with_previous_saved_graph",
            "shared_edge_fraction_with_previous_saved_graph",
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
        "sampling_procedure": _sampling_procedure(int(batch["edge_count"])),
        "sampling_diagnostics": sampling_diagnostics,
        "disconnected_graphs": disconnected,
        "disconnected_count": len(disconnected),
        "connected_count": len(batch["samples"]) - len(disconnected),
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


def diagnose_saved_graph_ensembles(
    data_root: str | Path,
    *,
    output_path: str | Path | None = None,
    min_lag: int = 20,
) -> dict:
    """Measure overlap decay and degree-assortativity dependence in saved ensembles.

    Reads ``experiment_material_N=.../generated_graphs/{pivot,other}/graph_####.json``
    files. This is a read-only post-processing diagnostic; it does not generate
    graphs or modify the edge-switch chain.
    """
    import statistics
    import re
    import networkx as nx

    if min_lag < 1:
        raise ValueError("min_lag must be at least 1")
    root = Path(data_root)
    ensembles = []
    if (root / "pivot").is_dir() and (root / "other").is_dir():
        batch_dirs = [(root, None)]
    else:
        batch_dirs = []
        for candidate in sorted(root.glob("experiment_material_*_N=*/generated_graphs")):
            match = re.search(r"N=(\d+)$", candidate.parent.name)
            if match:
                batch_dirs.append((candidate, int(match.group(1))))
    for batch_dir, configured_n in batch_dirs:
        for role in ("pivot", "other"):
            role_dir = batch_dir / role
            paths = sorted(role_dir.glob("graph_*.json"),
                           key=lambda path: int(re.search(r"graph_(\d+)\.json$", path.name).group(1))
                           if re.search(r"graph_(\d+)\.json$", path.name) else -1)
            paths = [path for path in paths if re.fullmatch(r"graph_\d+\.json", path.name)]
            if not paths:
                raise FileNotFoundError(f"no saved graph JSON files in {role_dir}")

            edge_sets, assortativities, node_count = [], [], None
            for path in paths:
                record = json.loads(path.read_text(encoding="utf-8"))
                adjacency = record.get("adjacency", record)
                graph = nx.Graph()
                graph.add_nodes_from(range(len(adjacency)))
                graph.add_edges_from((u, int(v)) for u, row in enumerate(adjacency) for v in row if u < int(v))
                if node_count is None:
                    node_count = graph.number_of_nodes()
                elif node_count != graph.number_of_nodes():
                    raise ValueError(f"node count varies within {role_dir}")
                edges = {tuple(sorted((int(u), int(v)))) for u, v in graph.edges()}
                edge_sets.append(edges)
                value = nx.degree_assortativity_coefficient(graph)
                assortativities.append(float(value) if math.isfinite(value) else None)

            edge_count = len(edge_sets[0])
            if edge_count == 0 or any(len(edges) != edge_count for edges in edge_sets):
                raise ValueError(f"edge count is zero or not constant within {role_dir}")
            m = len(edge_sets)
            n = node_count if configured_n is None else configured_n
            overlap_by_lag = {}
            for lag in (1, 2, 5, 10, 20):
                values = [len(edge_sets[t] & edge_sets[t + lag]) / edge_count
                          for t in range(m - lag)] if m > lag else []
                overlap_by_lag[str(lag)] = {
                    "pair_count": len(values),
                    "mean": statistics.mean(values) if values else None,
                    "sd": statistics.stdev(values) if len(values) > 1 else (0.0 if values else None),
                }
            adjacent = [len(edge_sets[t] & edge_sets[t + 1]) / edge_count for t in range(m - 1)]
            far = [len(edge_sets[t] & edge_sets[s]) / edge_count
                   for t in range(m) for s in range(t + min_lag, m)]
            valid_r = [value for value in assortativities if value is not None]
            rho = None
            if len(assortativities) > 2 and all(value is not None for value in assortativities):
                left, right = assortativities[:-1], assortativities[1:]
                if statistics.pstdev(left) > 0 and statistics.pstdev(right) > 0:
                    rho = sum((a - statistics.mean(left)) * (b - statistics.mean(right))
                              for a, b in zip(left, right)) / math.sqrt(
                                  sum((a - statistics.mean(left)) ** 2 for a in left)
                                  * sum((b - statistics.mean(right)) ** 2 for b in right))
            ensembles.append({
                "N": n, "role": role, "edge_count": edge_count, "graph_count": m,
                "graph_ids": [path.stem for path in paths], "min_far_lag": min_lag,
                "overlap_lag1": {"mean": statistics.mean(adjacent) if adjacent else None,
                                 "sd": statistics.stdev(adjacent) if len(adjacent) > 1 else None,
                                 "min": min(adjacent) if adjacent else None,
                                 "max": max(adjacent) if adjacent else None},
                "far_pair_overlap": {"pair_count": len(far),
                                     "mean": statistics.mean(far) if far else None,
                                     "sd": statistics.stdev(far) if len(far) > 1 else None},
                "consecutive_overlap_excess": (statistics.mean(adjacent) - statistics.mean(far)
                                                if adjacent and far else None),
                "mean_overlap_by_lag": overlap_by_lag,
                "degree_assortativity": {
                    "values": assortativities,
                    "mean": statistics.mean(valid_r) if valid_r else None,
                    "sd": statistics.stdev(valid_r) if len(valid_r) > 1 else None,
                    "lag1_pearson_correlation": rho,
                },
            })

    expected_ensembles = 2 if len(batch_dirs) == 1 and batch_dirs[0][0] == root else 4
    if len(ensembles) != expected_ensembles:
        raise ValueError(f"expected {expected_ensembles} (N, role) ensembles; found {len(ensembles)}")
    result = {"schema_version": 1, "method": "exact edge-set overlaps; NetworkX degree assortativity",
              "min_far_lag": min_lag, "ensembles": ensembles}
    destination = Path(output_path) if output_path else root / "graph_mixing_diagnostics.json"
    destination.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    print("N    |E|    M   Overlap1 mean ± sd   Overlap_rand mean ± sd   Delta   assortativity mean ± sd   rho1")
    for item in ensembles:
        o1, far, assort = item["overlap_lag1"], item["far_pair_overlap"], item["degree_assortativity"]
        fmt = lambda value: "n/a" if value is None else f"{value:.6f}"
        print(f"{item['N']:<5}{item['edge_count']:<7}{item['graph_count']:<5}"
              f"{fmt(o1['mean'])} ± {fmt(o1['sd'])}   {fmt(far['mean'])} ± {fmt(far['sd'])}   "
              f"{fmt(item['consecutive_overlap_excess'])}   {fmt(assort['mean'])} ± {fmt(assort['sd'])}   "
              f"{fmt(assort['lag1_pearson_correlation'])}")
    print(f"Saved: {destination}")
    return result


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
