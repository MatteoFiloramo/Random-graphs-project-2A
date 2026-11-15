"""Piece 2b: discrete-time mean-field map (exact one-step recovery) next to the ODE."""
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from piece1_degrees import load_degrees, degree_distribution
from piece2_ode import solve_ode, to_rate, CASES

ETA_P = 0.1          # Matteo's per-step immunity-loss probability

def step(i, r, ks, pk, lam, eta):
    """One time step of the map. lam, eta are per-step probabilities."""
    s = 1 - i - r
    Theta = np.sum(ks * pk * i) / np.sum(ks * pk)
    i_new = s * (1 - (1 - lam * Theta) ** ks)   # infected next step
    r_new = (1 - eta) * r + i                   # all current infected recover
    return i_new, r_new

def solve_map(ks, pk, lam, eta, i0=0.05, T=100):
    i, r = np.full(len(ks), i0), np.zeros(len(ks))
    I = [pk @ i]
    for _ in range(T):
        i, r = step(i, r, ks, pk, lam, eta)
        I.append(pk @ i)
    return np.arange(T + 1), np.array(I)

if __name__ == "__main__":
    fig, axs = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, (role, tau, lam_p) in zip(axs, CASES):
        ks, pk = degree_distribution(load_degrees(role)[0])
        t, I = solve_map(ks, pk, lam_p, ETA_P)
        to, Io = solve_ode(ks, pk, to_rate(lam_p), to_rate(ETA_P))
        ax.plot(to, Io, lw=2, label="ODE (converted rates)")
        ax.plot(t, I, "o-", ms=3, lw=1, label="map")
        ax.set_title(f"τ = {tau}, λ = {lam_p} per step"); ax.set_xlabel("time / steps"); ax.set_xlim(0, 50)
        j = I.argmax()
        print(f"tau={tau}  MAP: first peak {I[j]:.3f} at step {j}, I(100)={I[-1]:.4f}   "
              f"ODE: first peak {Io.max():.3f}, I(100)={Io[-1]:.4f}")
    axs[0].set_ylabel("infected fraction I(t)"); axs[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig("piece2b_map.png", dpi=140)
