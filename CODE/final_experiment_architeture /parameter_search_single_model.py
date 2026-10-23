"""Run an eta search for one power-law graph model and overlay its graph batch.

The model's lambda is twice the degree-moment reference value used in the
previous parameter search. Its eta threshold uses that model's own sampled
degree sequence. Ten eta rates, eta_c through 10*eta_c, are simulated on the
same batch of degree-preserving simple graphs. PNG plots are drawn directly
with matplotlib; no intermediate SVG files are used.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
from pathlib import Path
from typing import Mapping, Sequence

try:  # Support direct execution and package-style imports.
    from .graph_generator import generate_graphs
    from .epidemy_simulator import simulate_sirs
except ImportError:  # pragma: no cover - direct script execution
    from graph_generator import generate_graphs
    from epidemy_simulator import simulate_sirs


GRAPH_SIZE = 1_000
GRAPH_COUNT = 10
SEED = 2026
INITIAL_INFECTED_FRACTION = 0.05
MAX_TIME = 100
ETA_MULTIPLIERS = tuple(range(1, 11))
OUTPUT_ROOT = Path(__file__).resolve().parent / "parameter_search_single_model_results"


def rate_to_probability(rate: float) -> float:
    """Convert a nonnegative unit-time event rate to its step probability."""
    if rate < 0 or not math.isfinite(rate):
        raise ValueError("event rate must be finite and nonnegative")
    return -math.expm1(-rate)


def degree_parameters(degrees: Sequence[int]) -> dict[str, float | int]:
    """Compute degree moments and the model-specific reference lambda."""
    n = len(degrees)
    if n == 0:
        raise ValueError("graph generator returned an empty degree sequence")
    first = sum(degrees)
    second = sum(d * d for d in degrees)
    third = sum(d * d * d for d in degrees)
    denominator = second - first
    if denominator <= 0:
        raise ValueError("lambda denominator must be positive")
    return {
        "graph_size": n,
        "degree_sum": first,
        "degree_squared_sum": second,
        "degree_cubed_sum": third,
        "mean_degree": first / n,
        "second_degree_moment": second / n,
        "third_degree_moment": third / n,
        "lambda_reference": 2.0 * first / denominator,
    }


def critical_eta(parameters: Mapping, lambda_rate: float) -> float:
    """Compute eta_c using this model's moments and simulation lambda rate."""
    n = int(parameters["graph_size"])
    mean = float(parameters["mean_degree"])
    second = float(parameters["second_degree_moment"])
    third = float(parameters["third_degree_moment"])
    denominator = second - mean / lambda_rate
    if denominator <= 0:
        raise ValueError("eta_c denominator must be positive")
    eta = lambda_rate * third / (n * denominator)
    if not math.isfinite(eta) or eta <= 0:
        raise ValueError("eta_c must be finite and positive")
    return eta


def _save_graph_batch(batch: Mapping, directory: Path) -> None:
    """Save the generated shared-degree-sequence batch without SVG previews."""
    directory.mkdir(parents=True, exist_ok=True)
    for sample in batch["samples"]:
        index = int(sample["sample"])
        (directory / f"graph_{index:04d}_adjacency.json").write_text(
            json.dumps(sample["adjacency"], indent=2) + "\n", encoding="utf-8"
        )
        (directory / f"graph_{index:04d}_components.json").write_text(
            json.dumps(
                {
                    key: sample[key]
                    for key in (
                        "component_sizes", "component_relative_sizes", "accepted_swaps",
                        "proposal_attempts", "rejected_proposals",
                    )
                },
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )
    metadata = {key: value for key, value in batch.items() if key != "samples"}
    (directory / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def _render_pngs_direct(plots: Sequence[tuple[Mapping, Path]]) -> str:
    """Render each ten-curve chart directly to PNG with matplotlib."""
    try:
        import matplotlib
    except ImportError as error:
        raise RuntimeError("Install matplotlib with 'python3 -m pip install matplotlib' to render PNGs") from error
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = plt.get_cmap("tab10").colors
    for plot_data, output_path in plots:
        figure, axis = plt.subplots(figsize=(12, 7), layout="constrained")
        for index, curve in enumerate(plot_data["curves"]):
            axis.plot(
                curve["times"], curve["fractions"],
                color=colors[index % len(colors)], linewidth=1.8, label=curve["name"],
            )
        axis.set_xlim(0, 100)
        axis.set_ylim(0, 0.5)
        axis.set_xlabel("Time step")
        axis.set_ylabel("Infected fraction")
        axis.set_xticks(range(0, 101, 20))
        axis.set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
        axis.grid(True, color="#dce2e8", linewidth=0.8, alpha=0.9)
        axis.set_title(plot_data["title"], loc="left", fontsize=15, pad=28)
        axis.text(
            0, 1.015, plot_data["subtitle"], transform=axis.transAxes,
            ha="left", va="bottom", fontsize=9, color="#444444",
        )
        axis.legend(loc="upper right", fontsize=8, framealpha=0.95, ncols=1)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(output_path, format="png", dpi=150)
        plt.close(figure)
    return matplotlib.__version__


def run_search(
    tau: float,
    *,
    graph_count: int = GRAPH_COUNT,
    graph_size: int = GRAPH_SIZE,
    seed: int = SEED,
    output_root: Path = OUTPUT_ROOT,
    overwrite: bool = False,
) -> dict:
    """Generate one model batch and save one ten-graph overlay per eta."""
    if not math.isfinite(tau) or tau <= 1:
        raise ValueError("tau must be finite and greater than 1")
    if graph_count < 1 or graph_size < 1:
        raise ValueError("graph_count and graph_size must be positive")
    output_root = output_root.resolve()
    model_root = output_root / f"tau_{str(tau).replace('.', '_')}"
    if model_root.exists() and any(model_root.iterdir()) and not overwrite:
        raise FileExistsError(f"{model_root} already contains files; pass --overwrite to replace them")
    if model_root.exists() and overwrite:
        shutil.rmtree(model_root)
    model_root.mkdir(parents=True, exist_ok=True)

    batch = generate_graphs(tau=tau, n=graph_size, m=graph_count, seed=seed)
    model_parameters = degree_parameters(batch["degrees"])
    lambda_rate = 2.0 * float(model_parameters["lambda_reference"])
    eta_c = critical_eta(model_parameters, lambda_rate)
    eta_values = [eta_c * multiplier for multiplier in ETA_MULTIPLIERS]
    lambda_probability = rate_to_probability(lambda_rate)
    graph_dir = model_root / "graphs"
    _save_graph_batch(batch, graph_dir)

    data_dir = model_root / "curves"
    data_dir.mkdir(parents=True, exist_ok=True)
    plot_records = []
    plot_jobs: list[tuple[dict, Path]] = []
    for eta_index, eta_rate in enumerate(eta_values, start=1):
        eta_probability = rate_to_probability(eta_rate)
        curves = []
        raw_results = []
        for sample_index, sample in enumerate(batch["samples"], start=1):
            result = simulate_sirs(
                sample["adjacency"],
                infection_rate=lambda_probability,
                immunity_loss_rate=eta_probability,
                initial_infected_fraction=INITIAL_INFECTED_FRACTION,
                max_time=MAX_TIME,
                seed=seed + sample_index,
            )
            curves.append(
                {
                    "name": f"Graph {sample_index:02d}",
                    "times": result["times"],
                    "fractions": [percentage / 100.0 for percentage in result["infection_percentages"]],
                }
            )
            raw_results.append(result)
        eta_name = f"eta_{eta_index:02d}_{eta_rate:.6g}"
        filename = f"tau_{str(tau).replace('.', '_')}_{eta_name}.png"
        title = f"SIRS parameter search — tau={tau:g}, eta {eta_index}/10"
        subtitle = (
            f"N={graph_size}; graphs={graph_count}; lambda={lambda_rate:.6g}; eta={eta_rate:.6g}; "
            f"p_lambda={lambda_probability:.6g}; p_eta={eta_probability:.6g}; initial infected=5%"
        )
        plot_jobs.append(({"title": title, "subtitle": subtitle, "curves": curves}, model_root / filename))
        (data_dir / f"{eta_name}.json").write_text(
            json.dumps({"eta_rate": eta_rate, "curves": raw_results}, indent=2) + "\n",
            encoding="utf-8",
        )
        plot_records.append({"eta_id": eta_name, "eta_rate": eta_rate, "plot": filename})

    renderer_version = _render_pngs_direct(plot_jobs)

    summary = {
        "tau": tau,
        "graph_count": graph_count,
        "graph_size": graph_size,
        "seed": seed,
        "initial_infected_fraction": INITIAL_INFECTED_FRACTION,
        "max_time": MAX_TIME,
        "degree_sequence_shared_by_batch": True,
        "degree_parameters": model_parameters,
        "lambda_rate": lambda_rate,
        "lambda_reference_value_before_factor_two": model_parameters["lambda_reference"],
        "lambda_rule": "2 * this model's degree-moment reference lambda",
        "eta_c": eta_c,
        "eta_formula": "lambda * E[D^3] / (N * (E[D^2] - E[D]/lambda))",
        "eta_grid_rule": "eta_c, 2*eta_c, ..., 10*eta_c (ten points, one eta_c increment)",
        "eta_values": eta_values,
        "simulator_probabilities": {
            "p_lambda": lambda_probability,
            "p_eta_values": [rate_to_probability(value) for value in eta_values],
            "conversion": "p = 1 - exp(-rate) for a unit time step",
        },
        "plot_axes": {"x": [0, 100], "y": [0, 0.5]},
        "plot_format": "PNG rendered directly with matplotlib; no SVG intermediate",
        "matplotlib_version": renderer_version,
        "plots": plot_records,
        "graph_batch_directory": str(graph_dir),
    }
    (model_root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tau", type=float, help="degree exponent for this single model, e.g. 3.5")
    parser.add_argument("--graph-count", type=int, default=GRAPH_COUNT)
    parser.add_argument("--graph-size", type=int, default=GRAPH_SIZE)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    try:
        summary = run_search(
            args.tau,
            graph_count=args.graph_count,
            graph_size=args.graph_size,
            seed=args.seed,
            output_root=args.output_dir,
            overwrite=args.overwrite,
        )
    except (FileExistsError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
