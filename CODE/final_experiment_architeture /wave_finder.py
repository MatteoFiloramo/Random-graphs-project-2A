"""Landmark detection and second-wave ratio from pre-smoothed run trajectories."""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence


PEAK_NEIGHBOR_TIME_UNITS = 2.0
SEARCH_WINDOW_IN_T_WAVE = 2.2        # Last trough m_i must satisfy t(m_i) <= 2.2 * T_wave
EARLY_STOP_RISE = 0.05               # Stop early if y(M_i) - y(m_i) >= 5% of population (0.05)
MIN_RELATIVE_PROMINENCE = 0.02       # Ignore micro-ripples smaller than 2% of first-wave height


def _infer_time_step(times: Sequence[float], params: Mapping) -> float:
    if "time_step" in params and float(params["time_step"]) > 0:
        return float(params["time_step"])
    if len(times) >= 2:
        dt = float(times[1]) - float(times[0])
        if math.isfinite(dt) and dt > 0:
            return dt
    return 1.0


def _first_local_peak_index(values: Sequence[float], radius_samples: int) -> int | None:
    """Return the first index that is a local maximum over +/- radius_samples."""
    n = len(values)
    for i in range(n):
        left = max(0, i - radius_samples)
        right = min(n - 1, i + radius_samples)
        center = float(values[i])
        window_slice = [float(values[j]) for j in range(left, right + 1)]
        if center >= max(window_slice) and any(center > v for v in window_slice):
            return i
    return None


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
    smoothing_window: int | None = None,
) -> dict:
    """Detect landmarks (M0, P1, M1, P2) and second-wave ratio R on a spline-smoothed trajectory.

    After P1, pairs consecutive local minima m_i (with t(m_i) <= 3 * T_wave) with the
    next subsequent local maximum M_i (allowing M_i to occur after 3 * T_wave), records
    each upward distance y(M_i) - y(m_i), stops immediately if a pair reaches >= 0.05
    (5% of total population), and otherwise selects the largest recorded rise.
    """
    if infection_rate <= 0 or recovery_rate <= 0 or immunity_loss_rate <= 0:
        raise ValueError("wave analysis requires positive lambda, mu, and eta")
    times = [float(t) for t in trajectory["times"]]
    smooth = [float(y) for y in trajectory["infected_fractions"]]
    if len(times) != len(smooth) or not smooth:
        raise ValueError("trajectory must have equally sized, nonempty times and values")
    if any(not math.isfinite(x) for x in smooth):
        raise ValueError("trajectory contains non-finite infected values")

    params = trajectory.get("parameters", {})
    time_step = _infer_time_step(times, params)

    t_wave = (1.0 / float(recovery_rate)) + (1.0 / float(immunity_loss_rate))
    t_limit = SEARCH_WINDOW_IN_T_WAVE * t_wave

    spline_alpha = params.get("spline_alpha")
    n_splines = params.get("n_splines")
    spline_q = params.get("spline_q")
    spline_desc = (
        f"B-splines (alpha={spline_alpha}, n={n_splines}, q={spline_q})"
        if spline_alpha is not None
        else "penalized_cubic_bsplines"
    )
    result = {
        "smoothing_method": params.get("smoothing_method", "penalized_cubic_bsplines"),
        "smoothing_window": spline_desc,
        "smoothing_window_source": "penalized_cubic_bsplines",
        "t_wave": t_wave,
        "trough_search_horizon_from_zero": t_limit,
        "smoothed_values": smooth,
        "smoothed_times": times,
        "residual_sigma": 0.0,
        "landmarks": {},
        "prominence_threshold": 0.0,
        "second_wave_status": "no_first_peak",
        "R": 0.0,
    }

    radius = max(1, int(round(PEAK_NEIGHBOR_TIME_UNITS / time_step)))
    p1 = _first_local_peak_index(smooth, radius)
    if p1 is None or p1 == 0:
        result["second_wave_status"] = (
            "trajectory_extinct" if trajectory.get("extinction_time") is not None
            else "no_first_peak"
        )
        return result

    maxima, minima = _stationary_points(smooth)
    m0 = 0
    raw_y0 = trajectory.get(
        "initial_infected_fraction",
        params.get("initial_infected_fraction", smooth[m0]),
    )
    y0 = float(raw_y0) if raw_y0 is not None else smooth[m0]
    first_height = smooth[p1] - y0
    landmarks = {
        "M0": {"index": m0, "time": times[m0], "value": y0},
        "P1": _landmark(p1, times, smooth),
    }

    if first_height <= 1e-4:
        result["landmarks"] = landmarks
        result["second_wave_status"] = (
            "trajectory_extinct" if trajectory.get("extinction_time") is not None
            else "nonpositive_first_wave_height"
        )
        return result

    prominence_threshold = MIN_RELATIVE_PROMINENCE * first_height
    result["prominence_threshold"] = prominence_threshold

    # Collect all local minima m_i after P1 whose time is <= 3 * T_wave,
    # and all local maxima M_j after P1 across the trajectory (so the peak paired
    # with the last trough before 3 * T_wave can lie after 3 * T_wave).
    ext_time = trajectory.get("extinction_time")
    max_active_time = float(ext_time) if ext_time is not None else float("inf")

    troughs_after_p1 = [
        idx for idx in minima
        if idx > p1 and times[idx] <= t_limit and times[idx] <= max_active_time
    ]
    peaks_after_p1 = [
        idx for idx in maxima
        if idx > p1 and times[idx] <= max_active_time
    ]

    if not troughs_after_p1:
        result["landmarks"] = landmarks
        result["second_wave_status"] = "missing_required_trough"
        return result

    candidate_waves: list[tuple[float, int, int]] = []
    for m_idx in troughs_after_p1:
        next_peaks = [p_idx for p_idx in peaks_after_p1 if p_idx > m_idx]
        if not next_peaks:
            continue
        peak_idx = next_peaks[0]
        rise = smooth[peak_idx] - smooth[m_idx]
        candidate_waves.append((rise, m_idx, peak_idx))
        if rise >= EARLY_STOP_RISE:
            break

    if not candidate_waves:
        landmarks["M1"] = _landmark(troughs_after_p1[-1], times, smooth)
        result["landmarks"] = landmarks
        result["second_wave_status"] = (
            "trajectory_extinct" if trajectory.get("extinction_time") is not None
            else "no_significant_second_peak"
        )
        return result

    best_rise, best_m1, best_p2 = max(candidate_waves, key=lambda item: item[0])
    landmarks["M1"] = _landmark(best_m1, times, smooth)
    result["landmarks"] = landmarks

    if best_rise <= prominence_threshold:
        result["second_wave_status"] = (
            "trajectory_extinct" if trajectory.get("extinction_time") is not None
            else "no_significant_second_peak"
        )
        return result

    landmarks["P2"] = _landmark(best_p2, times, smooth)
    landmarks["P2_prominence"] = best_rise
    result["R"] = best_rise / first_height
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
    smoothing_window: int | None = None,
    exclusions: Mapping[str, Sequence[str]],
    t_wave_multiplier: float,
) -> tuple[dict, dict]:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    all_records, summaries = {}, {}
    for role, runs in role_runs.items():
        excluded_ids = set(exclusions.get(role, []))
        records = []
        for run in runs:
            parameters = run["parameters"]
            wave = analyze_trajectory(
                run,
                infection_rate=parameters["infection_rate_lambda"],
                recovery_rate=recovery_rate,
                immunity_loss_rate=immunity_loss_rate,
                smoothing_window=smoothing_window,
            )
            records.append({
                "role": role,
                "graph_id": run["graph_id"],
                "wave": wave,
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