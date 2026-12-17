"""Continuous-time SIRS simulation (Gillespie SSA) on a fixed undirected graph
represented by sparse adjacency lists (one neighbor-ID list per vertex).

Each infected vertex transmits along each edge to a susceptible neighbor as an
independent Poisson process with rate lambda, recovers to the temporarily
immune state at rate mu (default 1.0), and recovered vertices lose immunity
at rate eta. The continuous trajectory is sampled on the integer grid
0, 1, ..., max_time for downstream wave and calibration analysis.
"""

from __future__ import annotations

import html
import json
import math
import random
from pathlib import Path
from typing import Iterable, Mapping, Sequence

try:
    from .smoothing_splines import smooth_trajectory_dict_splines
except ImportError:
    from smoothing_splines import smooth_trajectory_dict_splines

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


class _GillespieSIRSState:
    """Maintain S/I/R compartments and active I->S edges with O(1) random picks."""

    def __init__(self, adjacency: list[tuple[int, ...]], infected_nodes: set[int]) -> None:
        n = len(adjacency)
        self.adjacency = adjacency
        # 0 = Susceptible (S), 1 = Infected (I), 2 = Temporarily Immune (R)
        self.state = [0] * n
        self.infected: list[int] = []
        self.infected_pos: dict[int, int] = {}
        self.recovered: list[int] = []
        self.recovered_pos: dict[int, int] = {}
        self.active_edges: list[tuple[int, int]] = []
        self.edge_pos: dict[tuple[int, int], int] = {}

        for u in infected_nodes:
            self.state[u] = 1
            self._add_infected(u)

        for u in self.infected:
            for v in adjacency[u]:
                if self.state[v] == 0:
                    self._add_edge((u, v))

    def _add_infected(self, u: int) -> None:
        self.infected_pos[u] = len(self.infected)
        self.infected.append(u)

    def _remove_infected(self, u: int) -> None:
        idx = self.infected_pos.pop(u)
        last = self.infected.pop()
        if idx < len(self.infected):
            self.infected[idx] = last
            self.infected_pos[last] = idx

    def _add_recovered(self, u: int) -> None:
        self.recovered_pos[u] = len(self.recovered)
        self.recovered.append(u)

    def _remove_recovered(self, u: int) -> None:
        idx = self.recovered_pos.pop(u)
        last = self.recovered.pop()
        if idx < len(self.recovered):
            self.recovered[idx] = last
            self.recovered_pos[last] = idx

    def _add_edge(self, edge: tuple[int, int]) -> None:
        self.edge_pos[edge] = len(self.active_edges)
        self.active_edges.append(edge)

    def _remove_edge(self, edge: tuple[int, int]) -> None:
        idx = self.edge_pos.pop(edge)
        last = self.active_edges.pop()
        if idx < len(self.active_edges):
            self.active_edges[idx] = last
            self.edge_pos[last] = idx

    def infect(self, v: int) -> None:
        """Transition v: S -> I."""
        self.state[v] = 1
        self._add_infected(v)
        for w in self.adjacency[v]:
            st = self.state[w]
            if st == 1:
                self._remove_edge((w, v))
            elif st == 0:
                self._add_edge((v, w))

    def recover(self, u: int) -> None:
        """Transition u: I -> R."""
        self.state[u] = 2
        self._remove_infected(u)
        self._add_recovered(u)
        for w in self.adjacency[u]:
            if self.state[w] == 0:
                self._remove_edge((u, w))

    def lose_immunity(self, r: int) -> None:
        """Transition r: R -> S."""
        self.state[r] = 0
        self._remove_recovered(r)
        for w in self.adjacency[r]:
            if self.state[w] == 1:
                self._add_edge((w, r))


def simulate_sirs(
    graph: Mapping | Sequence[Iterable[int]],
    infection_rate: float,
    immunity_loss_rate: float,
    initial_infected: int | None = None,
    initial_infected_fraction: float = 0.2,
    time_step: float = 1.0,
    max_time: float | int = 1_000,
    seed: int | None = None,
    recovery_rate: float = 1.0,
) -> dict:
    if infection_rate < 0 or not math.isfinite(infection_rate):
        raise ValueError("infection_rate must be a finite non-negative rate")
    if recovery_rate <= 0 or not math.isfinite(recovery_rate):
        raise ValueError("recovery_rate must be a finite positive rate")
    if immunity_loss_rate < 0 or not math.isfinite(immunity_loss_rate):
        raise ValueError("immunity_loss_rate must be a finite non-negative rate")
    if not 0 <= initial_infected_fraction <= 1:
        raise ValueError("initial_infected_fraction must be in [0, 1]")
    if not math.isfinite(max_time) or not 0 <= max_time <= 10_000:
        raise ValueError("max_time must be between 0 and 10,000")
    if not math.isfinite(time_step) or time_step <= 0:
        raise ValueError("time_step must be a finite positive number")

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
    initial_set = set(rng.sample(nodes, infected_count))
    sim = _GillespieSIRSState(adjacency, initial_set)

    t = 0.0
    sample_idx = 1
    next_sample_time = round(sample_idx * time_step, 10)
    times = [0.0]
    percentages = [100.0 * len(sim.infected) / graph_size if graph_size else 0.0]
    extinction_time: float | None = 0.0 if not sim.infected else None
    max_time_f = float(max_time)

    while sim.infected and t < max_time_f:
        rate_inf = infection_rate * len(sim.active_edges)
        rate_rec = recovery_rate * len(sim.infected)
        rate_imm = immunity_loss_rate * len(sim.recovered)
        total_rate = rate_inf + rate_rec + rate_imm

        if total_rate <= 0.0:
            break

        u1 = rng.random()
        while u1 == 0.0:
            u1 = rng.random()
        dt = -math.log(u1) / total_rate
        t_next = t + dt

        # Campiona tutti i punti della griglia time_step attraversati prima dell'evento
        sample_limit = min(max_time_f, t_next)
        current_pct = 100.0 * len(sim.infected) / graph_size
        while next_sample_time <= sample_limit + 1e-12:
            times.append(next_sample_time)
            percentages.append(current_pct)
            sample_idx += 1
            next_sample_time = round(sample_idx * time_step, 10)

        if t_next > max_time_f:
            break

        t = t_next
        threshold = rng.random() * total_rate
        if threshold < rate_inf:
            _, target = sim.active_edges[rng.randrange(len(sim.active_edges))]
            sim.infect(target)
        elif threshold < rate_inf + rate_rec:
            node = sim.infected[rng.randrange(len(sim.infected))]
            sim.recover(node)
        else:
            node = sim.recovered[rng.randrange(len(sim.recovered))]
            sim.lose_immunity(node)

        if not sim.infected:
            extinction_time = t
            if next_sample_time <= max_time_f + 1e-12:
                times.append(next_sample_time)
                percentages.append(0.0)
            break

    return {
        "times": times,
        "infection_percentages": percentages,
        "extinction_time": extinction_time,
        "parameters": {
            "lambda": infection_rate,
            "mu_recovery": recovery_rate,
            "eta_immunity_loss": immunity_loss_rate,
            "infection_rate_lambda": infection_rate,
            "healing_rate": recovery_rate,
            "immunity_loss_rate_mu": immunity_loss_rate,
            "time_step": float(time_step),
            "max_time": max_time_f,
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
    time_step: float | None = None,
    spline_alpha: float | None = 0.5,
    n_splines: int = 28,
    spline_q: float = 0.75,
    spline_knot_placement: str = "exp",
    use_sqrt_transform: bool = True,
) -> dict:
    """Save one continuous-time SIRS trajectory as JSON and, when requested, PNG."""
    enriched = format_trajectory(
        result,
        role=role,
        graph_id=graph_id,
        time_step=time_step,
        spline_alpha=spline_alpha,
        n_splines=n_splines,
        spline_q=spline_q,
        spline_knot_placement=spline_knot_placement,
        use_sqrt_transform=use_sqrt_transform,
    )
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{graph_id}_trajectory.json"
    target.write_text(json.dumps(enriched, indent=2) + "\n", encoding="utf-8")
    if extensive_generation:
        plot_trajectory_png(enriched, directory / f"{graph_id}_trajectory.png",
                            title=f"SIRS trajectory | {role} | {graph_id}")
    return enriched


def format_trajectory(
    result: Mapping,
    *,
    role: str,
    graph_id: str,
    time_step: float | None = None,
    spline_alpha: float | None = 0.5,
    n_splines: int = 28,
    spline_q: float = 0.75,
    spline_knot_placement: str = "exp",
    use_sqrt_transform: bool = True,
) -> dict:
    """Add counts, fractions, status, run identifiers, and spline smoothing to simulator output."""
    times = [float(t) for t in result["times"]]
    n = int(result["graph_size"])
    percentages = list(result["infection_percentages"])
    dt = float(time_step if time_step is not None else result["parameters"].get("time_step", 1.0))
    max_time = float(result["parameters"]["max_time"])

    extinction_time = result.get("extinction_time")
    if extinction_time is None and percentages and percentages[-1] == 0:
        extinction_time = float(times[-1])
    if extinction_time is not None:
        sample_count = round(max_time / dt) + 1
        while len(times) < sample_count:
            times.append(round(len(times) * dt, 10))
            percentages.append(0.0)
    counts = [round(float(value) * n / 100) for value in percentages]

    formatted = {
        **result,
        "times": times,
        "infection_percentages": percentages,
        "schema_version": 1,
        "role": role,
        "graph_id": graph_id,
        "infected_counts": counts,
        "infected_fractions": [count / n if n else 0.0 for count in counts],
        "extinction_time": extinction_time,
        "status": "extinct" if extinction_time is not None else "time_cap",
        "parameters": {
            **result["parameters"],
            "initial_infected_fraction": result["initial_infected_fraction"],
            "time_samples": len(times),
            "time_step": dt,
        },
    }
    if spline_alpha is None:
        return formatted
    return smooth_trajectory_dict_splines(
        formatted,
        alpha=spline_alpha,
        n_splines=n_splines,
        q=spline_q,
        knot_placement=spline_knot_placement,
        use_sqrt_transform=use_sqrt_transform,
    )
    

def plot_trajectory_png(result: Mapping, path: str | Path, *, title: str) -> None:
    """Render a labeled continuous-time SIRS trajectory directly to PNG."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    parameters = result["parameters"]
    recovery = parameters.get("mu_recovery", parameters.get("healing_rate", 1.0))
    values = result["infected_fractions"]
    figure, axis = plt.subplots(figsize=(10, 6), constrained_layout=True)
    axis.plot(result["times"], values, color="#c0392b")
    axis.set_title(title)
    axis.set_xlabel("Time (units)")
    axis.set_ylabel("Infected fraction")
    axis.set_xlim(0, max(1, result["times"][-1]))
    axis.set_ylim(0, 1)
    axis.grid(True, color="#e4e9ee")
    figure.suptitle(
        f"N={result['graph_size']}; lambda={parameters['infection_rate_lambda']}; "
        f"mu (recovery)={recovery}; "
        f"eta (immunity loss)={parameters['immunity_loss_rate_mu']}; "
        f"initial infected="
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

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "adjacency_json",
        type=Path,
        help="JSON adjacency list (array of neighbour arrays); legacy keyed objects are also accepted",
    )
    parser.add_argument("lambda_rate", type=float)
    parser.add_argument("eta_rate", type=float)
    parser.add_argument("--recovery-rate", type=float, default=1.0)
    parser.add_argument("--initial-infected", type=int)
    parser.add_argument("--time-step", type=float, default=1.0)
    parser.add_argument("--max-time", type=int, default=1_000)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--plot", type=Path, default=Path("infection_curve.svg"))
    args = parser.parse_args()
    adjacency_data = json.loads(args.adjacency_json.read_text(encoding="utf-8"))
    result = simulate_sirs(
        adjacency_data,
        args.lambda_rate,
        args.eta_rate,
        initial_infected=args.initial_infected,
        time_step=args.time_step,
        max_time=args.max_time,
        seed=args.seed,
        recovery_rate=args.recovery_rate,
    )
    plot_infection_curve(result, args.plot, graph_name=args.adjacency_json.name)
    print(json.dumps(result, indent=2))

