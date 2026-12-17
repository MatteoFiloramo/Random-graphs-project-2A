# Proof status — theory and explanatory claims

Use this file to distinguish algebra checked in the manuscript from claims that remain heuristic or interpretive. The final report is a hybrid simulation/theory project; a numerical result or a fluent derivation is not automatically a proof.

## Status words

- `QUESTION`: not yet precise
- `CONJECTURE`: precise but unsupported
- `HEURISTIC`: informal or assumption-dependent reasoning
- `PARTIAL`: some steps checked, with an unresolved gap
- `CITED`: supported by a checked external result
- `PROVED`: complete argument checked under stated assumptions
- `DISPROVED`: counterexample or contradiction found
- `ABANDONED`: no longer used

## Claim index

| ID | Claim | Role in report | Status | Origin | Location |
|---|---|---|---|---|---|
| PRF-001 | Infected-fraction noise scales like $N^{-1/2}$ under weak dependence | explanatory | HEURISTIC | combined | Report discussion of stochastic fluctuations, if retained in final PDF |
| PRF-002 | Displayed degree-based mean-field equations have disease-free threshold $\lambda_c=\langle k\rangle/\langle k^2\rangle$ | theory | PARTIAL | combined | Mean-field section |
| PRF-003 | Hub reinfection and limited susceptible rebuilding explain lower $R$ for $\tau=2.5$ | interpretation | CONJECTURE | combined | Conclusions |
| PRF-004 | Assortativity lag-one ACF has asymptotic standard error $1/\sqrt{M}$ under iid white-noise null | diagnostic theory | PARTIAL | combined | Graph diagnostics and appendix |

## Claims

### PRF-001 — Infected-fraction noise scaling

- **Precise claim:** For independent Bernoulli infected indicators with prevalence $i(t)$, the infected fraction has variance $i(t)(1-i(t))/N$, hence standard deviation of order $N^{-1/2}$ when prevalence does not itself vanish with $N$.
- **Role:** Background explanation for finite-size fluctuations.
- **Assumptions:** Independence (or a suitable weak-dependence condition), fixed time, and nondegenerate prevalence.
- **Status:** HEURISTIC for the interacting network process. The conditional binomial calculation is valid under independence.
- **Origin:** Combined.
- **Known gap:** Epidemic states on a fixed graph are dependent. Verify whether the final manuscript still makes this statement and keep it explicitly conditional rather than exact for the SIRS process.
- **Last checked:** Codex close-out, 2026-12-17; not rederived in this close-out.

### PRF-002 — Degree-based mean-field threshold

- **Precise claim:** For the report's HMF equations with $\Theta=\sum_k kp_k i_k/\langle k\rangle$, linearization at the disease-free state gives $\dot\Theta\approx(\lambda\langle k^2\rangle/\langle k\rangle-\mu)\Theta$. With the report's $\mu=1$, this yields $R_0=\lambda\langle k^2\rangle/\langle k\rangle$ and $\lambda_c=\langle k\rangle/\langle k^2\rangle$.
- **Role:** Theoretical basis for the mean-field interpretation and parameter discussion.
- **Assumptions:** The stated uncorrelated degree-based mean-field closure; linearization around the disease-free equilibrium.
- **Status:** PARTIAL in this record. The final manuscript now shows the corresponding derivation, and its displayed equations are algebraically consistent with this threshold. This close-out did not independently verify every numerical moment, endemic equilibrium, or Jacobian result in the report.
- **Origin:** Combined.
- **Known gap:** The threshold concerns this HMF approximation, not an exact threshold theorem for the finite graph SIRS process. Check degree moments against the exact sequences used in each table.
- **Last checked:** Codex close-out, 2026-12-17.

### PRF-003 — Hub reinfection mechanism

- **Precise claim:** In the $\tau=2.5$ ensemble, hubs are reinfected soon after losing immunity, limiting the buildup of susceptibles and damping the population-level second wave relative to $\tau=3.5$.
- **Role:** Interpretation of the finite simulation comparison.
- **Assumptions and scope:** The finite $N$, rates, degree sequence, graph sampler, calibration, smoothing, and wave detector reported in the paper.
- **Status:** CONJECTURE as a causal mechanism. The report's HMF calculations give a plausible account and the observed finite-run R ordering is compatible with it, but the simulations do not isolate hub reinfection by intervention or hub-stratified analysis.
- **Origin:** Combined.
- **Known gap:** Degree exponent, mean degree, and calibrated transmission rate change together; graph samples are sequential. The model's explanatory fit is not a causal test.
- **Last checked:** Codex close-out, 2026-12-17.

### PRF-004 — Autocorrelation reference band

- **Precise claim:** Under the iid, finite-variance white-noise null, the sample lag-one autocorrelation has asymptotic variance approximately $1/M$, giving a nominal 95% band $\pm1.96/\sqrt M$.
- **Role:** Reference band for the manuscript's degree-assortativity ACF diagnostic.
- **Assumptions:** iid observations, nonzero finite variance, large $M$, and the sample autocorrelation definition used in the appendix.
- **Status:** PARTIAL. The report includes an appendix derivation, but this close-out did not verify all normalization/indexing details or finite-sample behavior.
- **Origin:** Combined.
- **Known gap:** Even if the null approximation is correct, observing an ACF inside this band is not a test of graph-chain mixing or independence of the full graph samples. Also verify the plotted/reported series is the per-graph degree-assortativity sequence described in the paper, not the separate saved-edge-overlap ACF in older experiment metadata.
- **Last checked:** Codex close-out, 2026-12-17.
