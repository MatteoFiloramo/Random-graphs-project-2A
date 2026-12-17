# Project status and handoff

## Final report snapshot — 2026-12-17

- The current manuscript is `DELIVERABLES/SIRS_epidemic_waves.tex`; the submitted-style PDF is `DELIVERABLES/SIRS_epidemic_waves.pdf`. The technical validation note is `DELIVERABLES/Code_Validation_Technical_Report.md`, an earlier and narrower review of legacy modules, not a validation of the final active pipeline.
- The manuscript now reports continuous-time SIRS simulations on simple power-law graphs, comparisons at $(\tau,N)=(3.5,2.5)\times(1{,}000,5{,}000)$, an additional $(3.10,2.90)$ comparison, a degree-based mean-field analysis, graph-chain diagnostics, and 11-seed robustness checks at $N=5{,}000$.
- The reported main finite-run pattern is size-dependent: at $N=1{,}000$, early extinction is more frequent for the $\tau=3.5$ ensemble and the conditional positive-wave means are similar; at $N=5{,}000$, the manuscript reports a higher mean second-wave ratio for $\tau=3.5$. The near-$3$ comparison reports a smaller separation. These are simulation findings under the chosen finite configurations, not an asymptotic theorem or proof of a universal threshold effect.
- The mean-field section now derives $R_0=\lambda\langle k^2\rangle/\langle k\rangle$ from its displayed equations. The report's degree-based mean-field results predict the direction of the $N=5{,}000$ main comparison but substantially underpredict the observed wave ratios.
- New untracked run folders for seeds 2021–2030 are present under `CODE/final_experiment_architeture /`. Their saved summary indicates that 10/11 intervals exclude zero, with seed 2022 the exception. These folders are current working-tree data and have not been independently audited end-to-end in this close-out. The folders use a $3T_{\mathrm{wave}}$ wave/extinction horizon, whereas the main manuscript analysis specifies $2.5T_{\mathrm{wave}}$; therefore they are supporting robustness evidence under a different detector horizon, not exact replications of the main analysis.

## High-priority report consistency issue

The robustness paragraph describes the seed-2022 interval $[-0.0464,0.0153]$ as a difference in proportions/incidence. The saved seed-2022 `statistics.json` identifies this interval as the bootstrap interval for the difference in **mean $R$**. In the same output, both groups have 100/100 significant waves, so the observed incidence difference is exactly zero and its bootstrap interval would be $[0,0]$. The report should be corrected or the authors should identify a separate incidence analysis that generated the printed interval. This also means the sentence claiming a significant difference in incidence in 10/11 realizations is not supported by the displayed saved summaries as currently inspected; what the summaries support is an all-run mean-$R$ difference in 10/11 seed runs (subject to the horizon mismatch and independence caveat).

## Important limitations and unresolved provenance

1. The archived N=5,000 trajectories report spline $q=0.62$, while the working input and manuscript specify $q=0.63$. This prevents exact reproducibility from the current input alone.
2. The N=1,000 full-run graph, trajectory, calibration, and statistics artifacts supporting the manuscript's 100-run table are not present in the retained experiment archive inspected previously. Treat those table values as manuscript-reported, not independently reproduced from retained raw data.
3. Graphs are saved sequentially from one degree-preserving switch chain per batch after $5|E|$ proposals. Acceptance, overlap, and assortativity diagnostics are finite descriptive checks; they do not establish adequate mixing or independent graph samples. The Fisher and ordinary bootstrap procedures treat runs as independent and do not account for within-chain dependence.
4. The seed-robustness runs use a different $3T_{\mathrm{wave}}$ horizon from the main $2.5T_{\mathrm{wave}}$ analysis. Their inference should be described as a robustness check over seeds at that configuration, not a direct rerun of every main-report rule.
5. The proposed hub reinfection/susceptible-pool explanation is an interpretation supported by the degree-based mean-field model, not a directly isolated causal mechanism in the simulations. No hub intervention or hub-stratified test is documented.
6. Appendix autocorrelation calculations and the mean-field numerical results were not fully independently rederived during this close-out. Manuscript statements and citations remain the authors' responsibility to verify.

## Final quality assessment

The report has a coherent question, a substantially more complete methods/results structure, explicit finite-size and near-threshold comparisons, a clear wave observable, and an explanatory mean-field comparison. Its strongest contribution is the carefully qualified comparison of finite simulation regimes. Before treating it as fully reproducible or making strong inferential/causal claims, resolve the $q$ mismatch, retain or document the N=1,000 artifacts, align the detector horizon in robustness runs, and temper claims of graph independence and mechanism attribution. The present user request was to audit and update records; the manuscript itself was not edited.

## Repository state at close-out

- Repository root: this project directory; branch: `Part_1`.
- The working tree already contained uncommitted changes to the report source/PDF, active experiment input/code, and many untracked experiment outputs before this close-out. This close-out adds/updates `AI/` records only and does not stage or commit anything.
- Current prompt log: `AI/PROMPTS/2026-12-17-matteo-final-project-review.md`.

## Checks performed in this close-out

- Read the current report source, project memory, status, attempts, decisions, sources, experiment records, proof-status module, AI-use summary, and the most recent prior prompt record.
- Compared report claims with the documented archive gaps, active-input history, and saved summaries in the newly present seed-run folders.
- No report compilation, simulation rerun, statistical reanalysis, or independent proof/citation verification was performed.

## Handoff

The group should review the final AI-use summary and this close-out record, confirm whether the $3T_{\mathrm{wave}}$ seed runs are intended as supplementary sensitivity evidence, and preserve the experiment inputs/manifests with the report. Record any student review or changes in a dated addendum; do not silently replace this audit history.
