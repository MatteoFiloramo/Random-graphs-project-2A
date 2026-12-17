"""Coordinate one experiment from a single JSON input file.

Run with ``python CODE/experiment.py CODE/experiment_input.json``. Each
scientific or file-format operation is delegated to its owning module.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.metadata
import json
import math
import platform
import shutil
import subprocess
import time
import traceback
from pathlib import Path
from typing import Mapping, Sequence

try:
    from . import epidemy_simulator, fair_control_adapter, graph_generator, tester, wave_finder
except ImportError:
    import epidemy_simulator
    import fair_control_adapter
    import graph_generator
    import tester
    import wave_finder


CODE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = CODE_DIR / "experiment_input.json"

def _spline_kwargs(config: Mapping) -> dict:
    """Extract optional spline smoothing parameters from experiment config."""
    spline_cfg = config.get("spline_smoothing", {})
    return {
        "spline_alpha": spline_cfg.get("alpha", config.get("spline_alpha", 1.0)),
        "n_splines": int(spline_cfg.get("n_splines", config.get("n_splines", 40))),
        "spline_q": float(spline_cfg.get("q", config.get("spline_q", 0.62))),
        "spline_knot_placement": str(
            spline_cfg.get("knot_placement", config.get("spline_knot_placement", "exp"))
        ),
        "use_sqrt_transform": bool(
            spline_cfg.get("use_sqrt_transform", config.get("use_sqrt_transform", True))
        ),
    }
def _write_json(path: Path, value: Mapping) -> None:
    """Write one UTF-8 JSON record, replacing any previous version."""
    def make_json_safe(item):
        if isinstance(item, float) and not math.isfinite(item):
            return "Infinity" if item > 0 else "-Infinity"
        if isinstance(item, dict):
            return {str(key): make_json_safe(entry) for key, entry in item.items()}
        if isinstance(item, (list, tuple)):
            return [make_json_safe(entry) for entry in item]
        return item

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(make_json_safe(value), indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def _seed(master_seed: int, *labels: str) -> int:
    """Derive a reproducible module seed from the run seed and labels."""
    value = "|".join((str(master_seed), *labels)).encode("utf-8")
    return int.from_bytes(hashlib.sha256(value).digest()[:8], "big")


def validate_input(config: Mapping) -> dict:
    """Validate run inputs and confirm they match the discrete SIRS API."""
    config = json.loads(json.dumps(config))
    required = {
        "model_roles", "parameters", "initial_infected_fraction", "t_wave_multiplier",
        "smoothing_window", "simulation_time", "nodes_per_graph", "graphs_per_model",
        "bootstrap_resamples", "master_seed", "extensive_generation",
    }
    missing = required - config.keys()
    if missing:
        raise ValueError(f"experiment input is missing: {', '.join(sorted(missing))}")
    if "wave_search_window_multiplier" in config:
        raise ValueError(
            "wave_search_window_multiplier was merged into t_wave_multiplier; remove the old key"
        )
    for role in ("pivot", "other"):
        descriptor = config["model_roles"][role]
        if not descriptor.get("model_id") or float(descriptor["tau"]) <= 1:
            raise ValueError(f"model_roles.{role} requires a model_id and tau > 1")
    params = config["parameters"]
    pivot_rate = float(params["pivot"]["lambda"])
    if not math.isfinite(pivot_rate) or not pivot_rate > 0:
        raise ValueError("parameters.pivot.lambda must be a per-step probability in (0, +inf)")
    other_rate = params.get("other", {}).get("lambda")
    if other_rate is not None and (not math.isfinite(float(other_rate)) or not other_rate > 0):
        raise ValueError("parameters.other.lambda must be a per-step probability in (0, +inf)")
    shared = params["shared"]
    if not math.isfinite(float(shared["mu"])) or float(shared["mu"]) <= 0:
        raise ValueError("parameters.shared.mu must be a positive recovery rate")
    if not math.isfinite(float(shared["eta"])) or float(shared["eta"]) <= 0:
        raise ValueError("parameters.shared.eta must be a positive immunity-loss rate")
    ###time_step logic
    raw_dt = config.get("time_step", 1.0)
    time_step = 1.0 if raw_dt is None else float(raw_dt)
    if not math.isfinite(time_step) or time_step <= 0:
        raise ValueError("time_step must be a finite positive number")
    config["time_step"] = time_step
    
    if not math.isfinite(float(config["initial_infected_fraction"])) or not 0 < float(config["initial_infected_fraction"]) <= 1:
        raise ValueError("initial_infected_fraction must be in (0, 1]")
    if not math.isclose(
        float(config["initial_infected_fraction"]),
        wave_finder.INITIAL_INFECTED_FRACTION,
        rel_tol=0.0,
        abs_tol=1e-12,
    ):
        raise ValueError(
            "the configured wave measure currently requires initial_infected_fraction=0.01"
        )
    for name in ("simulation_time", "nodes_per_graph", "graphs_per_model", "bootstrap_resamples"):
        if not isinstance(config[name], int) or isinstance(config[name], bool) or config[name] <= 0:
            raise ValueError(f"{name} must be a positive integer")
    if config["simulation_time"] < 2 or config["nodes_per_graph"] < 1:
        raise ValueError("simulation_time must be at least 2 and nodes_per_graph at least 1")
    if config["smoothing_window"] is not None and config["smoothing_window"] <= 0:
        raise ValueError("smoothing_window must be positive or null")
    if not isinstance(config["extensive_generation"], bool):
        raise ValueError("extensive_generation must be true or false")
    if not math.isfinite(float(config["t_wave_multiplier"])) or float(config["t_wave_multiplier"]) <= 0:
        raise ValueError("t_wave_multiplier must be positive")
    pivot_tau = str(float(config["model_roles"]["pivot"]["tau"]))
    other_tau = str(float(config["model_roles"]["other"]["tau"]))
    config["output_directory"] = (
        f"experiment_{int(config['master_seed'])}_N={config['nodes_per_graph']}_"
        f"[{pivot_tau},{other_tau}]"
    )
    spline_cfg = _spline_kwargs(config)
    alpha = spline_cfg["spline_alpha"]
    if alpha is not None and (not math.isfinite(float(alpha)) or float(alpha) < 0):
        raise ValueError("spline alpha must be non-negative or null")
    if spline_cfg["n_splines"] < 4:
        raise ValueError("n_splines must be at least 4")
    if not math.isfinite(spline_cfg["spline_q"]) or not 0 < spline_cfg["spline_q"] < 1:
        raise ValueError("spline q must be strictly in (0, 1)")
    if spline_cfg["spline_knot_placement"].strip().lower() not in ("exp", "const"):
        raise ValueError("spline knot_placement must be 'exp' or 'const'")
    config["spline_smoothing"] = spline_cfg
    return config


def _simulate_batch(
    role: str,
    rate: float,
    graphs: Sequence[Mapping],
    config: Mapping,
    phase: str,
    candidate: str = "",
) -> list[dict]:
    """Call the continuous-time simulator and apply penalized spline smoothing."""
    runs = []
    eta = float(config["parameters"]["shared"]["eta"])
    mu = float(config["parameters"]["shared"].get("mu", 1.0))
    dt = float(config.get("time_step", 1.0))
    spline_kwargs = _spline_kwargs(config)

    for sample in graphs:
        graph_id = f"graph_{int(sample['sample']):04d}"
        labels = [phase, role, graph_id]
        if candidate:
            labels.append(candidate)
        seed = _seed(config["master_seed"], *labels)
        raw = epidemy_simulator.simulate_sirs(
            sample["adjacency"],
            infection_rate=float(rate),
            immunity_loss_rate=eta,
            recovery_rate=mu,
            initial_infected_fraction=float(config["initial_infected_fraction"]),
            time_step=dt,
            max_time=float(config["simulation_time"]) - dt,
            seed=seed,
        )
        raw["parameters"]["seed"] = seed
        runs.append(
            epidemy_simulator.format_trajectory(
                raw,
                role=role,
                graph_id=graph_id,
                time_step=dt,
                **spline_kwargs,
            )
        )
    return runs


def _record_stage(output: Path, manifest: dict, name: str, status: str) -> None:
    """Record a pipeline stage in the run manifest and stage log."""
    manifest.setdefault("stages", {})[name] = {
        "status": status,
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    _write_json(output / "manifest.json", manifest)
    _write_json(output / "logs" / "stages.json", manifest["stages"])


def run_experiment(input_path: str | Path = DEFAULT_INPUT) -> Path:
    """Run the configured experiment in its seed/size/exponent-named folder."""
    input_path = Path(input_path).resolve()
    source = input_path.read_bytes()
    config = validate_input(json.loads(source))
    output = (input_path.parent / config["output_directory"]).resolve()
    if output == input_path.parent or input_path.parent not in output.parents:
        raise ValueError("output_directory must be a child folder of the input JSON folder")
    if output.is_symlink():
        raise ValueError("output_directory must not be a symbolic link")
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    (output / "logs").mkdir()
    (output / "config.json").write_bytes(source)

    master = int(config["master_seed"])
    bootstrap_seed = master
    graph_seeds = {role: _seed(master, "graph_generation", role) for role in ("pivot", "other")}
    manifest = {
        "schema_version": 1,
        "run_id": output.name,
        "started_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "status": "running",
        "source_input_sha256": hashlib.sha256(source).hexdigest(),
        "effective_configuration": config,
        "code_revision": subprocess.run(["git", "rev-parse", "HEAD"], cwd=CODE_DIR.parent,
                                         capture_output=True, text=True).stdout.strip(),
        "git_branch": subprocess.run(["git", "branch", "--show-current"], cwd=CODE_DIR.parent,
                                     capture_output=True, text=True).stdout.strip(),
        "software_versions": {
            "python": platform.python_version(),
            "matplotlib": importlib.metadata.version("matplotlib"),
            "reportlab": importlib.metadata.version("reportlab"),
        },
        "model": "continuous-time SIRS (Gillespie SSA) from epidemy_simulator.simulate_sirs",
        "code_files_sha256": {
            name: hashlib.sha256((CODE_DIR / name).read_bytes()).hexdigest()
            for name in ("experiment.py", "epidemy_simulator.py", "graph_generator.py",
                         "fair_control_adapter.py", "wave_finder.py", "tester.py")
        },
        "seed_rules": {
            "graph_and_simulation": "SHA-256 of master seed and stage/role/graph/candidate labels",
            "bootstrap_all_and_nonzero_R": "master_seed",
        },
        "effective_seeds": {
            "graph_generation": graph_seeds,
            "bootstrap_all_runs": bootstrap_seed,
            "bootstrap_nonzero_R": bootstrap_seed,
        },
        "sample_interval": config["time_step"],
        "stages": {},
    }
    _write_json(output / "manifest.json", manifest)
    started = time.monotonic()
    try:
        graph_batches, graph_summaries = {}, {}
        for role in ("pivot", "other"):
            descriptor = config["model_roles"][role]
            batch = graph_generator.generate_graphs(
                tau=float(descriptor["tau"]), n=config["nodes_per_graph"],
                m=config["graphs_per_model"], seed=graph_seeds[role],
            )
            batch["model_id"] = descriptor["model_id"]
            graph_batches[role] = batch["samples"]
            graph_summaries[role] = graph_generator.save_graph_batch(
                batch, output / "generated_graphs" / role, role=role,
                model_id=descriptor["model_id"], seed=graph_seeds[role],
                render_png=config["extensive_generation"],
            )
        graph_generator.diagnose_saved_graph_ensembles(
            output / "generated_graphs",
            output_path=output / "generated_graphs" / "graph_mixing_diagnostics.json",
        )
        _record_stage(output, manifest, "graph_generation", "complete")

        pivot_rate = float(config["parameters"]["pivot"]["lambda"])
        other_input = config["parameters"].get("other", {}).get("lambda")
        if other_input is None:
            pivot_calibration = _simulate_batch(
                "pivot", pivot_rate, graph_batches["pivot"], config, "calibration_pivot"
            )

            def simulate_other(rate: float) -> list[dict]:
                return _simulate_batch("other", rate, graph_batches["other"], config,
                                       "calibration_other", f"lambda={rate:.10g}")

            calibration = fair_control_adapter.calibrate_lambda_other(
                lambda_pivot=pivot_rate, pivot_runs=pivot_calibration,
                simulate_other=simulate_other, smoothing_window=config["smoothing_window"],
            )
            other_rate = float(calibration["lambda_other"])
        else:
            pivot_calibration = None
            other_rate = float(other_input)
            calibration = {
                "lambda_other": other_rate,
                "selection_method": "supplied in experiment_input.json; calibration search skipped",
                "candidate_trace": [],
            }
        _record_stage(output, manifest, "calibration", "complete")

        final_runs = {
            "pivot": _simulate_batch("pivot", pivot_rate, graph_batches["pivot"], config, "final"),
            "other": _simulate_batch("other", other_rate, graph_batches["other"], config, "final"),
        }
        for role, runs in final_runs.items():
            role_dir = output / "epidemy_simulations" / role
            for run in runs:
                epidemy_simulator.save_trajectory(
                    run,
                    role_dir,
                    role=role,
                    graph_id=run["graph_id"],
                    extensive_generation=config["extensive_generation"],
                    spline_alpha=None
                )
        _record_stage(output, manifest, "final_simulations", "complete")

        shared = config["parameters"]["shared"]
        if pivot_calibration is None:
            checks = {
                "pivot": fair_control_adapter.check_peak_time_consistency(
                    final_runs["pivot"], pivot_rate, config["smoothing_window"]
                ),
                "other": fair_control_adapter.check_peak_time_consistency(
                    final_runs["other"], other_rate, config["smoothing_window"]
                ),
            }
            if any(not item["consistent"] for item in checks.values()):
                raise fair_control_adapter.CalibrationError(
                    "FUNCTIONAL ANALYSIS TECHNIQUES REQUIRED: final peak-time consistency failed"
                )
            calibration["peak_time_checks"] = checks
            pivot_peaks = checks["pivot"]["peak_times"]
            calibration["pivot_average_first_peak"] = {
                "time": sum(item["time"] for item in pivot_peaks) / len(pivot_peaks),
                "height": sum(item["height"] for item in pivot_peaks) / len(pivot_peaks),
            }
            pivot_exclusions = checks["pivot"]["outlier_graph_ids"]
            other_exclusions = checks["other"]["outlier_graph_ids"]
        else:
            pivot_exclusions = calibration["pivot_outlier_graph_ids"]
            other_exclusions = calibration["other_outlier_graph_ids"]
        calibration["effective_seeds"] = {
            role: {run["graph_id"]: run["parameters"]["seed"] for run in runs}
            for role, runs in final_runs.items()
        }
        manifest["effective_seeds"]["final_simulations"] = calibration["effective_seeds"]
        manifest["effective_seeds"]["calibration_candidates"] = {
            f"{row['phase']}:{row['lambda_other']:.10g}": row.get("effective_seeds", {})
            for row in calibration.get("candidate_trace", [])
        }
        fair_control_adapter.save_calibration_outputs(
            output / "calibration", calibration, final_runs["pivot"], final_runs["other"],
            pivot_exclusions=pivot_exclusions, other_exclusions=other_exclusions,
        )
        exclusions = {"pivot": pivot_exclusions, "other": other_exclusions}
        wave_records, wave_summaries = wave_finder.analyze_and_save_batch(
            final_runs, output / "wave_analysis", recovery_rate=float(shared["mu"]),
            immunity_loss_rate=float(shared["eta"]),
            smoothing_window=config["smoothing_window"], exclusions=exclusions,
            t_wave_multiplier=float(config["t_wave_multiplier"]),
        )
        wave_map = {role: {row["graph_id"]: row for row in records}
                    for role, records in wave_records.items()}
        analyzed = {
            role: [{**run,
                    "wave": wave_map[role][run["graph_id"]]["wave"],
                    "early_extinction": wave_map[role][run["graph_id"]]["early_extinction"]}
                   for run in runs]
            for role, runs in final_runs.items()
        }
        statistics = tester.analyze_runs(
            analyzed["pivot"], analyzed["other"],
            pivot_exclusions=pivot_exclusions, other_exclusions=other_exclusions,
            recovery_rate=float(shared["mu"]), immunity_loss_rate=float(shared["eta"]),
            bootstrap_resamples=config["bootstrap_resamples"], bootstrap_seed=bootstrap_seed,
            t_wave_multiplier=float(config["t_wave_multiplier"]),
        )
        _write_json(output / "statistics" / "statistics.json", statistics)
        _record_stage(output, manifest, "wave_analysis", "complete")
        _record_stage(output, manifest, "statistics", "complete")

        manifest["elapsed_seconds"] = time.monotonic() - started
        manifest["status"] = "complete"
        manifest["completed_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
        report = {
            "effective_configuration": config, "manifest": manifest,
            "graph_summaries": graph_summaries, "calibration": calibration,
            "statistics": statistics, "wave_summaries": wave_summaries,
            "wave_records": wave_records,
            "calibration_overlay_path": str(output / "calibration" / "calibration_overlay.png"),
        }
        tester.write_results_pdf(output / "results.pdf", report,
                                 output / "calibration" / "calibration_overlay.png")
        _record_stage(output, manifest, "report", "complete")
        manifest["status"] = "complete"
        _write_json(output / "manifest.json", manifest)
        (output / "COMPLETE").write_text(f"Completed {manifest['completed_at']}\n", encoding="utf-8")
        return output
    except Exception as error:
        manifest["status"] = "failed"
        manifest["failure"] = {"type": type(error).__name__, "message": str(error),
                               "traceback": traceback.format_exc()}
        manifest["elapsed_seconds"] = time.monotonic() - started
        _write_json(output / "manifest.json", manifest)
        raise


def main() -> int:
    """Read the one input JSON argument and start the workflow."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_json", nargs="?", type=Path, default=DEFAULT_INPUT,
                        help="one experiment input JSON file")
    args = parser.parse_args()
    try:
        print(run_experiment(args.input_json))
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
