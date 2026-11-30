# Project memory

This file contains the stable facts that a new student or AI session needs in
order to understand the project. Keep it short. Update it only when the project
question, scope, conventions, or file structure changes.

## Project identity

- **Working title:** PROJECT 2A: Why do epidemic waves fade? Theory and simulations on power-law random networks
- **Group members:** Matteo Filoramo, Martin Verweij
- **Course project sheet:** 2A
- **Primary orientation:**  hybrid
- **Optional modules in use:** `PROOF_STATUS.md` / `EXPERIMENTS.md`

## Research question

Investigate whether epidemic simulations on configuration-model networks are shaped by the network’s topological properties. 
In particular, we ask whether a limiting degree distribution with finite variance tends to produce recurrent epidemic waves, 
while an infinite asymptotic degree variance leads the epidemic to fade out more quickly.

## Planned contribution

- **Known result or phenomenon to understand or reproduce:** Simulations in the starting literature suggest that SIRS on power-law random graphs can show visible later waves when the limiting degree distribution has finite variance, while infinite-variance networks may relax faster and show no clear second peak.
- **Core task:** Reproduce and measure this phenomenon on configuration-model graphs by comparing power-law exponents on both sides of tau = 3 using a pre-specified wave measure.
- **Chosen extension:** Investigate the role of hubs in the persistence of epidemic waves
- **What would count as a successful project:** A careful comparison connecting simulated epidemic curves, the chosen wave measure, and the degree-based mean-field eigenvalue analysis, including an honest account of whether the finite-size simulations support a sharp or gradual difference between the cases.

## Definitions and conventions

Record only conventions that affect the mathematics or analysis. Examples:
whether graphs are directed, how repeated edges are treated, or which limit is
taken first.

- The epidemic model is the continuous-time SIRS process on a fixed finite, undirected, simple graph. Vertices are in states S, I, or R. Each S-I edge transmits at rate lambda, infected vertices recover at rate mu, and recovered vertices lose immunity at rate eta. The current full run uses mu=1 and eta=0.14.
- The degree sequence is sampled from d_i = 2 + floor(U_i^(-1/(tau-1))), with U_i uniform on [0,1], then oversized entries are discarded and graphicality is repaired when needed. The active graph generator constructs a Havel-Hakimi realization and advances a degree-preserving edge-switch chain.
- Each graph batch shares one sampled degree sequence. Successive graph samples continue the preceding chain state for 5|E| proposal transitions; rejected proposals count as self-transitions. This gives an asymptotically uniform stationary law under the cited chain assumptions, but adequate finite-time mixing and independence have not been established for the project batches.
- The simulator selects the initial infected vertices uniformly from the graph. New graph data use adjacency lists with one row per vertex.
- The exponent tau controls degree heterogeneity: for 2 < tau < 3 the limiting degree distribution has infinite variance, while for tau > 3 it has finite variance.
- The main comparison is between tau = 2.5 (infinite asymptotic degree variance) and tau = 3.5 (finite asymptotic degree variance).
- The project studies transient epidemic waves after a sizeable initial outbreak, not long-term survival, since the SIRS process eventually reaches the all-susceptible state on every finite graph.
- The current full run uses 100 graphs per exponent at N=5,000, lambda_pivot=1.39, lambda_other=0.69 after first-peak calibration, initial infected fraction 0.01, time step 0.1, and a nominal horizon of 99.9. The wave ratio and saved settings are recorded in AI/EXPERIMENTS.md; current input and trajectory metadata disagree on the spline q value, so that run detail remains unresolved.
- The current `wave_finder.py` implementation defines the second-wave rise from the global minimum between P1 and each later local maximum, selects the candidate with greatest rise, and accepts it at an inclusive 2% threshold relative to `y_hat(P1)-0.01`. One `t_wave_multiplier` sets both the P1-anchored peak-search window and early-extinction deadline: the deadline is `t(P1)+t_wave_multiplier*T_wave`. If extinction occurs without a valid P1, it is marked early because no anchor exists. The working input uses 2.5; saved EXP-008 metrics and manifest predate this definition and record a 2.2 cutoff measured from time zero.

- The reported second-wave ratio R is zero-coded for every early extinction, even if a temporary significant second-wave candidate was detected before extinction; that candidate ratio is retained separately. Part A still reports early extinction as its own outcome, and an incomplete observation window is not treated as R=0.

## Scope

### In scope

- Simulate SIRS dynamics on configuration-model graphs with power-law degree distributions.
- Compare epidemic trajectories for degree exponents on both sides of tau = 3.
- Define one pre-specified numerical measure of later waves, such as a second-peak-to-first-peak ratio or a relaxation-time measure.
- Show both representative individual trajectories and averages over repeated graph samples and epidemic runs.
- Report early extinctions separately.
- Include at least one modest graph-size check.
- Use one fair control, such as approximately matching mean degree or tuning lambda so that initial growth is comparable.
- Compare simulations with the degree-based mean-field approximation for the same finite degree distributions.
- Numerically examine the positive equilibrium and dominant Jacobian eigenvalues of the mean-field system.
- Investigate the role of hubs by truncating large degrees or comparing epidemic behaviour across broad low- and high-degree classes.

### Out of scope

- Explaining real epidemic waves completely.
- Modelling seasonal effects, behavioural changes, government interventions, variants, waning immunity beyond the SIRS mechanism, or time-varying contact networks.
- Proving survival of SIRS forever on finite graphs.
- Running a large parameter grid without enough repetitions at each point.
- Treating tau = 3 as a survival threshold rather than as a hypothesis about transient waves.
- Defining the wave measure only after inspecting the plots.

## Repository map

List the main report, code, data, and output locations.

- **Report source:** DELIVERABLES/sirs_epidemic_waves_on_power_law_random_networks.tex
- **Compiled report:** DELIVERABLES/SIRS Epidemic Waves on Power-Law Random Networks.pdf
- **Active experiment code:** CODE/final_experiment_architeture  / (directory name includes a trailing space)
- **Older code:** CODE/OUTDATED/ and CODE/graph_generator_erased.py
- **Current full-run inputs and outputs:** CODE/final_experiment_architeture  /experiment_input.json and CODE/final_experiment_architeture  /experiment_material_2026/

## Durable notes

Add only facts that should remain useful across many sessions. Put current work
and immediate next steps in `STATUS.md` instead.

-
