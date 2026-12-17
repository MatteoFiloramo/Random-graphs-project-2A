"""Savitzky-Golay (degree 3) trajectory smoother for continuous-time SIRS."""

from __future__ import annotations

import math
from typing import Mapping, Sequence


def _invert_matrix(matrix: list[list[float]]) -> list[list[float]]:
    """Invert a small square matrix via Gauss-Jordan elimination with partial pivoting."""
    n = len(matrix)
    aug = [
        [float(matrix[r][c]) for c in range(n)] + [1.0 if r == c else 0.0 for c in range(n)]
        for r in range(n)
    ]
    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot_row][col]) < 1e-15:
            raise ValueError("singular Vandermonde matrix in Savitzky-Golay filter")
        aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
        pivot_val = aug[col][col]
        for j in range(col, 2 * n):
            aug[col][j] /= pivot_val
        for r in range(n):
            if r != col:
                factor = aug[r][col]
                if factor != 0.0:
                    for j in range(col, 2 * n):
                        aug[r][j] -= factor * aug[col][j]
    return [row[n:] for row in aug]


def _savgol_projection_matrix(window: int, polyorder: int = 3) -> list[list[float]]:
    """Compute the W x W polynomial least-squares projection matrix H = A (A^T A)^-1 A^T."""
    half = window // 2
    cols = polyorder + 1
    xs = [float(k - half) for k in range(window)]
    a = [[x ** p for p in range(cols)] for x in xs]

    ata = [
        [sum(a[k][i] * a[k][j] for k in range(window)) for j in range(cols)]
        for i in range(cols)
    ]
    ata_inv = _invert_matrix(ata)

    # B = (A^T A)^-1 A^T  (cols x window)
    b = [
        [sum(ata_inv[i][p] * a[k][p] for p in range(cols)) for k in range(window)]
        for i in range(cols)
    ]
    # H = A B  (window x window)
    return [
        [sum(a[r][p] * b[p][k] for p in range(cols)) for k in range(window)]
        for r in range(window)
    ]


def normalize_window(window: int, series_length: int | None = None) -> int:
    """Validate and normalize a smoothing window to a positive odd integer."""
    if isinstance(window, bool) or not isinstance(window, int) or window <= 0:
        raise ValueError("smoothing_window must be a positive integer")
    odd_window = window if window % 2 == 1 else window + 1
    if series_length is not None and series_length > 0 and odd_window > series_length:
        odd_window = series_length if series_length % 2 == 1 else max(1, series_length - 1)
    return odd_window


def savitzky_golay_cubic(
    values: Sequence[float],
    window: int,
    *,
    clip_non_negative: bool = True,
    upper_bound: float | None = None,
) -> list[float]:
    """Smooth a 1D sequence with a cubic (degree 3) Savitzky-Golay filter.

    Matches ``scipy.signal.savgol_filter(values, window, polyorder=3, mode='interp')``:
    interior samples use the symmetric central polynomial fit, while the first and
    last ``window // 2`` samples are evaluated from the boundary polynomial fits.
    Even window sizes are automatically incremented by 1 to stay symmetric.
    """
    raw = [float(v) for v in values]
    n = len(raw)
    if n == 0:
        return []
    if any(not math.isfinite(v) for v in raw):
        raise ValueError("values must contain only finite numbers")

    eff_window = normalize_window(window, series_length=n)
    polyorder = 3
    # A cubic fit on <= 3 points is exact interpolation (no smoothing possible).
    if eff_window <= polyorder:
        return list(raw)

    h = _savgol_projection_matrix(eff_window, polyorder=polyorder)
    half = eff_window // 2
    smoothed = [0.0] * n

    # Left boundary
    for i in range(half):
        row = h[i]
        smoothed[i] = sum(row[k] * raw[k] for k in range(eff_window))

    # Interior points
    center_row = h[half]
    for i in range(half, n - half):
        offset = i - half
        smoothed[i] = sum(center_row[k] * raw[offset + k] for k in range(eff_window))

    # Right boundary
    tail_offset = n - eff_window
    for r in range(half + 1, eff_window):
        row = h[r]
        smoothed[tail_offset + r] = sum(row[k] * raw[tail_offset + k] for k in range(eff_window))

    if clip_non_negative or upper_bound is not None:
        for i, val in enumerate(smoothed):
            if clip_non_negative and val < 0.0:
                val = 0.0
            if upper_bound is not None and val > upper_bound:
                val = upper_bound
            smoothed[i] = val

    return smoothed


def smooth_trajectory_dict(result: Mapping, window: int) -> dict:
    """Return a shallow copy of a simulator result with smoothed infection series."""
    updated = dict(result)
    if "infection_percentages" in result:
        updated["infection_percentages"] = savitzky_golay_cubic(
            result["infection_percentages"],
            window,
            clip_non_negative=True,
            upper_bound=100.0,
        )
    if "infected_fractions" in result:
        updated["infected_fractions"] = savitzky_golay_cubic(
            result["infected_fractions"],
            window,
            clip_non_negative=True,
            upper_bound=1.0,
        )
    params = dict(result.get("parameters", {}))
    params["smoothing_method"] = "savitzky_golay_deg3"
    params["smoothing_window"] = normalize_window(window)
    updated["parameters"] = params
    return updated
