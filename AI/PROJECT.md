# Project memory

## Project identity

- **Title:** *SIRS Epidemic Second Waves on Power-Law Random Networks*
- **Authors:** Matteo Filoramo and Martin Verweij
- **Course:** WI4465 Advanced Topics in Probability
- **Orientation:** Hybrid theory and simulation
- **Final report:** `DELIVERABLES/SIRS_epidemic_waves.tex` and `DELIVERABLES/SIRS_epidemic_waves.pdf`

## Research question and reported contribution

The project asks how degree heterogeneity in power-law random networks is associated with transient secondary-wave incidence and amplitude in a continuous-time SIRS process. The report compares exponents on either side of $\tau=3$, adds a near-boundary pair, analyzes a degree-based mean-field model, and reports a multi-seed check. The conclusions concern these finite configurations; they do not prove an asymptotic threshold or a universal causal mechanism.

## Definitions and conventions

- Graphs are finite, undirected, simple, and fixed during an epidemic trajectory. Infection transmits along an S-I edge at rate $\lambda$, recovery occurs at rate $\mu$, and immunity is lost at rate $\eta$.
- Degrees are sampled by $d_i=2+\lfloor U_i^{-1/(\tau-1)}\rfloor$, truncated at $N-1$, with graphicality repair. The active generator uses Havel–Hakimi initialization and a degree-preserving double-edge-switch chain.
- Invalid edge-switch proposals remain self-transitions. Samples are saved after $5|E|$ proposals and are sequential within one chain per degree sequence. This supports the stated stationary distribution under the relevant chain assumptions, but does not establish finite-time mixing or independence for these batches.
- $\tau=3.5$ and $\tau=2.5$ are the main finite-variance and infinite-asymptotic-variance comparison. The report also compares $\tau=3.10$ and $2.90$.
- The reported wave ratio is the largest P1-anchored global-minimum-to-later-local-maximum rise divided by the first rise, accepted at an inclusive 2% first-rise threshold. For the main report analysis the search horizon is $t(P_1)+2.5T_{\rm wave}$, with $T_{\rm wave}=1/\mu+1/\eta$. Early extinction is descriptive and requires extinction strictly before that horizon without a significant second wave; reported $R=0$ applies to early extinction/no significant wave, while an observed significant pre-extinction wave retains its ratio.
- In the report's mean-field approximation, $\Theta=\sum_k kp_k i_k/\langle k\rangle$ and the disease-free linear growth rate gives $R_0=\lambda\langle k^2\rangle/\langle k\rangle$.

## Final report scope

- Continuous-time Gillespie simulations on power-law simple graphs.
- Main exponents $3.5$ and $2.5$ at $N=1{,}000$ and $5{,}000$; near-boundary pair $3.10$ and $2.90$ at both sizes.
- Graph-chain acceptance/edge-overlap/assortativity diagnostics, calibrated transmission, smoothed trajectory wave measurement, Fisher exact comparisons and percentile bootstrap intervals.
- Degree-based mean-field endemic equilibria and Jacobian damping comparison, plus an $N=5{,}000$ multi-seed robustness section.
- The manuscript proposes a hub reinfection mechanism but does not directly isolate it experimentally.

## Repository map

- Main report and figure: `DELIVERABLES/SIRS_epidemic_waves.tex`, `DELIVERABLES/SIRS_epidemic_waves.pdf`, `DELIVERABLES/PICTURES/calibration_overlay.png`.
- Active pipeline: `CODE/final_experiment_architeture /` (directory name includes a trailing space).
- Main historical run: `CODE/final_experiment_architeture /experiment_material_2026/` (see actual named subfolders for the $N,\tau$ settings).
- Additional seed runs currently present: `experiment_2021_N=5000_[3.5,2.5]` through `experiment_2030_N=5000_[3.5,2.5]`; their manifests/statistics are untracked at the close-out snapshot and use a $3T_{\rm wave}$ horizon.
- Simulation records and handoff: `AI/EXPERIMENTS.md`, `AI/STATUS.md`; AI interaction records: `AI/PROMPTS/`.

## Durable limitations

- Archived main N=5,000 trajectory metadata uses spline $q=0.62$, while the current input and report state $q=0.63$.
- Full raw N=1,000 artifacts supporting the report table were not found in the prior archive audit.
- Sequential graph sampling and finite diagnostics do not establish independent samples; standard Fisher/bootstrap calculations do not account for that dependence.
- The added multi-seed runs use a different detector horizon from the main analysis, so label their scope precisely.
- The report's causal hub explanation remains interpretive, and the appendix autocorrelation proof/numerical mean-field findings need author verification.
