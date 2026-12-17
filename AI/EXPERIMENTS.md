# Experiment record — optional simulation module

Use this file for a simulation-heavy project. Write the important choices down
before running a large experiment, then add the result afterwards. This helps
separate a planned test from a story invented after seeing the plot.

Use IDs `EXP-001`, `EXP-002`, and so on.

## Experiment index

| ID | Question | Observable | Main parameter range | Status | Output |
|---|---|---|---|---|---|
| EXP-001 | Initial exploratory tau=2.5 batch | Infected percentage per step | N=1,000; lambda=0.2, mu=0.01, initial 20% | run | CODE/simulation_results_test_1_tau2_5/ |
| EXP-002 | Matching exploratory tau=3.5 batch | Infected percentage per step | N=1,000; lambda=0.2, mu=0.01, initial 20% | run | CODE/simulation_results_test_1_tau3_5/ |
| EXP-003 | Larger exploratory pair | Infected percentage and extinction time | N=10,000; lambda=0.4, mu=0.01, initial 1% | run | CODE/test_2/ |
| EXP-004 | Repeat test_2 at higher lambda | Infected percentage and extinction time | Same graphs; lambda=0.6, mu=0.01, initial 1% | run | CODE/test_2/simulation_results_lambda_0_6/ |
| EXP-005 | Repeat test_2 at higher immunity loss | Infected percentage at time cap | Same graphs; lambda=0.6, mu=0.05, initial 1% | run | CODE/test_2/simulation_results_lambda_0_6_mu_0_05/ |
| EXP-006 | Repeat test_2 at intermediate immunity loss | Infected percentage and extinction time | Same graphs; lambda=0.6, mu=0.02, initial 1% | run; temporary outputs | /tmp/test_2_mu_0_02/ |
| EXP-007 | Earlier calibrated continuous-time SIRS wave comparison | Early extinction; all-run and positive-R mean comparisons | N=1,000; 100 graphs/model; lambda pivot=0.75, calibrated other=0.28; eta=0.1, mu=1; T_wave=22 | historical; full outputs replaced by EXP-008 | Previous contents of CODE/final_experiment_architeture /experiment_material_2026/ are not retained |
| EXP-008 | N=5,000 calibrated continuous-time SIRS wave comparison | Early extinction; all-run and positive-R mean R | N=5,000; 100 graphs/model; lambda pivot=1.39, calibrated other=0.69; eta=0.14, mu=1; T_wave cutoff=17.9143 | complete; audit found input/output mismatch | CODE/final_experiment_architeture /experiment_material_2026/ |
| EXP-011 | Final-manuscript integrated comparisons | Finite-size, near-threshold, and mean-field results | Main and near-threshold pairs at N=1,000 and 5,000 | reported; partly reproducible from retained archive | DELIVERABLES/SIRS_epidemic_waves.tex |
| EXP-012 | N=5,000 multi-seed robustness runs | All-run mean-R difference and bootstrap interval | Seeds 2020–2030; 100 graphs/model; saved horizon 3 T_wave | summaries present; horizon differs from main report | CODE/final_experiment_architeture /experiment_{seed}_N=5000_[3.5,2.5]/ |
| EXP-010 | Graph-chain overlap diagnostics and early-extinction R recoding | Switch acceptance; adjacent graph overlap; lag-1 overlap ACF; recoded R means | Saved N=1,000 and N=5,000 graph batches; 100 graphs per role | completed as read-only post-processing; no simulations rerun | DELIVERABLES/Report.tex; graph-generator metadata schema |
| EXP-009 | Shared multiplier sensitivity for wave search and early extinction | Early-extinction status, second-wave status, R, and P2 delay | Existing N=5,000 trajectories; compare 2.2, 2.5, and 3.0 `T_wave` after P1 | planned; not run as an official reanalysis | Preserve EXP-008 artifacts; write any accepted reanalysis separately |

## Preliminary cross-experiment observations (2026-10-20)

- The generator uses a sampled and repaired degree sequence, Havel–Hakimi initialization, and a degree-distribution-preserving double-edge-switch chain with 5|E| proposal transitions per graph. Invalid proposals count as self-transitions. This matches the simple-graph specialization of the chain whose asymptotic ergodicity and uniform stationary distribution are proved in SRC-002, Section 2.4, Theorem 3. The 5|E| result from SRC-001 is a finite-run empirical stopping heuristic and does not prove adequate mixing after 5|E| transitions for these specific graphs.
- The empirical degree distributions inspected for the N=1,000 batches were close to the specified power-law sampling law. The implementation has passed selected code and output checks and appears consistent with the reviewed papers. Asymptotic convergence follows from the cited ergodicity theorem under its state-space and transition assumptions; adequate mixing after the finite 5|E| run and full model validity are not thereby established.
- In the preliminary SIRS curves at N=1,000 and N=10,000, tau=2.5 and tau=3.5 have so far shown the same broad qualitative class under matched settings: both decay to extinction in some settings, and both remain active through the time cap in another. Visual inspection suggests the second wave may be higher for tau=2.5, but no wave metric has been defined or applied.
- This is exploratory evidence only: repetitions are limited, one N=10,000 graph was used per tau, the mean degrees differ, and the implemented SIRS process is discrete-time rather than the project's stated continuous-time process.

## Entry template

### EXP-___ — Short title

#### Before running

- **Question or hypothesis:**
- **Graph or process model:**
- **Observable or finite-size estimator:**
- **Sizes and parameter values:**
- **Number of repetitions:**
- **Sources of randomness:** graph / process / sampling / other
- **Seed rule:**
- **Control, baseline, or null model:**
- **Small exact case or sanity check:**
- **Stopping rule or runtime limit:**
- **Code and planned output locations:**

#### After running

- **Date and environment:** Python and important package versions
- **Result:**
- **Uncertainty shown:**
- **Finite-size or boundary effects:**
- **Validation result:**
- **Failures, warnings, or negative results:**
- **Interpretation supported by the experiment:**
- **Claims not supported by the experiment:**
- **Decision or next experiment:**
- **Related attempt, source, prompt, commit, or pull request:**

---

## Experiments

### EXP-012 — N=5,000 multi-seed robustness runs

- **Question:** Check whether the sign and interval evidence for the $\tau=3.5$ versus $\tau=2.5$ second-wave ratio difference depends on the realized degree-sequence seed.
- **Model/data:** Continuous-time SIRS runs with 100 trajectories per role at $N=5{,}000$, in the untracked folders `experiment_2021_N=5000_[3.5,2.5]` through `experiment_2030_N=5000_[3.5,2.5]` under `CODE/final_experiment_architeture /`. The manuscript also counts seed 2020, for 11 seeds total.
- **Observable and method:** Each saved `statistics/statistics.json` reports significant-wave incidence and a two-sample bootstrap interval for the all-run mean-R difference. The manuscript states 10 of 11 intervals exclude zero; seed 2022 is the exception with interval $[-0.0464,0.0153]$.
- **Horizon:** The inspected summaries record `cutoff_multiplier=3.0`, equivalent to $3T_{\rm wave}$. The main manuscript analysis specifies $2.5T_{\rm wave}$, so these runs are a supplementary seed check under a different detector horizon, not exact replications of the primary analysis.
- **Selected saved results:** Seed 2021: means 0.2836/0.1558, difference 0.1278, interval [0.1097, 0.1455]. Seed 2022: 0.3041/0.3202, difference -0.0161, interval [-0.0464, 0.0153]. Seed 2023: 0.3104/0.2193, difference 0.0912, interval [0.0680, 0.1149]. Seed 2024: 0.3053/0.1589, difference 0.1464, interval [0.1293, 0.1634]. Seed 2025: 0.3249/0.1703, difference 0.1546, interval [0.1340, 0.1760]. The 2026–2030 summaries were not extracted individually during this close-out.
- **Important report mismatch:** The manuscript labels seed 2022's $[-0.0464,0.0153]$ interval as a difference in proportions/incidence. The saved JSON identifies it as the bootstrap interval for the mean-R difference. Since all runs in both groups have $R>0$, the observed incidence difference is zero; the inspected output does not support a nontrivial incidence interval. Therefore the manuscript's claim of significant incidence differences in 10/11 seeds is not established by the saved summaries currently inspected.
- **Limitations:** The run folders are untracked at this snapshot; this review did not verify every manifest, source-input hash, trajectory, or statistical computation. Bootstrap and Fisher analyses use run-level independence despite sequential graph chains. Different horizon from the main report limits direct comparability.
- **Status:** Summary files inspected; full reproducibility review pending. Treat as supplementary evidence, not as a replacement for EXP-008.
- **Related records:** DEC-011; ATT-007; `AI/PROMPTS/2026-12-17-matteo-final-project-review.md`.

### EXP-011 — Final-manuscript integrated comparisons

- **Question:** How does transient second-wave behavior vary across finite network sizes and exponent pairs, and how does the degree-based mean-field model compare?
- **Model/data:** The final manuscript reports the main $(\tau=3.5,2.5)$ comparison at $N=1{,}000$ and $5{,}000$, near-boundary $(3.10,2.90)$ comparisons at both sizes, mean-field ODE/eigenvalue calculations, and graph diagnostics.
- **Reported findings:** Main $N=1{,}000$ table reports early extinction 30/100 versus 7/100 and all-run mean R 0.1932 versus 0.2834 (pivot/other); conditional positive-R means 0.3220/0.3047. Main $N=5{,}000$ table reports early extinction 0/100 in both groups and all-run means 0.2957/0.1406. Near-boundary all-run means are 0.2801/0.2398 at $N=1{,}000$ and 0.2171/0.1884 at $N=5{,}000$. The mean-field table reports the threshold consistent with its displayed equations and predicts stronger damping at $\tau=2.5$, with much smaller R than the stochastic simulations.
- **Evidence and qualification:** Values are transcribed from `DELIVERABLES/SIRS_epidemic_waves.tex`; they were not all independently recomputed here. Prior archive review found no retained full N=1,000 artifacts to reproduce the N=1,000 table. The main N=5,000 archived trajectories have q=0.62 metadata, while the input and report state q=0.63. The full result chain is therefore not reproducible from archived inputs as they stand.
- **Interpretation:** Results support a finite-configuration association between broader degree heterogeneity and smaller R in the larger main comparison; the near-boundary difference is smaller. They do not prove an asymptotic transition at $\tau=3$ or establish the proposed hub mechanism causally.
- **Status:** Reported in manuscript; provenance and numerical checks incomplete for this close-out.
- **Related records:** ATT-007; DEC-011; PRF-002 and PRF-003; `AI/PROMPTS/2026-12-17-matteo-final-project-review.md`.

### EXP-006 — Repeat test_2 trajectories at lambda=0.6 and mu=0.02

- **Question:** Reuse the fixed test_2 graphs at an intermediate immunity-loss probability.
- **Graph or process model:** Same N=10,000 graphs as EXP-003 through EXP-005; synchronous discrete-time SIRS simulator.
- **Observable:** Infected percentage per step and extinction time.
- **Parameters:** tau=2.5 and 3.5; lambda=0.6, healing convention 1, mu=0.02, initial infected fraction 0.01, max time 10,000.
- **Repetitions and seeds:** One trajectory per fixed graph; process seed 20261021 for both; no graph regeneration.
- **Result:** Both trajectories extinguished. Tau 2.5 reached extinction after 15 updates; tau 3.5 after 26 updates. Both began with 100 infected vertices.
- **Validation:** Checked graph size, parameter values, initial count, extinction, and SVG XML validity.
- **Limitations:** One graph and trajectory per tau; outputs were temporary and are not stored in the repository.
- **Outputs:** /tmp/test_2_mu_0_02/.
- **Related prompt:** AI/PROMPTS/2026-10-20-matteo-session-close.md (the temporary run was recorded during this session-close update).

### EXP-005 — Repeat test_2 trajectories at lambda=0.6 and mu=0.05

- **Question:** Reuse the fixed test_2 graphs and raise immunity loss while holding lambda and initial infection fixed.
- **Graph or process model:** Same N=10,000 graphs as EXP-003 and EXP-004; synchronous discrete-time SIRS simulator.
- **Observable:** Per-step infected percentage and final infection percentage at the time cap.
- **Parameters:** tau=2.5 and 3.5; lambda=0.6, healing convention 1, mu=0.05, initial infected fraction 0.01, max time 10,000.
- **Repetitions and seeds:** One trajectory per fixed graph; process seed 20261021 for both; no graph regeneration.
- **Result:** Both trajectories remained active at the 10,000-step cap. Tau 2.5 ended at 2.42% infected; tau 3.5 ended at 2.15%. Both began with 100 infected vertices.
- **Validation:** Result JSON parameters and length, graph size, initial count, positive final infection, and SVG XML validity checked.
- **Limitations:** One graph and trajectory per tau; not an estimate of expected behavior and still uses the discrete-time simulator.
- **Outputs:** CODE/test_2/simulation_results_lambda_0_6_mu_0_05/.
- **Related prompt:** AI/PROMPTS/2026-10-20-matteo-test-2-mu-0-05.md.

### EXP-004 — Repeat test_2 trajectories at lambda=0.6

- **Question:** Check the same two fixed test_2 graphs at a higher infection probability while preserving all other process inputs.
- **Graph or process model:** Reuse the N=10,000 graphs generated for EXP-003; same synchronous discrete-time SIRS simulator.
- **Observable:** Per-step infected percentage and extinction time.
- **Parameters:** tau=2.5 and 3.5; lambda=0.6, healing convention 1, mu=0.01, initial infected fraction 0.01, max time 10,000.
- **Repetitions and seeds:** One trajectory per fixed graph; process seed 20261021 for both. No graph regeneration.
- **Result:** Tau 2.5 (21,644 edges) extinguished after 12 updates; tau 3.5 (16,564 edges) after 27 updates. Both started with 100 infected vertices and ended at 0%.
- **Validation:** Result JSON parameters, graph size, initial count, extinction, and SVG XML validity checked.
- **Limitations:** One graph and trajectory per tau; this is descriptive only and remains the discrete-time model.
- **Outputs:** CODE/test_2/simulation_results_lambda_0_6/; summary.json records the settings and file paths.
- **Related prompt:** AI/PROMPTS/2026-10-20-matteo-test-2-lambda-0-6.md.

### EXP-003 — Exploratory N=10,000 SIRS comparison at tau=2.5 and tau=3.5

#### Before running

- **Question or hypothesis:** Check that graph generation and the SIRS pipeline run at a larger size and compare one seeded trajectory for each exponent. This is exploratory, not a statistical test of the wave hypothesis.
- **Graph or process model:** One simple undirected graph per tau, generated by the existing degree sampler, Havel–Hakimi initialization, and the degree-preserving edge-switch chain; current synchronous discrete-time SIRS implementation.
- **Observable or finite-size estimator:** Per-step infected percentage, extinction time, and final state.
- **Sizes and parameter values:** N=10,000; tau=2.5, 3.5; lambda=0.4, healing convention 1, mu=0.01, initial infected fraction 0.01, max time 10,000.
- **Number of repetitions:** One graph and one epidemic trajectory per tau.
- **Sources of randomness:** Graph degree sampling/edge switches and epidemic initial-condition/transmission/immunity-loss randomness.
- **Seed rule:** Graph seed 69; process seed 20261021 for each tau.
- **Control, baseline, or null model:** Descriptive pair only; mean degrees differ and there is no replication or matching control.
- **Small exact case or sanity check:** Check graph and result sizes, 100 initial infecteds, the requested SIRS parameters, extinction, and SVG XML validity.
- **Stopping rule or runtime limit:** Extinction or 10,000 discrete steps.
- **Code and planned output locations:** CODE/test_2_simulator.py; graph data and metadata under CODE/test_2/tau_2_5/ and CODE/test_2/tau_3_5/; results under CODE/test_2/simulation_results/.

#### After running

- **Date and environment:** 2026-10-20; Python standard library, Python 3.
- **Result:** Both graphs had 10,000 vertices. The tau=2.5 graph had 21,644 edges and its trajectory extinguished after 15 updates. The tau=3.5 graph had 16,564 edges and its trajectory extinguished after 44 updates. Both began with 100 infected vertices and ended at 0% infected.
- **Uncertainty shown:** None; one graph and one stochastic trajectory per tau.
- **Finite-size or boundary effects:** This is a finite-size pipeline check; degree sampling results in different mean degrees and edge counts across tau.
- **Validation result:** Both adjacency files had 10,000 rows; result JSONs recorded N=10,000, lambda=0.4, mu=0.01, and 100 initial infecteds; both SVGs parsed as XML; both trajectories reached extinction.
- **Failures, warnings, or negative results:** No runtime or output-validation failures. These runs use the project's discrete-time simulator while the project question is framed in continuous time.
- **Interpretation supported by the experiment:** The generator and simulator completed at N=10,000 for these seeds; under these particular inputs, the tau=3.5 run lasted longer than the tau=2.5 run.
- **Claims not supported by the experiment:** No causal or statistical conclusion about tau, infinite variance, or recurrent epidemic waves; no evidence of adequate MCMC mixing or equivalence to the continuous-time process.
- **Decision or next experiment:** Treat outputs as exploratory. If comparing tau effects, use replicated graph batches and epidemic runs, address the mean-degree difference, and resolve the continuous-time/discrete-time model mismatch.
- **Related attempt, source, prompt, commit, or pull request:** AI/PROMPTS/2026-10-20-matteo-test-2-n10000.md.


### EXP-001 — Exploratory SIRS run on the first tau=2.5 graph batch

#### Before running

- **Question or hypothesis:** Exercise the simulator on the prepared first graph batch and inspect infection-curve outputs; this is a pipeline check, not a test of the project's continuous-time SIRS hypothesis.
- **Graph or process model:** Ten pre-generated undirected adjacency-list graphs from `CODE/test_1_tau2_5/`, each with `N=1000`; the existing simulator's synchronous discrete-time SIRS convention, per-edge infection probability, certain recovery after one step, and immunity-loss probability per step.
- **Observable or finite-size estimator:** Per-step infected percentage plotted against discrete time.
- **Sizes and parameter values:** `tau=2.5`, `N=1000`, `lambda=0.2`, healing convention `1`, `mu=0.01`, initial infected fraction `0.20`, maximum `10,000` steps.
- **Number of repetitions:** One epidemic trajectory on each of the ten input graphs.
- **Sources of randomness:** Graphs were generated beforehand; epidemic random streams are seeded separately for each graph.
- **Seed rule:** `20261020 + graph number` (e.g. graph 0001 uses seed 20261021).
- **Control, baseline, or null model:** None; exploratory run only.
- **Small exact case or sanity check:** Check that ten SVGs are generated and that the plotted time series begins at exactly 20% infected.
- **Stopping rule or runtime limit:** Simulator's extinction stopping rule or 10,000-step cap.
- **Code and planned output locations:** `CODE/test_1_simulator.py`; `CODE/simulation_results_test_1_tau2_5/`; graph representations in `CODE/test_1_tau2_5/test_1_graph_representation/`.

#### After running

- **Date and environment:** 2026-10-20; Python standard library only for batch runner and SVG output.
- **Result:** The original 10%/`mu=0.005` SVGs were deleted and replaced. All ten trajectories reached extinction after 6–13 discrete updates; each initial state had exactly 200 infected vertices (20%). Ten replacement SVGs were created.
- **Uncertainty shown:** No uncertainty estimate; there is one stochastic run per graph.
- **Finite-size or boundary effects:** This is one finite batch at `N=1000`; no graph-size or parameter sensitivity check was performed.
- **Validation result:** Script compiled; generated SVGs were checked for existence and XML validity; the simulator reported graph size 1,000 and initial infected fraction 0.20 for each input.
- **Failures, warnings, or negative results:** None in the runner. Rapid extinction is an outcome of this discrete-time implementation and the selected seeds/parameters.
- **Interpretation supported by the experiment:** The batch runner processes the ten files and produces one curve for each under the requested settings.
- **Claims not supported by the experiment:** No conclusion about continuous-time SIRS, recurrent waves, graph-ensemble behavior, or the effect of `tau` is supported.
- **Decision or next experiment:** Review the discrete-time/continuous-time model mismatch before using the curves as project evidence; run multiple epidemic seeds per graph and pre-specify a wave observable for substantive analysis.
- **Related attempt, source, prompt, commit, or pull request:** `AI/PROMPTS/2026-10-20-matteo-sirs-simulator.md`.

### EXP-002 — Exploratory SIRS run on a tau=3.5 graph batch

#### Before running

- **Question or hypothesis:** Repeat the first exploratory pipeline at `tau=3.5` while holding the graph size, graph count, graph seed, and SIRS inputs fixed, to prepare a visual and trajectory comparison. This is not a definitive test of the continuous-time research hypothesis.
- **Graph or process model:** Generate ten undirected graphs using the current degree sampler and edge-switch generator; simulate each with the current synchronous discrete-time SIRS implementation.
- **Observable or finite-size estimator:** Per-step infected percentage and graph structure SVG for each sample.
- **Sizes and parameter values:** `tau=3.5`, `N=1000`, `m=10`, graph seed `69`; `lambda=0.2`, healing convention `1`, `mu=0.01`, initial infected fraction `0.20`, max time `10,000`.
- **Number of repetitions:** Ten generated graphs and one epidemic trajectory on each.
- **Sources of randomness:** Graph generation and epidemic dynamics; both use the same seed rules as EXP-001.
- **Seed rule:** Graph seed `69`; epidemic seed `20261020 + graph number`.
- **Control, baseline, or null model:** EXP-001 at `tau=2.5` is the descriptive comparison batch; graph batches use the same initial seed but degree-sampling outcomes differ with `tau`.
- **Small exact case or sanity check:** Ten graph JSON files, generator-generated SVGs, ten visualizer SVGs, ten SIRS SVGs; verify each simulation starts with 200 infected vertices.
- **Stopping rule or runtime limit:** Simulator stops at extinction or 10,000 discrete steps.
- **Code and planned output locations:** `CODE/graph_generator.py`; `CODE/graph_visualizer.py`; `CODE/test_1_simulator.py`; outputs under `CODE/test_1_tau3_5/` and `CODE/simulation_results_test_1_tau3_5/`.

#### After running

- **Date and environment:** 2026-10-20; Python standard library only for graph visualization and SVG output.
- **Result:** Ten graphs were generated with `graph_size=1000` and total `edge_count=1639`. All ten seeded epidemic trajectories reached extinction after 5–9 discrete updates, starting with 200 infected vertices (20%). Ten generator SVGs, ten visualizer SVGs, and ten SIRS SVGs were created.
- **Uncertainty shown:** No uncertainty estimate; there is one epidemic trajectory per graph and one generated graph batch.
- **Finite-size or boundary effects:** Results are limited to this `N=1000` batch; no size or seed sensitivity check was performed.
- **Validation result:** Metadata matches `tau=3.5`, `N=1000`, `m=10`, seed `69`; each adjacency has 1,000 rows and `edge_count=1639`; each graph uses exactly `5|E|` proposals; all 30 SVGs parse as XML; all SIRS titles include their input graph filename and all initial states contain exactly 200 infecteds.
- **Failures, warnings, or negative results:** None in generation or output validation. All runs extinguished rapidly under the discrete-time simulator.
- **Interpretation supported by the experiment:** The tau=3.5 batch generation, graph-visualization, and SIRS pipeline ran with the requested inputs.
- **Claims not supported by the experiment:** It does not establish a tau effect, recurrent-wave behavior, continuous-time SIRS conclusions, independence/mixing of graph samples, or a statistically supported comparison between tau values.
- **Decision or next experiment:** Compare curves and graph diagnostics descriptively; before making claims, address the continuous-time/discrete-time mismatch and run multiple epidemic seeds and graph batches.
- **Related attempt, source, prompt, commit, or pull request:** `AI/PROMPTS/2026-10-20-matteo-sirs-simulator.md`.
### EXP-008 — N=5,000 calibrated continuous-time SIRS wave comparison

#### Before running

- **Question or hypothesis:** Compare early-extinction frequency and the second-wave ratio between tau=3.5 (pivot) and tau=2.5 (other), after calibrating the other model's lambda to the pivot first-peak height.
- **Plan source:** Reconstructed during the 2026-11-26 audit from experiment_input.json and manifest.json. No contemporaneous pre-run entry for this parameter set was found in AI/EXPERIMENTS.md.
- **Graph or process model:** Continuous-time SIRS Gillespie simulation on simple undirected graphs. Each role has one sampled degree sequence; the 100 graph samples continue one degree-preserving edge-switch chain and are dependent.
- **Observable or finite-size estimator:** Under the historical rule, early extinction strictly before 2.2(1/mu+1/eta) measured from time zero; spline-smoothed second-wave ratio R; Fisher exact test and two percentile-bootstrap comparisons (all R values and R>0 only).
- **Sizes and parameter values:** N=5,000; lambda_pivot=1.39; lambda_other calibrated to 0.69; mu=1; eta=0.14; initial infected fraction 0.01; time step 0.1; max_time=99.9; 40 splines; alpha=1; exponential knot placement; square-root transform; input q=0.63.
- **Number of repetitions:** 100 graph samples and 100 final epidemic trajectories per role.
- **Sources of randomness:** Degree sampling and graph-switch proposals, initial infected selection and Gillespie events, calibration, and bootstrap.
- **Seed rule:** Master seed 2026; graph and simulation seeds derived from SHA-256 labels; bootstrap seed 2026.
- **Control, baseline, or null model:** Calibrate tau=2.5 infection rate against the tau=3.5 ensemble first-peak height.
- **Stopping rule or runtime limit:** Simulate to max_time=99.9 or extinction; record on the 0.1 grid. Format extinct trajectories with zeros to the end of the grid.
- **Code and planned output locations:** CODE/final_experiment_architeture /experiment.py; input and outputs in CODE/final_experiment_architeture /experiment_material_2026/.

#### After running

- **Date and environment:** 2026-11-17 run, per manifest timestamps; Python 3.10.20, Matplotlib 3.10.9, reportlab 5.1.0.
- **Result:** The completed manifest records lambda_other=0.69. Part A: 0/100 early extinctions in each group; Fisher two-sided p=1. Part B1 (all runs): mean R=0.306448 for pivot and 0.135535 for other; difference 0.170913; 95% percentile-bootstrap interval [0.148128, 0.194253]. Part B2 (R>0) is numerically identical because all 200 runs have R>0.
- **Uncertainty shown:** 100 trajectories per role. Graph samples share a degree sequence and are sequential states of one MCMC chain; adequate mixing and independence were not established. The bootstrap and Fisher calculation treat run outcomes as independent.
- **Finite-size or boundary effects:** N=5,000 and observation horizon 99.9; results are finite-run and conditional on the selected parameters and wave detector.
- **Validation result:** All stages are marked complete. Independent checks found 100 simple, symmetric, degree-preserving, connected graph files per role and 100 trajectories per role with 50 initial infections and 1,000 samples from 0 to 99.9. Means recomputed from wave_metrics.csv agree with statistics.json and the report's rounded N=5,000 table.
- **Failures, warnings, or negative results:** Input and manifest specify spline q=0.63, while all final trajectory metadata records q=0.62; the report also says q=0.62. The saved statistics therefore cannot be reproduced from the declared input without resolving this mismatch. The manifest code_revision is 49c1773, while five of its hashed script blobs differ from that commit; the recorded script hashes do match the current files.
- **Interpretation supported by the experiment:** Under the saved finite configuration and detector, the mean second-wave ratio is higher for the tau=3.5 group than for the tau=2.5 group, with the recorded bootstrap interval excluding zero.
- **Claims not supported by the experiment:** The run does not establish a general asymptotic tau effect or prove that hubs cause the difference. The sampling dependence and unverified mixing limit the inferential interpretation.
- **Decision or next experiment:** Align input and output smoothing settings; account for graph-chain dependence; and preserve the exact code revision and settings used for any rerun.
- **Related attempt, source, prompt, or pull request:** ATT-002; DEC-006; SRC-001 and SRC-002; AI/PROMPTS/2026-11-26-matteo-project-audit.md.

**Detector addendum (2026-11-26):** The saved wave metrics and statistics above were generated by the detector that preceded DEC-007, with the early-extinction cutoff measured from time zero. They are historical EXP-008 results and are not outputs of the revised global-minimum rule or the shared P1-anchored cutoff. In the prior detector's saved P2 timings, 53/100 pivot and 14/100 other delays exceeded 2.2 `T_wave`; 5/100 pivot delays exceeded 2.5 `T_wave`. These timings motivate a sensitivity check but are not a new experiment result. Temporary compatibility passes processed the 200 stored trajectories with the unified multiplier 2.5 without writing over EXP-008; they reported no incomplete windows and 0/100 early extinctions in each role. Formal comparisons are planned in EXP-009.

### EXP-010 — Graph-chain overlap diagnostics and early-extinction R recoding

- **Question:** What graph-sampling diagnostics are supported by the saved batches, and do Part B values change when all early extinctions are coded as R=0?
- **Model/data:** Read the saved simple-graph batches and wave-analysis records for N=1,000 and N=5,000, with tau=3.5 (pivot) and tau=2.5 (other); no new graphs or epidemics were generated.
- **Observables:** Pooled accepted switches / proposals; mean shared-edge fraction across the 99 adjacent pairs among 100 saved graphs; sample lag-one autocorrelation of that 99-value overlap series; early-extinction counts and all-run/positive-R summaries.
- **Method:** Compute each overlap as |E_i intersection E_(i+1)|/|E|. Keep the overlap ACF descriptive; it is not an edge-wise ACF or proof of mixing. Recode R=0 for early extinctions in memory and recompute bootstrap and Fisher summaries using the saved seed and resample count. The archived wave-analysis files were not changed.
- **Graph diagnostics:** N=1,000 pivot/other acceptance rates 0.992765/0.897628, mean overlap 0.004112/0.047287, and overlap ACF1 0.141497/0.059409. N=5,000 pivot/other acceptance rates 0.997951/0.984366, mean overlap 0.001117/0.007360, and overlap ACF1 -0.055827/0.046438.
- **Exclusion finding:** Calibration record other/graph_0010 has t(P1)=4.5 versus median 2.0, exceeding the 2.0-unit tolerance. The later wave detector records P1=3.0, R=0.229223, and no early extinction; the two detectors' peak definitions differ and should be reconciled.
- **R-recoding result:** At N=1,000, six of 13 early extinctions in tau=2.5 and one of 31 in tau=3.5 previously had R>0. After coding them zero, the excluded-run all-R means are 0.192776/0.272075 and the positive-R counts are 59/86. Including graph_0010 gives tau=2.5 n=100, mean R=0.271647, and 87 positive-R runs. Fisher p=0.003405 remains significant in either case; the all-run bootstrap intervals exclude zero and positive-R intervals include zero. N=5,000 has no early extinctions, so its means are unchanged.
- **Limitations:** Graph states within batches are sequential and only have the chosen 5|E| spacing; acceptance and aggregate overlap statistics cannot establish stationarity or mixing. The saved N=5,000 q=0.62 metadata versus q=0.63 input mismatch remains unresolved.
- **Related records:** ATT-005; DEC-009; SRC-003; AI/PROMPTS/2026-11-29-matteo-graph-diagnostics.md.

### EXP-009 — Shared-multiplier sensitivity for wave search and early extinction

#### Before running

- **Question or hypothesis:** Determine how both early-extinction classifications and second-wave measurements change when the shared P1-anchored horizon uses 2.2, 2.5, or 3.0 `T_wave`.
- **Graph or process model:** Reanalyze the existing continuous-time SIRS trajectories from EXP-008; do not generate new graphs or epidemic paths for this detector-sensitivity check.
- **Observable or finite-size estimator:** Per-run early-extinction status, `second_wave_status`, `R`, and delay `t(P2)-t(P1)` where P2 is accepted; summarize status counts and role-specific R distributions at each shared multiplier.
- **Sizes and parameter values:** Existing N=5,000, 100 trajectories per role, mu=1, eta=0.14, lambda_pivot=1.39, lambda_other=0.69, and initial fraction 0.01. The saved trajectory metadata records q=0.62 while the input/manifest record q=0.63; the working input uses `t_wave_multiplier=2.5` while the saved manifest records 2.2. Resolve the input/manifest differences before treating this as an official reanalysis.
- **Number of repetitions:** Reuse the 100 stored trajectories per role at each of the three multipliers.
- **Sources of randomness:** None added; all parameter settings and stochastic paths are held fixed across detector windows.
- **Seed rule:** Reuse EXP-008 trajectories and seeds; no new random seeds.
- **Control, baseline, or null model:** Within-trajectory comparison across the shared multiplier; 2.2 is the student's proposed value and the working input currently uses 2.5.
- **Small exact case or sanity check:** Use the synthetic cases recorded in ATT-003 and ATT-004; confirm that a trajectory lacking observations beyond its requested horizon is not zero-coded as having no second wave, and that an extinct run without a valid P1 is marked early.
- **Stopping rule or runtime limit:** Reanalysis only; no epidemic simulation.
- **Code and planned output locations:** `wave_finder.py`; if the group accepts a reanalysis, write it to a new versioned output directory and preserve `experiment_material_2026/wave_analysis/` as the EXP-008 record.

#### After running

- **Status:** Planned; no formal sensitivity results produced. The 2.5 pass in ATT-004 was an integration check only.
- **Related attempt, source, prompt, commit, or pull request:** ATT-003 and ATT-004; DEC-007 and DEC-008; `AI/PROMPTS/2026-11-26-matteo-unified-wave-multiplier.md`.

### EXP-007 — Calibrated continuous-time SIRS wave comparison

#### Before running

- **Question or hypothesis:** Compare early extinction frequency and second-wave ratio between tau=3.5 (pivot) and tau=2.5 (other), after calibrating the other model's lambda to match the pivot's first-wave peak.
- **Graph or process model:** Continuous-time SIRS Gillespie process on 100 generated simple graphs per role; degree-preserving graph samples within each batch are sequential and dependent.
- **Observable or finite-size estimator:** Early extinction before `T_wave`; two Part B mean-R comparisons with within-group bootstrap CIs: all runs with zero-coded absent peaks, and the subset with `R>0`.
- **Sizes and parameter values:** N=1,000; lambda pivot=0.75; calibrated lambda other=0.28; mu=1 (recovery); eta=0.1 (immunity loss); initial infection fraction 5%; 100 unit-spaced samples; smoothing window 2; `T_wave=2*(1/mu+1/eta)=22`.
- **Number of repetitions:** 100 graph samples and 100 epidemic trajectories per role.
- **Sources of randomness:** Graph generation, SIRS event process, bootstrap.
- **Seed rule:** Master seed 2026; stage, role, graph ID, and candidate labels are SHA-256-derived; separate deterministic bootstrap seeds for all runs and positive-R runs are recorded in the manifest.
- **Control, baseline, or null model:** Tau=3.5 pivot calibrated against tau=2.5 other model.
- **Small exact case or sanity check:** Confirm 50 initial infecteds per run, shared 100-sample time grid, and threshold classification against extinction times.
- **Stopping rule or runtime limit:** Trajectories simulated on the configured 100-sample grid; event simulation stops at extinction or horizon.
- **Code and planned output locations:** `CODE/experiment.py`; report and raw outputs in `CODE/experiment_material_2026/`.

#### After running

- **Date and environment:** 2026-10-23; Python 3.12.4; reportlab 4.4.9; pypdf validation. After the threshold and Part B definitions were updated, the full experiment was rerun with the same master seed and `extensive_generation=true`.
- **Result:** With `T_wave=22`, early-extinction counts were 83/100 (pivot) and 86/100 (other); Fisher two-sided p=0.696473. Part B1 (all runs): zero-R counts 83 and 73; means 0.661247 and 0.444004; difference 0.217242; 95% bootstrap CI [-0.388477, 1.213788]. Part B2 (`R>0`): n=17 and 27; means 3.889687 and 1.644461; difference 2.245225; 95% bootstrap CI [-0.784532, 7.481461]. Both intervals include zero.
- **Uncertainty shown:** 100 runs per group for B1; 17 and 27 positive-R runs for B2. Graph samples within each batch are dependent.
- **Finite-size or boundary effects:** N=1,000 and 100 time samples; results are finite-run and sensitive to the chosen T_wave cutoff. The 22-unit threshold is a student-selected approximation for two-wave timescale, not an estimated wave period.
- **Validation result:** Saved configuration, manifest, trajectories, wave-analysis files, statistics, and the 211-page PDF agree on multiplier 2, T_wave=22, zero-coded no-second-peak values, and both bootstrap populations; all stages complete. Extensive outputs include 200 graph PNGs and 200 trajectory plots in both PNG and SVG. Each trajectory plot now shows a title, continuous SIRS parameters, time axis, and infected fraction axis.
- **Failures, warnings, or negative results:** No mechanical failures in the recalculation. Part A does not reject equal early-extinction frequency; Part B interval includes zero. The graph-chain length does not establish adequate MCMC mixing.
- **Interpretation supported by the experiment:** Under this finite configuration and cutoff, no statistically significant difference was detected by the specified tests.
- **Claims not supported by the experiment:** No general claim about degree exponent effects, true two-wave periods, infinite-size behavior, or fully independent graph sampling.
- **Decision or next experiment:** Treat the doubled threshold as an operational choice. Sensitivity to alternative thresholds and mixing diagnostics would help assess robustness.
- **Related attempt, source, prompt, or pull request:** `AI/PROMPTS/2026-10-23-matteo-experiment-architecture.md`; `AI/DECISIONS.md` DEC-004 and DEC-005.

