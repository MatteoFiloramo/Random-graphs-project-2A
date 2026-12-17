# Source record

Use this file for papers, books, datasets, and software documentation that
matter to the project. A search result or AI suggestion is only a lead until a
group member has opened and checked the source.

## Quick index

| ID | Short name | Type | Status | Main use |
|---|---|---|---|---|
| SRC-001 | Ray, Pinar, and Seshadhri (2018) | Paper | CHECKED | DD-preserving edge-switch chain and empirical stopping criteria |
| SRC-002 | Fosdick et al. (2017) | Paper | CHECKED | Fixed-degree graph spaces, edge-switch chains, and Havel–Hakimi initialization |
| SRC-003 | Ray, Pinar, and Seshadhri (2012) | Conference paper | CHECKED | Edge-presence time series and lagged autocorrelation as graph-chain diagnostics |

## Sources

### Final-manuscript bibliography note — 2026-12-17

The final report's bibliography now covers the SIRS background, power-law networks, heterogeneous mean-field theory, smoothing, statistical methods, and graph-chain diagnostics (including additional sources such as Hethcote; Alonso, McKane, and Pascual; Rozhnova and Nunes; Pastor-Satorras and Vespignani; Eilers and Marx; and Box, Jenkins, and Reinsel). This close-out read the bibliography in `DELIVERABLES/SIRS_epidemic_waves.tex` but did **not** independently open and verify every cited source or each claim attributed to it. Those references are therefore manuscript bibliography entries, not newly checked sources. The three graph-sampling sources below retain their earlier checked status and scope; the other manuscript references should be source-checked by the authors before final submission if that has not already been done.

### SRC-001 — A stopping criterion for Markov chains when generating independent random graphs

- **Status:** CHECKED
- **Full citation:** J. Ray, A. Pinar, and C. Seshadhri, “A stopping criterion for Markov chains when generating independent random graphs” (2018).
- **Stable link, DOI, or version:** Local copy: SOURCES/A stopping criterion for MCMC.pdf.
- **Checked by and date:** Codex, 2026-10-20; the project group should independently verify before relying on it in submitted work.
- **Exact relevant location:** The technical validation report identifies Sections II–III, Figure 1, and the empirical comparisons around pp. 5–6 of the PDF.
- **What it supports:** The simple double-edge-switch chain used to preserve the degree distribution and the proposal-time convention for counting transitions. The paper reports empirical stopping lengths for tested networks, observables, and tolerances, including 5|E| for its DD-preserving chain.
- **What it does not support or important limitations:** It does not guarantee mixing after 5|E| transitions for this project's generated power-law sequences and does not validate the SIRS simulator.
- **Where it is used:** The active implementation is CODE/final_experiment_architeture (directory name ends with a space)/graph_generator.py. DELIVERABLES/Code_Validation_Technical_Report.md is an earlier implementation review and should not be treated as validation of every current module.
- **Related prompt log:** AI/PROMPTS/2026-10-20-matteo-sirs-simulator.md.

### SRC-003 — Are we there yet? When to stop a Markov chain while generating random graphs

- **Status:** CHECKED
- **Full citation:** J. Ray, A. Pinar, and C. Seshadhri, “Are we there yet? When to stop a Markov chain while generating random graphs,” in *Algorithms and Models for the Web Graph*, Lecture Notes in Computer Science 7323, pp. 153–164, Springer, 2012.
- **Stable link, DOI, or version:** https://doi.org/10.1007/978-3-642-30541-2_12; arXiv:1202.3473.
- **Checked by and date:** Codex, 2026-11-29.
- **Exact relevant location:** Section 2 defines an edge's binary occurrence/non-occurrence time series Z_t, its lag-l autocorrelation rho(l), and uses the decay of edge autocorrelation to assess whether thinning has reduced dependence.
- **What it supports:** A graph-valued Markov chain can be examined through time series of edge-presence indicators and their autocorrelation. This gives a direct motivation for recording lagged edge-overlap diagnostics for the project's degree-preserving chain.
- **What it does not support or important limitations:** The paper's edge-wise autocorrelation method is not identical to the project's scalar mean-overlap series. The overlap and its ACF are coarse diagnostics over a finite set of saved samples; they do not prove stationarity, adequate mixing, or independence, and the paper's numerical thinning recommendations are not automatically transferable to the project's degree sequences.
- **Where it is used:** CODE/final_experiment_architeture /graph_generator.py, DELIVERABLES/Report.tex, and generated graph-batch metadata.json.
- **Related prompt log:** AI/PROMPTS/2026-11-29-matteo-graph-diagnostics.md.

### SRC-002 — Configuring Random Graph Models with Fixed Degree Sequences

- **Status:** CHECKED
- **Full citation:** B. K. Fosdick, D. B. Larremore, J. Nishimura, and J. Ugander, “Configuring Random Graph Models with Fixed Degree Sequences,” arXiv:1608.00607v3 (2017).
- **Stable link, DOI, or version:** arXiv:1608.00607v3; local copy: SOURCES/Approaches for generation of configuration models.pdf.
- **Checked by and date:** Codex, 2026-10-20; the project group should independently verify before relying on it in submitted work.
- **Exact relevant location:** Section 2.4, Lemmas 8–10 and Theorem 3; Section 2.5 on mixing time; Algorithm 2 (vertex-labeled MCMC).
- **What it supports:** Theorem 3 proves that Algorithm 2 is ergodic and has a uniform stationary distribution on the specified vertex-labeled fixed-degree graph spaces, including the simple-graph space. In a finite irreducible, aperiodic chain this gives asymptotic convergence to that distribution. Algorithm 2's simple-graph specialization matches the project's proposal: choose two distinct edges uniformly, choose one of the two swaps uniformly, and retain invalid proposals as self-transitions.
- **What it does not support or important limitations:** The ergodicity theorem does not bound the mixing time or prove that 5|E| transitions are sufficient for these project-specific sequences. Havel–Hakimi alone is not a uniform graph sampler, and the paper does not validate the epidemic process.
- **Where it is used:** The active implementation is CODE/final_experiment_architeture (directory name ends with a space)/graph_generator.py. DELIVERABLES/Code_Validation_Technical_Report.md is an earlier implementation review and should not be treated as validation of every current module.
- **Related prompt log:** AI/PROMPTS/2026-10-20-matteo-sirs-simulator.md.
