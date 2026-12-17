"""Run an eta search for one power-law graph model and overlay its graph batch.

By default, the model's lambda is twice the degree-moment reference value and
its base eta (eta_c) is computed from that model's sampled degree sequence.
Both values can be overridden via CLI flags (--lambda-rate and --eta-base) to
initialize the ten-point grid (eta_base through 10*eta_base) manually.
Simulations run in continuous time (Gillespie SSA, recovery rate mu=1) on a
batch of degree-preserving simple graphs, sampled onto a uniform grid of step
time_step, and PNG plots are rendered directly with matplotlib.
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


GRAPH_SIZE = 1000
GRAPH_COUNT = 10
SEED = 2026
INITIAL_INFECTED_FRACTION = 0.05
RECOVERY_RATE = 1.0
TIME_STEP = 1.0
MAX_TIME = 100
ETA_MULTIPLIERS = tuple(range(1, 11))
OUTPUT_ROOT = Path(__file__).resolve().parent / "parameter_search_single_model_results"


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


def _render_pngs_direct(plots: Sequence[tuple[Mapping, Path]], max_time: int) -> str:
    """Render each ten-curve chart directly to PNG with matplotlib."""
    try:
        import matplotlib
    except ImportError as error:
        raise RuntimeError("Install matplotlib with 'python3 -m pip install matplotlib' to render PNGs") from error
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = plt.get_cmap("tab10").colors
    x_upper = max(1, int(max_time))
    for plot_data, output_path in plots:
        figure, axis = plt.subplots(figsize=(12, 7), layout="constrained")
        peak_fraction = 0.0
        for index, curve in enumerate(plot_data["curves"]):
            if curve["fractions"]:
                peak_fraction = max(peak_fraction, max(curve["fractions"]))
            axis.plot(
                curve["times"], curve["fractions"],
                color=colors[index % len(colors)], linewidth=1.8, label=curve["name"],
            )
        y_upper = 0.5 if peak_fraction <= 0.5 else min(1.0, math.ceil(peak_fraction * 10.0) / 10.0)
        axis.set_xlim(0, x_upper)
        axis.set_ylim(0, y_upper)
        axis.set_xlabel("Time (units)")
        axis.set_ylabel("Infected fraction")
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
    lambda_rate: float | None = None,
    eta_base: float | None = None,
    initial_infected_fraction: float = INITIAL_INFECTED_FRACTION,
    time_step: float = TIME_STEP,
    graph_count: int = GRAPH_COUNT,
    graph_size: int = GRAPH_SIZE,
    max_time: int = MAX_TIME,
    seed: int = SEED,
    output_root: Path = OUTPUT_ROOT,
    overwrite: bool = False,
) -> dict:
    """Generate one model batch and save one ten-graph overlay per eta."""
    if not math.isfinite(tau) or tau <= 1:
        raise ValueError("tau must be finite and greater than 1")
    if graph_count < 1 or graph_size < 1:
        raise ValueError("graph_count and graph_size must be positive")
    if max_time < 1:
        raise ValueError("max_time must be positive")
    if not math.isfinite(time_step) or time_step <= 0:
        raise ValueError("time_step must be finite and positive")
    if not math.isfinite(initial_infected_fraction) or not 0 <= initial_infected_fraction <= 1:
        raise ValueError("initial_infected_fraction must be in [0, 1]")
    if lambda_rate is not None and (not math.isfinite(lambda_rate) or lambda_rate <= 0):
        raise ValueError("lambda_rate must be finite and positive")
    if eta_base is not None and (not math.isfinite(eta_base) or eta_base <= 0):
        raise ValueError("eta_base must be finite and positive")

    output_root = output_root.resolve()
    model_root = output_root / f"tau_{str(tau).replace('.', '_')}"
    if model_root.exists() and any(model_root.iterdir()) and not overwrite:
        raise FileExistsError(f"{model_root} already contains files; pass --overwrite to replace them")
    if model_root.exists() and overwrite:
        shutil.rmtree(model_root)
    model_root.mkdir(parents=True, exist_ok=True)

    batch = generate_graphs(tau=tau, n=graph_size, m=graph_count, seed=seed)
    model_parameters = degree_parameters(batch["degrees"])

    if lambda_rate is None:
        effective_lambda = 2.0 * float(model_parameters["lambda_reference"])
        lambda_source = "computed_from_degree_moments"
    else:
        effective_lambda = float(lambda_rate)
        lambda_source = "cli_supplied"

    if eta_base is None:
        effective_eta_base = critical_eta(model_parameters, effective_lambda)
        eta_source = "computed_from_degree_moments"
    else:
        effective_eta_base = float(eta_base)
        eta_source = "cli_supplied"

    eta_values = [effective_eta_base * multiplier for multiplier in ETA_MULTIPLIERS]
    graph_dir = model_root / "graphs"
    _save_graph_batch(batch, graph_dir)

    data_dir = model_root / "curves"
    data_dir.mkdir(parents=True, exist_ok=True)
    plot_records = []
    plot_jobs: list[tuple[dict, Path]] = []
    for eta_index, eta_rate in enumerate(eta_values, start=1):
        curves = []
        raw_results = []
        for sample_index, sample in enumerate(batch["samples"], start=1):
            result = simulate_sirs(
                sample["adjacency"],
                infection_rate=effective_lambda,
                immunity_loss_rate=eta_rate,
                recovery_rate=RECOVERY_RATE,
                initial_infected_fraction=initial_infected_fraction,
                time_step=time_step,
                max_time=max_time,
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
        title = f"Continuous-time SIRS parameter search — tau={tau:g}, eta {eta_index}/10"
        subtitle = (
            f"N={graph_size}; graphs={graph_count}; lambda={effective_lambda:.6g} ({lambda_source}); "
            f"mu={RECOVERY_RATE:g}; eta={eta_rate:.6g} ({eta_source}); "
            f"dt={time_step:g}; initial infected={initial_infected_fraction:.1%}"
        )
        plot_jobs.append(({"title": title, "subtitle": subtitle, "curves": curves}, model_root / filename))
        (data_dir / f"{eta_name}.json").write_text(
            json.dumps({"eta_rate": eta_rate, "curves": raw_results}, indent=2) + "\n",
            encoding="utf-8",
        )
        plot_records.append({"eta_id": eta_name, "eta_rate": eta_rate, "plot": filename})

    renderer_version = _render_pngs_direct(plot_jobs, max_time=max_time)

    summary = {
        "tau": tau,
        "graph_count": graph_count,
        "graph_size": graph_size,
        "seed": seed,
        "initial_infected_fraction": initial_infected_fraction,
        "time_step": float(time_step),
        "max_time": max_time,
        "simulation_engine": "continuous_time_gillespie",
        "recovery_rate_mu": RECOVERY_RATE,
        "degree_sequence_shared_by_batch": True,
        "degree_parameters": model_parameters,
        "lambda_rate": effective_lambda,
        "lambda_source": lambda_source,
        "lambda_reference_value_before_factor_two": model_parameters["lambda_reference"],
        "lambda_rule": (
            "2 * this model's degree-moment reference lambda"
            if lambda_source == "computed_from_degree_moments"
            else "supplied via CLI (--lambda-rate)"
        ),
        "eta_base": effective_eta_base,
        "eta_source": eta_source,
        "eta_formula": (
            "lambda * E[D^3] / (N * (E[D^2] - E[D]/lambda))"
            if eta_source == "computed_from_degree_moments"
            else "supplied via CLI (--eta-base)"
        ),
        "eta_grid_rule": "eta_base, 2*eta_base, ..., 10*eta_base (ten points, one eta_base increment)",
        "eta_values": eta_values,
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
    parser.add_argument(
        "--lambda-rate", "--lambda", dest="lambda_rate", type=float, default=None,
        help="manual infection rate lambda (bypasses automatic degree-moment calculation)",
    )
    parser.add_argument(
        "--eta-base", "--eta-start", "--eta", dest="eta_base", type=float, default=None,
        help="manual base immunity-loss rate eta to initialize the grid eta_base * 1..10 (bypasses eta_c)",
    )
    parser.add_argument("--time-step", type=float, default=TIME_STEP, help="sampling time step dt (default: 1.0)")
    parser.add_argument("--graph-count", type=int, default=GRAPH_COUNT)
    parser.add_argument("--graph-size", type=int, default=GRAPH_SIZE)
    parser.add_argument("--max-time", type=int, default=MAX_TIME)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--initial-infected-fraction", type=float, default=INITIAL_INFECTED_FRACTION)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    try:
        summary = run_search(
            args.tau,
            lambda_rate=args.lambda_rate,
            eta_base=args.eta_base,
            initial_infected_fraction=args.initial_infected_fraction,
            time_step=args.time_step,
            graph_count=args.graph_count,
            graph_size=args.graph_size,
            max_time=args.max_time,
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