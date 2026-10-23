"""Generate and simulate one N=10,000 graph for each tau in test_2.

The defaults repeat the latest exploratory SIRS inputs from the project
conversation: lambda=0.4, mu=0.01, and 1% initially infected. Graphs and
simulation outputs are stored under CODE/test_2/.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from epidemy_simulator import plot_infection_curve, simulate_sirs
from graph_generator import generate_graphs


CODE_DIR = Path(__file__).resolve().parent
TEST_DIR = CODE_DIR / "test_2"
TAU_VALUES = (2.5, 3.5)


def run_test(
    *,
    n: int = 10_000,
    graph_seed: int = 69,
    process_seed: int = 20261021,
    max_time: int = 10_000,
    infection_rate: float = 0.4,
    immunity_loss_rate: float = 0.01,
    initial_infected_fraction: float = 0.01,
) -> list[dict]:
    """Generate and simulate one graph for each tau; return run summaries."""
    summaries = []
    for tau in TAU_VALUES:
        label = f"tau_{str(tau).replace('.', '_')}"
        graph_dir = TEST_DIR / label
        generated = generate_graphs(
            tau=tau,
            n=n,
            m=1,
            output_dir=graph_dir,
            seed=graph_seed,
        )
        graph_path = graph_dir / "graph_0001_adjacency.json"
        graph = json.loads(graph_path.read_text(encoding="utf-8"))
        result = simulate_sirs(
            graph,
            infection_rate=infection_rate,
            immunity_loss_rate=immunity_loss_rate,
            initial_infected_fraction=initial_infected_fraction,
            max_time=max_time,
            seed=process_seed,
        )

        result_dir = TEST_DIR / "simulation_results" / label
        result_dir.mkdir(parents=True, exist_ok=True)
        result_path = result_dir / "graph_0001_sirs.json"
        result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        svg_path = result_dir / "graph_0001_sirs.svg"
        plot_infection_curve(result, svg_path, graph_name=graph_path.name)

        summary = {
            "tau": tau,
            "graph_size": generated["graph_size"],
            "edge_count": generated["edge_count"],
            "graph_seed": graph_seed,
            "process_seed": process_seed,
            "lambda": infection_rate,
            "mu": immunity_loss_rate,
            "initial_infected_fraction": result["initial_infected_fraction"],
            "initial_infected_count": result["initial_infected_count"],
            "steps": len(result["times"]) - 1,
            "final_infected_percentage": result["infection_percentages"][-1],
            "graph_directory": str(graph_dir),
            "result_json": str(result_path),
            "plot_svg": str(svg_path),
        }
        summaries.append(summary)
        print(
            f"tau={tau}: N={summary['graph_size']}, E={summary['edge_count']}, "
            f"I(0)={summary['initial_infected_count']} "
            f"({summary['initial_infected_fraction']:.1%}), "
            f"steps={summary['steps']}, "
            f"final I={summary['final_infected_percentage']:.4g}%, "
            f"SVG={svg_path}"
        )

    (TEST_DIR / "summary.json").write_text(
        json.dumps(
            {
                "experiment": "test_2",
                "n": n,
                "graph_samples_per_tau": 1,
                "taus": list(TAU_VALUES),
                "graph_seed": graph_seed,
                "process_seed": process_seed,
                "lambda": infection_rate,
                "healing_rate": 1,
                "mu": immunity_loss_rate,
                "initial_infected_fraction": initial_infected_fraction,
                "max_time": max_time,
                "runs": summaries,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return summaries


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=10_000)
    parser.add_argument("--graph-seed", type=int, default=69)
    parser.add_argument("--process-seed", type=int, default=20261021)
    parser.add_argument("--max-time", type=int, default=10_000)
    parser.add_argument("--lambda-rate", type=float, default=0.4)
    parser.add_argument("--mu-rate", type=float, default=0.01)
    parser.add_argument("--initial-infected-fraction", type=float, default=0.01)
    args = parser.parse_args()
    run_test(
        n=args.n,
        graph_seed=args.graph_seed,
        process_seed=args.process_seed,
        max_time=args.max_time,
        infection_rate=args.lambda_rate,
        immunity_loss_rate=args.mu_rate,
        initial_infected_fraction=args.initial_infected_fraction,
    )


if __name__ == "__main__":
    main()
