"""Run a single-eta SIRS simulation batch and overlay raw, SG, and spline curves.

Uses the same model setup and CLI parameters as ``parameter_search_single_model``
plus the parameters for both smoothers:
  - ``--smoothing-window`` for the cubic (degree 3) Savitzky-Golay filter
  - ``--spline-alpha``, ``--n-splines``, ``--spline-q``, and
    ``--spline-knot-placement`` (``exp`` or ``const``) for penalized
    cubic B-splines.

A single immunity-loss rate ``eta`` is used (either supplied via ``--eta-rate``
or computed automatically as ``eta_c`` from the sampled degree sequence), and
one PNG per graph is saved overlaying:
  - Original Gillespie curve (blue)
  - Savitzky-Golay smoothed curve (red)
  - Penalized spline smoothed curve (green)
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
    from .smoother import normalize_window, savitzky_golay_cubic
    from .smoothing_splines import (
        SPLINE_DEGREE,
        KnotPlacement,
        VALID_KNOT_PLACEMENTS,
        compute_transient_horizon,
        penalized_spline_smooth,
    )
except ImportError:  # pragma: no cover - direct script execution
    from graph_generator import generate_graphs
    from epidemy_simulator import simulate_sirs
    from smoother import normalize_window, savitzky_golay_cubic
    from smoothing_splines import (
        SPLINE_DEGREE,
        KnotPlacement,
        VALID_KNOT_PLACEMENTS,
        compute_transient_horizon,
        penalized_spline_smooth,
    )


GRAPH_SIZE = 1_000
GRAPH_COUNT = 10
SEED = 2026
INITIAL_INFECTED_FRACTION = 0.05
RECOVERY_RATE = 1.0
TIME_STEP = 1.0
MAX_TIME = 100
SMOOTHING_WINDOW = 11
SPLINE_ALPHA = 0.5
N_SPLINES = 28
SPLINE_Q = 0.75
SPLINE_KNOT_PLACEMENT: KnotPlacement = "exp"
OUTPUT_ROOT = Path(__file__).resolve().parent / "smoothing_tester_results"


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


def _render_overlay_pngs(plots: Sequence[tuple[Mapping, Path]], max_time: int) -> str:
    """Render one PNG per trajectory overlaying original (blue), SG (red), and splines (green)."""
    try:
        import matplotlib
    except ImportError as error:
        raise RuntimeError("Install matplotlib with 'python3 -m pip install matplotlib' to render PNGs") from error
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x_upper = max(1, int(max_time))
    for plot_data, output_path in plots:
        figure, axis = plt.subplots(figsize=(12, 7), layout="constrained")
        raw_fractions = plot_data["raw_fractions"]
        sg_fractions = plot_data["sg_fractions"]
        spline_fractions = plot_data["spline_fractions"]

        peak_fraction = 0.0
        for series in (raw_fractions, sg_fractions, spline_fractions):
            if series:
                peak_fraction = max(peak_fraction, max(series))

        axis.plot(
            plot_data["times"],
            raw_fractions,
            color="#1f77b4",
            alpha=0.65,
            linewidth=1.2,
            label="Original (Gillespie)",
        )
        axis.plot(
            plot_data["times"],
            sg_fractions,
            color="#d62728",
            linewidth=1.8,
            label=plot_data["sg_label"],
        )
        axis.plot(
            plot_data["times"],
            spline_fractions,
            color="#2ca02c",
            linewidth=2.0,
            label=plot_data["spline_label"],
        )

        y_upper = 0.5 if peak_fraction <= 0.5 else min(1.0, math.ceil(peak_fraction * 10.0) / 10.0)
        axis.set_xlim(0, x_upper)
        axis.set_ylim(0, y_upper)
        axis.set_xlabel("Time (units)")
        axis.set_ylabel("Infected fraction")
        axis.grid(True, color="#dce2e8", linewidth=0.8, alpha=0.9)
        axis.set_title(plot_data["title"], loc="left", fontsize=15, pad=36)
        axis.text(
            0,
            1.012,
            plot_data["subtitle"],
            transform=axis.transAxes,
            ha="left",
            va="bottom",
            fontsize=8.5,
            color="#444444",
        )
        axis.legend(loc="upper right", fontsize=9, framealpha=0.95)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(output_path, format="png", dpi=150)
        plt.close(figure)
    return matplotlib.__version__


def run_smoothing_test(
    tau: float,
    *,
    smoothing_window: int = SMOOTHING_WINDOW,
    spline_alpha: float = SPLINE_ALPHA,
    n_splines: int = N_SPLINES,
    spline_q: float = SPLINE_Q,
    spline_knot_placement: KnotPlacement = SPLINE_KNOT_PLACEMENT,
    use_sqrt_transform: bool = True,
    lambda_rate: float | None = None,
    eta_rate: float | None = None,
    initial_infected_fraction: float = INITIAL_INFECTED_FRACTION,
    time_step: float = TIME_STEP,
    graph_count: int = GRAPH_COUNT,
    graph_size: int = GRAPH_SIZE,
    max_time: int = MAX_TIME,
    seed: int = SEED,
    output_root: Path = OUTPUT_ROOT,
    overwrite: bool = False,
) -> dict:
    """Generate one model batch and save per-graph PNG overlays with SG and spline smoothers."""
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
    if eta_rate is not None and (not math.isfinite(eta_rate) or eta_rate <= 0):
        raise ValueError("eta_rate must be finite and positive")
    if not math.isfinite(spline_alpha) or spline_alpha < 0:
        raise ValueError("spline_alpha must be finite and non-negative")
    if isinstance(n_splines, bool) or not isinstance(n_splines, int) or n_splines < SPLINE_DEGREE + 1:
        raise ValueError(f"n_splines must be an integer >= {SPLINE_DEGREE + 1}")
    if not math.isfinite(spline_q) or not (0.0 < spline_q < 1.0):
        raise ValueError("spline_q must be strictly between 0 and 1")
    if spline_knot_placement not in VALID_KNOT_PLACEMENTS:
        raise ValueError(f"spline_knot_placement must be one of {VALID_KNOT_PLACEMENTS}")

    effective_window = normalize_window(smoothing_window)
    window_physical = effective_window * float(time_step)

    output_root = output_root.resolve()
    tau_slug = str(tau).replace(".", "_")
    model_root = output_root / f"tau_{tau_slug}"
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

    if eta_rate is None:
        effective_eta = critical_eta(model_parameters, effective_lambda)
        eta_source = "computed_from_degree_moments"
    else:
        effective_eta = float(eta_rate)
        eta_source = "cli_supplied"

    t_wave, t_trans = compute_transient_horizon(RECOVERY_RATE, effective_eta, multiplier=2.0)

    graph_dir = model_root / "graphs"
    _save_graph_batch(batch, graph_dir)

    raw_results = []
    plot_records = []
    plot_jobs: list[tuple[dict, Path]] = []
    eta_slug = f"eta_{effective_eta:.6g}"

    for sample_index, sample in enumerate(batch["samples"], start=1):
        result = simulate_sirs(
            sample["adjacency"],
            infection_rate=effective_lambda,
            immunity_loss_rate=effective_eta,
            recovery_rate=RECOVERY_RATE,
            initial_infected_fraction=initial_infected_fraction,
            time_step=time_step,
            max_time=max_time,
            seed=seed + sample_index,
        )
        raw_fractions = [percentage / 100.0 for percentage in result["infection_percentages"]]
        sg_fractions = savitzky_golay_cubic(
            raw_fractions,
            effective_window,
            clip_non_negative=True,
            upper_bound=1.0,
        )
        spline_fractions = penalized_spline_smooth(
            result["times"],
            raw_fractions,
            alpha=spline_alpha,
            immunity_loss_rate=effective_eta,
            recovery_rate=RECOVERY_RATE,
            infection_rate=effective_lambda,
            n_splines=n_splines,
            q=spline_q,
            knot_placement=spline_knot_placement,
            use_sqrt_transform=use_sqrt_transform,
            clip_non_negative=True,
            upper_bound=1.0,
        )

        enriched_result = {
            **result,
            "raw_infected_fractions": raw_fractions,
            "sg_smoothed_infected_fractions": sg_fractions,
            "spline_smoothed_infected_fractions": spline_fractions,
            "smoothing": {
                "savitzky_golay": {
                    "method": "savitzky_golay_deg3",
                    "requested_window": smoothing_window,
                    "effective_window": effective_window,
                    "physical_window": window_physical,
                },
                "splines": {
                    "method": "penalized_cubic_bsplines",
                    "knot_placement": spline_knot_placement,
                    "alpha": float(spline_alpha),
                    "n_splines": int(n_splines),
                    "q": float(spline_q),
                    "t_wave": t_wave,
                    "t_trans": t_trans,
                    "use_sqrt_transform": bool(use_sqrt_transform),
                },
            },
        }
        raw_results.append(enriched_result)

        filename = f"tau_{tau_slug}_{eta_slug}_graph_{sample_index:02d}.png"
        title = (
            f"SIRS smoothing comparison — tau={tau:g}, "
            f"Graph {sample_index:02d}/{graph_count:02d}"
        )
        subtitle = (
            f"N={graph_size}; lambda={effective_lambda:.6g} ({lambda_source}); "
            f"mu={RECOVERY_RATE:g}; eta={effective_eta:.6g} ({eta_source}); "
            f"dt={time_step:g}; initial infected={initial_infected_fraction:.1%}\n"
            f"SG deg=3, win={effective_window} ({window_physical:.3g}t) | "
            f"Splines ({spline_knot_placement}): alpha={spline_alpha:g}, n={n_splines}, q={spline_q:g}, "
            f"T_wave={t_wave:.3g}, T_trans={t_trans:.3g}"
        )
        plot_jobs.append(
            (
                {
                    "title": title,
                    "subtitle": subtitle,
                    "times": result["times"],
                    "raw_fractions": raw_fractions,
                    "sg_fractions": sg_fractions,
                    "spline_fractions": spline_fractions,
                    "sg_label": f"Savitzky-Golay (deg=3, win={effective_window})",
                    "spline_label": (
                        f"Penalized Splines ({spline_knot_placement}, alpha={spline_alpha:g}, "
                        f"n={n_splines}, q={spline_q:g})"
                    ),
                },
                model_root / filename,
            )
        )
        plot_records.append({"graph": sample_index, "plot": filename})

    (model_root / "curves.json").write_text(
        json.dumps(
            {
                "lambda_rate": effective_lambda,
                "eta_rate": effective_eta,
                "t_wave": t_wave,
                "t_trans": t_trans,
                "curves": raw_results,
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    renderer_version = _render_overlay_pngs(plot_jobs, max_time=max_time)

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
        "smoothing": {
            "savitzky_golay": {
                "method": "savitzky_golay_deg3",
                "requested_window": smoothing_window,
                "effective_window": effective_window,
                "physical_window": window_physical,
            },
            "splines": {
                "method": "penalized_cubic_bsplines",
                "knot_placement": spline_knot_placement,
                "alpha": float(spline_alpha),
                "n_splines": int(n_splines),
                "q": float(spline_q),
                "t_wave": t_wave,
                "t_trans": t_trans,
                "use_sqrt_transform": bool(use_sqrt_transform),
            },
        },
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
        "eta_rate": effective_eta,
        "eta_source": eta_source,
        "eta_rule": (
            "computed as eta_c = lambda * E[D^3] / (N * (E[D^2] - E[D]/lambda))"
            if eta_source == "computed_from_degree_moments"
            else "supplied via CLI (--eta-rate)"
        ),
        "plot_format": (
            "One PNG per graph (original in blue, Savitzky-Golay degree 3 in red, "
            "penalized cubic B-splines in green)"
        ),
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
        "--smoothing-window", "--window", dest="smoothing_window", type=int, default=SMOOTHING_WINDOW,
        help="odd window size in samples for cubic Savitzky-Golay filter (default: 11)",
    )
    parser.add_argument(
        "--spline-alpha", "--alpha", dest="spline_alpha", type=float, default=SPLINE_ALPHA,
        help="roughness penalty parameter alpha for penalized cubic B-splines (default: 0.5)",
    )
    parser.add_argument(
        "--n-splines", "--num-splines", "--splines", dest="n_splines", type=int, default=N_SPLINES,
        help="total number of cubic B-spline basis functions (>= 4, default: 28)",
    )
    parser.add_argument(
        "--spline-q", "--q", dest="spline_q", type=float, default=SPLINE_Q,
        help="fraction q in (0, 1) of splines concentrated inside T_trans = 2*T_wave (default: 0.75)",
    )
    parser.add_argument(
        "--spline-knot-placement", "--knot-placement", dest="spline_knot_placement",
        choices=VALID_KNOT_PLACEMENTS, default=SPLINE_KNOT_PLACEMENT,
        help="spline knot distribution: 'exp' (concentrated in 2*T_wave) or 'const' (uniform) (default: exp)",
    )
    parser.add_argument(
        "--no-sqrt-transform", dest="use_sqrt_transform", action="store_false",
        help="fit splines directly on infected fractions instead of sqrt(y)",
    )
    parser.add_argument(
        "--lambda-rate", "--lambda", dest="lambda_rate", type=float, default=None,
        help="manual infection rate lambda (bypasses automatic degree-moment calculation)",
    )
    parser.add_argument(
        "--eta-rate", "--eta", "--eta-base", dest="eta_rate", type=float, default=None,
        help="manual immunity-loss rate eta (bypasses automatic eta_c calculation)",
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
        summary = run_smoothing_test(
            args.tau,
            smoothing_window=args.smoothing_window,
            spline_alpha=args.spline_alpha,
            n_splines=args.n_splines,
            spline_q=args.spline_q,
            spline_knot_placement=args.spline_knot_placement,
            use_sqrt_transform=args.use_sqrt_transform,
            lambda_rate=args.lambda_rate,
            eta_rate=args.eta_rate,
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