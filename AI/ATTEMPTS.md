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

Add new entries above older entries. Do not erase a failed attempt.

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
