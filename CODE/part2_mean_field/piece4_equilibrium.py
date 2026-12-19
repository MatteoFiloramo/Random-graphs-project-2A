"""Piece 4: positive equilibrium of the ODE and of the map, via the scalar equation Theta = F(Theta)."""
import numpy as np
from scipy.optimize import brentq
from piece1_degrees import load_degrees, degree_distribution
from piece2_ode import solve_ode, to_rate, CASES
from piece2b_map import solve_map, ETA_P

def infected_given_theta(Theta, ks, lam, eta, model):
    """i_k at equilibrium for a given Theta.  Both models: i_k = q_k / (1 + c q_k), c = 1 + 1/eta."""
    c = 1 + 1 / eta
    q = lam * ks * Theta if model == "ode" else 1 - (1 - lam * Theta) ** ks
    return q / (1 + c * q)

def equilibrium(ks, pk, lam, eta, model):
    w = ks * pk / np.sum(ks * pk)                       # edge-end weights k p_k / <k>
    F = lambda Th: w @ infected_given_theta(Th, ks, lam, eta, model)
    R = lam * np.sum(ks**2 * pk) / np.sum(ks * pk)      # F'(0): must exceed 1
    if R <= 1:
        return None, R
    Theta = brentq(lambda Th: F(Th) - Th, 1e-12, 1.0)   # unique positive root
    i = infected_given_theta(Theta, ks, lam, eta, model)
    return dict(Theta=Theta, i=i, r=i / eta, I=pk @ i), R

if __name__ == "__main__":
    for role, tau, lam_p in CASES:
        ks, pk = degree_distribution(load_degrees(role)[0])
        print(f"tau={tau}")
        for model, lam, eta, curve in [
            ("map", lam_p, ETA_P, solve_map(ks, pk, lam_p, ETA_P, T=2000)[1]),
            ("ode", to_rate(lam_p), to_rate(ETA_P), solve_ode(ks, pk, to_rate(lam_p), to_rate(ETA_P), T=2000)[1])]:
            eq, R = equilibrium(ks, pk, lam, eta, model)
            print(f"   {model}: F'(0) = {R:5.2f}  Theta* = {eq['Theta']:.4f}  I* = {eq['I']:.4f}"
                  f"   (curve after long time: {curve[-1]:.4f})   i_k*: k=3 {eq['i'][0]:.3f}, k={int(ks[-1])} {eq['i'][-1]:.3f}")
