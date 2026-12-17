# AI working session: experiment architecture implementation

- **Date:** 2026-10-23
- **Participating student:** Matteo Filoramo (inferred from project group and prior prompt records; please correct if needed)
- **AI tool and interface:** Codex desktop
- **Visible model:** GPT-6
- **Branch:** `Part_1`
- **Purpose:** Implement the workflow in `CODE/Complete_Architecture_Description_Final.pdf` and run it with `CODE/Experiment_Run_Inputs.pdf`.
- **Initial student prompt:** “You should implement the experiment architecture from CODE/Complete_Architecture_Description_Final.pdf and then run the experiment using the inputs from CODE/Experiment_Run_Inputs.pdf. Ask any clarificatory questions if you need”
- **Follow-up student clarification:** “you should use the specified parameters in Experiment_Run_Inputs.pdf and initial fraction 5%”
- **Files influenced:** `CODE/continuous_sirs.py`, `CODE/wave_finder.py`, `CODE/fair_control_adapter.py`, `CODE/tester.py`, `CODE/experiment.py`, `CODE/experiment_run_config.json`, and this prompt record.
- **AI contribution so far:** Added a Gillespie continuous-time SIRS simulator; smoothing, wave landmark and R analysis; peak-height/peak-time calibration; Fisher exact and bootstrap analysis; run orchestration, provenance/output handling, report generation; and the supplied known run inputs with the clarified 5% initial infection fraction.
- **Important implementation conventions:** Interpreted the run sheet and architecture as using `eta` for immunity loss and `mu` for recovery, despite the older project convention assigning `mu` to immunity loss. Samples are on a unit-spaced grid. The required number of samples is absent from the run-input PDF; the runner requires it as `--simulation-time` and has not been launched.
- **Pre-existing repository state:** Branch `Part_1`; at start, 122 tracked files under `CODE/TESTS/` were deleted and additional modifications/untracked files were present. These were preserved.
- **Checks performed:** Parsed all implementation modules with Python's AST parser. Ran smoke checks for a two-vertex Gillespie extinction case, centered window-2 smoothing/alignment, and a known Fisher exact p-value. All passed. The full experiment and final PDF have not been run because the sample count is unspecified.
- **Student review status:** Implementation and mathematical conventions are awaiting student review; the requested experiment remains pending the simulation sample count.
- **Commit or pull request:** None yet.

## Dated addendum — run input and completed experiment

- **Date:** 2026-10-23
- **Student clarification:** The student annotated “sample count” with “100 steps.” This was implemented as 100 unit-spaced samples at times 0 through 99 and added to `CODE/experiment_run_config.json` as `simulation_time: 100`.
- **Implementation correction before final run:** The first execution completed simulation and analysis but the report builder expected a missing disconnected-graph count. During report inspection, the calibration MSE was also found to use the shifted smoothed-array index rather than the physical first-peak time, making several MSE values incorrectly zero. The MSE window was corrected to include raw samples strictly before `T_peak`; residuals are now paired by raw/smoothed vector index, with the even-window half-sample landmark alignment recorded separately. The first run's outputs were preserved under `/tmp/sirs_experiment_material_2026_initial_run`; the experiment was rerun with the same configuration and seeds.
- **Final run output:** `CODE/experiment_material_2026/`; manifest and `COMPLETE` marker report successful completion. The report is 11 pages. Calibration selected `lambda_other=0.28` at the fine-grid match.
- **Observed finite-run results:** N=1,000 and 100 dependent edge-switch graph samples per model; 100 final SIRS trajectories per role; all trajectories had 100 samples. Early-extinction counts before `T_wave=11` were 7/100 for pivot and 34/100 for other; Fisher two-sided p-value `2.690912456013725e-06`. No trajectories in either group survived infection through the full 100-sample horizon, so the non-extinct Part B R comparison and bootstrap interval are not estimable for this run. These are descriptive results for this finite configuration, not general claims about the degree exponents.
- **Checks after the final run:** Verified graph and trajectory counts, 50 initial infecteds per N=1,000 run, all 100-point time grids, MCMC proposal counts in graph metadata, calibration trace/match, analysis JSON, completed stage statuses, and PDF text. Rendered and visually inspected the final PDF pages, including the calibration overlay, statistical summary, and final landmark table.
- **Student review status:** The student supplied the 100-step value; interpretation of “100 steps” as 100 samples at unit spacing, the implementation, and the reported results still await review.

## Dated addendum — Part B eligibility correction

- **Date:** 2026-10-23
- **Student follow-up:** Asked why Part B did not use the runs that Part A counted as not early extinct.
- **Finding:** The architecture explicitly says Part B excludes trajectories that die out before `T_wave`, and includes `R=0` for later-surviving runs without a significant second peak. The implementation incorrectly filtered on `status != "extinct"`, which required infection to remain active through the full finite horizon and excluded all runs in both groups.
- **Correction:** Part B now uses `not early_extinction` as its eligibility rule. The report heading names the cutoff, and the saved statistics/report were recomputed from the existing simulations and wave analyses; the stochastic experiment itself was not rerun.
- **Corrected Part B results:** Eligible n=93 (pivot) and 66 (other); mean R=0.711018 and 0.672734; pivot-minus-other difference=0.0382839; 95% bootstrap CI [-0.648337, 1.16151], so the interval includes zero. Runs without a significant second wave contribute R=0 (76 pivot, 39 other).
- **Check:** Confirmed the regenerated PDF text contains the corrected Part B counts, means, interval, and decision. The earlier Part B result in the preceding addendum is superseded by this correction.
- **Student review status:** The correction follows the architecture's explicit eligibility rule and is ready for student review.

## Dated addendum — doubled T_wave cutoff

- **Date:** 2026-10-23
- **Student instruction:** “considera t wave pari al doppio (così dovrebbe rappresentare circa il periodo di due onde)” (“use twice T_wave, as that should roughly represent the period of two waves”).
- **Decision recorded:** Use `T_wave = 2 * (1/mu + 1/eta)`, which equals 22 time units for `mu=1`, `eta=0.1`. This is an operational cutoff chosen by the student, not a theoretical derivation of the period of two waves.
- **Changes:** Added `t_wave_multiplier: 2.0` to the run configuration; made early-extinction classification and Part A/Part B statistics use the multiplier; updated report provenance and methods to state the cutoff. Reclassified existing trajectories and recomputed Part A and Part B without rerunning stochastic simulations.
- **Results:** `T_wave=22`. Part A early-extinction counts were 83/100 (pivot) and 86/100 (other), Fisher two-sided `p=0.696473`. Part B eligible counts were 17 and 14; mean R values were 3.31875 and 1.37824; pivot-minus-other difference was 1.94051 with 95% bootstrap CI [-1.10202, 7.25285], which includes zero.
- **Checks:** Confirmed the saved config and manifest record multiplier 2; confirmed trajectory classifications match the 22-unit cutoff, updated statistics are consistent with Part A/B sample sizes, and the regenerated 11-page PDF contains the same values and states `T_wave=2(1/mu+1/eta)`.
- **Student review status:** The doubled cutoff and its interpretation as an approximate two-wave period are student-selected; computed results are ready for review.

## Dated addendum — extensive-generation rerun

- **Date:** 2026-10-23
- **Student instruction:** Rerun the experiment with the `Extensive` flag set to true.
- **Changes:** Set `extensive_generation: true` and reran the full experiment with the same model parameters, doubled `T_wave`, Part B definitions, master seed, and derived seeds. The previous report-only run was preserved under `/tmp/sirs_experiment_material_2026_pre_extensive`; the canonical `CODE/experiment_material_2026/` now contains the complete extensive run.
- **Outputs and result:** The manifest records `extensive_generation: true`; 200 graph PNGs and 200 trajectory PNGs were generated. The 11-page PDF includes both Part B bootstrap comparisons. Results match the deterministic post-processing from the same seeded trajectories: Part A counts 83/100 and 86/100; B1 means 0.661247 and 0.444004, difference 0.217242, CI [-0.388477, 1.213788]; B2 means 3.889687 and 1.644461, difference 2.245225, CI [-0.784532, 7.481461].
- **Checks:** Manifest and all stages complete; all 200 graph and 200 trajectory PNGs present; report text agrees with saved statistics; no “eligible” filter appears in Part B.
- **Student review status:** Full extensive run and report are ready for review.

## Dated addendum — two Part B bootstrap populations

- **Date:** 2026-10-23
- **Student instruction:** Record absent second peaks as `R=0`; remove the eligible-run filter; report Part B as two bootstrap comparisons, one on all simulations and one on only nonzero R values.
- **Changes:** Part B now computes within-group bootstrap CIs for the pivot-minus-other mean R difference on all analyzed simulations and separately on `R>0` runs. Each comparison has its own deterministic seed recorded in the manifest. The report no longer presents an eligible-run population or filter.
- **Results:** All-run comparison: n=100 per group; zero-R counts 83 (pivot) and 73 (other); means 0.661247 and 0.444004; difference 0.217242; 95% CI [-0.388477, 1.213788]. Positive-R comparison: n=17 and 27; means 3.889687 and 1.644461; difference 2.245225; 95% CI [-0.784532, 7.481461]. Both intervals include zero.
- **Checks:** To be completed after validating regenerated report and statistics.
- **Student review status:** The requested two-population interpretation is implemented; results await review.

## Dated addendum — labeled trajectory figures in the extensive PDF

- **Date:** 2026-10-23
- **Student instruction:** Add missing references to generated simulation PDFs, specifically axes and titles, using the existing plotting support in `epidemy_simulator`.
- **Clarification:** Adapted the existing `plot_infection_curve` to recognize the continuous-time result schema (`lambda`, `mu_recovery`, `eta_immunity_loss`) while preserving its legacy discrete-time schema. In this context, “continuous SIRS parameters” refers to those field names and rate labels.
- **Changes:** Trajectory PNGs now include graph/role title, N and SIRS parameters, initial infection fraction, tick labels, and labeled time and infected-fraction axes. Added matching SVG output via `plot_infection_curve`; extensive report generation now embeds all 200 trajectory PNGs in an individual-trajectory appendix. The same seeded trajectory data were reused; the stochastic simulations were not rerun.
- **Checks:** Regenerated 200 PNG and 200 SVG plots; visually inspected a PNG; confirmed SVG title, axes, and parameter labels; regenerated and checked the PDF has 211 pages, includes the trajectory appendix, and all stages report complete. Code hashes in the manifest were refreshed.
- **Student review status:** Plot and PDF changes are ready for review.
