"""Piece 5: Jacobian of the mean-field map (and ODE) at the endemic equilibrium, and its eigenvalues."""
import numpy as np
from piece1_degrees import load_degrees, degree_distribution
from piece2_ode import to_rate, CASES
from piece2b_map import step, solve_map, ETA_P
from piece4_equilibrium import equilibrium

# ---------------------------------------------------------------- map
def jacobian_map(ks, pk, lam, eta, eq):
    """J = dG/dx at x* for the map x(t+1) = G(x(t)),  x = (i_1..i_K, r_1..r_K)."""
    K = len(ks)
    w = ks * pk / np.sum(ks * pk)                    # dTheta/di_j
    i, r, Th = eq["i"], eq["r"], eq["Theta"]
    s = 1 - i - r
    q = 1 - (1 - lam * Th) ** ks
    dq = lam * ks * (1 - lam * Th) ** (ks - 1)       # dq_k/dTheta
    J = np.zeros((2 * K, 2 * K))
    J[:K, :K] = -np.diag(q) + np.outer(s * dq, w)    # d i_k(t+1) / d i_j
    J[:K, K:] = -np.diag(q)                          # d i_k(t+1) / d r_j
    J[K:, :K] = np.eye(K)                            # d r_k(t+1) / d i_j
    J[K:, K:] = (1 - eta) * np.eye(K)                # d r_k(t+1) / d r_j
    return J

def jacobian_numeric(ks, pk, lam, eta, eq, h=1e-7):
    """Finite-difference check of the Jacobian."""
    K = len(ks); x0 = np.concatenate([eq["i"], eq["r"]])
    G = lambda x: np.concatenate(step(x[:K], x[K:], ks, pk, lam, eta))
    return np.column_stack([(G(x0 + h * e) - G(x0 - h * e)) / (2 * h) for e in np.eye(2 * K)])

# ---------------------------------------------------------------- ODE
def jacobian_ode(ks, pk, lam, eta, eq):
    K = len(ks)
    w = ks * pk / np.sum(ks * pk)
    i, r, Th = eq["i"], eq["r"], eq["Theta"]
    s = 1 - i - r
    J = np.zeros((2 * K, 2 * K))
    J[:K, :K] = np.diag(-1 - lam * ks * Th) + np.outer(lam * ks * s, w)
    J[:K, K:] = -np.diag(lam * ks * Th)
    J[K:, :K] = np.eye(K)
    J[K:, K:] = -eta * np.eye(K)
    return J

# ---------------------------------------------------------------- which modes move I(t)?
def mode_weights(J, pk, delta):
    """Write the deviation delta = sum_j a_j v_j (eigenvectors v_j).
    Mode j then contributes b_j * mu_j^t to I(t) - I*, with b_j = a_j * (p . v_j)."""
    mu, V = np.linalg.eig(J)
    a = np.linalg.solve(V, delta)
    p = np.concatenate([pk, np.zeros(len(pk))])
    return mu, a * (p @ V)

def peaks(x):
    return [t for t in range(1, len(x) - 1) if x[t] > x[t - 1] and x[t] >= x[t + 1]]

if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    for role, tau, lam in CASES:
        ks, pk = degree_distribution(load_degrees(role)[0])
        K = len(ks)
        eq, _ = equilibrium(ks, pk, lam, ETA_P, "map")
        J = jacobian_map(ks, pk, lam, ETA_P, eq)
        err = np.abs(J - jacobian_numeric(ks, pk, lam, ETA_P, eq)).max()
        mu = np.linalg.eigvals(J)
        order = np.argsort(-np.abs(mu))
        print(f"\n===== tau={tau}: K={K} degree classes -> {2*K} eigenvalues   (Jacobian check: max error {err:.1e})")
        print("  5 largest |mu|:", "  ".join(f"{m.real:+.3f}{m.imag:+.3f}i (|mu|={abs(m):.3f})" for m in mu[order][:5]))

        # deviation from equilibrium at step 10 (after the first wave) -> which modes carry I(t)?
        t, I = solve_map(ks, pk, lam, ETA_P, T=200)
        x = (np.full(K, 0.05), np.zeros(K))
        for _ in range(10): x = step(*x, ks, pk, lam, ETA_P)
        delta = np.concatenate(x) - np.concatenate([eq["i"], eq["r"]])
        mus, b = mode_weights(J, pk, delta)
        share = np.abs(b) / np.abs(b).sum()
        print("  modes carrying I(t) (share of |contribution|):")
        for j in np.argsort(-share)[:4]:
            m = mus[j]; th = abs(np.angle(m))
            per = 2 * np.pi / th if th > 1e-9 else np.inf
            print(f"     mu={m.real:+.4f}{m.imag:+.4f}i  |mu|={abs(m):.4f}  share={share[j]:.2f}  "
                  f"period={per:6.1f} steps  amplitude kept per period={abs(m)**per if np.isfinite(per) else 0:.3f}")
        pk_t = [p for p in peaks(I) if p > 5]
        print("  map curve peaks after first wave at steps:", pk_t[:4], " spacing:", np.diff(pk_t[:4]))

        # ODE for comparison
        eqo, _ = equilibrium(ks, pk, to_rate(lam), to_rate(ETA_P), "ode")
        muo = np.linalg.eigvals(jacobian_ode(ks, pk, to_rate(lam), to_rate(ETA_P), eqo))
        cplx = muo[np.abs(muo.imag) > 1e-9]
        m = cplx[np.argmax(cplx.real)] if len(cplx) else None
        print(f"  ODE: rightmost eigenvalue {muo[np.argmax(muo.real)]:.4f};  rightmost complex pair {m:.4f}"
              f" -> period {2*np.pi/abs(m.imag):.1f}" if m is not None else "  ODE: no complex eigenvalues")
