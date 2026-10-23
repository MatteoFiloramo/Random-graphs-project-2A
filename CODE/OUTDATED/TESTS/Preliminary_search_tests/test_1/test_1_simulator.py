"""Run the first tau=2.5 graph batch through the SIRS simulator.

By default, reads ``test_1_tau2_5/graph_*_adjacency.json`` beside this file
and saves one infection-curve SVG per graph in
``simulation_results_test_1_tau2_5/``. Re-running with the same seed gives
the same epidemic trajectories. Example::

    python CODE/test_1_simulator.py
    python CODE/test_1_simulator.py --seed 123 --max-time 10000
    python CODE/test_1_simulator.py --lambda-rate 0.2 --mu-rate 0.01 \
        --initial-infected-fraction 0.2
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from epidemy_simulator import plot_infection_curve, simulate_sirs


CODE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT_DIR = CODE_DIR / "test_1_tau2_5"
DEFAULT_OUTPUT_DIR = CODE_DIR / "simulation_results_test_1_tau2_5"


def run_batch(
    input_dir: Path = DEFAULT_INPUT_DIR,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    *,
    seed: int = 20261020,
    max_time: int = 10_000,
    infection_rate: float = 0.2,
    immunity_loss_rate: float = 0.01,
    initial_infected_fraction: float = 0.2,
) -> list[Path]:
    """Simulate each adjacency JSON in ``input_dir`` and return SVG paths."""
    graph_files = sorted(input_dir.glob("graph_*_adjacency.json"))
    if not graph_files:
        raise FileNotFoundError(f"no graph_*_adjacency.json files found in {input_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)
    svg_paths = []
    for graph_file in graph_files:
        graph_number = graph_file.stem.split("_")[1]
        graph = json.loads(graph_file.read_text(encoding="utf-8"))
        result = simulate_sirs(
            graph,
            infection_rate=infection_rate,
            immunity_loss_rate=immunity_loss_rate,
            initial_infected_fraction=initial_infected_fraction,
            max_time=max_time,
            seed=seed + int(graph_number),
        )
        svg_path = output_dir / f"graph_{graph_number}_sirs.svg"
        plot_infection_curve(result, svg_path, graph_name=graph_file.name)
        svg_paths.append(svg_path)
        print(
            f"{graph_file.name}: N={result['graph_size']}, "
            f"I(0)={result['initial_infected_count']} "
            f"({result['initial_infected_fraction']:.1%}), "
            f"steps={len(result['times']) - 1}, "
            f"extinct={result['infection_percentages'][-1] == 0.0}, "
            f"SVG={svg_path}"
        )
    return svg_paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--seed", type=int, default=20261020)
    parser.add_argument("--max-time", type=int, default=10_000)
    parser.add_argument("--lambda-rate", type=float, default=0.2)
    parser.add_argument("--mu-rate", type=float, default=0.01)
    parser.add_argument("--initial-infected-fraction", type=float, default=0.2)
    args = parser.parse_args()
    run_batch(
        args.input_dir,
        args.output_dir,
        seed=args.seed,
        max_time=args.max_time,
        infection_rate=args.lambda_rate,
        immunity_loss_rate=args.mu_rate,
        initial_infected_fraction=args.initial_infected_fraction,
    )


if __name__ == "__main__":
    main()
