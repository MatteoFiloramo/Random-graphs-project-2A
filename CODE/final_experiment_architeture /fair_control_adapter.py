"""Calibration of the comparison infection rate against a pivot graph batch."""

from __future__ import annotations

import math
import csv
from typing import Callable, Mapping, Sequence
from pathlib import Path

try:
    from .wave_finder import centered_moving_average
except ImportError:  # direct script execution
    from wave_finder import centered_moving_average


class CalibrationError(RuntimeError):
    pass


def _mean_curve(runs: Sequence[Mapping]) -> list[float]:
    if not runs:
        raise CalibrationError("no trajectories are available for calibration")
    length = len(runs[0]["infected_fractions"])
    if any(len(run["infected_fractions"]) != length for run in runs):
        raise CalibrationError("calibration trajectories do not share one time grid")
    return [sum(run["infected_fractions"][i] for run in runs) / len(runs)
            for i in range(length)]


def _first_peak(run: Mapping, rate: float, smoothing_window: int | None) -> tuple[float, float] | None:
    window = smoothing_window or max(1, math.floor(0.2 * (1.0 / rate + 1.0)))
    values, times = centered_moving_average(run["infected_fractions"], window)
    if len(values) < 2:
        return None
    if values[0] > values[1]:
        return times[0], values[0]
    for index in range(1, len(values) - 1):
        left = values[index - 1]
        right = values[index + 1]
        if values[index] >= left and values[index] >= right and (values[index] > left or values[index] > right):
            return times[index], values[index]
    return None


def _consistency(runs: Sequence[Mapping], rate: float, window: int | None) -> tuple[bool, list[dict], list[str]]:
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
    mean_time = sum(row["time"] for row in peaks) / len(peaks)
    retained = [row for row in peaks if abs(row["time"] - mean_time) <= 2.0]
    outliers = [row["graph_id"] for row in peaks if abs(row["time"] - mean_time) > 2.0]
    outliers.extend(missing)
    return len(retained) / max(1, len(runs)) >= 0.95, peaks, outliers


def check_peak_time_consistency(runs: Sequence[Mapping], rate: float, window: int | None) -> dict:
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


def _average_peak(curve: Sequence[float], window: int | None, rate: float) -> tuple[int, float, float]:
    smooth_window = window or max(1, math.floor(0.2 * (1.0 / rate + 1.0)))
    smoothed, times = centered_moving_average(curve, smooth_window)
    index = max(range(len(smoothed)), key=smoothed.__getitem__)
    return index, times[index], smoothed[index]


def _candidate_record(
    rate: float,
    runs: Sequence[Mapping],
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
    other_curve = _mean_curve(retained_runs)
    peak_index, peak_time, peak_height = _average_peak(other_curve, window, rate)
    target_index, target_time, target_height = target
    shared_length = min(len(pivot_curve), len(other_curve))
    # T_peak is a physical time on the unit grid. Include the samples strictly
    # before it, rather than using the smoothed-array index (which is shifted
    # by half a sample for an even moving-average window).
    stop = min(shared_length, max(math.ceil(target_time), 1))
    mse = sum((pivot_curve[i] - other_curve[i]) ** 2 for i in range(stop)) / stop
    if phase == "coarse":
        matched = abs(peak_height - target_height) < 0.005 and abs(peak_time - target_time) < 5.0
    else:
        matched = abs(peak_height - target_height) < 0.0025 and abs(peak_time - target_time) < 2.0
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
    smoothing_window: int | None,
) -> dict:
    """Run the specified coarse and fine peak-height/time search."""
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
    pivot_curve = _mean_curve(retained_pivot)
    peak_index, peak_time, peak_height = _average_peak(pivot_curve, smoothing_window, lambda_pivot)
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
            rate, simulate_other(rate), pivot_curve, target, smoothing_window, "coarse"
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
            rate, simulate_other(rate), pivot_curve, target, smoothing_window, "fine"
        )
        trace.append(record)
        fine_records.append(record)
    selected = next((row for row in fine_records if row["matched"]), None)
    if selected is None:
        selected = min(fine_records, key=lambda row: row["mean_squared_error"])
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
            else "calibrated; minimum-MSE fine-grid candidate",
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
            axis.plot(range(len(runs[0]["infected_fractions"])), _mean_curve(runs),
                      label=label, color=color)
    axis.set(title=f"Calibration overlay | selected lambda_other={record['lambda_other']:.4g}",
             xlabel="Time step", ylabel="Mean infected fraction")
    axis.set_ylim(bottom=0)
    axis.grid(True, color="#e4e9ee")
    axis.legend()
    figure.savefig(output / "calibration_overlay.png", dpi=140)
    plt.close(figure)
