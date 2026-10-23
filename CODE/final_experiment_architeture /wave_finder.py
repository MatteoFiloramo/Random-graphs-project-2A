"""Smoothing, landmark detection, and second-wave ratio from run trajectories."""

from __future__ import annotations

import math
import statistics
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence


def _window_for(rate: float, supplied: int | None) -> tuple[int, str]:
    if supplied is not None:
        if not isinstance(supplied, int) or supplied <= 0:
            raise ValueError("smoothing_window must be a positive integer")
        return supplied, "supplied"
    return max(1, math.floor(0.2 * (1.0 / rate + 1.0))), "derived"


def centered_moving_average(
    values: Sequence[float], window: int
) -> tuple[list[float], list[float]]:
    """Return edge-adjusted moving averages and their aligned sample times.

    Odd windows align to input sample times in the interior. Even windows
    align at the midpoint of their central samples. At either edge, average
    only the samples that exist and report the midpoint of those samples.
    """
    if window <= 0:
        raise ValueError("window must be positive")
    if not values:
        return [], []
    left = (window - 1) // 2
    right = window // 2
    smoothed, aligned_times = [], []
    for center in range(len(values)):
        start = max(0, center - left)
        stop = min(len(values), center + right + 1)
        smoothed.append(sum(values[start:stop]) / (stop - start))
        aligned_times.append((start + stop - 1) / 2.0)
    return smoothed, aligned_times


def _stationary_points(values: Sequence[float]) -> tuple[list[int], list[int]]:
    maxima: list[int] = []
    minima: list[int] = []
    if len(values) >= 2:
        if values[0] > values[1]:
            maxima.append(0)
        elif values[0] < values[1]:
            minima.append(0)
    for index in range(1, len(values) - 1):
        left, here, right = values[index - 1:index + 2]
        if here >= left and here >= right and (here > left or here > right):
            maxima.append(index)
        if here <= left and here <= right and (here < left or here < right):
            minima.append(index)
    return maxima, minima


def analyze_trajectory(
    trajectory: Mapping,
    *,
    infection_rate: float,
    recovery_rate: float,
    immunity_loss_rate: float,
    smoothing_window: int | None,
) -> dict:
    if infection_rate <= 0 or recovery_rate <= 0 or immunity_loss_rate <= 0:
        raise ValueError("wave analysis requires positive lambda, mu, and eta")
    times = [float(t) for t in trajectory["times"]]
    raw = [float(y) for y in trajectory["infected_fractions"]]
    if len(times) != len(raw) or not raw:
        raise ValueError("trajectory must have equally sized, nonempty times and values")
    if any(not math.isfinite(x) for x in raw):
        raise ValueError("trajectory contains non-finite infected values")
    window, window_source = _window_for(infection_rate, smoothing_window)
    smooth, aligned = centered_moving_average(raw, window)
    # The architecture asks for residuals over paired trajectory samples. Pair
    # the equal-length raw/smoothed vectors by index; preserve the separate
    # half-grid alignment for landmark times.
    residuals = [x - y for x, y in zip(raw, smooth)]
    sigma = statistics.pstdev(residuals) if residuals else 0.0
    maxima, minima = _stationary_points(smooth)
    result = {
        "smoothing_window": window,
        "smoothing_window_source": window_source,
        "smoothing_std_convention": "population standard deviation of raw minus smoothed values",
        "residual_pairing": "raw and smoothed vectors paired by sample index",
        "time_alignment": "centered; even-window samples align between central input samples; "
            "edge samples use the midpoint of available inputs",
        "smoothed_values": smooth,
        "smoothed_times": aligned,
        "residual_sigma": sigma,
        "landmarks": {},
        "prominence_threshold": 3.0 * sigma,
        "second_wave_status": "no_first_peak",
        "R": 0.0,
    }
    if not maxima:
        return result
    first_peak = maxima[0]
    before = [index for index in minima if index < first_peak]
    after = [index for index in minima if index > first_peak]
    if not before or not after:
        result["second_wave_status"] = "missing_required_trough"
        return result
    m0 = before[-1]
    p1 = first_peak
    current_trough = after[0]
    landmarks = {
        "M0": _landmark(m0, aligned, smooth),
        "P1": _landmark(p1, aligned, smooth),
    }
    second_peak = None
    for peak in (index for index in maxima if index > p1):
        troughs_between = [index for index in minima if current_trough < index < peak]
        for trough in troughs_between:
            if smooth[trough] < smooth[current_trough]:
                current_trough = trough
        prominence = smooth[peak] - smooth[current_trough]
        if prominence > 3.0 * sigma:
            second_peak = peak
            break
    landmarks["M1"] = _landmark(current_trough, aligned, smooth)
    result["landmarks"] = landmarks
    if second_peak is None:
        result["second_wave_status"] = (
            "trajectory_extinct" if trajectory.get("extinction_time") is not None
            else "no_significant_second_peak"
        )
        return result
    landmarks["P2"] = _landmark(second_peak, aligned, smooth)
    prominence = smooth[second_peak] - smooth[current_trough]
    landmarks["P2_prominence"] = prominence
    first_height = smooth[p1] - smooth[m0]
    second_height = prominence
    if first_height <= 0:
        result["second_wave_status"] = "nonpositive_first_wave_height"
        return result
    result["R"] = second_height / first_height
    result["second_wave_status"] = "significant_second_wave"
    return result


def _landmark(index: int, times: Sequence[float], values: Sequence[float]) -> dict:
    return {"index": index, "time": times[index], "value": values[index]}


def is_early_extinction(
    trajectory: Mapping,
    recovery_rate: float,
    immunity_loss_rate: float,
    t_wave_multiplier: float = 1.0,
) -> bool:
    """Classify zero infection before multiplier * (1/mu + 1/eta)."""
    if not math.isfinite(t_wave_multiplier) or t_wave_multiplier <= 0:
        raise ValueError("t_wave_multiplier must be finite and positive")
    threshold = t_wave_multiplier * (1.0 / recovery_rate + 1.0 / immunity_loss_rate)
    extinction_time = trajectory.get("extinction_time")
    if extinction_time is not None:
        return float(extinction_time) < threshold
    return any(float(t) < threshold and int(count) == 0
               for t, count in zip(trajectory["times"], trajectory["infected_counts"]))


def analyze_and_save_batch(
    role_runs: Mapping[str, Sequence[Mapping]],
    output_dir: str | Path,
    *,
    recovery_rate: float,
    immunity_loss_rate: float,
    smoothing_window: int | None,
    exclusions: Mapping[str, Sequence[str]],
    t_wave_multiplier: float,
) -> tuple[dict, dict]:
    """Analyze each role's saved trajectories and write wave JSON and CSV."""
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    all_records, summaries = {}, {}
    for role, runs in role_runs.items():
        excluded_ids = set(exclusions.get(role, []))
        records = []
        for run in runs:
            parameters = run["parameters"]
            wave = analyze_trajectory(
                run, infection_rate=parameters["infection_rate_lambda"],
                recovery_rate=recovery_rate, immunity_loss_rate=immunity_loss_rate,
                smoothing_window=smoothing_window,
            )
            records.append({
                "role": role, "graph_id": run["graph_id"], "wave": wave,
                "early_extinction": is_early_extinction(
                    run, recovery_rate, immunity_loss_rate, t_wave_multiplier
                ),
                "excluded": run["graph_id"] in excluded_ids,
                "exclusion_reason": "first-peak-time outlier" if run["graph_id"] in excluded_ids else None,
                "trajectory_status": run["status"],
            })
        all_records[role] = records
        included = [record for record in records if not record["excluded"]]
        summaries[role] = {
            "count": len(included),
            "early_extinctions": sum(record["early_extinction"] for record in included),
            "status_counts": dict(Counter(record["wave"]["second_wave_status"] for record in included)),
            "mean_R_all_nonexcluded": (
                sum(record["wave"]["R"] for record in included) / len(included) if included else None
            ),
        }
        (directory / f"{role}_wave_metrics.json").write_text(
            json.dumps({"schema_version": 1, "records": records, "summary": summaries[role]},
                       indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    with (directory / "wave_metrics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["role", "graph_id", "R", "second_wave_status", "residual_sigma",
                         "early_extinction", "excluded", "exclusion_reason"])
        for role, records in all_records.items():
            for record in records:
                wave = record["wave"]
                writer.writerow([role, record["graph_id"], wave["R"], wave["second_wave_status"],
                                 wave["residual_sigma"], record["early_extinction"],
                                 record["excluded"], record["exclusion_reason"] or ""])
    (directory / "exclusions.json").write_text(
        json.dumps({"schema_version": 1,
                    "pivot_graph_ids": sorted(exclusions.get("pivot", [])),
                    "other_graph_ids": sorted(exclusions.get("other", []))}, indent=2) + "\n",
        encoding="utf-8",
    )
    return all_records, summaries
