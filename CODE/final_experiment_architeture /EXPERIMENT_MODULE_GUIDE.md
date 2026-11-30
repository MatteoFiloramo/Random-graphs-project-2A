# Experiment code: inputs, modules, and functions

## Run and edit the experiment

Edit [`experiment_input.json`](experiment_input.json), then run:

```bash
python CODE/experiment.py CODE/experiment_input.json
```

The JSON is the only run input. Its `initial_infected_fraction` is the initial
infected share of each graph. `parameters.pivot.lambda` is the per-edge
transmission probability per discrete time step. `parameters.shared.eta` is
the probability that a recovered vertex loses immunity in a step. The existing
simulator recovers every infected vertex after one step, so `mu` must remain
`1.0`. A null `parameters.other.lambda` asks the fair-control module to
calibrate the comparison probability. `simulation_time` counts samples,
including time zero; for 100 samples the simulator is called through step 99.
`output_directory` is a relative subfolder beside the input file. A run
replaces that folder's previous contents.

`t_wave_multiplier` is the single multiplier for both the second-peak search
window and early-extinction deadline. Both are anchored at the first valid peak
P1: the search ends at `t(P1) + t_wave_multiplier*T_wave`, where
`T_wave = 1/mu + 1/eta`, and extinction strictly before that deadline is early.
If extinction occurs without a valid P1, the trajectory is marked as an early
extinction because no P1 anchor exists.

The reported wave ratio `R` is set to zero for every early extinction, even if
a temporary second-wave candidate was detected before extinction. In that
case, the candidate ratio is retained separately as `detected_R`. A trajectory
whose observation horizon does not establish the full search window has no
valid `R` and is not treated as a zero-wave outcome.

The workflow uses `epidemy_simulator.simulate_sirs`, the existing synchronous
discrete-time process. The earlier duplicate `continuous_sirs.py` has been
removed. The extensive flag creates graph and trajectory PNGs directly with
Matplotlib in their module folders. The report contains the calibration
overlay and tables, not the collection of individual graph and trajectory
images. Both Part B bootstrap calculations use `master_seed` as their seed.

The graph sampler starts from a Havel--Hakimi realization. It does not save
that initialization as `graph_0000`; it advances the chain by `5|E|` proposals
before saving `graph_0001`, then uses another `5|E|` proposals between saved
graphs. There is no additional burn-in interval. Each proposal selects two
distinct undirected edges uniformly without replacement and selects one of the
two cross-pairings with probability one half. Proposals that would create a
shared-endpoint switch, a self-loop, or a duplicate edge are rejected as
self-transitions and remain in the proposal denominator.

Each generated-graph `metadata.json` records the pooled switch acceptance rate
(accepted switches divided by all proposals), connectivity counts, and the
mean fraction of shared edges across adjacent saved graphs. It also records the
lag-one sample autocorrelation of the resulting overlap-fraction sequence,
centered by the full-series mean and normalized by the full-series sum of
squared deviations.
For 100 saved graphs, the overlap mean uses 99 adjacent pairs. These values are
descriptive diagnostics for states spaced `5|E|` proposals apart; they do not
establish that the chain has mixed or that the graph samples are independent.

The batch-level metadata fields are
sampling_diagnostics.switch_acceptance_rate,
sampling_diagnostics.mean_fraction_shared_edges_between_consecutive_saved_graphs,
and sampling_diagnostics.lag1_autocorrelation_of_shared_edge_fraction. Each
per-graph component JSON also records its switch acceptance rate and overlap
with the previous saved graph (undefined for the first saved sample).

## Module responsibilities

| Module | Responsibility | Main inputs | Outputs |
|---|---|---|---|
| `experiment.py` | Validate the JSON and coordinate stages | One JSON path | Manifest and stage records |
| `graph_generator.py` | Generate graph samples and save graph records and optional plots | Tau, graph size/count, seed | Adjacency JSON, component summaries, PNGs |
| `epidemy_simulator.py` | Simulate and save discrete SIRS trajectories | Graph, probabilities, initial fraction, horizon, seed | Trajectory JSON and optional PNG |
| `fair_control_adapter.py` | Calibrate the other model and save calibration outputs | Pivot runs, graph batches, rate candidates | Selected rate, trace, overlay PNG |
| `wave_finder.py` | Detect waves and save metrics | Trajectories, rates, smoothing and exclusions | Wave records, summary CSV/JSON |
| `tester.py` | Compute Part A and Part B statistics and write the report | Enriched runs and bootstrap inputs | Statistics and `results.pdf` |

## Function guide

### `experiment.py`

- `_write_json(path, value)`: serialize a manifest or statistics mapping to a
  readable UTF-8 JSON file. Input: path and mapping. Output: replaced file.
- `_seed(master_seed, *labels)`: derive a repeatable graph or simulation seed.
  Input: master seed and stage labels. Output: integer seed.
- `validate_input(config)`: check required fields and discrete-simulator
  probability ranges. Input: parsed JSON object. Output: normalized settings;
  invalid settings raise `ValueError` before output cleanup.
- `_simulate_batch(role, rate, graphs, config, phase, candidate)`: call the
  existing simulator for each graph and attach run metadata. Input: graph
  samples, rate, and run settings. Output: in-memory trajectory records.
- `_record_stage(output, manifest, name, status)`: update the run manifest and
  stage log. Input: output folder and stage state. Output: replaced JSON logs.
- `run_experiment(input_path)`: create the configured output layout and call
  each module in order. Input: one JSON path. Output: run folder.
- `main()`: parse the optional input-file argument and invoke the workflow.
  Input: command line. Output: process status and printed run folder.
- Nested `make_json_safe(item)` in `_write_json`: convert non-finite numeric
  values to printable strings before JSON encoding. Input: nested value.
  Output: JSON-safe value.

### `graph_generator.py`

- `is_graphical(degrees)`: check whether a degree sequence has a simple graph
  realization. Input: degrees. Output: Boolean.
- `adjust_degree_sequence(degrees, n_bound)`: reduce invalid sampled degrees
  until the sequence is graphical. Input: degrees and maximum degree. Output:
  adjusted sequence.
- `sample_degree_sequence(n, tau, rng)`: sample and repair a power-law degree
  sequence. Input: size, exponent, and random generator. Output: degrees.
- `havel_hakimi(degrees)`: construct an initial simple graph. Input: degrees.
  Output: adjacency mapping.
- `_edge_list(graph)`: list each undirected edge once. Input: adjacency
  mapping. Output: edge pairs.
- `edge_switch_chain(graph, steps, rng, return_stats)`: advance the
  degree-preserving Markov chain. Input: graph, proposal count, random
  generator. Output: graph and, when requested, proposal diagnostics.
- `connected_components(graph)`: find and order graph components. Input:
  adjacency mapping. Output: component vertex lists.
- `generate_graphs(tau, n, m, output_dir, seed)`: generate the graph batch.
  The experiment calls it without `output_dir` so saving stays in the explicit
  `save_graph_batch` call. Output: graph samples, per-sample acceptance and
  adjacent-edge-overlap values, and batch diagnostics including mean overlap
  and its lag-one autocorrelation.
- `save_graph_batch(batch, output_dir, role, model_id, seed, render_png)`: save
  each graph, component data, batch metadata, and optional PNGs. Input: batch
  from `generate_graphs` and a role output folder. Output: metadata summary
  with sampler procedure, burn-in convention, acceptance and overlap
  diagnostics, and connectivity summary.
- `_save_graph_png(path, adjacency, graph_id)`: draw a graph directly to PNG
  with Matplotlib. Input: graph and destination. Output: PNG file.

### `epidemy_simulator.py`

- `_normalize_graph(graph)`: validate and normalize adjacency lists. Input:
  sequence or vertex mapping. Output: compact adjacency rows.
- `simulate_sirs(graph, infection_rate, immunity_loss_rate, initial_infected,
  initial_infected_fraction, max_time, seed)`: run the existing synchronous
  SIRS process. Input: graph, per-step probabilities, initial state settings,
  horizon, and seed. Output: time points, infection percentages, and run
  parameters.
- `plot_infection_curve(result, path, graph_name)`: create the legacy SVG
  infection plot. Input: simulator result and optional path/title. Output:
  SVG text and, when requested, an SVG file.
- `save_trajectory(result, output_dir, role, graph_id,
  extensive_generation)`: enrich and save a trajectory; optionally call the
  Matplotlib plotter. Input: simulator result and run identifiers. Output:
  saved JSON, optional PNG, and enriched record.
- `format_trajectory(result, role, graph_id)`: add counts, fractions,
  extinction status, and identifiers to the simulator result. Input: result
  and run identifiers. Output: enriched mapping.
- `plot_trajectory_png(result, path, title)`: render one labeled trajectory
  directly to PNG. Input: enriched result, destination, title. Output: PNG.

### `fair_control_adapter.py`

- `CalibrationError`: exception for calibration conditions that require the
  run to stop.
- `_mean_curve(runs)`: average equally sampled trajectories point by point.
  Input: run records. Output: mean infected fractions.
- `_first_peak(run, rate, smoothing_window)`: locate the first smoothed peak.
  Input: one run and smoothing settings. Output: time/height pair or `None`.
- `_consistency(runs, rate, window)`: apply the 95%-within-two-steps peak-time
  rule. Input: runs and smoothing settings. Output: pass flag, peak list, and
  outlier IDs.
- `check_peak_time_consistency(runs, rate, window)`: return the consistency
  check as a named record. Input: runs and settings. Output: check mapping.
- `_average_peak(curve, window, rate)`: find the maximum of a smoothed mean
  curve. Input: curve and settings. Output: index, aligned time, and height.
- `_candidate_record(rate, runs, pivot_curve, target, window, phase)`: score
  one calibration candidate. Input: candidate runs and pivot target. Output:
  candidate metrics and retained runs.
- `calibrate_lambda_other(lambda_pivot, pivot_runs, simulate_other,
  smoothing_window)`: run coarse and fine candidate searches. Input: pivot
  target and callback for candidate simulations. Output: selected rate and
  full candidate trace.
- `save_calibration_outputs(directory, calibration, pivot_runs, other_runs,
  pivot_exclusions, other_exclusions)`: save calibration JSON/CSV and a
  Matplotlib overlay. Input: selected calibration and runs. Output: three
  files in the calibration folder.

### `wave_finder.py`

- `_local_maximum_indices(values)`: identify strict local maxima and collapse
  flat peak plateaus to one representative sample. Input: smoothed series.
  Output: peak indices.
- `analyze_trajectory(trajectory, *, infection_rate, recovery_rate,
  immunity_loss_rate, smoothing_window, t_wave_multiplier=2.5)`: locate
  P1, then compare each local maximum in the P1-anchored window with the global
  minimum since P1. Select the largest rise and accept it at the inclusive 2%
  first-wave threshold. An incomplete observation window has its own status.
  Input: one trajectory and model rates. Output: wave analysis record.
- `_landmark(index, times, values)`: package one landmark. Input: index and
  aligned series. Output: index/time/value record.
- `is_early_extinction(trajectory, recovery_rate, immunity_loss_rate,
  t_wave_multiplier)`: classify extinction before the configured cutoff.
  Input: trajectory and shared threshold settings. Output: Boolean.
- `analyze_and_save_batch(role_runs, output_dir, recovery_rate,
  immunity_loss_rate, smoothing_window, exclusions, t_wave_multiplier)`: run
  wave analysis per role and save JSON/CSV/exclusion
  files. It raises an error if any observation window is incomplete. Input:
  final runs and settings. Output: records and role summaries.

### `tester.py`

- `write_results_pdf(path, report, overlay_path)`: format the run summary,
  calibration overlay, tests, and landmarks as a PDF. Input: report mappings
  and overlay path. Output: `results.pdf`; individual graph/trajectory images
  are not embedded.
- `_table(rows, widths, small)`: format report rows as a styled table. Input:
  rows and layout options. Output: ReportLab table.
- `_fmt(value)`: format a statistic or missing value for the report. Input:
  scalar. Output: display string.
- `_landmark_text(value)`: format a peak/trough as time and value. Input:
  landmark record or empty value. Output: display string.
- `fisher_exact_two_sided(table)`: calculate the two-sided Fisher exact test.
  Input: 2x2 counts. Output: odds ratio, p-value, and decision.
- `_quantile(values, probability)`: linearly interpolate an empirical
  quantile. Input: values and probability. Output: scalar quantile.
- `bootstrap_mean_difference(pivot_values, other_values, resamples, seed)`:
  bootstrap the pivot-minus-other mean difference. Input: two groups and one
  seed. Output: estimate, 95% interval, and decision.
- `analyze_runs(pivot_runs, other_runs, exclusions, recovery_rate,
  immunity_loss_rate, bootstrap_resamples, bootstrap_seed,
  t_wave_multiplier)`: compute Part A and both Part B summaries. The same
  bootstrap seed is used for all-run and positive-R comparisons. Output:
  statistics mapping.
- Nested `probability(x)` in `fisher_exact_two_sided`: evaluate one
  hypergeometric table probability. Input: first-row count. Output:
  probability under the fixed margins.
