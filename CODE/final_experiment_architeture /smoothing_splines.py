"""Penalized cubic B-spline smoother for continuous-time SIRS trajectories."""

from __future__ import annotations

import math
from typing import Literal, Mapping, Sequence

import numpy as np

try:
    from scipy.interpolate import BSpline as _ScipyBSpline
except ImportError:  # pragma: no cover - fallback when SciPy is unavailable
    _ScipyBSpline = None


SPLINE_DEGREE = 3
KnotPlacement = Literal["exp", "const"]
VALID_KNOT_PLACEMENTS: tuple[KnotPlacement, ...] = ("exp", "const")


def _normalize_knot_placement(placement: str) -> KnotPlacement:
    """Validate and normalize knot placement strategy ('exp' or 'const')."""
    if not isinstance(placement, str):
        raise ValueError("knot_placement must be 'exp' or 'const'")
    normalized = placement.strip().lower()
    if normalized not in VALID_KNOT_PLACEMENTS:
        raise ValueError(f"knot_placement must be one of {VALID_KNOT_PLACEMENTS}, got {placement!r}")
    return normalized  # type: ignore[return-value]


def compute_wave_period(recovery_rate: float, immunity_loss_rate: float) -> float:
    """Compute the characteristic wave timescale T_wave = 1/mu + 1/eta."""
    if not math.isfinite(recovery_rate) or recovery_rate <= 0:
        raise ValueError("recovery_rate (mu) must be finite and positive")
    if not math.isfinite(immunity_loss_rate) or immunity_loss_rate <= 0:
        raise ValueError("immunity_loss_rate (eta) must be finite and positive")
    return (1.0 / float(recovery_rate)) + (1.0 / float(immunity_loss_rate))


def compute_transient_horizon(
    recovery_rate: float,
    immunity_loss_rate: float,
    multiplier: float = 2.0,
) -> tuple[float, float]:
    """Return (T_wave, T_trans) with T_trans = multiplier * T_wave (default 2 * T_wave)."""
    if not math.isfinite(multiplier) or multiplier <= 0:
        raise ValueError("transient horizon multiplier must be finite and positive")
    t_wave = compute_wave_period(recovery_rate, immunity_loss_rate)
    return t_wave, float(multiplier) * t_wave


def build_concentrated_knots(
    t_min: float,
    t_max: float,
    *,
    n_splines: int,
    t_trans: float,
    q: float,
    knot_placement: KnotPlacement = "exp",
    degree: int = SPLINE_DEGREE,
) -> tuple[np.ndarray, float, float]:
    """Construct a clamped knot vector concentrating fraction ``q`` of splines inside [t_min, t_trans].

    For a clamped B-spline of degree ``d`` with ``K`` internal knots, the basis
    dimension is ``n_splines = K + d + 1``. Uniform quantiles ``u_k = k / (K + 1)``
    in ``(0, 1)`` are mapped to ``[t_min, t_max]`` according to ``knot_placement``:
    - ``knot_placement='exp'``: smooth power-law stretching
      ``xi_k = t_min + (t_max - t_min) * u_k**gamma`` where
      ``gamma = max(1.0, ln((t_trans - t_min) / (t_max - t_min)) / ln(q))``.
    - ``knot_placement='const'``: piecewise-uniform spacing where the first
      ``q`` quantile fraction has constant step ``(t_trans - t_min) / q``
      and the remaining ``1 - q`` fraction has constant step
      ``(t_max - t_trans) / (1 - q)`` (so ``n_before = q * n_splines`` splines
      span ``[t_min, t_trans]`` with spacing ``(t_trans - t_min) / n_before``
      and ``n_after = (1 - q) * n_splines`` span ``[t_trans, t_max]`` with
      spacing ``(t_max - t_trans) / n_after``).

    Returns ``(knots, gamma, effective_t_trans)``.
    """
    placement = _normalize_knot_placement(knot_placement)
    if isinstance(n_splines, bool) or not isinstance(n_splines, int) or n_splines < degree + 1:
        raise ValueError(f"n_splines must be an integer >= {degree + 1}")
    if not math.isfinite(t_min) or not math.isfinite(t_max) or t_max <= t_min:
        raise ValueError("t_max must be finite and strictly greater than t_min")
    if not math.isfinite(q) or not (0.0 < q < 1.0):
        raise ValueError("q must be strictly between 0 and 1")
    if not math.isfinite(t_trans) or t_trans <= t_min:
        raise ValueError("t_trans must be finite and strictly greater than t_min")

    n_internal = n_splines - (degree + 1)
    effective_t_trans = min(float(t_trans), float(t_max))
    ratio = (effective_t_trans - t_min) / (t_max - t_min)

    if n_internal == 0:
        internal = np.array([], dtype=float)
        gamma = 1.0
    elif ratio >= 1.0:
        u = np.linspace(0.0, 1.0, n_internal + 2)[1:-1]
        gamma = 1.0
        internal = t_min + (t_max - t_min) * u
    elif placement == "const":
        u = np.linspace(0.0, 1.0, n_internal + 2)[1:-1]
        q_val = float(q)
        gamma = 1.0
        internal = np.where(
            u <= q_val,
            t_min + (effective_t_trans - t_min) * (u / q_val),
            effective_t_trans + (t_max - effective_t_trans) * ((u - q_val) / (1.0 - q_val)),
        )
    else:
        u = np.linspace(0.0, 1.0, n_internal + 2)[1:-1]
        gamma = max(1.0, math.log(ratio) / math.log(float(q)))
        internal = t_min + (t_max - t_min) * (u ** gamma)

    knots = np.concatenate([
        np.repeat(float(t_min), degree + 1),
        internal,
        np.repeat(float(t_max), degree + 1),
    ])
    return knots, gamma, effective_t_trans


def _evaluate_bspline_basis_and_second_deriv(
    t: np.ndarray,
    q_t: np.ndarray,
    knots: np.ndarray,
    degree: int = SPLINE_DEGREE,
) -> tuple[np.ndarray, np.ndarray]:
    """Evaluate B-spline basis matrix B(t) and second-derivative matrix B''(q_t)."""
    n_basis = len(knots) - degree - 1
    if _ScipyBSpline is not None:
        b_mat = _ScipyBSpline.design_matrix(t, knots, degree).toarray()
        b2_mat = np.zeros((len(q_t), n_basis), dtype=float)
        for j in range(n_basis):
            coeffs = np.zeros(n_basis, dtype=float)
            coeffs[j] = 1.0
            b2_mat[:, j] = _ScipyBSpline(knots, coeffs, degree).derivative(2)(q_t)
        return b_mat, b2_mat

    # Pure-NumPy Cox-de Boor fallback
    def _eval_basis_and_derivs(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        m = len(x)
        b0 = np.zeros((m, len(knots) - 1), dtype=float)
        for i in range(len(knots) - 1):
            if i == len(knots) - degree - 2:
                mask = (x >= knots[i]) & (x <= knots[i + 1])
            else:
                mask = (x >= knots[i]) & (x < knots[i + 1])
            b0[mask, i] = 1.0

        bases = [b0]
        for p in range(1, degree + 1):
            prev = bases[-1]
            cols = len(knots) - 1 - p
            curr = np.zeros((m, cols), dtype=float)
            for i in range(cols):
                denom1 = knots[i + p] - knots[i]
                if denom1 > 0.0:
                    curr[:, i] += ((x - knots[i]) / denom1) * prev[:, i]
                denom2 = knots[i + p + 1] - knots[i + 1]
                if denom2 > 0.0:
                    curr[:, i] += ((knots[i + p + 1] - x) / denom2) * prev[:, i + 1]
            bases.append(curr)

        b1 = bases[1]
        d2 = np.zeros((m, n_basis), dtype=float)
        p = degree
        for i in range(n_basis):
            d_outer1 = knots[i + p] - knots[i]
            if d_outer1 > 0.0:
                d_in1 = knots[i + p - 1] - knots[i]
                if d_in1 > 0.0:
                    d2[:, i] += (p * (p - 1) / (d_outer1 * d_in1)) * b1[:, i]
                d_in2 = knots[i + p] - knots[i + 1]
                if d_in2 > 0.0:
                    d2[:, i] -= (p * (p - 1) / (d_outer1 * d_in2)) * b1[:, i + 1]
            d_outer2 = knots[i + p + 1] - knots[i + 1]
            if d_outer2 > 0.0:
                d_in2 = knots[i + p] - knots[i + 1]
                if d_in2 > 0.0:
                    d2[:, i] -= (p * (p - 1) / (d_outer2 * d_in2)) * b1[:, i + 1]
                d_in3 = knots[i + p + 1] - knots[i + 2]
                if d_in3 > 0.0:
                    d2[:, i] += (p * (p - 1) / (d_outer2 * d_in3)) * b1[:, i + 2]
        return bases[degree], d2

    b_mat, _ = _eval_basis_and_derivs(t)
    _, b2_mat = _eval_basis_and_derivs(q_t)
    return b_mat, b2_mat


def penalized_spline_smooth(
    times: Sequence[float],
    values: Sequence[float],
    *,
    alpha: float,
    immunity_loss_rate: float,
    recovery_rate: float = 1.0,
    infection_rate: float | None = None,
    n_splines: int = 28,
    q: float = 0.75,
    knot_placement: KnotPlacement = "exp",
    use_sqrt_transform: bool = True,
    clip_non_negative: bool = True,
    upper_bound: float | None = None,
    pin_initial_value: bool = True,
) -> list[float]:
    """Smooth a 1D trajectory via penalized cubic B-splines.

    Parameters
    ----------
    times:
        Monotonically increasing physical sample times.
    values:
        Observed trajectory values (e.g. infected fractions in [0, 1]).
    alpha:
        Non-negative roughness penalty weight multiplying ``\\int (f''(t))^2 dt``.
    immunity_loss_rate:
        SIRS immunity-loss rate ``eta`` used to compute ``T_wave = 1/mu + 1/eta``.
    recovery_rate:
        SIRS recovery rate ``mu`` (default ``1.0``).
    infection_rate:
        Optional SIRS infection rate ``lambda`` (validated if provided).
    n_splines:
        Total number of cubic B-spline basis functions (must be >= 4).
    q:
        Fraction in ``(0, 1)`` of splines concentrated inside ``T_trans = 2 * T_wave``.
    knot_placement:
        ``'exp'`` uses smooth power-law stretching to place fraction ``q`` of splines
        inside ``[0, 2 * T_wave]``; ``'const'`` uses two piecewise-uniform grids
        with constant spacing ``T_trans / (q * n_splines)`` before ``T_trans`` and
        ``(T_max - T_trans) / ((1 - q) * n_splines)`` after ``T_trans``.
    use_sqrt_transform:
        Apply variance-stabilizing ``sqrt(y)`` transform before fitting (default ``True``).
    clip_non_negative:
        Clamp reconstructed curve below at ``0.0``.
    upper_bound:
        Optional upper clamp (e.g. ``1.0`` for fractions or ``100.0`` for percentages).
    """
    placement = _normalize_knot_placement(knot_placement)
    t = np.asarray(times, dtype=float)
    y = np.asarray(values, dtype=float)
    if t.ndim != 1 or y.ndim != 1 or len(t) != len(y):
        raise ValueError("times and values must be 1D sequences of equal length")
    n = len(t)
    if n == 0:
        return []
    if not np.all(np.isfinite(t)) or not np.all(np.isfinite(y)):
        raise ValueError("times and values must contain only finite numbers")
    if n >= 2 and np.any(np.diff(t) <= 0):
        raise ValueError("times must be strictly increasing")
    if not math.isfinite(alpha) or alpha < 0.0:
        raise ValueError("alpha must be finite and non-negative")
    if infection_rate is not None and (not math.isfinite(infection_rate) or infection_rate <= 0.0):
        raise ValueError("infection_rate must be finite and positive")

    _, t_trans = compute_transient_horizon(recovery_rate, immunity_loss_rate, multiplier=2.0)

    if isinstance(n_splines, bool) or not isinstance(n_splines, int) or n_splines < SPLINE_DEGREE + 1:
        raise ValueError(f"n_splines must be an integer >= {SPLINE_DEGREE + 1}")
    if not math.isfinite(q) or not (0.0 < q < 1.0):
        raise ValueError("q must be strictly between 0 and 1")

    if n < SPLINE_DEGREE + 1:
        return y.tolist()

    effective_n_splines = min(n_splines, n)
    knots, _, _ = build_concentrated_knots(
        float(t[0]),
        float(t[-1]),
        n_splines=effective_n_splines,
        t_trans=t_trans,
        q=float(q),
        knot_placement=placement,
        degree=SPLINE_DEGREE,
    )

    z = np.sqrt(np.maximum(y, 0.0)) if use_sqrt_transform else y.copy()

    # Exact second-derivative penalty matrix Omega_ij = \int B_i''(t) B_j''(t) dt
    # via 4-point Gauss-Legendre quadrature on each non-empty knot interval.
    unique_knots = np.unique(knots)
    gl_x, gl_w = np.polynomial.legendre.leggauss(4)
    quad_pts = []
    quad_weights = []
    for a, b in zip(unique_knots[:-1], unique_knots[1:]):
        if b > a:
            mid = 0.5 * (a + b)
            half = 0.5 * (b - a)
            quad_pts.append(mid + half * gl_x)
            quad_weights.append(half * gl_w)

    q_t = np.concatenate(quad_pts)
    q_w = np.concatenate(quad_weights)

    b_mat, b2_mat = _evaluate_bspline_basis_and_second_deriv(t, q_t, knots, degree=SPLINE_DEGREE)
    omega = (b2_mat * q_w[:, None]).T @ b2_mat

    lhs = b_mat.T @ b_mat + float(alpha) * omega
    rhs = b_mat.T @ z

    if pin_initial_value:
        c0 = float(z[0])
        lhs_sub = lhs[1:, 1:]
        rhs_sub = rhs[1:] - lhs[1:, 0] * c0
        try:
            c_rest = np.linalg.solve(lhs_sub, rhs_sub)
        except np.linalg.LinAlgError:
            c_rest, *_ = np.linalg.lstsq(lhs_sub, rhs_sub, rcond=None)
        coeffs = np.concatenate(([c0], c_rest))
    else:
        try:
            coeffs = np.linalg.solve(lhs, rhs)
        except np.linalg.LinAlgError:
            coeffs, *_ = np.linalg.lstsq(lhs, rhs, rcond=None)

    z_hat = b_mat @ coeffs
    if use_sqrt_transform:
        y_hat = np.maximum(z_hat, 0.0) ** 2
    else:
        y_hat = z_hat

    if clip_non_negative:
        y_hat = np.maximum(y_hat, 0.0)
    if upper_bound is not None:
        y_hat = np.minimum(y_hat, float(upper_bound))

    return y_hat.tolist()


def smooth_trajectory_dict_splines(
    result: Mapping,
    *,
    alpha: float,
    n_splines: int = 28,
    q: float = 0.75,
    knot_placement: KnotPlacement = "exp",
    use_sqrt_transform: bool = True,
) -> dict:
    """Return a shallow copy of a simulator trajectory smoothed via penalized splines."""
    placement = _normalize_knot_placement(knot_placement)
    params = dict(result.get("parameters", {}))
    eta = float(params.get("eta_immunity_loss", params.get("immunity_loss_rate_mu")))
    mu = float(params.get("mu_recovery", params.get("healing_rate", 1.0)))
    lam = params.get("lambda", params.get("infection_rate_lambda"))
    lam_val = float(lam) if lam is not None else None
    times = result["times"]
    t_wave, t_trans = compute_transient_horizon(mu, eta, multiplier=3.0)

    updated = dict(result)
    if "infection_percentages" in result:
        updated["infection_percentages"] = penalized_spline_smooth(
            times,
            result["infection_percentages"],
            alpha=alpha,
            immunity_loss_rate=eta,
            recovery_rate=mu,
            infection_rate=lam_val,
            n_splines=n_splines,
            q=q,
            knot_placement=placement,
            use_sqrt_transform=use_sqrt_transform,
            clip_non_negative=True,
            upper_bound=100.0,
        )
    if "infected_fractions" in result:
        updated["infected_fractions"] = penalized_spline_smooth(
            times,
            result["infected_fractions"],
            alpha=alpha,
            immunity_loss_rate=eta,
            recovery_rate=mu,
            infection_rate=lam_val,
            n_splines=n_splines,
            q=q,
            knot_placement=placement,
            use_sqrt_transform=use_sqrt_transform,
            clip_non_negative=True,
            upper_bound=1.0,
        )
    params.update({
        "smoothing_method": "penalized_cubic_bsplines",
        "spline_knot_placement": placement,
        "spline_alpha": float(alpha),
        "n_splines": int(n_splines),
        "spline_q": float(q),
        "t_wave": t_wave,
        "t_trans": t_trans,
        "use_sqrt_transform": bool(use_sqrt_transform),
    })
    updated["parameters"] = params
    return updated