"""Eigenvalues of the map Jacobian in the complex plane, relevant pair highlighted."""
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from piece1_degrees import load_degrees, degree_distribution
from piece2_ode import CASES
from piece2b_map import step, ETA_P
from piece4_equilibrium import equilibrium
from piece5_jacobian import jacobian_map, mode_weights

fig, axs = plt.subplots(1, 2, figsize=(11, 5))
for ax, (role, tau, lam) in zip(axs, CASES):
    ks, pk = degree_distribution(load_degrees(role)[0]); K = len(ks)
    eq, _ = equilibrium(ks, pk, lam, ETA_P, "map")
    J = jacobian_map(ks, pk, lam, ETA_P, eq)
    x = (np.full(K, 0.05), np.zeros(K))
    for _ in range(10): x = step(*x, ks, pk, lam, ETA_P)
    mu, b = mode_weights(J, pk, np.concatenate(x) - np.concatenate([eq["i"], eq["r"]]))
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), "k-", lw=0.8, label="unit circle |μ| = 1")
    ax.scatter(mu.real, mu.imag, s=25, c="grey", label=f"all {2*K} eigenvalues")
    j = np.argmax(np.abs(b) * (np.abs(mu.imag) > 1e-9))
    rel = mu[j]; R = abs(rel)
    ax.plot(R * np.cos(th), R * np.sin(th), "C3:", lw=1)
    ax.scatter([rel.real, rel.real], [rel.imag, -rel.imag], s=90, c="C3", zorder=3,
               label=f"pair driving I(t): |μ| = {R:.3f}, θ = {abs(np.angle(rel)):.3f}")
    big = mu[np.argmax(np.abs(mu))]
    if abs(big.imag) < 1e-9:
        ax.annotate("largest |μ| is real\nbut barely moves I(t)", xy=(big.real, 0), xytext=(0.15, -0.55),
                    arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.plot([0, rel.real], [0, abs(rel.imag)], "C3-", lw=1)
    ax.set_aspect("equal"); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1)
    ax.axhline(0, c="k", lw=0.3); ax.axvline(0, c="k", lw=0.3)
    ax.set_title(f"τ = {tau}: map Jacobian eigenvalues"); ax.set_xlabel("Re μ"); ax.set_ylabel("Im μ")
    ax.legend(fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig("piece5_eigenvalues.png", dpi=140)
