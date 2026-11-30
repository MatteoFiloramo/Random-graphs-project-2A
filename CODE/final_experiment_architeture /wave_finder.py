"""Landmark detection and second-wave ratio from pre-smoothed run trajectories."""

from __future__ import annotations

import csv
import json
import math
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence


PEAK_NEIGHBOR_TIME_UNITS = 2.0
T_WAVE_MULTIPLIER = 2.5              # Provisional default based on saved inter-peak delays
MIN_RELATIVE_PROMINENCE = 0.02       # Minimum rise as a fraction of first-wave height
INITIAL_INFECTED_FRACTION = 0.01


def _local_maximum_indices(values: Sequence[float]) -> list[int]:
    """Return one representative index for each strict local-maximum plateau.

    A plateau is collapsed to its left-middle sample. Endpoints are not treated
    as local maxima because their missing neighbour does not establish a peak.
    """
    maxima: list[int] = []
    n = len(values)
    index = 1
    while index < n - 1:
        plateau_end = index
        while (
            plateau_end + 1 < n
            and math.isclose(
                float(values[plateau_end + 1]),
                float(values[index]),
                rel_tol=0.0,
                abs_tol=1e-12,
            )
        ):
            plateau_end += 1
        if (
            float(values[index]) > float(values[index - 1]) + 1e-12
            and plateau_end < n - 1
            and float(values[plateau_end]) > float(values[plateau_end + 1]) + 1e-12
        ):
            maxima.append((index + plateau_end) // 2)
        index = plateau_end + 1
    return maxima


def _first_local_peak_index(
    values: Sequence[float],
    times: Sequence[float],
    radius_time_units: float,
) -> int | None:
    """Return the first local maximum that dominates its physical-time window."""
    for index in _local_maximum_indices(values):
        left = bisect_left(times, float(times[index]) - radius_time_units)
        right = bisect_right(times, float(times[index]) + radius_time_units)
        if float(values[index]) >= max(float(value) for value in values[left:right]):
            return index
    return None


def _trajectory_extinction_time(trajectory: Mapping, times: Sequence[float]) -> float | None:
    """Read an exact extinction time, falling back to the first recorded zero count."""
    raw_time = trajectory.get("extinction_time")
    if raw_time is not None:
        value = float(raw_time)
        if not math.isfinite(value) or value < 0:
            raise ValueError("extinction_time must be finite and non-negative")
        return value
    counts = trajectory.get("infected_counts")
    if counts is not None:
        if len(counts) != len(times):
            raise ValueError("infected_counts must have the same length as times")
        for time, count in zip(times, counts):
            if float(count) == 0.0:
                return float(time)
    return None


def analyze_trajectory(
    trajectory: Mapping,
    *,
    infection_rate: float,
    recovery_rate: float,
    immunity_loss_rate: float,
    smoothing_window: int | None = None,
    t_wave_multiplier: float = T_WAVE_MULTIPLIER,
) -> dict:
    """Detect the strongest post-P1 rise in a bounded, spline-smoothed trajectory.

    Each candidate local maximum in (t(P1), t(P1)+t_wave_multiplier*T_wave]
    is compared with the global minimum from P1 through that candidate. Ties in
    minima use the earliest time; ties between candidate rises use the earliest
    peak. A trajectory is not assigned R=0 merely because its observation window
    ended before the requested search window was complete. Early extinction uses
    the same multiplier and deadline; without a valid P1, any extinct trajectory
    is marked as an early extinction because no P1 anchor exists. Under the
    project convention, every early extinction is assigned R=0, even if a
    significant temporary second-wave candidate appeared before extinction;
    its candidate ratio is retained separately as ``detected_R``.
    """
    rates = (infection_rate, recovery_rate, immunity_loss_rate)
    if any(not math.isfinite(float(rate)) or float(rate) <= 0 for rate in rates):
        raise ValueError("wave analysis requires finite positive lambda, mu, and eta")
    if not math.isfinite(t_wave_multiplier) or t_wave_multiplier <= 0:
        raise ValueError("t_wave_multiplier must be finite and positive")
    times = [float(t) for t in trajectory["times"]]
    smooth = [float(y) for y in trajectory["infected_fractions"]]
    if len(times) != len(smooth) or not smooth:
        raise ValueError("trajectory must have equally sized, nonempty times and values")
    if any(not math.isfinite(time) for time in times):
        raise ValueError("trajectory times must be finite")
    if any(right <= left for left, right in zip(times, times[1:])):
        raise ValueError("trajectory times must be strictly increasing")
    if any(not math.isfinite(x) for x in smooth):
        raise ValueError("trajectory contains non-finite infected values")
    if any(value < 0.0 or value > 1.0 for value in smooth):
        raise ValueError("infected fractions must lie in [0, 1]")

    params = trajectory.get("parameters", {})
    t_wave = (1.0 / float(recovery_rate)) + (1.0 / float(immunity_loss_rate))
    search_duration = float(t_wave_multiplier) * t_wave
    if not math.isfinite(t_wave) or not math.isfinite(search_duration):
        raise ValueError("rates and t_wave_multiplier must give a finite T_wave window")
    extinction_time = _trajectory_extinction_time(trajectory, times)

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
        "t_wave_multiplier": float(t_wave_multiplier),
        "search_window_duration": search_duration,
        "search_window_start": None,
        "search_window_end": None,
        "search_window_observed_end": None,
        "search_window_complete": None,
        "early_extinction_cutoff": None,
        "early_extinction_anchor": None,
        "early_extinction": False,
        "first_wave_valid": False,
        "smoothed_values": smooth,
        "smoothed_times": times,
        "residual_sigma": 0.0,
        "landmarks": {},
        "prominence_threshold": 0.0,
        "candidate_peak_count": 0,
        "second_wave_status": "no_first_peak",
        "R": 0.0,
        "detected_R": None,
        "R_zero_reason": "no_valid_first_peak",
    }

    p1 = _first_local_peak_index(smooth, times, PEAK_NEIGHBOR_TIME_UNITS)
    if (
        p1 is None
        or p1 == 0
        or (extinction_time is not None and times[p1] > extinction_time)
    ):
        result["early_extinction_anchor"] = "no_valid_first_peak"
        result["early_extinction"] = is_early_extinction(
            trajectory, recovery_rate, immunity_loss_rate, t_wave_multiplier,
            first_peak_time=None, first_wave_valid=False,
        )
        if result["early_extinction"]:
            result["second_wave_status"] = "early_extinction_no_first_peak"
            result["R_zero_reason"] = "early_extinction"
        elif extinction_time is not None:
            result["second_wave_status"] = "trajectory_extinct"
        return result

    m0 = 0
    raw_y0 = trajectory.get(
        "initial_infected_fraction",
        params.get("initial_infected_fraction", INITIAL_INFECTED_FRACTION),
    )
    y0_metadata = float(raw_y0) if raw_y0 is not None else INITIAL_INFECTED_FRACTION
    if not math.isfinite(y0_metadata) or not 0.0 <= y0_metadata <= 1.0:
        raise ValueError("initial infected fraction must be finite and in [0, 1]")
    if not math.isclose(y0_metadata, INITIAL_INFECTED_FRACTION, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError(
            "this wave measure is defined for initial_infected_fraction=0.01"
        )
    y0 = INITIAL_INFECTED_FRACTION
    first_height = smooth[p1] - y0
    landmarks = {
        "M0": {"index": m0, "time": times[m0], "value": y0},
        "P1": _landmark(p1, times, smooth),
    }

    if first_height <= 1e-4:
        result["landmarks"] = landmarks
        result["early_extinction_anchor"] = "no_valid_first_wave"
        result["early_extinction"] = is_early_extinction(
            trajectory, recovery_rate, immunity_loss_rate, t_wave_multiplier,
            first_peak_time=None, first_wave_valid=False,
        )
        result["second_wave_status"] = (
            "early_extinction_no_first_wave" if result["early_extinction"]
            else "nonpositive_first_wave_height"
        )
        result["R_zero_reason"] = (
            "early_extinction" if result["early_extinction"] else "invalid_first_wave"
        )
        return result

    result["first_wave_valid"] = True
    prominence_threshold = MIN_RELATIVE_PROMINENCE * first_height
    result["prominence_threshold"] = prominence_threshold

    p1_time = times[p1]
    window_end = p1_time + search_duration
    if not math.isfinite(window_end):
        raise ValueError("search window endpoint must be finite")
    result["early_extinction_cutoff"] = window_end
    result["early_extinction_anchor"] = "P1"
    result["early_extinction"] = is_early_extinction(
        trajectory, recovery_rate, immunity_loss_rate, t_wave_multiplier,
        first_peak_time=p1_time, first_wave_valid=True,
    )
    result["R_zero_reason"] = (
        "early_extinction" if result["early_extinction"] else "no_accepted_second_peak"
    )
    tolerance = 1e-10 * max(1.0, abs(window_end))
    observed_end = min(window_end, times[-1])
    if extinction_time is not None:
        observed_end = min(observed_end, extinction_time)
    extinct_in_window = (
        extinction_time is not None
        and extinction_time >= p1_time - tolerance
        and extinction_time <= window_end + tolerance
    )
    window_complete = (
        times[-1] > window_end + tolerance
        or (
            extinct_in_window
            and times[-1] >= extinction_time - tolerance
        )
    )
    result.update({
        "search_window_start": p1_time,
        "search_window_end": window_end,
        "search_window_observed_end": observed_end,
        "search_window_complete": window_complete,
    })

    maxima = _local_maximum_indices(smooth)
    candidate_peaks = [
        index for index in maxima
        if index > p1
        and times[index] <= window_end + tolerance
        and (extinction_time is None or times[index] <= extinction_time + tolerance)
    ]
    result["candidate_peak_count"] = len(candidate_peaks)

    candidate_waves: list[tuple[float, int, int]] = []
    for peak_index in candidate_peaks:
        minimum_index = min(
            range(p1, peak_index + 1),
            key=lambda index: smooth[index],
        )
        rise = smooth[peak_index] - smooth[minimum_index]
        candidate_waves.append((rise, minimum_index, peak_index))

    if candidate_waves:
        best_rise, best_m1, best_p2 = max(
            candidate_waves, key=lambda item: item[0]
        )
        landmarks["M1"] = _landmark(best_m1, times, smooth)
        result["best_candidate"] = {
            "P2": _landmark(best_p2, times, smooth),
            "rise": best_rise,
        }
    else:
        observed_end_index = bisect_right(times, observed_end + tolerance) - 1
        if observed_end_index >= p1:
            minimum_index = min(
                range(p1, observed_end_index + 1),
                key=lambda index: smooth[index],
            )
            landmarks["M1"] = _landmark(minimum_index, times, smooth)
        best_rise = None
        best_p2 = None

    result["landmarks"] = landmarks

    if not window_complete:
        result["second_wave_status"] = "incomplete_search_window"
        result["R"] = None
        result["R_zero_reason"] = "incomplete_search_window"
        return result

    if not candidate_waves:
        result["second_wave_status"] = (
            "trajectory_extinct" if extinct_in_window
            else "no_local_maximum_in_search_window"
        )
        if not result["early_extinction"]:
            result["R_zero_reason"] = "no_candidate_second_peak"
        return result

    if best_rise < prominence_threshold:
        result["second_wave_status"] = (
            "trajectory_extinct" if extinct_in_window
            else "no_significant_second_peak"
        )
        if not result["early_extinction"]:
            result["R_zero_reason"] = "second_peak_below_threshold"
        return result

    landmarks["P2"] = _landmark(best_p2, times, smooth)
    landmarks["P2_prominence"] = best_rise
    result["landmarks"] = landmarks
    result["detected_R"] = best_rise / first_height
    # A significant second wave takes precedence over a later extinction in
    # the search window; early extinction is descriptive only.
    result["early_extinction"] = False
    result["R"] = result["detected_R"]
    result["R_zero_reason"] = None
    result["second_wave_status"] = "significant_second_wave"
    return result


def _landmark(index: int, times: Sequence[float], values: Sequence[float]) -> dict:
    return {"index": index, "time": times[index], "value": values[index]}


def is_early_extinction(
    trajectory: Mapping,
    recovery_rate: float,
    immunity_loss_rate: float,
    t_wave_multiplier: float = 1.0,
    *,
    first_peak_time: float | None = None,
    first_wave_valid: bool = False,
) -> bool:
    """Classify extinction before the shared P1-anchored wave horizon.

    An extinct trajectory without a valid first wave is marked early because it
    has no P1 from which to define the horizon. Otherwise the strict deadline is
    ``first_peak_time + t_wave_multiplier*T_wave``.
    """
    rates = (recovery_rate, immunity_loss_rate)
    if any(not math.isfinite(float(rate)) or float(rate) <= 0 for rate in rates):
        raise ValueError("recovery and immunity-loss rates must be finite and positive")
    if not math.isfinite(t_wave_multiplier) or t_wave_multiplier <= 0:
        raise ValueError("t_wave_multiplier must be finite and positive")
    times = [float(time) for time in trajectory["times"]]
    extinction_time = _trajectory_extinction_time(trajectory, times)
    if extinction_time is None:
        return False
    if not first_wave_valid or first_peak_time is None:
        return True
    first_peak_time = float(first_peak_time)
    if not math.isfinite(first_peak_time):
        raise ValueError("first_peak_time must be finite")
    cutoff = first_peak_time + t_wave_multiplier * (
        1.0 / float(recovery_rate) + 1.0 / float(immunity_loss_rate)
    )
    if not math.isfinite(cutoff):
        raise ValueError("early-extinction cutoff must be finite")
    return extinction_time < cutoff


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
    rates = (recovery_rate, immunity_loss_rate)
    if any(not math.isfinite(float(rate)) or float(rate) <= 0 for rate in rates):
        raise ValueError("recovery and immunity-loss rates must be finite and positive")
    if not math.isfinite(t_wave_multiplier) or t_wave_multiplier <= 0:
        raise ValueError("t_wave_multiplier must be finite and positive")
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    all_records, summaries = {}, {}
    for role, runs in role_runs.items():
        # `exclusions` records calibration peak-selection outliers only.
        # They remain in wave analysis and all final batch summaries.
        excluded_ids = set()
        records = []
        for run in runs:
            parameters = run["parameters"]
            wave = analyze_trajectory(
                run,
                infection_rate=parameters["infection_rate_lambda"],
                recovery_rate=recovery_rate,
                immunity_loss_rate=immunity_loss_rate,
                smoothing_window=smoothing_window,
                t_wave_multiplier=t_wave_multiplier,
            )
            if wave["second_wave_status"] == "incomplete_search_window":
                raise ValueError(
                    f"{role}/{run['graph_id']} ends at t={run['times'][-1]:g}, but "
                    f"the complete search window ending at "
                    f"t={wave['search_window_end']:g} is not established; extend "
                    "the trajectory beyond the window or "
                    "choose a shorter t_wave_multiplier"
                )
            records.append({
                "role": role,
                "graph_id": run["graph_id"],
                "wave": wave,
                "early_extinction": wave["early_extinction"],
                "excluded": run["graph_id"] in excluded_ids,
                "exclusion_reason": "first-peak-time outlier" if run["graph_id"] in excluded_ids else None,
                "trajectory_status": run["status"],
            })
        all_records[role] = records
        included = records
        summaries[role] = {
            "count": len(included),
            "early_extinctions": sum(record["early_extinction"] for record in included),
            "status_counts": dict(Counter(record["wave"]["second_wave_status"] for record in included)),
            "mean_R_all_nonexcluded": (
                sum(record["wave"]["R"] for record in included) / len(included) if included else None
            ),
        }
    for role, records in all_records.items():
        (directory / f"{role}_wave_metrics.json").write_text(
            json.dumps({
                "schema_version": 2,
                "detector": "p1_anchored_global_minimum_rise",
                "t_wave_multiplier": float(t_wave_multiplier),
                "records": records,
                "summary": summaries[role],
            }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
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
