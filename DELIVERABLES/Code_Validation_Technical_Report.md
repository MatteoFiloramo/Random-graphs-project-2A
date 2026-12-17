# Technical report: validation of the graph and SIRS implementation

**Date:** 2026-10-20  
**Repository branch:** `Part_1`  
**Scope:** `CODE/graph_generator.py` and `CODE/epidemy_simulator.py`, with emphasis on matching the degree-distribution-preserving chain in the saved papers.

## Executive assessment

The graph generator now runs the ordinary simple-graph double-edge-switch chain for exactly `5|E|` proposal transitions per sampled graph. Invalid proposals remain at the current graph and count as self-transitions. The implementation chooses two distinct edges uniformly and one of the two cross-pairings uniformly, rejects loops and repeated edges, and records accepted swaps, rejected proposals, and total proposals.

This matches the degree-distribution-preserving (DD-preserving) chain and transition-count convention behind Ray, Pinar, and Seshadhri's empirical `5|E|` setting. Their result is empirical and tied to the tested graph data, metrics, and chain; it is not a general mixing-time guarantee for the project's generated power-law degree sequences. Their JDD-preserving chain is a different variant and their paper tests a larger factor for that case.

The papers concern graph sampling, not epidemic processes. The SIRS implementation received execution sanity checks, but no validation against an epidemic-model source is claimed.

## Papers examined

1. J. Ray, A. Pinar, and C. Seshadhri, *A stopping criterion for Markov chains when generating independent random graphs* (2018). The local copy is [here](../../Saved%20papers/A%20stopping%20criterion%20for%20MCMC.pdf). Pages 2-5 and 9-10 describe the rewiring variants, step-count convention, and empirical mixing checks.
2. B. K. Fosdick, D. B. Larremore, J. Nishimura, and J. Ugander, *Configuring Random Graph Models with Fixed Degree Sequences*, arXiv:1608.00607v3 (2017). The local copy is [here](../../Saved%20papers/1608.00607v3.pdf). Sections 2.4-2.5 and 3.1, including Algorithms 1-2, discuss graph spaces, edge-switch chains, stationarity, mixing, and Havel-Hakimi initialization.

## Validation against the papers

| Topic | Implementation | Assessment |
|---|---|---|
| Graph space | Vertex-labeled undirected simple graphs: no loops or repeated edges | Matches the simple-graph setting discussed by Fosdick et al. Invalid switches are retained as self-transitions, as in their vertex-labeled MCMC algorithm. |
| Initial graph | Erdos-Gallai graphicality check followed by Havel-Hakimi construction | Consistent with Fosdick et al., Section 3.1: Havel-Hakimi constructs a realization and is useful as an MCMC initial state, but is not itself a uniform sampler. |
| DD-preserving switch | Select two distinct edges uniformly; choose one of the two cross-pairings uniformly; accept only if the result remains simple | This is the ordinary double-edge-switch operation depicted as DD-preserving in Ray et al., Figure 1. The random choice of cross-pairing is equivalent to randomly orienting the selected edges and crossing the endpoints. |
| Rejected proposals | Invalid proposals leave the graph unchanged and still consume one chain transition | Matches the Markov-chain convention in the papers. This retains the lazy-chain self-transitions needed for the symmetric proposal chain's uniform stationary distribution over its simple-graph state space. |
| `5|E|` length | `generate_graphs` performs exactly `5 * edge_count` proposals for each G1,...,GM | Matches the DD-preserving proposal-step convention used in Ray et al.'s empirical `5|E|` result. It does not use their separate JDD-preserving chain. |
| Component output | Absolute and relative component sizes, plus proposal counts, are saved for each sample | Deterministic summaries; the papers do not prescribe a file format. |
| Graph representation | Adjacency is serialized as a JSON array of neighbor arrays and passed directly into the SIRS simulator | Sparse adjacency lists fit these sparse power-law graphs: storage and neighbor scans scale with vertices and edges, while dense matrices scale quadratically in the vertex count. The simulator still accepts legacy keyed objects and rejects detected binary matrices. |
| SIRS | Synchronous discrete-time simulation with per-edge infection probability, one-step healing, and immunity loss | Not covered by the saved papers; no paper-based validation of this module is claimed. |

### What the `5|E|` evidence establishes

Ray et al. (2018, Section III, pp. 5-6 in the PDF) compare graph-property distributions after different chain lengths on four real networks. For their DD-preserving chain, they report that `5|E|` steps gave converged distributions for the selected statistics and tolerance in the tested cases. They present this as empirical evidence, and their paper also notes that decorrelation of individual edges is a necessary but not sufficient condition for complete mixing. In the JDD-preserving case, they use a distinct rewiring scheme and report a larger `10|E|` factor for the selected tests.

Accordingly, `5|E|` is a faithful reproduction of the paper's DD-chain proposal count, not proof that the current power-law degree sequences mix adequately in that many transitions. The saved paper's numerical diagnostics should be repeated on the project's degree sequences and observables before claiming independent or well-mixed samples.

### Stationarity and transition details

For a simple graph, the code's proposal chooses an unordered pair of distinct edges with equal probability and chooses either cross-pairing with probability one half. Each legal switch has a reciprocal proposal of equal probability. Invalid proposals—shared-endpoint choices, loops, or repeated edges—leave the graph unchanged. Thus the transition matrix is symmetric on the simple-graph realization space and the uniform distribution is stationary on a connected state space. This conclusion concerns stationarity; it does not imply that a finite `5|E|` run has mixed.

The earlier accepted-only variant was removed. Counting only successful switches would delete state-dependent self-transitions and create a jump chain whose stationary law can favor graphs with more valid outgoing switches. Keeping rejected proposals as transitions avoids that time-change and is the behavior requested by the latest instruction to use the paper's algorithm.

## Degree-sequence construction

The inverse-transform power-law rule and left-tail repair are project specifications, not methods validated by the two papers. The code discards sampled degrees above `N - 1`, checks graphicality with Erdos-Gallai conditions, and lowers entries from the smallest upward, with a floor of 2. Havel-Hakimi then realizes the repaired sequence.

This establishes that the repaired sequence can be realized by a simple graph; it does not establish that the repaired sequence follows the original power-law law. The papers' fixed-degree-sequence results apply after the degree sequence is fixed and do not validate this sampling or repair rule.

## Verification performed

- `python3 -m py_compile CODE/graph_generator.py CODE/epidemy_simulator.py` passed.
- Seeded degree-sequence generation and Havel-Hakimi checks passed for 30 seeds each at `tau = 2.5` and `tau = 3.5`, with `N = 100`.
- A seeded four-cycle check confirmed that a request for 20 transitions made exactly 20 proposals, preserved all degrees, and maintained simplicity; accepted and rejected counts summed to 20.
- A graph-output check confirmed that the saved component JSON contains absolute and relative component sizes and transition, accepted-swap, and rejected-proposal counts.
- SIRS sanity checks passed for a deterministic `lambda = 0` trajectory and SVG contents.
- `git diff --check` passed.

These checks validate selected implementation behavior. They do not establish mixing on the project's power-law degree sequences, independence of successive graph samples, or any substantive epidemic conclusion.

### Data-structure timing check

A lightweight Python microbenchmark compared infection-neighbor counting on an identical sparse graph with `N = 900` and `|E| = 1,149`. Forty full sparse adjacency-list scans took 0.0083 seconds; forty dense adjacency-matrix scans took 1.3265 seconds. The neighbor counts matched exactly. This one-run timing supports the complexity-based choice for this sparse graph, but it is not a general benchmark across machines, Python versions, graph densities, or implementations.

## Recommended follow-up

Before using the graph ensemble for inference, run mixing diagnostics on the actual degree sequences and project observables, compare multiple dispersed initial graphs where feasible, and report graph-to-graph variability. Before using epidemic curves to support the research question, validate the synchronous SIRS convention against an appropriate epidemic-model source and document it in the experiment plan.
