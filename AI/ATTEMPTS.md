# Attempt log

Record substantial approaches, including failed and inconclusive ones. This
prevents the group from repeating an earlier approach without addressing its
known limitations.

Use IDs ATT-001, ATT-002, and so on.

## Entry template

### ATT-___ — Short title

- **Date:**
- **Question or goal:**
- **Origin of the approach:** student / source / AI / combined
- **Method tried:**
- **Outcome:** successful / partial / failed / inconclusive
- **Evidence:** proof notes, output files, plots, or checks
- **Obstacle or uncertainty:**
- **What we learned:**
- **Next step or new ingredient needed:**
- **Related decision, source, experiment, data, or proof IDs:**
- **Related prompt log, commit, or pull request:**

---

## Attempts

### ATT-007 — Final manuscript quality review and AI-record close-out

- **Date:** 2026-12-17
- **Question or goal:** Assess the report in `DELIVERABLES` and bring the project AI records up to date with the manuscript and current experiment folders.
- **Origin of the approach:** Student-directed final-project review; audit and synthesis by AI.
- **Method tried:** Read the final report source and current AI project/method/experiment records; inspect the current working-tree inventory and selected seed-run statistics; compare reported methods and conclusions with archived provenance and previous audit findings. Update project memory and the end-of-project logs without editing the report.
- **Outcome:** Review and record updates completed; manuscript claims were not independently re-run or re-proved.
- **Evidence:** Main report source; `experiment_2021` through `experiment_2025` N=5,000 summary JSONs; existing EXP-008/EXP-010 audit; working-tree status.
- **Quality assessment:** Strong coherent structure and broader synthesis than the older AI handoff: the report now includes a finite-size comparison, a near-$\tau=3$ pair, a consistent HMF threshold derivation, a mean-field damping analysis, graph diagnostics, and seed robustness. The conclusion should remain explicitly finite-configuration. Main concerns are q=0.62 output versus q=0.63 declared, missing retained N=1,000 full-run artifacts, seed-robustness horizon $3T_{\rm wave}$ versus primary horizon $2.5T_{\rm wave}$, independence claims from finite graph-chain diagnostics, and causal language about hubs that is not directly isolated.
- **Specific inconsistency found:** The robustness text calls seed 2022's interval $[-0.0464,0.0153]$ an interval for a difference in proportions/incidence. The saved JSON shows it is the bootstrap interval for mean-R difference. Both groups have 100/100 significant waves, making the observed incidence difference zero. The statement that incidence differs significantly in 10/11 seeds therefore needs correction or separate supporting output.
- **What the review did not establish:** It did not compile/render the PDF, re-run simulations/statistics, verify all bibliography items, independently rederive the appendix's autocorrelation limit or all numerical mean-field outputs, or audit all seed manifests and trajectory files.
- **Next step:** Authors review the findings and update the submitted report or preserve a dated note of accepted limitations. Commit/push the AI records together with the work they document when appropriate.
- **Related decision, source, experiment, data, or proof IDs:** DEC-011; EXP-011/EXP-012; PRF-001–PRF-003; existing SRC-001–SRC-003.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-12-17-matteo-final-project-review.md`; no commit or pull request created.

### ATT-006 — Separate calibration exclusions from final inference

- **Date:** 2026-11-30
- **Question or goal:** Apply the requested outlier, early-extinction, significant-wave, and bootstrap rules consistently in the active code.
- **Origin of the approach:** student-directed; implementation by AI
- **Method tried:** Kept all final trajectories in wave summaries and `tester.analyze_runs`; made Fisher's table compare `R >= 0.02` to `R=0`; retained unconditional all-run bootstrap and conditional bootstrap over `R >= 0.02`; preserved descriptive early-extinction counts; retained measured R when a significant wave preceded extinction.
- **Outcome:** implemented; syntax compilation succeeded
- **Evidence:** `CODE/final_experiment_architeture /wave_finder.py` and `tester.py`; Python bytecode compilation completed without errors.
- **Obstacle or uncertainty:** The existing saved result archives were not reprocessed, so their values and PDFs do not reflect these rules yet. No behavior-level tests or full experiment were run in this session.
- **What we learned:** Calibration's peak-time outlier IDs can remain recorded as calibration diagnostics while final inferential sample size stays equal to completed runs.
- **Next step or new ingredient needed:** Review and regenerate outputs from aligned input/code after resolving the existing smoothing-parameter mismatch; review report wording and graph-sample dependence.
- **Related decision, source, experiment, data, or proof IDs:** DEC-009; EXP-008/EXP-010.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-11-30-matteo-statistical-classification.md`; no commit or pull request created.

Add new entries above older entries. Do not erase a failed attempt.

### ATT-005 — Audit the graph exclusion, zero-code early extinctions, and add sampling diagnostics

- **Date:** 2026-11-29
- **Question or goal:** Resolve the N=1,000 graph_0010 exclusion, check the early-extinction convention for R, and record switch acceptance and edge-overlap diagnostics for graph generation.
- **Origin of the approach:** Student request and the relevant sections of the attached review-resolution note.
- **Method tried:** Read the calibration and wave-analysis records; apply the adopted R=0 convention to existing saved wave records in memory; recompute Fisher and bootstrap summaries with and without graph_0010; calculate acceptance rates and adjacent-graph overlap summaries directly from saved graph files; implement these diagnostics in the generator metadata.
- **Outcome:** Implemented; no graph or epidemic simulations were regenerated. The revised report compiled to 8 pages and was visually checked. A small generator/save smoke check confirmed that the new batch and per-graph metadata are written; a synthetic wave check confirmed that an early-extinction candidate retains `detected_R` while reported R is zero, and an incomplete search window remains invalid.
- **Evidence:** The calibration record flags other/graph_0010 with t(P1)=4.5 versus a median of 2.0, exceeding the 2.0 time-unit tolerance by 0.5. The saved wave record's distinct detector reports P1=3.0, R=0.2292, and no early extinction. In N=1,000 tau=2.5, 6 of 13 early-extinction records previously had positive R; zero-coding reduces positive-R n from 92 to 86. Inclusion of graph_0010 leaves the Fisher and bootstrap interval conclusions unchanged.
- **Outcome data:** The report uses recoded N=1,000 all-run means 0.1928 (tau=3.5) and 0.2721 (tau=2.5), with difference -0.0793 and 95% interval [-0.1320,-0.0269]. Graph-generation diagnostics are acceptance 0.9928/0.8976 and mean shared-edge fraction 0.0041/0.0473 for N=1,000 (tau=3.5/2.5), and 0.9980/0.9844 and 0.0011/0.0074 for N=5,000. The lag-one ACF is computed on each batch's sequence of 99 adjacent-pair overlap fractions.
- **Obstacle or uncertainty:** The calibration first-peak detector and wave-analysis detector report different P1 times for graph_0010; harmonize these definitions before a final calibration. The lag-one ACF of overlap fractions is a coarse diagnostic over only 99 values, not an edge-wise convergence test or proof of mixing. Existing archive files remain under their original convention.
- **What we learned:** The exclusion is a peak-time quality-control outlier, not a graph-generation failure or an early extinction. The current code left early extinctions with detected positive R in the wave metric, contrary to the adopted review-note convention; this has been corrected in the active detector and report writer.
- **Next step or new ingredient needed:** Review the revised report and new metadata schema; align the calibration and wave peak detectors and resolve the saved q=0.62/input q=0.63 discrepancy before a final reproducible run.
- **Related decision, source, experiment, data, or proof IDs:** DEC-009; EXP-010; SRC-003.
- **Related prompt log, commit, or pull request:** AI/PROMPTS/2026-11-29-matteo-graph-diagnostics.md; no commit or pull request created.

### ATT-004 — Unify the P1-anchored wave and extinction horizon

- **Date:** 2026-11-26
- **Question or goal:** Use one multiplier measured after P1 for both second-wave search and early-extinction classification.
- **Origin of the approach:** Student follow-up to ATT-003.
- **Method tried:** Removed `wave_search_window_multiplier` and used `t_wave_multiplier` for both the interval `(t(P1), t(P1)+m*T_wave]` and the strict extinction deadline `t(P1)+m*T_wave`. An extinct trajectory without a valid P1 is marked early because no anchor exists. Updated input validation, batch output, tester descriptions, and the wave-finder guide.
- **Outcome:** Implemented and checked; the resulting Part A statistics have not been adopted as official results.
- **Evidence:** Compiled `wave_finder.py`, `experiment.py`, and `tester.py`. Synthetic checks confirmed the P1 offset, same-multiplier behavior, strict inequality at the deadline, the no-valid-P1 rule, no-wave classification, and incomplete-window rejection. A temporary batch over the 200 archived trajectories completed and `tester.py` accepted the records; it reported 0/100 early extinctions in both roles at m=2.5, but these remain compatibility diagnostics on q=0.62 trajectories, not official EXP-008 results.
- **Obstacle or uncertainty:** The first report and EXP-008 used a time-zero early-extinction cutoff. The no-valid-P1 fallback marks any trajectory that eventually extinguishes as early; this is intentional for the stated “no valid first outbreak” condition but should be clear in the report. q=0.62/0.63 remains unresolved.
- **What we learned:** The run input now has one multiplier and the search/extinction deadlines stay synchronized. The saved EXP-008 artifacts remain historical outputs of the prior rule.
- **Next step or new ingredient needed:** Compare m=2.2, 2.5, and 3.0 for both early-extinction counts and R after deciding which saved smoothing configuration is authoritative.
- **Related decision, source, experiment, data, or proof IDs:** DEC-008; EXP-008 and planned EXP-009.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-11-26-matteo-unified-wave-multiplier.md`; no commit or pull request created.

### ATT-003 — Implement a P1-anchored global-minimum detector

- **Date:** 2026-11-26
- **Question or goal:** Implement the requested second-wave rule and decide whether a 2.2 `T_wave` observation interval is adequate for the current trajectories.
- **Origin of the approach:** Student-specified algorithm; AI recommendation on the interval multiplier.
- **Method tried:** For each later strict local maximum in a finite P1-anchored interval, measure the rise from the global minimum since P1, select the largest rise, and accept it when it is at least 2% of the first-wave height above the fixed 0.01 baseline. Added plateau handling, post-extinction candidate exclusion, early-extinction status, and an explicit incomplete-window error in batch analysis. The window multiplier is configurable through the run input; the provisional default is 2.5.
- **Outcome:** Successful implementation and integration checks; scientific sensitivity analysis remains pending.
- **Evidence:** `python3 -m py_compile` passed for `wave_finder.py` and `experiment.py`; run-input validation checked the explicit default, the backward-compatible default when omitted, and rejection of a nonpositive multiplier. Deterministic checks covered a noisy rise, global-minimum anchoring, inclusive threshold equality, no later peak, early extinction, post-extinction spline artifacts, plateau endpoints, and incomplete windows. A temporary batch pass processed all 200 saved trajectories with no incomplete windows; `tester.py` accepted the enriched records. No EXP-008 artifacts were overwritten.
- **Obstacle or uncertainty:** In the prior detector's saved P2 timing, the post-P1 delay exceeded 2.2 `T_wave` for 53/100 pivot runs and 14/100 other runs; 5/100 pivot runs still exceeded 2.5 `T_wave`. These diagnostics are from the old detector and do not establish coverage under the revised rule. A 2% threshold is not universally immune to every smoothed micro-maximum, and no fixed multiplier is guaranteed to cover all parameter regimes.
- **What we learned:** The proposed global-minimum anchor prevents successive small troughs from resetting the reference, but the interval and threshold remain operational choices. The saved trajectories are long enough for a batch check with the 2.5 default.
- **Next step or new ingredient needed:** After resolving the q=0.62/0.63 mismatch, compare 2.2, 2.5, and 3.0 `T_wave` on aligned trajectories, then decide whether to publish new metrics and revise the report.
- **Related decision, source, experiment, data, or proof IDs:** DEC-007; EXP-008 and planned EXP-009.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-11-26-matteo-wave-detection.md`; no commit or pull request created.

### ATT-002 — Audit the current continuous-time run and report

- **Date:** 2026-11-26
- **Question or goal:** Reconcile the AI records with the current Part_1 project state, check the active simulation pipeline, and compare the first report draft with the scripts and saved outputs.
- **Origin of the approach:** Student request and AI-assisted audit.
- **Method tried:** Read the current project records, active code modules, configuration, run manifest, graph and trajectory outputs, wave metrics, statistics, report source, and compiled PDF. Reviewed the Gillespie event rates and state updates; checked saved graph invariants and trajectory grids; compared stored means, confidence interval, and extinction counts with the report.
- **Outcome:** Partial. The N=5,000 table values agree with the saved statistics, and all 200 saved graphs and trajectories passed the inspected structural checks. The report and run are not fully reproducible or logically aligned because the input/output spline q values differ, the N=1,000 full-run artifacts are absent, and the mean-field threshold derivation does not match its displayed linearization.
- **Evidence:** CODE/final_experiment_architeture  /experiment_input.json; CODE/final_experiment_architeture  /experiment_material_2026/manifest.json; generated_graphs, epidemy_simulations, wave_analysis, and statistics under that run folder; DELIVERABLES/sirs_epidemic_waves_on_power_law_random_networks.tex; CODE/final_experiment_architeture  /epidemy_simulator.py, wave_finder.py, tester.py, and graph_generator.py.
- **Obstacle or uncertainty:** The report's N=1,000 table has no matching retained full-run data. Current input and manifest specify q=0.63 while final trajectory metadata records q=0.62. Bootstrap and Fisher analyses do not account for the sequential dependence of graph samples, and finite-time mixing is unverified. The manifest's commit pointer predates the current blobs of five hashed scripts, although its file hashes match the current files.
- **What we learned:** The current saved N=5,000 run has 100 graphs per role, no early extinctions, mean R values 0.306448 and 0.135535, and bootstrap interval [0.148128, 0.194253]. Those finite-run values alone do not establish the report's proposed hub-driven mechanism or an asymptotic tau effect.
- **Next step or new ingredient needed:** Align the input and output smoothing settings, preserve or remove unsupported N=1,000 results, make the threshold derivation consistent, and decide how to address graph-chain dependence before relying on inferential claims.
- **Related decision, source, experiment, data, or proof IDs:** DEC-006; EXP-008; PRF-001 through PRF-003; SRC-001 and SRC-002.
- **Related prompt log, commit, or pull request:** AI/PROMPTS/2026-11-26-matteo-project-audit.md; no commit or pull request created in this session.

### ATT-001 — Havel–Hakimi initialization and 5|E| edge-switch sampling

- **Date:** 2026-10-20
- **Question or goal:** Generate simple graphs with sampled power-law degree sequences and use them for preliminary SIRS comparisons at tau=2.5 and tau=3.5.
- **Origin of the approach:** Combined student specification and methods described in the papers recorded in AI/SOURCES.md.
- **Method tried:** Sample and repair a degree sequence; check graphicality; construct an initial realization with Havel–Hakimi; then run a degree-distribution-preserving double-edge-switch MCMC chain. For each generated graph, use 5|E| proposal transitions, counting invalid proposals as self-transitions, and start each new sample from the preceding graph.
- **Outcome:** Partial. The implementation's simple-graph switch rule matches the simple, vertex-labeled specialization of Algorithm 2 in SRC-002. SRC-002, Section 2.4, Theorem 3 proves that this chain is ergodic and has the uniform stationary distribution on the fixed-degree simple-graph state space; hence it converges asymptotically. Empirical degree distributions for the N=1,000 batches were close to the specified law. The separate 5|E| rule is an empirically selected finite run length and does not establish that this many transitions achieves adequate mixing for these project-specific sequences.
- **Evidence:** CODE/graph_generator.py; DELIVERABLES/Code_Validation_Technical_Report.md; N=1,000 batches in CODE/test_1_tau2_5/ and CODE/test_1_tau3_5/; N=10,000 graphs in CODE/test_2/.
- **Obstacle or uncertainty:** The chain starts at a Havel–Hakimi realization. Asymptotic ergodicity and the uniform stationary law are proved for the matching chain and simple fixed-degree state space, but the 5|E| length alone does not establish that a finite sample has mixed. The epidemic implementation is synchronous discrete-time, while the project statement defines a continuous-time SIRS process.
- **What we learned:** Current preliminary runs show broadly similar qualitative epidemic behavior for both exponents under matched settings: both curves have decayed/extinguished in some settings, while both remained active at the 10,000-step cap in another. Visual inspection suggests a higher second wave for tau=2.5 in some curves, but no wave metric has been defined, so this is not a quantified comparison. These observations do not establish an effect of tau.
- **Next step or new ingredient needed:** Formalize the experimental protocol and a wave observable before further comparisons. Generate configuration-model graphs using an alternative construction, then erase self-loops and multiedges; measure and report how erasing changes degrees and graph properties. Also resolve the continuous-time/discrete-time mismatch, use repeated graph and process seeds, and assess mixing.
- **Related decision, source, experiment, data, or proof IDs:** DEC-002; SRC-001 and SRC-002; EXP-001 through EXP-006.
- **Related prompt log, commit, or pull request:** AI/PROMPTS/2026-10-20-matteo-session-close.md.
