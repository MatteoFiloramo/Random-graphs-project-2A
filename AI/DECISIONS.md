# Decision log

Record choices that affect the direction, interpretation, or reproducibility of
the project. Do not record every small edit. Keep old decisions, and mark them
as superseded if the group later changes its mind.

Use IDs `DEC-001`, `DEC-002`, and so on.

## Entry template

### DEC-___ — Short title

- **Date:** YYYY-MM-DD
- **Status:** active / superseded
- **Decision:**
- **Alternatives considered:**
- **Reason:**
- **Consequences or limitations:**
- **Approved by:**
- **Related attempt, source, experiment, data, or proof IDs:**
- **Related prompt log, commit, or pull request:**

---

## Decisions

### DEC-011 — Close out the project records against the final manuscript

- **Date:** 2026-12-17
- **Status:** active as a record-keeping decision; student review pending
- **Decision:** Treat `DELIVERABLES/SIRS_epidemic_waves.tex` and its matching PDF as the final report snapshot for this close-out. Update the research-memory files to describe its finite-size main comparison, near-threshold extension, mean-field analysis, graph diagnostics, and seed-robustness section, while explicitly retaining reproducibility and inference limitations.
- **Alternatives considered:** Leave the older AI records as the only project handoff; treat manuscript-reported values as independently verified outputs.
- **Reason:** The report and experiment folders have changed materially since the November audit, while the AI memory still described earlier scope and results.
- **Consequences or limitations:** This is documentation, not a validation or adoption of every numerical or mathematical claim. New seed folders are untracked and use $3T_{\rm wave}$, unlike the main report's $2.5T_{\rm wave}$. The saved seed-2022 interval labeled as an incidence/proportion interval in the manuscript is actually an interval for mean-R difference; the inspected output has 100/100 significant waves in both groups. The q=0.62/0.63 mismatch, missing retained N=1,000 full-run evidence, graph-chain dependence, and causal-mechanism uncertainty remain visible in the handoff.
- **Approved by:** Requested by the student; review of exact record wording remains pending.
- **Related attempt, source, experiment, data, or proof IDs:** ATT-007; EXP-011 and EXP-012; PRF-001 through PRF-003.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-12-17-matteo-final-project-review.md`; no commit or pull request created.

### DEC-010 — Keep calibration outliers in final analysis and test significant-wave incidence

- **Date:** 2026-11-30
- **Status:** active; implemented in the working tree, archived experiment outputs not regenerated
- **Decision:** First-peak-time outliers identified by `fair_control_adapter` are removed only while selecting the peak for calibration. All completed trajectories, including those outliers, enter wave summaries and final statistics. Early extinction is descriptive: extinction before the P1-anchored second-wave search horizon is early only when no significant second wave (`R >= 0.02`) was detected before extinction. Such runs and all sub-threshold/no-wave runs receive `R=0`; a significant wave keeps its measured R even if extinction follows within the window. Fisher's exact test compares significant-wave incidence (`R >= 0.02`) against `R=0`. Unconditional bootstrap includes all runs; conditional bootstrap includes only `R >= 0.02`.
- **Alternatives considered:** Carry calibration outliers into final exclusions; test early-extinction incidence; condition the all-run bootstrap on survival; or zero-code a detected significant wave after early extinction.
- **Reason:** The student requested an unambiguous distinction between calibration selection, descriptive early-extinction counts, and inference about significant second waves.
- **Consequences or limitations:** Existing N=1,000/N=5,000 archived statistics and PDFs still reflect earlier rules; they were not regenerated. Fisher and bootstrap continue to treat runs as independent despite sequential, dependent graph sampling.
- **Approved by:** Student instruction on 2026-11-30.
- **Related attempt, source, experiment, data, or proof IDs:** ATT-006; EXP-008/EXP-010.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-11-30-matteo-statistical-classification.md`; no commit or pull request created.

### DEC-009 — Zero-code R for every early extinction

- **Date:** 2026-11-29
- **Status:** active
- **Decision:** Assign R=0 to every early-extinction trajectory, even when a temporary, significant second-wave candidate was detected before extinction. Retain the candidate ratio separately as detected_R. Continue reporting early extinction as its own outcome; R=0 can also result from no valid or significant second wave. An incomplete observation window is not a zero-wave result.
- **Alternatives considered:** Keep a positive R for early-extinction runs when a transient candidate was found; exclude early extinctions from both Part B comparisons.
- **Reason:** The student-provided review-resolution note states this as the adopted coding rule and requests refreshed counts before using the report's results.
- **Consequences or limitations:** This changes Part B values for N=1,000, where some early extinctions had R>0. Part A counts are unchanged. The archived wave-analysis outputs remain historical; revised report statistics recode the saved trajectories without overwriting those records.
- **Approved by:** Student-provided review-resolution document, followed by the student's request to verify the early-extinction R convention.
- **Related attempt, source, experiment, data, or proof IDs:** ATT-005; EXP-010; SRC-003.
- **Related prompt log, commit, or pull request:** AI/PROMPTS/2026-11-29-matteo-graph-diagnostics.md; no commit or pull request created.

### DEC-008 — Use one P1-anchored multiplier for waves and early extinction

- **Date:** 2026-11-26
- **Status:** active; the shared parameter and anchor rule were requested by the student; the value 2.5 remains subject to sensitivity review
- **Decision:** Use only `t_wave_multiplier`. For a valid first wave, both the second-peak search window and the early-extinction deadline end at `t(P1)+t_wave_multiplier*(1/mu+1/eta)`. Extinction strictly before that deadline is early. If an extinct trajectory has no valid P1, mark it early because there is no peak from which to anchor the horizon. Reject the obsolete `wave_search_window_multiplier` input key.
- **Alternatives considered:** Keep separate search and extinction multipliers; keep measuring early extinction from time zero; or leave extinction unanchored when no valid P1 exists.
- **Reason:** The student requested one multiplier measured from the first peak and asked that the same criterion govern early-extinction verification.
- **Consequences or limitations:** This changes Part A classification from the historical time-zero threshold and can change saved counts, although it does not change the simulated trajectories. The working input's value is 2.5; the saved EXP-008 manifest uses 2.2 under the earlier definition. An extinct run with no valid P1 is classified early regardless of its absolute extinction time. Recompute and report new statistics only after reviewing this definition and resolving q=0.62/0.63.
- **Approved by:** Student request in this follow-up. The multiplier value 2.5 is retained from the working input; sensitivity remains pending.
- **Related attempt, source, experiment, data, or proof IDs:** ATT-004; EXP-008; planned EXP-009.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-11-26-matteo-unified-wave-multiplier.md`; no commit or pull request created.

### DEC-007 — Use a P1-anchored global-minimum second-wave rise

- **Date:** 2026-11-26
- **Status:** superseded by DEC-008
- **Decision at adoption (superseded in part by DEC-008):** For each local maximum in `(t(P1), t(P1)+m*T_wave]`, use the global minimum of the smoothed trajectory from P1 through that candidate, select the candidate with the largest rise, and accept it when the rise is at least 0.02 times `y_hat(P1)-0.01`. At that stage, the code defaulted to `m=2.5`, the search multiplier could be set through `wave_search_window_multiplier`, and early-extinction classification still used the separate `t_wave_multiplier`. DEC-008 later unified these parameters and anchors.
- **Alternatives considered:** Keep the old trough/next-peak detector; use the proposed `m=2.2`; or extend the search to `m=3.0`.
- **Reason:** The global-minimum anchor follows the student's specified rule and avoids resetting the reference at small troughs. In saved timings from the old detector, P2 delays exceeded `2.2*T_wave` for 53/100 pivot and 14/100 other runs; 5/100 pivot delays exceeded `2.5*T_wave`. This makes 2.2 too short as the default for the present run and 2.5 a more useful provisional compromise.
- **Consequences or limitations:** These timing diagnostics are from EXP-008's old detector, not from a sensitivity analysis under the revised rule. The 2.5 multiplier is not a universal wave period, still omits some old pivot P2 delays, and must be checked against 2.2 and 3.0 on aligned data. A 2% threshold does not guarantee that every micro-maximum is rejected. The report and saved statistics remain on the previous detector until reviewed and recomputed.
- **Approved by:** Student authorized implementation of the proposed algorithm; the 2.5 default is an AI recommendation pending group review.
- **Related attempt, source, experiment, data, or proof IDs:** ATT-003; EXP-008; planned EXP-009.
- **Related prompt log, commit, or pull request:** `AI/PROMPTS/2026-11-26-matteo-wave-detection.md`; no commit or pull request created.

### DEC-006 — Current full-run configuration on Part_1

- **Date:** 2026-11-17
- **Status:** active
- **Decision:** The committed full-run input compares tau=3.5 and tau=2.5 with N=5,000 and 100 graphs per role, mu=1, eta=0.14, lambda_pivot=1.39, lambda_other calibrated to 0.69, initial infection fraction 0.01, time step 0.1, t_wave_multiplier=2.2, 10,000 bootstrap resamples, and master seed 2026.
- **Alternatives considered:** Earlier EXP-007 used N=1,000, mu=1, eta=0.1, lambda_pivot=0.75, a calibrated lambda_other=0.28, and a cutoff multiplier of 2.
- **Reason:** These are the settings in the committed experiment_input.json and the completed experiment manifest for EXP-008. The current run gives T_wave=1/mu+1/eta=8.1429 and an early-extinction cutoff of 17.9143.
- **Consequences or limitations:** This records the committed EXP-008 configuration, not a claim that the group formally approved every choice. The saved input and manifest specify spline q=0.63, but all final trajectory metadata records q=0.62; the actual smoothing setting must be resolved. A separate uncommitted working-tree edit changes `t_wave_multiplier` to 2.5 while the EXP-008 manifest remains at 2.2. Graph samples are sequential and dependent.
- **Approved by:** Not separately documented; settings were recorded from the committed input and run manifest.
- **Related attempt, source, experiment, data, or proof IDs:** ATT-002; EXP-008; SRC-001 and SRC-002.
- **Related prompt log, commit, or pull request:** AI/PROMPTS/2026-11-26-matteo-project-audit.md; run manifest code_revision is 49c1773; current branch head is 8dd1d26.

### DEC-005 — Report two Part B bootstrap comparisons using zero-coded absent peaks

- **Date:** 2026-10-23
- **Status:** active
- **Decision:** Encode an absent significant second peak as `R=0` and report two separate bootstrap comparisons: (1) all analyzed simulations, including zeros; (2) only simulations with `R>0`.
- **Alternatives considered:** Restrict Part B to runs that survive an extinction cutoff; report only the all-run comparison; report only positive-R runs.
- **Reason:** The student explicitly requested both the population-level comparison and the conditional positive-R comparison, with no eligible-run filter.
- **Consequences or limitations:** The positive-R comparison is conditional on a nonzero detected second-wave ratio and must not be read as the overall probability or average outcome across simulations. Both comparisons remain finite-run estimates.
- **Approved by:** User instruction in this session.
- **Related attempt, source, experiment, data, or proof IDs:** EXP-007.
- **Related prompt log, commit, or pull request:** `PROMPTS/2026-10-23-matteo-experiment-architecture.md` (dated follow-up).

### DEC-004 — Set the early-extinction cutoff to twice the recovery/immunity timescale sum

- **Date:** 2026-10-23
- **Status:** superseded as the current full-run setting by DEC-006
- **Decision:** Use `T_wave = 2 * (1/mu + 1/eta)` for Part A early-extinction classification and Part B eligibility. With `mu=1` and `eta=0.1`, `T_wave=22` time units.
- **Alternatives considered:** Retain the architecture's original `T_wave = 1/mu + 1/eta` cutoff (11 time units), or define the cutoff through a separately estimated inter-wave period.
- **Reason:** The student requested the doubled cutoff as an approximation to the period of two waves.
- **Consequences or limitations:** This is a student-selected operational threshold, not a derived estimate of the actual two-wave period. It changes Part A classifications and Part B's eligible population, while leaving trajectories and wave landmarks unchanged.
- **Approved by:** User instruction in this session.
- **Related attempt, source, experiment, data, or proof IDs:** EXP for the 2026 run; update the experiment record with the recalculated results.
- **Related prompt log, commit, or pull request:** `PROMPTS/2026-10-23-matteo-experiment-architecture.md` (dated addendum).

### DEC-003 — Use sparse adjacency lists across generation and simulation

- **Date:** 2026-10-20
- **Status:** active
- **Decision:** Use one JSON array row per vertex, where each row contains its neighbor IDs. The generator serializes this format and the simulator consumes it directly; the simulator also accepts legacy mappings keyed by vertex ID.
- **Alternatives considered:** Dense adjacency matrix, or retaining different serialized and simulation input formats.
- **Reason:** The generated power-law graphs are sparse, and infection updates need only inspect existing neighbors. Adjacency lists require `O(N+E)` storage and per-full-step neighbor work, versus `O(N^2)` storage and scans for a dense matrix. A small same-graph neighbor-count microbenchmark also favored adjacency lists.
- **Consequences or limitations:** This standardizes the JSON format for new graph files. Matrix input is rejected with a clear error. The measured timing is an illustrative Python microbenchmark, not a universal performance guarantee.
- **Approved by:** Codex recommendation in response to the student's request to align graph and simulator data structures; pending student review
- **Related attempt, source, experiment, data, or proof IDs:** None
- **Related prompt log, commit, or pull request:** `PROMPTS/2026-10-20-matteo-sirs-simulator.md`

### DEC-001 — Count successful graph switches for the sampling interval

- **Date:** 2026-10-20
- **Status:** superseded by DEC-002
- **Decision:** Each generated graph receives exactly `5|E|` successful, legal edge swaps. Rejected proposals do not advance this count. The implementation also records the total proposal attempts.
- **Alternatives considered:** Count every Markov-chain proposal, including rejected moves that leave the graph unchanged, as one step; or retain accepted-swap counting and label the resulting process as an accepted-move (jump) chain.
- **Reason:** The student explicitly clarified that invalid proposals should not count toward the requested `5|E|` moves.
- **Consequences or limitations:** This changes the clock from the conventional lazy edge-switch Markov chain. When the number of available legal swaps varies by graph, the accepted-move chain generally has stationary mass proportional to the number of legal outgoing switches rather than a uniform distribution over simple graphs with the degree sequence. Thus the current implementation honors the requested move count but is not validated as a uniform configuration-model sampler. A proposal cap raises an error if the requested accepted moves cannot be found.
- **Approved by:** User instruction in this session
- **Related attempt, source, experiment, data, or proof IDs:** None
- **Related prompt log, commit, or pull request:** `PROMPTS/2026-10-20-matteo-sirs-simulator.md` (historical follow-up)

### DEC-002 — Match the paper's DD-preserving proposal-time chain

- **Date:** 2026-10-20
- **Status:** active
- **Decision:** For each sampled graph, run exactly `5|E|` proposals of the degree-distribution-preserving simple double-edge-switch chain. Invalid proposals remain at the current graph and count as transitions. Record the number of accepted and rejected proposals.
- **Alternatives considered:** Count only successful swaps, producing an accepted-move jump chain; use the paper's separate JDD-preserving variant; or retain the paper's DD-preserving proposal-time chain.
- **Reason:** The student asked to perform the same algorithm as the paper after the distinction between accepted moves and Markov-chain transitions was explained. The empirical `5|E|` result is for the DD-preserving chain and proposal-time convention.
- **Consequences or limitations:** The update matches the paper's DD-preserving double-edge-switch transition convention, but the paper's empirical mixing evidence is not a guarantee for this project's power-law degree sequences. It does not use the paper's distinct JDD-preserving scheme. Project-specific mixing diagnostics remain necessary.
- **Approved by:** User instruction in this session
- **Related attempt, source, experiment, data, or proof IDs:** Ray, Pinar, and Seshadhri (2018), Sections II-III
- **Related prompt log, commit, or pull request:** `PROMPTS/2026-10-20-matteo-sirs-simulator.md`

Add new entries above older entries.
