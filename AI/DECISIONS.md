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
- **Status:** active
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
