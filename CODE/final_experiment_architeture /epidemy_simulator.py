"""Discrete-time SIRS simulation on a fixed undirected graph represented by
sparse adjacency lists (one neighbor-ID list per vertex).

At each step, susceptible vertices are exposed to infected neighbours from
the start of that step; each edge transmits independently with probability
lambda. Existing infected vertices then recover with probability one, and
existing recovered vertices lose immunity independently with probability mu.
New infections do not recover in the same step. The returned time series
contains infection percentages from time 0 through extinction or the time cap.
"""

from __future__ import annotations

import html
import json
import random
from pathlib import Path
from typing import Iterable, Mapping, Sequence


def _normalize_graph(
    graph: Mapping | Sequence[Iterable[int]],
) -> list[tuple[int, ...]]:
    """Normalize adjacency lists to compact rows and check graph validity.

    Sequences use the canonical ``rows[v] = [neighbours of v]`` format.
    Mappings keyed by vertex ID remain accepted for backward compatibility.
    Dense adjacency matrices are rejected explicitly.
    """
    if isinstance(graph, Mapping):
        items = [(int(node), tuple(map(int, neighbours))) for node, neighbours in graph.items()]
        if len({node for node, _ in items}) != len(items):
            raise ValueError("vertex IDs must be unique after integer conversion")
        keyed = dict(items)
        nodes = sorted(keyed)
        index = {node: row for row, node in enumerate(nodes)}
        adjacency = [tuple(index[n] for n in keyed[node] if n in index) for node in nodes]
        if any(n not in index for neighbours in keyed.values() for n in neighbours):
            raise ValueError("every neighbour must be a graph vertex")
    else:
        rows = [tuple(map(int, neighbours)) for neighbours in graph]
        size = len(rows)
        if rows and all(
            len(row) == size and all(value in (0, 1) for value in row)
            for row in rows
        ):
            raise ValueError(
                "expected adjacency lists (one neighbour-ID list per vertex), "
                "got a binary adjacency matrix"
            )
        adjacency = rows

    neighbour_sets = [set(row) for row in adjacency]
    for node, neighbours in enumerate(neighbour_sets):
        if node in neighbours:
            raise ValueError("graph must not contain self-loops")
        for neighbour in neighbours:
            if not 0 <= neighbour < len(adjacency):
                raise ValueError(f"neighbour {neighbour} is not a graph vertex")
            if node not in neighbour_sets[neighbour]:
                raise ValueError("graph adjacency must be undirected and symmetric")
        if len(neighbours) != len(adjacency[node]):
            raise ValueError("neighbour lists must not contain duplicates")
    return adjacency


def simulate_sirs(
    graph: Mapping | Sequence[Iterable[int]],
    infection_rate: float,
    immunity_loss_rate: float,
    initial_infected: int | None = None,
    initial_infected_fraction: float = 0.2,
    max_time: int = 10_000,
    seed: int | None = None,
) -> dict:
    """Simulate a synchronous SIRS process and return a structured result.

    ``initial_infected`` is a node count. If omitted, the count is the nearest
    integer to ``initial_infected_fraction * graph_size`` (at least one for a
    nonempty graph). Infection and immunity-loss rates are per-step
    probabilities in [0, 1]. Existing infected vertices recover after one
    time unit with probability one.
    """
    if not 0 <= infection_rate <= 1:
        raise ValueError("infection_rate must be a probability in [0, 1]")
    if not 0 <= immunity_loss_rate <= 1:
        raise ValueError("immunity_loss_rate must be a probability in [0, 1]")
    if not 0 <= initial_infected_fraction <= 1:
        raise ValueError("initial_infected_fraction must be in [0, 1]")
    if not 0 <= max_time <= 10_000:
        raise ValueError("max_time must be between 0 and 10,000")

    adjacency = _normalize_graph(graph)
    graph_size = len(adjacency)
    nodes = range(graph_size)
    if initial_infected is None:
        infected_count = int(initial_infected_fraction * graph_size + 0.5)
        if graph_size and initial_infected_fraction > 0:
            infected_count = max(1, infected_count)
    else:
        infected_count = int(initial_infected)
        if infected_count != initial_infected or not 0 <= infected_count <= graph_size:
            raise ValueError("initial_infected must be an integer between 0 and graph size")
    rng = random.Random(seed)
    infected = set(rng.sample(nodes, infected_count))
    recovered: set[int] = set()
    susceptible = set(nodes) - infected

    times = [0]
    percentages = [100.0 * len(infected) / graph_size if graph_size else 0.0]
    for time in range(1, max_time + 1):
        newly_infected = set()
        for vertex in susceptible:
            infected_neighbours = sum(neighbour in infected for neighbour in adjacency[vertex])
            if infected_neighbours:
                probability = 1.0 - ((1.0 - infection_rate) ** infected_neighbours)
                if rng.random() < probability:
                    newly_infected.add(vertex)

        # Transition synchronously: today's infecteds recover, today's
        # recovereds may lose immunity, and new infecteds remain infected.
        lose_immunity = {
            vertex for vertex in recovered if rng.random() < immunity_loss_rate
        }
        susceptible = (susceptible - newly_infected) | lose_immunity
        recovered = (recovered - lose_immunity) | infected
        infected = newly_infected

        times.append(time)
        percentages.append(100.0 * len(infected) / graph_size if graph_size else 0.0)
        if not infected:
            break

    return {
        "times": times,
        "infection_percentages": percentages,
        "parameters": {
            "infection_rate_lambda": infection_rate,
            "healing_rate": 1,
            "immunity_loss_rate_mu": immunity_loss_rate,
            "max_time": max_time,
            "seed": seed,
        },
        "graph_size": graph_size,
        "initial_infected_count": infected_count,
        "initial_infected_fraction": infected_count / graph_size if graph_size else 0.0,
    }


def plot_infection_curve(
    result: Mapping,
    path: str | Path | None = None,
    graph_name: str | None = None,
) -> str:
    """Plot infected population percentage, with model parameters in the title.

    If ``path`` is supplied, save a standalone SVG there. ``graph_name`` is
    shown as the plot title. Returns SVG text in all cases, so plots can be
    created without a plotting package.
    """
    parameters = result["parameters"]
    continuous_time = "mu_recovery" in parameters
    width, height = 900, 520
    left, right, top, bottom = 85, 25, 85, 65
    plot_width, plot_height = width - left - right, height - top - bottom
    times = result["times"]
    percentages = result.get("infection_percentages")
    if percentages is None:
        percentages = [100.0 * fraction for fraction in result["infected_fractions"]]
    max_time = max(times, default=0)
    max_time = max(max_time, 1)
    points = " ".join(
        f"{left + plot_width * time / max_time:.2f},"
        f"{top + plot_height * (100 - percentage) / 100:.2f}"
        for time, percentage in zip(times, percentages)
    )
    graph_title = html.escape(graph_name or "SIRS on a fixed graph")
    if continuous_time:
        subtitle = (
            f"N={result['graph_size']}, lambda={parameters['lambda']}, "
            f"mu (recovery)={parameters['mu_recovery']}, "
            f"eta (immunity loss)={parameters['eta_immunity_loss']}, "
            f"initial infected={result['initial_infected_fraction']:.1%}"
        )
    else:
        subtitle = (
            f"N={result['graph_size']}, "
            f"lambda={parameters['infection_rate_lambda']}, "
            f"mu={parameters['immunity_loss_rate_mu']}, healing rate=1, "
            f"initial infected={result['initial_infected_fraction']:.1%}"
        )
    grid = []
    for percentage in (0, 20, 40, 60, 80, 100):
        y = top + plot_height * (100 - percentage) / 100
        grid.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" '
            'stroke="#d9dee5" stroke-width="1" />'
            f'<text x="{left-12}" y="{y+5:.1f}" text-anchor="end" '
            f'font-size="13" fill="#374151">{percentage}</text>'
        )
    for step in range(5):
        time_value = max_time * step / 4
        x = left + plot_width * step / 4
        grid.append(
            f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height-bottom}" '
            'stroke="#eef0f3" stroke-width="1" />'
            f'<text x="{x:.1f}" y="{height-bottom+22}" text-anchor="middle" '
            f'font-size="13" fill="#374151">{time_value:g}</text>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        '<rect width="100%" height="100%" fill="white" />'
        f'<text x="{width/2:.0f}" y="31" text-anchor="middle" '
        f'font-size="19" font-family="sans-serif" fill="#111827">{graph_title}</text>'
        f'<text x="{width/2:.0f}" y="55" text-anchor="middle" '
        f'font-size="14" font-family="sans-serif" fill="#374151">{subtitle}</text>'
        + "".join(grid)
        + f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="#374151" />'
        + f'<line x1="{left}" y1="{height-bottom}" x2="{width-right}" y2="{height-bottom}" stroke="#374151" />'
        + f'<polyline points="{points}" fill="none" stroke="#c0392b" stroke-width="2" />'
        + f'<text x="{left + plot_width/2:.0f}" y="{height-18}" text-anchor="middle" '
        f'font-size="14" font-family="sans-serif" fill="#111827">'
        f'{"Time (units)" if continuous_time else "Time step"}</text>'
        + f'<text x="20" y="{top + plot_height/2:.0f}" text-anchor="middle" '
        'font-size="14" font-family="sans-serif" fill="#111827" '
        f'transform="rotate(-90 20 {top + plot_height/2:.0f})">Infected vertices (%)</text>'
        '</svg>'
    )
    if path is not None:
        Path(path).write_text(svg, encoding="utf-8")
    return svg


def save_trajectory(
    result: Mapping,
    output_dir: str | Path,
    *,
    role: str,
    graph_id: str,
    extensive_generation: bool,
) -> dict:
    """Save one discrete SIRS trajectory as JSON and, when requested, PNG."""
    enriched = format_trajectory(result, role=role, graph_id=graph_id)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{graph_id}_trajectory.json"
    target.write_text(json.dumps(enriched, indent=2) + "\n", encoding="utf-8")
    if extensive_generation:
        plot_trajectory_png(enriched, directory / f"{graph_id}_trajectory.png",
                            title=f"SIRS trajectory | {role} | {graph_id}")
    return enriched


def format_trajectory(result: Mapping, *, role: str, graph_id: str) -> dict:
    """Add counts, fractions, status, and run identifiers to simulator output."""
    times = list(result["times"])
    n = int(result["graph_size"])
    percentages = list(result["infection_percentages"])
    extinction_time = result.get("extinction_time")
    if extinction_time is None and percentages and percentages[-1] == 0:
        extinction_time = times[-1]
    if extinction_time is not None:
        sample_count = int(result["parameters"]["max_time"]) + 1
        while len(times) < sample_count:
            times.append(times[-1] + 1)
            percentages.append(0.0)
    counts = [round(float(value) * n / 100) for value in percentages]
    return {
        **result,
        "times": times,
        "infection_percentages": percentages,
        "schema_version": 1,
        "role": role,
        "graph_id": graph_id,
        "infected_counts": counts,
        "infected_fractions": [count / n for count in counts],
        "extinction_time": extinction_time,
        "status": "extinct" if extinction_time is not None else "time_cap",
        "parameters": {
            **result["parameters"],
            "initial_infected_fraction": result["initial_infected_fraction"],
            "time_samples": len(times),
            "time_step": 1,
        },
    }


def plot_trajectory_png(result: Mapping, path: str | Path, *, title: str) -> None:
    """Render a labeled discrete SIRS trajectory directly to PNG with Matplotlib."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    parameters = result["parameters"]
    values = result["infected_fractions"]
    figure, axis = plt.subplots(figsize=(10, 6), constrained_layout=True)
    axis.plot(result["times"], values, color="#c0392b")
    axis.set_title(title)
    axis.set_xlabel("Time step")
    axis.set_ylabel("Infected fraction")
    axis.set_xlim(0, max(1, result["times"][-1]))
    axis.set_ylim(0, 1)
    axis.grid(True, color="#e4e9ee")
    figure.suptitle(
        f"N={result['graph_size']}; lambda={parameters['infection_rate_lambda']}; "
        f"eta (immunity loss)={parameters['immunity_loss_rate_mu']}; "
        f"recovery probability=1; initial infected="
        f"{result['initial_infected_count']}/{result['graph_size']} "
        f"({result['initial_infected_fraction']:.1%})",
        fontsize=9,
    )
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=140)
    plt.close(figure)


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "adjacency_json",
        type=Path,
        help="JSON adjacency list (array of neighbour arrays); legacy keyed objects are also accepted",
    )
    parser.add_argument("lambda_rate", type=float)
    parser.add_argument("mu_rate", type=float)
    parser.add_argument("--initial-infected", type=int)
    parser.add_argument("--max-time", type=int, default=10_000)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--plot", type=Path, default=Path("infection_curve.svg"))
    args = parser.parse_args()
    adjacency_data = json.loads(args.adjacency_json.read_text(encoding="utf-8"))
    result = simulate_sirs(
        adjacency_data,
        args.lambda_rate,
        args.mu_rate,
        initial_infected=args.initial_infected,
        max_time=args.max_time,
        seed=args.seed,
    )
    plot_infection_curve(result, args.plot, graph_name=args.adjacency_json.name)
    print(json.dumps(result, indent=2))
