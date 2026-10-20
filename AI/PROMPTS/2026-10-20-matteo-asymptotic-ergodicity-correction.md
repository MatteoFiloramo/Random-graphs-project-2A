# AI follow-up: asymptotic ergodicity versus finite-time mixing

- **Date:** 2026-10-20
- **Student:** Matteo Filoramo (from active project context)
- **AI tool and interface:** Codex desktop
- **Visible model:** GPT-6
- **Branch:** Part_1
- **Request:** Check the paper in SOURCES for the result that the edge-swap Markov chain on simple graphs is aperiodic/ergodic with a uniform invariant distribution, and clarify the earlier wording about convergence.
- **Source checked:** Fosdick, Larremore, Nishimura, and Ugander, Configuring Random Graph Models with Fixed Degree Sequences, arXiv:1608.00607v3; Section 2.4, Lemmas 8–10, Theorem 3, and Algorithm 2. The official arXiv text was also consulted.
- **Finding:** Theorem 3 proves ergodicity and a uniform stationary distribution for Algorithm 2 on the vertex-labeled simple-graph space with fixed degree sequence. The inspected implementation's simple-graph proposal is the corresponding specialization: uniformly choose two distinct edges and one of two swaps; reject an invalid simple-graph proposal as a self-transition. Thus the chain converges asymptotically under these assumptions.
- **Important distinction:** The theorem does not prove that the particular finite run of 5|E| transitions is sufficiently mixed. That stopping length is empirical evidence from Ray, Pinar, and Seshadhri for their tested networks and observables.
- **Files updated:** AI/ATTEMPTS.md, AI/EXPERIMENTS.md, AI/STATUS.md, AI/SOURCES.md, and this prompt record.
- **Validation:** Compared the stated simple-graph proposal to CODE/graph_generator.py and checked the source's theorem and algorithm text; ran git diff --check on edited AI records.
- **Student review:** The group should review the source interpretation and confirm the chain's state-space assumptions.
