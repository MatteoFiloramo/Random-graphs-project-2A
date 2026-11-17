"""Calibration of the comparison infection rate against a pivot graph batch."""

from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path
from typing import Callable, Mapping, Sequence


PEAK_NEIGHBOR_TIME_UNITS = 2.0


class CalibrationError(RuntimeError):
    pass


def _infer_time_step(times: Sequence[float]) -> float:
    """Infer positive sampling step ``dt`` from a trajectory time grid."""
    if len(times) < 2:
        return 1.0
    dt = float(times[1]) - float(times[0])
    if not math.isfinite(dt) or dt <= 0.0:
        raise CalibrationError("trajectory times must be strictly increasing")
    return dt


def _neighbor_radius_samples(times: Sequence[float], time_units: float = PEAK_NEIGHBOR_TIME_UNITS) -> int:
    """Convert a physical window (default 2.0 time units) into sample count ``round(2.0 / dt)``."""
    dt = _infer_time_step(times)
    return max(1, int(round(float(time_units) / dt)))


def _first_local_peak_index(
    values: Sequence[float],
    radius_samples: int,
) -> int | None:
    """Return the index of the first local maximum across ``+/- radius_samples``.

    An index ``i`` is accepted when ``values[i]`` is greater than or equal to all
    samples in ``[max(0, i - radius_samples), min(len(values) - 1, i + radius_samples)]``
    and strictly greater than at least one neighbor in that window (so flat constant
    lines are not falsely flagged as peaks).
    """
    n = len(values)
    if n == 0:
        return None
    for i in range(n):
        left = max(0, i - radius_samples)
        right = min(n - 1, i + radius_samples)
        center = float(values[i])
        window_slice = [float(values[j]) for j in range(left, right + 1)]
        if center >= max(window_slice) and any(center > v for v in window_slice):
            return i
    return None


def _trajectory_times(run: Mapping) -> list[float]:
    """Return the physical time grid of a trajectory (defaulting to unit steps)."""
    raw_times = run.get("times")
    if raw_times is not None:
        return [float(t) for t in raw_times]
    length = len(run.get("infected_fractions", []))
    return [float(i) for i in range(length)]


def _mean_curve(runs: Sequence[Mapping]) -> tuple[list[float], list[float]]:
    """Compute the pointwise mean smoothed curve and its shared time grid."""
    if not runs:
        raise CalibrationError("no trajectories are available for calibration")
    length = len(runs[0]["infected_fractions"])
    if any(len(run["infected_fractions"]) != length for run in runs):
        raise CalibrationError("calibration trajectories do not share one time grid")
    times = _trajectory_times(runs[0])
    mean_values = [
        sum(float(run["infected_fractions"][i]) for run in runs) / len(runs)
        for i in range(length)
    ]
    return times, mean_values


def _first_peak(
    run: Mapping,
    rate: float | None = None,
    smoothing_window: int | None = None,
) -> tuple[float, float] | None:
    """Find the first peak of an already-smoothed trajectory using a +/- 2 time-unit window."""
    values = [float(y) for y in run.get("infected_fractions", [])]
    if not values:
        return None
    times = _trajectory_times(run)
    if len(times) != len(values):
        raise CalibrationError("trajectory times and infected_fractions must have equal length")

    radius = _neighbor_radius_samples(times, PEAK_NEIGHBOR_TIME_UNITS)
    peak_idx = _first_local_peak_index(values, radius)
    if peak_idx is None:
        return None

    return float(times[peak_idx]), float(values[peak_idx])


def _consistency(
    runs: Sequence[Mapping],
    rate: float | None = None,
    window: int | None = None,
) -> tuple[bool, list[dict], list[str]]:
    peaks = []
    missing = []
    for run in runs:
        peak = _first_peak(run, rate, window)
        if peak is not None:
            peaks.append({"graph_id": run["graph_id"], "time": peak[0], "height": peak[1]})
        else:
            missing.append(run["graph_id"])

    if not peaks:
        raise CalibrationError("FUNCTIONAL ANALYSIS TECHNIQUES REQUIRED: no first peaks were found")

    times = [row["time"] for row in peaks]
    median_time = statistics.median(times)

    retained = [row for row in peaks if abs(row["time"] - median_time) <= 2.0]
    outliers = [row["graph_id"] for row in peaks if abs(row["time"] - median_time) > 2.0]
    outliers.extend(missing)

    return len(retained) / max(1, len(runs)) >= 0.95, peaks, outliers


def check_peak_time_consistency(
    runs: Sequence[Mapping],
    rate: float | None = None,
    window: int | None = None,
) -> dict:
    """Expose the architecture's 95%-within-two-time-units quality check."""
    consistent, peaks, outliers = _consistency(runs, rate, window)
    mean_time = sum(row["time"] for row in peaks) / len(peaks) if peaks else None
    return {
        "consistent": consistent,
        "mean_peak_time": mean_time,
        "peak_times": peaks,
        "outlier_graph_ids": outliers,
        "checked_run_count": len(runs),
    }


def _average_peak(
    times: Sequence[float],
    curve: Sequence[float],
    window: int | None = None,
    rate: float | None = None,
) -> tuple[int, float, float]:
    """Find the first peak on the mean smoothed curve using a +/- 2 time-unit window."""
    if not curve:
        raise CalibrationError("cannot find peak on empty curve")
    if len(times) != len(curve):
        raise CalibrationError("times and curve must have equal length")

    radius = _neighbor_radius_samples(times, PEAK_NEIGHBOR_TIME_UNITS)
    index = _first_local_peak_index(curve, radius)
    if index is None:
        index = max(range(len(curve)), key=curve.__getitem__)

    return index, float(times[index]), float(curve[index])


def _candidate_record(
    rate: float,
    runs: Sequence[Mapping],
    pivot_times: Sequence[float],
    pivot_curve: Sequence[float],
    target: tuple[int, float, float],
    window: int | None,
    phase: str,
) -> tuple[dict, list[Mapping]]:
    consistent, peaks, outliers = _consistency(runs, rate, window)
    if not consistent:
        raise CalibrationError(
            "FUNCTIONAL ANALYSIS TECHNIQUES REQUIRED: fewer than 95% of candidate "
            "first-peak times lie within +/-2 time units of their mean"
        )
    keep = set(outliers)
    retained_runs = [run for run in runs if run["graph_id"] not in keep]
    other_times, other_curve = _mean_curve(retained_runs)
    peak_index, peak_time, peak_height = _average_peak(other_times, other_curve, window, rate)
    target_index, target_time, target_height = target
    shared_length = min(len(pivot_curve), len(other_curve))

    # Compare trajectories strictly prior to the target physical peak time T_peak.
    stop = sum(1 for t in pivot_times[:shared_length] if float(t) < target_time)
    stop = min(shared_length, max(stop, 1))
    mse = sum((pivot_curve[i] - other_curve[i]) ** 2 for i in range(stop)) / stop

    if phase == "coarse":
        matched = abs(peak_height - target_height) < 0.02 and abs(peak_time - target_time) < 5.0
    else:
        matched = abs(peak_height - target_height) < 0.01 and abs(peak_time - target_time) < 2.0
    return ({
        "phase": phase, "lambda_other": rate,
        "peak_height": peak_height, "peak_time": peak_time,
        "height_difference": peak_height - target_height,
        "time_difference": peak_time - target_time,
        "mean_squared_error": mse, "matched": matched,
        "outlier_graph_ids": outliers,
        "retained_run_count": len(retained_runs),
        "effective_seeds": {run["graph_id"]: run["parameters"]["seed"] for run in runs},
    }, retained_runs)


def calibrate_lambda_other(
    *,
    lambda_pivot: float,
    pivot_runs: Sequence[Mapping],
    simulate_other: Callable[[float], Sequence[Mapping]],
    smoothing_window: int | None = None,
) -> dict:
    """Run the specified coarse and fine peak-height/time search on pre-smoothed trajectories."""
    pivot_consistent, pivot_peaks, pivot_outliers = _consistency(
        pivot_runs, lambda_pivot, smoothing_window
    )
    if not pivot_consistent:
        raise CalibrationError(
            "FUNCTIONAL ANALYSIS TECHNIQUES REQUIRED: fewer than 95% of pivot first-peak "
            "times lie within +/-2 time units of their mean"
        )
    pivot_outlier_set = set(pivot_outliers)
    retained_pivot = [run for run in pivot_runs if run["graph_id"] not in pivot_outlier_set]
    pivot_times, pivot_curve = _mean_curve(retained_pivot)
    peak_index, peak_time, peak_height = _average_peak(
        pivot_times, pivot_curve, smoothing_window, lambda_pivot
    )
    if peak_index == 0:
        raise CalibrationError("The model decays steadily, check the initial parameters again")
    if peak_height >= 1.0:
        raise CalibrationError("The epidemic diverges")
    target = (peak_index, peak_time, peak_height)
    trace: list[dict] = []

    coarse_start = math.floor(lambda_pivot * 10.0 + 0.5) / 10.0
    coarse_rates = []
    value = coarse_start
    while value >= 0.1 - 1e-9:
        coarse_rates.append(round(value, 10))
        value -= 0.1
    coarse_records = []
    for rate in coarse_rates:
        record, _ = _candidate_record(
            rate, simulate_other(rate), pivot_times, pivot_curve, target, smoothing_window, "coarse"
        )
        trace.append(record)
        coarse_records.append(record)
        if record["matched"]:
            break
    selected_coarse = next((row for row in coarse_records if row["matched"]), None)
    if selected_coarse is None:
        selected_coarse = min(coarse_records, key=lambda row: row["mean_squared_error"])
    center = selected_coarse["lambda_other"]
    fine_rates = [round(center + 0.05 - 0.01 * i, 10) for i in range(11)]
    fine_records = []
    for rate in fine_rates:
        if rate <= 0:
            continue
        record, _ = _candidate_record(
            rate, simulate_other(rate), pivot_times, pivot_curve, target, smoothing_window, "fine"
        )
        trace.append(record)
        fine_records.append(record)
    matched_fine = [row for row in fine_records if row["matched"]]
    if matched_fine:
        selected = min(matched_fine, key=lambda row: abs(row["height_difference"]))
    else:
        selected = min(fine_records, key=lambda row: abs(row["height_difference"]))
    selected_rate = selected["lambda_other"]
    selected_runs = simulate_other(selected_rate)
    final_consistent, final_peaks, other_outliers = _consistency(
        selected_runs, selected_rate, smoothing_window
    )
    if not final_consistent:
        raise CalibrationError(
            "FUNCTIONAL ANALYSIS TECHNIQUES REQUIRED: selected other-model first-peak "
            "times fail the 95% consistency check"
        )
    return {
        "lambda_other": selected_rate,
        "selection_method": "calibrated; fine-grid matched candidate" if selected["matched"]
            else "calibrated; minimum-height-diff fine-grid candidate",
        "pivot_average_first_peak": {"time": peak_time, "height": peak_height, "index": peak_index},
        "pivot_peak_times": pivot_peaks,
        "pivot_outlier_graph_ids": pivot_outliers,
        "other_selected_peak_times": final_peaks,
        "other_outlier_graph_ids": other_outliers,
        "candidate_trace": trace,
        "pivot_retained_count": len(retained_pivot),
    }


def save_calibration_outputs(
    directory: str | Path,
    calibration: Mapping,
    pivot_runs: Sequence[Mapping],
    other_runs: Sequence[Mapping],
    *,
    pivot_exclusions: Sequence[str],
    other_exclusions: Sequence[str],
) -> None:
    """Save the calibration record, candidate table, and mean-curve overlay."""
    import json
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output = Path(directory)
    output.mkdir(parents=True, exist_ok=True)
    record = dict(calibration)
    (output / "calibration.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    fields = ["phase", "lambda_other", "peak_height", "peak_time", "height_difference",
              "time_difference", "mean_squared_error", "matched", "retained_run_count"]
    with (output / "candidate_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(record.get("candidate_trace", []))

    pivot = [run for run in pivot_runs if run["graph_id"] not in set(pivot_exclusions)]
    other = [run for run in other_runs if run["graph_id"] not in set(other_exclusions)]
    figure, axis = plt.subplots(figsize=(9, 5), constrained_layout=True)
    for runs, label, color in ((pivot, "pivot", "#2468b4"), (other, "other", "#c0392b")):
        if runs:
            times, mean_vals = _mean_curve(runs)
            axis.plot(times, mean_vals, label=label, color=color)
    axis.set(title=f"Calibration overlay | selected lambda_other={record['lambda_other']:.4g}",
             xlabel="Time (units)", ylabel="Mean infected fraction")
    axis.set_ylim(bottom=0)
    axis.grid(True, color="#e4e9ee")
    axis.legend()
    figure.savefig(output / "calibration_overlay.png", dpi=140)
    plt.close(figure)
