# Part 2 – degree-based mean-field model

Reads the Part 1 graphs and simulations from `../final_experiment_architeture /experiment_material_2026`.
Requires numpy, scipy, matplotlib. Run from this folder:

| script | what it does | output |
|---|---|---|
| `piece1_degrees.py` | degree distributions p_k of the Part 1 graphs | printed table |
| `piece2_ode.py` | continuous-time model (2)–(3), rates converted with r = −ln(1−p) | `piece2_ode.png` |
| `piece2b_map.py` | discrete-time mean-field map next to the ODE | `piece2b_map.png` |
| `piece3_compare.py` | Part 1 simulations vs. both models | `piece3_compare.png` |
| `piece4_equilibrium.py` | positive equilibrium via Θ = F(Θ) | printed table |
| `piece5_jacobian.py` | Jacobian (checked by finite differences), eigenvalues, mode weights | printed table |
| `piece5_plot.py` | eigenvalues in the complex plane | `piece5_eigenvalues.png` |
