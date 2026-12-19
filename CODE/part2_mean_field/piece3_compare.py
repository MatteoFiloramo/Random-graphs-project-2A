"""Piece 3: Matteo's simulated curves vs. the two mean-field models."""
import json, glob
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from piece1_degrees import DATA, load_degrees, degree_distribution
from piece2_ode import solve_ode, to_rate, CASES
from piece2b_map import solve_map, ETA_P

T = 99          # Matteo's runs have 100 samples: steps 0..99

def load_runs(role):
    """Infected fraction per step for each run, and whether the run died out before step 99."""
    runs, died = [], []
    for f in sorted(glob.glob(f"{DATA}/epidemy_simulations/{role}/*_trajectory.json")):
        d = json.load(open(f))
        x = np.array(d["infected_fractions"])
        runs.append(np.pad(x, (0, T + 1 - len(x))))
        died.append(d["status"] == "extinct")
    return np.array(runs), np.array(died)

if __name__ == "__main__":
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3), sharey=True)
    for ax, (role, tau, lam_p) in zip(axs, CASES):
        runs, died = load_runs(role)
        ks, pk = degree_distribution(load_degrees(role)[0])
        t, Im = solve_map(ks, pk, lam_p, ETA_P, T=T)
        to, Io = solve_ode(ks, pk, to_rate(lam_p), to_rate(ETA_P), T=T)
        for x in runs[~died][:5]:
            ax.plot(t, x, color="grey", lw=0.7, alpha=0.6)
        ax.plot([], [], color="grey", lw=0.7, label="5 individual simulations")
        ax.plot(t, runs[~died].mean(0), "k", lw=2.2, label=f"simulation average ({(~died).sum()} surviving runs)")
        ax.plot(t, Im, "o-", color="C1", ms=2.5, lw=1.2, label="mean-field map")
        ax.plot(to, Io, color="C0", lw=1.6, label="mean-field ODE (converted rates)")
        ax.set_title(f"τ = {tau}, λ = {lam_p} per step;  {died.sum()}/100 runs died out")
        ax.set_xlabel("time / steps"); ax.set_xlim(0, 50)
        sim = runs[~died].mean(0)
        print(f"tau={tau}: died out {died.sum()}/100 | first peak  sim {sim.max():.3f} (step {sim.argmax()}), "
              f"map {Im.max():.3f} (step {Im.argmax()}), ODE {Io.max():.3f} | "
              f"level at end  sim {sim[-20:].mean():.3f}, map {Im[-1]:.3f}, ODE {Io[-1]:.3f}")
    axs[0].set_ylabel("infected fraction"); axs[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig("piece3_compare.png", dpi=140)
