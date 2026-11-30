# Current status and handoff

## Update — 2026-11-30

- The active code now treats fair-control first-peak outliers as calibration-only exclusions. All completed trajectories enter wave summaries and final tests.
- Early extinction is descriptive only and requires extinction before the P1-anchored search horizon with no significant second wave detected. A significant pre-extinction wave retains its measured R.
- Fisher's exact test now compares significant-wave incidence (`R >= 0.02`) with `R=0`. The unconditional bootstrap includes every run; the conditional bootstrap includes only `R >= 0.02`. Report tables show early-extinction counts descriptively alongside wave-incidence counts.
- `tester.py` and `wave_finder.py` compile successfully. No behavior-level tests or full experiment were run. Existing archived statistics and PDFs were not regenerated and remain outputs of earlier rules.
- See DEC-009, ATT-006, and `AI/PROMPTS/2026-11-30-matteo-statistical-classification.md`.

## Update — 2026-11-29

- The active wave analysis now codes every early extinction as R=0, retains any pre-extinction candidate ratio as detected_R, and leaves incomplete search windows invalid rather than zero-coded. The existing N=1,000 and N=5,000 wave-analysis archives were not overwritten; report statistics were recalculated from the saved records under this convention.
- The N=1,000 tau=2.5 exclusion graph_0010 is a calibration peak-time outlier: calibration t(P1)=4.5, median=2.0, tolerance=2.0. The separate wave detector records P1=3.0, so those peak definitions need harmonization.
- The graph generator now reports switch acceptance, mean shared-edge fraction between adjacent saved graphs, lag-one autocorrelation of the overlap-fraction series, sampling/burn-in details, and connectivity in generated metadata. These are descriptive diagnostics, not evidence of adequate mixing.
- The report's N=1,000 tables and conclusion use zero-coded early-extinction results and include an all-100-run sensitivity analysis for graph_0010. The N=5,000 results are unchanged because no run was early extinct.
- Remaining issues include the calibration/wave P1-definition mismatch, the N=5,000 input/output q mismatch, and completion of the mean-field and near-threshold sections.

- **Last updated:** 2026-11-26
- **Updated by:** Codex, after the audit and the student's requests to revise and unify wave/extinction timing
- **Repository branch:** Part_1
- **Working tree before this unification:** contained the preceding uncommitted detector implementation and AI-record updates. Two untracked lower-case PDF/DVI files in DELIVERABLES remain untouched. The working input already had `t_wave_multiplier=2.5`; this follow-up preserves it and removes the separate `wave_search_window_multiplier` field.
- **Current stage:** one P1-anchored multiplier now governs both peak search and early-extinction classification; full experiment reanalysis is pending

## Current full-run snapshot

The saved full run is under CODE/final_experiment_architeture  /experiment_material_2026/. Its manifest marks every stage complete and records a run on 2026-11-17. The committed input is CODE/final_experiment_architeture  /experiment_input.json.

- The comparison uses tau=3.5 (pivot) and tau=2.5 (other), 100 graphs per role, N=5,000, initial infection fraction 0.01, mu=1, eta=0.14, lambda_pivot=1.39, and calibrated lambda_other=0.69.
- Sampling uses dt=0.1 and the simulator is called through t=99.9, producing 1,000 observations per trajectory. The saved run used an early-extinction cutoff of 2.2(1/mu+1/eta)=17.9143 from time zero. The current working input uses the unified multiplier 2.5, applied after P1 to both wave search and early-extinction deadline.
- Each graph batch has one shared degree sequence and sequential edge-switch samples. The saved metadata report mean degrees 3.3492 and 4.4696, edge counts 8,373 and 11,174, and zero disconnected graphs.
- Saved statistics report 0/100 early extinctions in each role; mean R=0.306448 for pivot and 0.135535 for other; difference 0.170913; percentile-bootstrap 95% interval [0.148128, 0.194253], with 10,000 resamples and seed 2026.
- The two Part B samples coincide because every saved run has R>0. The result is a finite-run comparison, not evidence by itself for a general asymptotic effect of tau.
- These saved wave metrics and report values were produced by the previous detector and time-zero extinction cutoff. They have not been overwritten or recomputed with the revised unified rule.

## Checks completed

- Read the active experiment input, module guide, simulator, graph generator, calibration adapter, wave finder, statistics writer, saved manifest, configuration, graph metadata, trajectory files, wave metrics, statistics JSON, and the report source and PDF.
- The simulator's total event rate lambda*E_SI + mu*N_I + eta*N_R and its S->I, I->R, and R->S updates match the stated continuous-time SIRS model.
- Verified all 200 saved N=5,000 graph files are simple, symmetric, preserve the recorded degree sequence, and are connected. Verified all 200 trajectories have 50 initial infections and 1,000 samples from 0 to 99.9 at intervals of 0.1.
- Recomputed the means from wave_metrics.csv; they agree with statistics.json and with the rounded N=5,000 table in the report.
- Compiled `wave_finder.py`, `experiment.py`, and `tester.py`; synthetic checks covered P1-anchored search and extinction deadlines, strict cutoff equality, the no-valid-P1 case, the inclusive 2% threshold, post-extinction artifacts, plateaus, and incomplete windows.
- Ran the unified batch analyzer on all 200 archived trajectories into a temporary directory, then passed its enriched records to `tester.py`. It completed with `t_wave_multiplier=2.5` and did not modify archived outputs; this was an integration check, not a replacement experiment result.
- Merged the prior search-window field into `t_wave_multiplier`, routed that single setting through `experiment.py`, and updated the module guide and generated-report methods description. The old duplicate input key now receives a clear validation error.
- At the preceding audit, the manifest's source-input hash and all six recorded code-file hashes matched the then-current files. The follow-ups change `wave_finder.py`, `experiment.py`, `tester.py`, the module guide, and the input schema, so those hashes no longer describe the present working tree. The manifest's `code_revision` still points to 49c1773 rather than branch head 8dd1d26; five script blobs already differed between those commits at the preceding audit.
- No full N=1,000 run matching the report was found. The retained N=1,000 smoothing outputs contain 10 graphs per role, initial fraction 0.05, lambda_other=0.65, and q=0.6; they do not support the report's 100-run table, 0.01 initial fraction, lambda_other=0.61, or its reported outcome counts.

## Audit findings and unresolved issues

1. **Smoothing configuration mismatch:** The current input and manifest specify spline q=0.63, while all 200 saved final trajectories record q=0.62 and the report states q=0.62. The saved N=5,000 statistics therefore do not match the declared current input configuration.
2. **N=1,000 evidence gap:** The report presents a second 100-graph experiment, but the corresponding graph, trajectory, calibration, and statistics artifacts are not retained. The available 10-graph smoothing run has different settings.
3. **Mean-field threshold derivation:** The linearization displayed in the report yields a threshold involving <k^2>; the next paragraph introduces the excess-degree expression <k^2>-<k> without deriving it from those equations. The threshold table and supercriticality claims need a consistent derivation and checked inputs.
4. **Wave-detector/report mismatch:** The code now uses one multiplier for the P1-anchored global-minimum wave search and the early-extinction deadline `t(P1)+m*T_wave`; an extinct trajectory without a valid P1 is marked early. The first report draft still describes the old trough/peak rule and a time-zero extinction cutoff. EXP-008 metrics and report tables remain outputs of the earlier definitions; regenerate them only after review and after resolving the q mismatch.
5. **Dependence in inference:** Each graph batch shares a degree sequence and advances one MCMC chain sequentially. Fisher's exact test and the percentile bootstrap treat run outcomes as independent; the current analysis does not account for graph-sample dependence or establish adequate mixing.
6. **Zero-cell odds ratio:** For the N=5,000 table with no early extinctions in either group, tester.py reports an odds ratio of 0. The odds ratio is not estimable from this 0/0 case; the Fisher p-value of 1 is the relevant reported result.
7. **Interpretation exceeds measured evidence:** The observed R difference is compatible with a topology effect in this finite experiment, but the report's causal account in terms of hub-driven desynchronization is not separately measured. The 1/sqrt(N) noise calculation is conditional on weakly correlated Bernoulli states and is not an exact variance law for the interacting network process.
8. **Output provenance:** The input/manifest q mismatch is unresolved. In addition, manifest code_revision does not identify the current versions of five scripts, although their SHA-256 values do match the current files.
9. **Stale code documentation:** The module guide still describes the overall workflow as synchronous discrete-time, although the active pipeline is continuous-time. Its wave-finder section was updated in this task; tester.py still labels the sampling interval as one time unit despite dt=0.1, and experiment.py validation messages call lambda a per-step probability although it is a rate.
10. **Initial condition and endpoint wording:** The report calls the 1% initial outbreak localized, while the simulator selects infected vertices uniformly over the graph. The report states observations on [0,100]; the active pipeline records 1,000 points from 0 to 99.9.
11. **Working input/manifest timing mismatch:** The current uncommitted input uses `t_wave_multiplier=2.5` for both P1-anchored rules, whereas the saved EXP-008 manifest records 2.2 under the old time-zero early-extinction definition. The saved metrics do not reflect the unified rule.

## Next actions

1. Decide whether q=0.62 or q=0.63 is authoritative and review the unified 2.5 multiplier; align the input and manifest before generating new official metrics.
2. Recover and archive the N=1,000 experiment artifacts or remove/reframe the unsupported 100-run comparison in the report.
3. Repair the mean-field threshold derivation and recompute its table from the exact graph degree moments used in the relevant run.
4. Review the shared P1-anchored rule; run a 2.2/2.5/3.0 sensitivity analysis of both wave detection and early-extinction rates on aligned data, then revise the report and regenerate statistics if accepted.
5. Decide how to report inference under sequential, dependent graph sampling; assess mixing or use a dependence-aware analysis before interpreting confidence intervals as population-level evidence.
6. Represent the odds ratio as undefined when both event counts are zero, and correct stale script/module documentation in a separately reviewed code task.
7. Update the experiment manifest's commit provenance after the run is reproduced from an aligned input and committed code state.

## Files to open first

- AI/EXPERIMENTS.md (EXP-008 and historical EXP-007)
- AI/DECISIONS.md (DEC-006 through DEC-008)
- CODE/final_experiment_architeture  /experiment_input.json
- CODE/final_experiment_architeture  /experiment_material_2026/manifest.json
- CODE/final_experiment_architeture  /wave_finder.py
- AI/EXPERIMENTS.md (EXP-008 historical outputs and planned EXP-009 sensitivity analysis)
- CODE/final_experiment_architeture  /tester.py
- DELIVERABLES/sirs_epidemic_waves_on_power_law_random_networks.tex

## Related records

- AI/ATTEMPTS.md (ATT-002)
- AI/ATTEMPTS.md (ATT-003)
- AI/ATTEMPTS.md (ATT-004)
- AI/DECISIONS.md (DEC-007)
- AI/DECISIONS.md (DEC-008)
- AI/PROOF_STATUS.md (PRF-001 through PRF-003)
- AI/PROMPTS/2026-11-26-matteo-project-audit.md
- AI/PROMPTS/2026-11-26-matteo-unified-wave-multiplier.md
- The report remains unchanged; the follow-up changes the active detector, unified run-input wiring, generated-report methods text and focused module-guide section, plus AI records.
