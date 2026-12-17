# AI session: SIRS graph generator and simulator

- **Date:** 2026-10-20
- **Student(s):** Matteo Filoramo (inferred from the active project context; confirm)
- **AI tool and interface:** Codex desktop
- **Visible model name, if shown:** GPT-6
- **Branch:** Part_1
- **Purpose:** Implement the graph generator and discrete-time SIRS simulator requested for the project.
- **Files or sources provided to the AI:** `AGENTS.md`, `README.md`, project memory/status and AI records, plus the referenced conversation prompts.

## Initial prompt

> Inspect the current repository and its repository/agent instructions, then implement `graph_generator.py` and `epidemy_simulator.py` in place as requested. Respect existing project conventions and do not overwrite human-owned files. Implement degree distribution and graphicality adjustment (remove degrees > N-1, test graphicality, iteratively reduce the left tail from minimum degree upward without going below 2, checking after each iteration), initialize with Havel–Hakimi, use a degree-preserving simple-graph MCMC edge-switch chain with 5*|E| steps per sampled graph, use G0 to start G1 and each generated graph as the next starting point through GM, and save adjacency lists and connected-component sizes absolute and relative. Implement discrete-time SIRS with random initial infected nodes (~20% default), infection rate lambda, healing rate 1, immunity-loss rate mu, max 10,000 time units, a clear infection percentage plot, structured result containing ordered infection percentages, parameters, graph size, and initial infected fraction. Add concise docs per file, run suitable tests/sanity checks, and report changed files, test outcomes, plus assumptions about edge swaps and transition ordering.

## Substantive follow-up prompts

> The referenced earlier conversation specified the degree law `2 + floor(U**(-1/(t-1)))` and said to lower the minimum degree one unit at a time until 2, then continue to the next-smallest degree, checking graphicality after every decrement.

## What the AI contributed

- Added `CODE/graph_generator.py` with degree sampling, degree-sequence repair using Erdos–Gallai, Havel–Hakimi initialization, edge-switch sampling, connected-component summaries, and JSON/CSV output.
- Added `CODE/epidemy_simulator.py` with a synchronous discrete-time SIRS process, structured results, and a standalone SVG plot export.
- Used standard-library code for the simulator and SVG export because Matplotlib is not installed in the checked environment.
- Recorded the edge-switch proposal and SIRS transition-ordering assumptions in the module documentation and final report.

## Student decision

- **Outcome:** still under review
- **What the students decided or changed:** The group should review the edge-switch mixing length and the SIRS update convention before using generated outputs in the project analysis.

## Verification

- `python3 -m py_compile CODE/graph_generator.py CODE/epidemy_simulator.py` completed successfully.
- A temporary-output sanity script checked Erdos–Gallai examples, a Havel–Hakimi degree realization, degree preservation and simplicity after 1,000 edge-switch proposals, component coverage/fractions, persisted graph files, a deterministic lambda=0 SIRS path, and SVG contents. All assertions passed.
- These checks validate implementation behavior on selected cases; they do not establish that 5|E| proposals produce an adequately mixed or uniform graph sample.

## Resulting work

- **Related record IDs:** none
- **Files changed:** `CODE/graph_generator.py`, `CODE/epidemy_simulator.py`, this prompt record
- **Related earlier commit or pull request, if applicable:** none
- **Remaining uncertainty:** No report section or previous code established edge-swap conventions or transition ordering. The chosen conventions are documented in the module docstrings and should be reviewed by the group. The working tree had an unrelated pre-existing modification to `STARTING_PAPERS/Paper_1.pdf`, which was not changed.

## Later corrections or addenda

### 2026-10-20 follow-up

> Invalid proposals should not count in the 5|E| steps. Update AI/Status and AI/Decisions, and produce a technical report validating the code against the papers in the saved-papers folder.

- Changed the edge-switch chain to retry invalid proposals until it completes exactly `5|E|` successful switches; each graph record now stores both successful swaps and total proposal attempts. A retry cap raises an error rather than returning a short chain.
- Added `DEC-001` to record the requested accepted-move clock and its consequence: deleting self-transitions generally changes the stationary law when valid-switch rates differ by state.
- Replaced the stale status template with the current handoff and added `DELIVERABLES/Code_Validation_Technical_Report.md`.
- Verification: compilation and focused graph checks passed; the four-cycle check completed 20 successful switches in 191 proposals. Direct enumeration of simple graphs on five vertices found 4 and 6 valid proposals for two realizations of degree sequence `(2,2,2,1,1)`, demonstrating the state-dependent switch rate.
- Paper review: Ray et al.'s empirical `5|E|` counts proposal-chain transitions, including rejected self-transitions, and their DD-preserving proposal mechanism differs from this implementation. Fosdick et al. likewise retain invalid proposals as self-transitions in their uniform vertex-labeled chain. These sources do not validate a uniform accepted-move chain or the SIRS model.

### 2026-10-20 follow-up correction

> Can you perform then the same algorithm?

- Interpreted this as a request to match Ray, Pinar, and Seshadhri's DD-preserving chain and its proposal-time `5|E|` convention. Inspection of the paper's Figure 1 and Section II.A showed that its DD-preserving chain uses the simple double-edge switch already used by the code; the separate same-degree constrained scheme is the JDD-preserving variant.
- Reverted accepted-move counting. Exactly `5|E|` proposals are now made per sample; invalid proposals remain self-transitions and count as steps. Results record proposal, accepted-swap, and rejected-proposal counts.
- Marked `DEC-001` superseded and added `DEC-002`. Revised the technical report and current status to distinguish the DD and JDD schemes and to state that the paper's empirical mixing result is not a guarantee for the project's degree sequences.
- Verification of the final chain change is recorded in the technical report; the prior accepted-only check (20 accepted swaps in 191 proposals) is historical and does not describe the current implementation.

### 2026-10-20 data-structure follow-up

> I noticed that the graph generator creates a list to store the graph, while the simulation accepts an adjacency matrix, can we match the output and input in order to choose the best data structure for performing the simulation in the least time?

- Inspection showed that the simulator accepted adjacency lists (sequence-of-neighbor-iterables or keyed mapping), not a dense adjacency matrix. Standardized the generator's returned and saved adjacency to a JSON array of neighbor arrays, consumed directly by the simulator. Kept keyed mapping compatibility and added explicit binary-matrix rejection.
- Chose adjacency lists because these generated graphs are sparse: storage and neighbor-based updates scale as `O(N+E)`, compared with `O(N^2)` for a dense matrix. The simulator normalizes rows once to tuples for repeated scans.
- A lightweight timing comparison on the same `N=900`, `|E|=1,149` graph found identical neighbor counts; 40 sparse-list scans took 0.0083 s and 40 dense-matrix scans took 1.3265 s in this environment. This illustrative timing is not a universal benchmark.
- Verification: compilation, generated-and-saved JSON round trip into SIRS, legacy keyed mapping input, binary-matrix rejection, duplicate-neighbor rejection, seeded simulation, and `git diff --check` passed.
- Files affected: `CODE/graph_generator.py`, `CODE/epidemy_simulator.py`, `AI/STATUS.md`, `AI/DECISIONS.md` (`DEC-003`), this prompt log, and the technical report.
- **Student review:** data-structure choice and format change are recommendations for review; confirm before treating `DEC-003` as a group decision.

### 2026-10-20 first-batch simulation follow-up

> Ho preparato un batch di grafi per effettuare un primo test di simulazione in `CODE/test_1_tau2_5`. Puoi scrivere un piccolo script (chiamalo `test_1_simulator`) che chiami un `epidemy_simulator` prendendo ciascuno in input e passando come lambda 0.2 e mu 0.005, metti una percentuale iniziale di infetti del 10% e salva gli svg in `simulation_results_test_1_tau2_5`.

- Added `CODE/test_1_simulator.py`; it loads every matching adjacency JSON, invokes `simulate_sirs` with `lambda=0.2`, `mu=0.005`, and 10% initially infected, then writes one SVG per graph. The default seed is `20261020 + graph number` for repeatability.
- Ran it on the ten input graphs; all SVGs were produced and the trajectories reached extinction after 8–13 discrete updates. This is an exploratory run of the current discrete-time simulator, not validation of the project's continuous-time SIRS model.
- Verification: script compilation, SVG count and XML parsing, initial infection count/fraction, and `git diff --check`.
- Files affected: `CODE/test_1_simulator.py`, `CODE/simulation_results_test_1_tau2_5/*.svg`, `AI/EXPERIMENTS.md` (`EXP-001`), `AI/STATUS.md`, and this prompt log.

### 2026-10-20 parameter-change follow-up

> Cancella questi risultati e sostituiscila, modificando il simulatore, con un test sulla batch test_1 che prenda in input lambda 0.2, mu 0.01, initial fraction 0.2.

- Updated the batch runner's defaults and command-line options to use `lambda=0.2`, `mu=0.01`, and initial infected fraction `0.20`. Deleted the ten prior batch SVGs and regenerated them from the same ten graph inputs.
- All ten replacement trajectories reached extinction after 6–13 discrete updates, with 200 infected vertices at time zero. This remains an exploratory test of the current discrete-time simulator.
- Validation: Python compilation, ten SVG/XML checks, and confirmation that each SVG starts at 20% infected; `git diff --check`.

### 2026-10-20 graph-visualization follow-up

> L'etichetta del plot finale dovrebbe anche contenere il nome del grafo dato in input; vorrei uno script che visualizzi i grafi a partire dalle liste di adiacenza e lo esegua per ogni grafo in `test_1`, salvando gli SVG in `test_1_graph_representation`. Integra poi la generazione delle immagini in `graph_generator` per i test futuri.

- Added `CODE/graph_visualizer.py`, a standard-library SVG renderer and batch CLI. It places vertices on a circle in decreasing-degree/ID order, colors and sizes vertices by degree, and uses the same vertex placement for samples with the same degree sequence to support visual comparison.
- Ran the visualizer on all ten `test_1_tau2_5` graphs and saved one SVG per graph in `CODE/test_1_tau2_5/test_1_graph_representation/`.
- Added the input graph filename to SIRS SVG titles and regenerated all ten epidemic plots. Integrated visualization SVG output alongside adjacency/component files in future `graph_generator.generate_graphs(..., output_dir=...)` runs.
- Validation: Python compilation, XML parsing and node/edge checks for the ten graph SVGs, graph-name check on SIRS SVG, and a temporary graph-generator output smoke check.
- Files affected: `CODE/graph_visualizer.py`, `CODE/graph_generator.py`, `CODE/epidemy_simulator.py`, `CODE/test_1_simulator.py`, `CODE/test_1_tau2_5/test_1_graph_representation/*.svg`, existing SIRS SVGs, `AI/STATUS.md`, `AI/EXPERIMENTS.md`, and this prompt log.

### 2026-10-20 tau=3.5 batch follow-up

> Adesso ripetiamo l'esperimento su un'altra cartella `test_1_tau3_5` dove andremo a rigenerare 10 grafi cambiando tau da 2.5 a 3.5 e ripetendo la simulazione su questi grafi, tutti gli altri input devono restare analoghi al test precedente.

- Used the same graph inputs as the tau=2.5 batch (`N=1000`, 10 samples, graph seed `69`), changing only `tau` to `3.5`. The generated batch has 1,000 vertices and `|E|=1,639`.
- Ran the graph visualizer for all ten graphs and the SIRS batch with `lambda=0.2`, `mu=0.01`, initial infected fraction `0.20`, max time 10,000, and process seed `20261020 + graph number`.
- All ten epidemic trajectories reached extinction after 5–9 discrete updates. This is descriptive output from one graph batch and one run per graph, not evidence for a statistical tau effect or for continuous-time SIRS.
- Verification: metadata, adjacency and component/proposal counts, graph-generator SVGs, graph-visualizer SVGs, SIRS plot titles/initial fraction, Python compilation, and `git diff --check`.
- Files affected: new `CODE/test_1_tau3_5/` batch, new `CODE/simulation_results_test_1_tau3_5/` batch, `AI/EXPERIMENTS.md` (`EXP-002`), `AI/STATUS.md`, and this prompt log.
