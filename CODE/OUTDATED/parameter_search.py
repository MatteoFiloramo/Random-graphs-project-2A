"""Run a degree-moment SIRS parameter search on two graph batches.

The eta threshold is computed as lambda * E[D^3] /
(N * (E[D^2] - E[D]/lambda)), using the shared simulation lambda. The
simulator is synchronous discrete-time and expects probabilities, so both
theoretical rates are converted to one-step event probabilities
1 - exp(-rate), for a unit time step. SVG plots are rendered to PNG through
macOS AppKit so the deliverable images are PNG files.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import math
import shutil
import sys
import subprocess
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

try:  # Support direct execution and package-style imports.
    from .graph_generator import generate_graphs
    from .graph_generator_erased import generate_graphs as generate_erased_graphs
    from .epidemy_simulator import simulate_sirs
except ImportError:  # pragma: no cover - direct script execution
    from graph_generator import generate_graphs
    from graph_generator_erased import generate_graphs as generate_erased_graphs
    from epidemy_simulator import simulate_sirs


EXPONENTS = (2.5, 3.5)
GRAPH_SIZE = 1_000
BASE_SEED = 2026
INITIAL_INFECTED_FRACTION = 0.05
ETA_POINT_COUNT = 11
ETA_GRID_MIN = 0.001
ETA_GRID_MAX = 0.3
MAX_TIME = 500
OUTPUT_ROOT = Path(__file__).resolve().parent / "parameter_search_logarithmic_0.001_to_0.3"


def rate_to_probability(rate: float) -> float:
    """Convert a nonnegative event rate to its one-unit-step probability."""
    if rate < 0 or not math.isfinite(rate):
        raise ValueError("rate must be finite and nonnegative")
    return -math.expm1(-rate)


def degree_parameters(degrees: Sequence[int]) -> dict[str, float | int]:
    """Compute the moments and exponent-specific lambda from a degree list."""
    n = len(degrees)
    if n == 0:
        raise ValueError("graph generator returned an empty degree sequence")
    first_sum = sum(degrees)
    second_sum = sum(degree * degree for degree in degrees)
    third_sum = sum(degree * degree * degree for degree in degrees)
    denominator_lambda = second_sum - first_sum
    if denominator_lambda <= 0:
        raise ValueError("lambda denominator must be positive")
    lam = 2.0 * first_sum / denominator_lambda
    mean_degree = first_sum / n
    second_moment = second_sum / n
    third_moment = third_sum / n
    return {
        "graph_size": n,
        "degree_sum": first_sum,
        "degree_squared_sum": second_sum,
        "degree_cubed_sum": third_sum,
        "mean_degree": mean_degree,
        "second_degree_moment": second_moment,
        "third_degree_moment": third_moment,
        "lambda": lam,
    }


def eta_critical(parameters: Mapping, lambda_rate: float) -> float:
    """Compute eta_c with the shared lambda as both prefactor and denominator rate."""
    n = int(parameters["graph_size"])
    mean_degree = float(parameters["mean_degree"])
    second_moment = float(parameters["second_degree_moment"])
    third_moment = float(parameters["third_degree_moment"])
    denominator = second_moment - mean_degree / lambda_rate
    if denominator <= 0:
        raise ValueError("eta_c denominator must be positive for the shared lambda")
    value = lambda_rate * third_moment / (n * denominator)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("eta_c must be finite and positive")
    return value


def eta_grid(eta_min: float, eta_max: float, spacing: str) -> list[float]:
    """Return inclusive eta values with the requested spacing and endpoints."""
    if not (math.isfinite(eta_min) and math.isfinite(eta_max) and 0 < eta_min < eta_max):
        raise ValueError("eta bounds must be finite, positive, and increasing")
    if spacing == "logarithmic":
        ratio = eta_max / eta_min
        return [eta_min * (ratio ** (index / (ETA_POINT_COUNT - 1))) for index in range(ETA_POINT_COUNT)]
    if spacing == "linear":
        step = (eta_max - eta_min) / (ETA_POINT_COUNT - 1)
        return [eta_min + step * index for index in range(ETA_POINT_COUNT)]
    raise ValueError("spacing must be 'linear' or 'logarithmic'")


def _svg_overlay(
    tau25: Mapping,
    tau35: Mapping,
    lambda_rate: float,
    eta_rate: float,
    lambda_probability: float,
    eta_probability: float,
    eta_id: str,
    sample_number: int,
    path: Path,
) -> None:
    width, height = 940, 590
    left, right, top, bottom = 95, 35, 110, 75
    plot_w, plot_h = width - left - right, height - top - bottom
    x_max, y_max = 500.0, 0.3

    def coords(result: Mapping) -> str:
        return " ".join(
            f"{left + plot_w * min(float(t), x_max) / x_max:.2f},"
            f"{top + plot_h * (y_max - min(float(y) / 100.0, y_max)) / y_max:.2f}"
            for t, y in zip(result["times"], result["infection_percentages"])
            if float(t) <= x_max
        )

    grid: list[str] = []
    for value in (0.0, 0.1, 0.2, 0.3):
        y = top + plot_h * (y_max - value) / y_max
        grid.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" '
            'stroke="#d9dee5" stroke-width="1" />'
            f'<text x="{left-12}" y="{y+5:.1f}" text-anchor="end" '
            f'font-size="13" fill="#374151">{value:g}</text>'
        )
    for value in (0, 125, 250, 375, 500):
        x = left + plot_w * value / x_max
        grid.append(
            f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height-bottom}" '
            'stroke="#eef0f3" stroke-width="1" />'
            f'<text x="{x:.1f}" y="{height-bottom+22}" text-anchor="middle" '
            f'font-size="13" fill="#374151">{value}</text>'
        )
    title = html.escape(f"{eta_id}: graph {sample_number:04d}")
    subtitle = html.escape(
        f"N={tau25['graph_size']}; lambda={lambda_rate:.6g}; eta={eta_rate:.6g}; "
        f"simulator probabilities: p_lambda={lambda_probability:.6g}, p_eta={eta_probability:.6g}"
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="white" />'
        f'<text x="{width/2:.0f}" y="30" text-anchor="middle" font-size="19" '
        f'font-family="sans-serif" fill="#111827">{title}</text>'
        f'<text x="{width/2:.0f}" y="54" text-anchor="middle" font-size="12" '
        f'font-family="sans-serif" fill="#374151">{subtitle}</text>'
        + "".join(grid)
        + f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="#374151" />'
        + f'<line x1="{left}" y1="{height-bottom}" x2="{width-right}" y2="{height-bottom}" stroke="#374151" />'
        + f'<polyline points="{coords(tau25)}" fill="none" stroke="#c0392b" stroke-width="2.5" />'
        + f'<polyline points="{coords(tau35)}" fill="none" stroke="#2468b4" stroke-width="2.5" />'
        + f'<line x1="{left+15}" y1="77" x2="{left+48}" y2="77" stroke="#c0392b" stroke-width="3" />'
        + f'<text x="{left+55}" y="82" font-size="13" fill="#374151">exponent 2.5</text>'
        + f'<line x1="{left+165}" y1="77" x2="{left+198}" y2="77" stroke="#2468b4" stroke-width="3" />'
        + f'<text x="{left+205}" y="82" font-size="13" fill="#374151">exponent 3.5</text>'
        + f'<text x="{left+plot_w/2:.0f}" y="{height-20}" text-anchor="middle" '
        'font-size="14" font-family="sans-serif" fill="#111827">Time step</text>'
        + f'<text x="22" y="{top+plot_h/2:.0f}" text-anchor="middle" font-size="14" '
        'font-family="sans-serif" fill="#111827" '
        f'transform="rotate(-90 22 {top+plot_h/2:.0f})">Infected fraction</text></svg>'
    )
    path.write_text(svg, encoding="utf-8")


def _render_svg_pairs_to_png(pairs: Sequence[tuple[Path, Path]]) -> None:
    """Rasterize SVG previews to PNG using the macOS AppKit renderer."""
    if not pairs:
        return
    swift = shutil.which("swift")
    if sys.platform != "darwin" or swift is None:
        raise RuntimeError("PNG export requires macOS Swift/AppKit (swift executable not found)")
    swift_source = """import AppKit
import Foundation
let paths = Array(CommandLine.arguments.dropFirst())
if paths.count % 2 != 0 { fatalError("Expected source/destination path pairs") }
for index in stride(from: 0, to: paths.count, by: 2) {
    let input = paths[index]
    let output = paths[index + 1]
    guard let image = NSImage(contentsOfFile: input) else { fatalError("Cannot load SVG: \\(input)") }
    let width = Int(image.size.width)
    let height = Int(image.size.height)
    guard let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: width, pixelsHigh: height,
        bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
        colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0) else {
        fatalError("Cannot allocate PNG bitmap: \\(output)")
    }
    let context = NSGraphicsContext(bitmapImageRep: bitmap)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = context
    NSColor.white.setFill()
    NSRect(origin: .zero, size: image.size).fill()
    image.draw(in: NSRect(origin: .zero, size: image.size))
    context.flushGraphics()
    NSGraphicsContext.restoreGraphicsState()
    guard let png = bitmap.representation(using: .png, properties: [:]) else {
        fatalError("Cannot encode PNG: \\(output)")
    }
    try png.write(to: URL(fileURLWithPath: output), options: .atomic)
}
"""
    with tempfile.TemporaryDirectory(prefix="parameter-search-png-") as temporary:
        temp_path = Path(temporary)
        swift_file = temp_path / "render_svgs.swift"
        swift_file.write_text(swift_source, encoding="utf-8")
        args: list[str] = [
            swift,
            "-module-cache-path",
            str(temp_path / "swift-module-cache"),
            str(swift_file),
        ]
        for source, destination in pairs:
            destination.parent.mkdir(parents=True, exist_ok=True)
            args.extend((str(source), str(destination)))
        subprocess.run(args, check=True, capture_output=True, text=True)


def _save_graph_batch(batch: Mapping, directory: Path) -> None:
    """Persist graph data without asking the generator to create SVG images."""
    directory.mkdir(parents=True, exist_ok=True)
    for sample in batch["samples"]:
        index = int(sample["sample"])
        (directory / f"graph_{index:04d}_adjacency.json").write_text(
            json.dumps(sample["adjacency"], indent=2) + "\n", encoding="utf-8"
        )
        component_keys = (
            "component_sizes", "component_relative_sizes", "accepted_swaps",
            "proposal_attempts", "rejected_proposals", "initial_edge_count",
            "self_loops_erased", "multiedges_erased", "total_edges_erased",
            "final_edge_count", "self_loops_erased_fraction_initial_edges",
            "multiedges_erased_fraction_initial_edges", "total_erased_fraction_initial_edges",
        )
        (directory / f"graph_{index:04d}_components.json").write_text(
            json.dumps({key: sample[key] for key in component_keys if key in sample}, indent=2)
            + "\n", encoding="utf-8"
        )
    metadata = {key: value for key, value in batch.items() if key != "samples"}
    (directory / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    if batch.get("sample_erasure_stats"):
        stats = batch["sample_erasure_stats"]
        with (directory / "erasure_summary.csv").open("w", newline="", encoding="utf-8") as stream:
            columns = tuple(stats[0])
            writer = csv.writer(stream)
            writer.writerow(columns)
            for row in stats:
                writer.writerow([row[key] for key in columns])


def run_search(
    graph_count: int,
    *,
    output_root: Path = OUTPUT_ROOT,
    graph_size: int = GRAPH_SIZE,
    seed: int = BASE_SEED,
    max_time: int = MAX_TIME,
    eta_min: float = ETA_GRID_MIN,
    eta_max: float = ETA_GRID_MAX,
    eta_spacing: str = "logarithmic",
    graph_generator_type: str = "edge_switch",
    overwrite: bool = False,
) -> dict:
    if graph_count < 1:
        raise ValueError("graph_count must be at least 1")
    if graph_size < 1:
        raise ValueError("graph_size must be at least 1")
    if max_time < 0 or max_time > 10_000:
        raise ValueError("max_time must be between 0 and 10,000")
    if graph_generator_type not in ("edge_switch", "erased"):
        raise ValueError("graph_generator_type must be 'edge_switch' or 'erased'")
    output_root = output_root.resolve()
    if output_root.exists() and any(output_root.iterdir()) and not overwrite:
        raise FileExistsError(
            f"{output_root} already contains files; choose another output path or pass --overwrite"
        )
    output_root.mkdir(parents=True, exist_ok=True)
    if overwrite:
        # Remove only image files created by earlier versions of this runner.
        for pattern in ("eta_*/graph_*.svg", "graphs/tau_*/graph_*_visualization.svg"):
            for old_svg in output_root.glob(pattern):
                old_svg.unlink()

    batches: dict[float, dict] = {}
    for tau in EXPONENTS:
        graph_dir = output_root / "graphs" / f"tau_{str(tau).replace('.', '_')}"
        generator = generate_erased_graphs if graph_generator_type == "erased" else generate_graphs
        batch = generator(
            tau=tau,
            n=graph_size,
            m=graph_count,
            seed=seed,
        )
        batch["parameters"] = degree_parameters(batch["degrees"])
        batches[tau] = batch

    lambda_reference_tau = max(EXPONENTS, key=lambda tau: batches[tau]["parameters"]["lambda"])
    lambda_rate = 2.0 * float(batches[lambda_reference_tau]["parameters"]["lambda"])
    for batch in batches.values():
        batch["parameters"]["eta_c"] = eta_critical(batch["parameters"], lambda_rate)
        batch["parameters"]["eta_c_lambda_rate"] = lambda_rate
    eta_c_25 = float(batches[2.5]["parameters"]["eta_c"])
    eta_c_35 = float(batches[3.5]["parameters"]["eta_c"])
    shared_eta_values = eta_grid(eta_min, eta_max, eta_spacing)
    lambda_probability = rate_to_probability(lambda_rate)
    for batch in batches.values():
        batch["eta_values"] = shared_eta_values
    for tau, batch in batches.items():
        graph_dir = output_root / "graphs" / f"tau_{str(tau).replace('.', '_')}"
        _save_graph_batch(batch, graph_dir)

    eta_ids = [f"eta_{index:02d}" for index in range(ETA_POINT_COUNT)]
    summary = {
        "graph_count": graph_count,
        "graph_generator": graph_generator_type,
        "graph_size_requested": graph_size,
        "seed": seed,
        "initial_infected_fraction": INITIAL_INFECTED_FRACTION,
        "max_time": max_time,
        "eta_grid_point_count": ETA_POINT_COUNT,
        "eta_formula": "lambda * E[D^3] / (N * (E[D^2] - E[D]/lambda))",
        "eta_formula_lambda": "shared simulation lambda rate = 2 * max(exponent-specific lambda)",
        "degree_moment_basis": (
            "The lambda and eta_c calculations use the sampled degree sequence before erasure; "
            "self-loop and parallel-edge removal can change each simple graph's realized degrees."
        ),
        "eta_c_comparison": {
            "eta_c_2_5": eta_c_25,
            "eta_c_3_5": eta_c_35,
            "tau_3_5_is_greatest": eta_c_35 >= eta_c_25,
            "greatest_exponent": 3.5 if eta_c_35 >= eta_c_25 else 2.5,
            "basis": "Each exponent has one generated degree sequence shared by its graph samples.",
        },
        "common_simulation_parameters": {
            "lambda_rate": lambda_rate,
            "lambda_reference_exponent": lambda_reference_tau,
            "lambda_reference_value_before_factor_two": batches[lambda_reference_tau]["parameters"]["lambda"],
            "eta_grid_range": [eta_min, eta_max],
            "eta_grid_type": f"{eta_spacing} with inclusive endpoints",
            "eta_values": shared_eta_values,
            "simulator_infection_probability": lambda_probability,
        },
        "simulator_model_note": (
            "Existing simulator is synchronous discrete-time and expects probabilities; theoretical "
            "lambda and eta rates are converted to one-step probabilities as 1-exp(-rate). "
            "This does not make the simulator a continuous-time SIRS process."
        ),
        "image_format": "PNG",
        "eta_id_interpretation": (
            "The same raw eta value and lambda rate are used for both exponents. "
            f"The shared eta grid has 11 {eta_spacing} values from {eta_min:g} to {eta_max:g}, inclusive."
        ),
        "batches": {},
        "plots_per_eta_id": graph_count,
        "eta_ids": eta_ids,
    }
    for tau, batch in batches.items():
        summary["batches"][str(tau)] = {
            "parameters": batch["parameters"],
            "eta_values": batch["eta_values"],
            "graph_directory": str((output_root / "graphs" / f"tau_{str(tau).replace('.', '_')}")),
            "edge_count": batch["edge_count"],
            "initial_edge_count_per_graph": batch.get("initial_edge_count_per_graph", batch["edge_count"]),
            "sample_erasure_stats": batch.get("sample_erasure_stats", []),
        }

    preview_root = Path(tempfile.mkdtemp(prefix="parameter-search-svg-"))
    png_pairs: list[tuple[Path, Path]] = []
    for eta_index, eta_id in enumerate(eta_ids):
        eta_rate = shared_eta_values[eta_index]
        eta_probability = rate_to_probability(eta_rate)
        eta_dir = output_root / eta_id
        eta_dir.mkdir(parents=True, exist_ok=True)
        eta_meta = {
            "eta_id": eta_id,
            "relative_position": eta_index,
            "simulation_parameters": {
                "lambda_rate": lambda_rate,
                "eta_rate": eta_rate,
            },
            "simulator_probabilities": {
                "infection_per_edge": lambda_probability,
                "immunity_loss_per_step": eta_probability,
            },
        }
        (eta_dir / "parameters.json").write_text(
            json.dumps(eta_meta, indent=2) + "\n", encoding="utf-8"
        )
        for sample_index in range(graph_count):
            sample25 = batches[2.5]["samples"][sample_index]
            sample35 = batches[3.5]["samples"][sample_index]
            sim_seed = seed + sample_index + 1
            result25 = simulate_sirs(
                sample25["adjacency"],
                infection_rate=lambda_probability,
                immunity_loss_rate=eta_probability,
                initial_infected_fraction=INITIAL_INFECTED_FRACTION,
                max_time=max_time,
                seed=sim_seed,
            )
            result35 = simulate_sirs(
                sample35["adjacency"],
                infection_rate=lambda_probability,
                immunity_loss_rate=eta_probability,
                initial_infected_fraction=INITIAL_INFECTED_FRACTION,
                max_time=max_time,
                seed=sim_seed,
            )
            filename = f"graph_{sample_index + 1:04d}"
            svg_path = preview_root / eta_id / f"{filename}.svg"
            svg_path.parent.mkdir(parents=True, exist_ok=True)
            _svg_overlay(
                result25,
                result35,
                lambda_rate,
                eta_rate,
                lambda_probability,
                eta_probability,
                eta_id,
                sample_index + 1,
                svg_path,
            )
            png_pairs.append((svg_path, eta_dir / f"{filename}.png"))
            (eta_dir / f"{filename}.json").write_text(
                json.dumps({"tau_2_5": result25, "tau_3_5": result35}, indent=2) + "\n",
                encoding="utf-8",
            )

    try:
        _render_svg_pairs_to_png(png_pairs)
    finally:
        shutil.rmtree(preview_root, ignore_errors=True)
    (output_root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph_count", type=int, help="number of graphs to generate per exponent (10 for this run)")
    parser.add_argument("--graph-size", type=int, default=GRAPH_SIZE)
    parser.add_argument("--seed", type=int, default=BASE_SEED)
    parser.add_argument("--max-time", type=int, default=MAX_TIME)
    parser.add_argument("--eta-min", type=float, default=ETA_GRID_MIN)
    parser.add_argument("--eta-max", type=float, default=ETA_GRID_MAX)
    parser.add_argument("--eta-grid-type", choices=("linear", "logarithmic"), default="logarithmic")
    parser.add_argument("--graph-generator", choices=("edge_switch", "erased"), default="edge_switch")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--overwrite", action="store_true", help="allow writing into a non-empty output directory")
    args = parser.parse_args(argv)
    try:
        summary = run_search(
            args.graph_count,
            output_root=args.output_dir,
            graph_size=args.graph_size,
            seed=args.seed,
            max_time=args.max_time,
            eta_min=args.eta_min,
            eta_max=args.eta_max,
            eta_spacing=args.eta_grid_type,
            graph_generator_type=args.graph_generator,
            overwrite=args.overwrite,
        )
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
