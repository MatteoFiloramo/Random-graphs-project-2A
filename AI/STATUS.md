# Current status and handoff

This file summarizes the present state, open uncertainties, and next actions.

- **Last updated:** 2026-10-20
- **Updated by:** Codex, following the student's session-closing instructions
- **Repository branch:** Part_1
- **Current stage:** exploratory implementation review; prepare a formal experiment design

## Done and checked

- Implemented a power-law degree sampler and repair procedure, graphicality checks, Havel–Hakimi initialization, and a degree-distribution-preserving simple-graph edge-switch MCMC generator in CODE/graph_generator.py.
- The graph sampler uses exactly 5|E| proposal transitions for each generated sample. Invalid proposals are self-transitions and count toward this length. The simple-graph transition rule matches the vertex-labeled simple-graph case of Algorithm 2 in SRC-002. Theorem 3 in Section 2.4 proves ergodicity and a uniform stationary distribution for that chain, which gives asymptotic convergence. The 5|E| run length is an empirical finite-time heuristic from SRC-001; adequate mixing after that many transitions remains unverified.
- Generated and visually inspected N=1,000 batches for tau=2.5 and tau=3.5. The empirical degree distributions were close to the specified sampling law; no degree truncation or graphicality repair was needed for those inspected seeds.
- Generated one N=10,000 graph for each tau and ran exploratory SIRS trajectories under several parameter settings. Results and limitations are recorded as EXP-001 through EXP-006 in AI/EXPERIMENTS.md.
- Across the current matched comparisons, both exponents have shown qualitatively similar behavior in each setting: both have decayed to extinction in some settings, and both have persisted through the 10,000-step cap in another. A higher second wave for tau=2.5 is a visual impression only; the group has not defined a wave metric.
- Recorded the two reviewed graph-sampling papers in AI/SOURCES.md and assessed the implementation against them in DELIVERABLES/Code_Validation_Technical_Report.md.

## Open questions and limitations

- The ergodicity theorem establishes asymptotic convergence for the matching simple-graph chain and fixed degree sequence. It does not establish that 5|E| transitions are sufficient for adequate finite-time mixing or independence for this project's sampled sequences.
- The exploratory epidemic results use one graph and one process seed per tau at N=10,000; the N=1,000 batches also have limited replication and no pre-specified numerical wave measure.
- The two exponents yield different realized mean degrees and edge counts, so the current comparisons are not controlled for mean degree.
- The code's SIRS process is synchronous discrete-time, while AI/PROJECT.md states the research model as continuous-time.
- The possible difference in second-wave height has not been quantified and must not be presented as a measured result.

## Next actions

1. Formalize the experiments before running further comparisons: define the primary wave metric, parameter settings, graph and process replication counts, seed rules, a fair degree/mean-degree control, and how extinction and time-cap runs are handled.
2. Generate configuration-model graphs using an alternative construction method, then erase self-loops and multiedges. Measure and report the effects of erasing on the degree sequence and graph summaries.
3. Compare the alternative graph construction with the Havel–Hakimi plus MCMC approach at N=1,000 and N=10,000, using repeated seeds and suitable mixing/structural diagnostics.
4. Resolve or explicitly account for the discrete-time/continuous-time SIRS mismatch before drawing conclusions about the paper's hypothesis.

## Files to open first

- AI/ATTEMPTS.md (ATT-001)
- AI/EXPERIMENTS.md (EXP-001 through EXP-006)
- AI/SOURCES.md (SRC-001 and SRC-002)
- AI/DECISIONS.md (DEC-002 and DEC-003)
- CODE/graph_generator.py
- CODE/epidemy_simulator.py
- CODE/test_2_simulator.py
- DELIVERABLES/Code_Validation_Technical_Report.md

## Related records

- AI/PROMPTS/2026-10-20-matteo-session-close.md
