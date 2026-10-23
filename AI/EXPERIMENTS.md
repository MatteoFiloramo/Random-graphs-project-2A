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
| EXP-007 | Calibrated continuous-time SIRS wave comparison | Early extinction; all-run and positive-R mean comparisons | N=1,000; 100 graphs/model; lambda pivot=0.75, calibrated other=0.28; eta=0.1, mu=1; T_wave=22 | run; post-processed analyses | CODE/experiment_material_2026/ |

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

