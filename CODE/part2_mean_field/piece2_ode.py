"""Piece 2: solve the mean-field ODE (2)-(3) on the Part 1 degree distributions."""
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from piece1_degrees import load_degrees, degree_distribution

def to_rate(p):                      # per-step probability -> continuous-time rate
    return -np.log(1 - p)

def rhs(t, y, ks, pk, lam, eta):
    K = len(ks)
    i, r = y[:K], y[K:]
    s = 1 - i - r
    Theta = np.sum(ks * pk * i) / np.sum(ks * pk)      # eq. (3)
    di = -i + lam * ks * s * Theta                     # eq. (2)
    dr = i - eta * r
    return np.concatenate([di, dr])

def solve_ode(ks, pk, lam, eta, i0=0.05, T=100):
    K = len(ks)
    y0 = np.concatenate([np.full(K, i0), np.zeros(K)])
    t = np.linspace(0, T, 2001)
    sol = solve_ivp(rhs, (0, T), y0, t_eval=t, args=(ks, pk, lam, eta), rtol=1e-9, atol=1e-12)
    return sol.t, pk @ sol.y[:K]                       # I(t) = sum_k p_k i_k

ETA = to_rate(0.1)
CASES = [("pivot", 3.5, 0.75), ("other", 2.5, 0.34)]

if __name__ == "__main__":
    for role, tau, lam_p in CASES:
        ks, pk = degree_distribution(load_degrees(role)[0])
        t, I = solve_ode(ks, pk, to_rate(lam_p), ETA)
        plt.plot(t, I, lw=2, label=f"τ={tau}, λ={to_rate(lam_p):.3f}")
        j = I.argmax()
        print(f"tau={tau}: first peak {I[j]:.3f} at t={t[j]:.1f}, I(100)={I[-1]:.4f}")
    plt.xlabel("time"); plt.ylabel("infected fraction I(t)"); plt.legend()
    plt.title("Mean-field ODE on Part 1 degree distributions (η = 0.105)")
    plt.tight_layout(); plt.savefig("piece2_ode.png", dpi=140)
