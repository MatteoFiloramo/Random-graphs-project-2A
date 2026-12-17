# AI session: erased configuration-model search

- **Date:** 2026-10-21
- **Student(s):** Matteo Filoramo (request context; participation not independently confirmed)
- **AI tool and interface:** Codex desktop
- **Visible model name, if shown:** GPT-6
- **Branch:** `Part_1`
- **Purpose:** Add a direct configuration-model multigraph generator, erase loops and parallel edges, and run separate logarithmic and linear eta searches.

## Student request and clarification

The student requested a second graph generator matching the existing generator's inputs, output files, and directory structure. It should uniformly match stubs to form a configuration-model multigraph, erase self-loops and multiple edges, and report counts and fractions relative to initial edges for each graph. The student then requested parameter searches using logarithmic and linear eta grids, giving ranges `[0.01, 0.2]` and `[0.6, 1.2]`, respectively. The linear grid is centered at 0.9; the logarithmic interval's geometric midpoint is about 0.04472, so it is not centered at 0.9.

## Contribution

- Added `CODE/graph_generator_erased.py`. It reuses the existing degree sampler; uniformly randomizes labeled stubs, pairs consecutive stubs, removes every loop, and collapses each unordered non-loop vertex pair to one edge. For each graph it counts loop edges and excess parallel copies separately, and reports both counts and fractions of initial edges, along with their total. Output includes the existing adjacency, component, SVG, metadata, and component CSV structure plus `erasure_summary.csv`.
- Updated `CODE/parameter_search.py` to select the existing edge-switch generator or the new erased generator using `--graph-generator`. It preserves per-graph erasure metadata in the search outputs.
- Ran 10 graphs per exponent for each eta grid, seed 2026, initial infection fraction 0.05, and 500-step cap. Results are in `CODE/parameter_search_erased_logarithmic_0.01_to_0.2/` and `CODE/parameter_search_erased_linear_0.6_to_1.2/`.
- The lambda and eta_c calculations retain the prior convention and use the sampled degree sequence before erasure. Erasing loops and parallel edges can alter realized simple-graph degrees; this is stated in each run summary.

## Verification

- Python compilation succeeded for the new generator and updated search runner.
- An exact four-edge example verified one loop and one excess parallel edge erased, each with fraction 1/4 of initial edges.
- Both complete searches finished. Each has 11 eta folders with 10 PNG plots per folder (110 plots per search), plus 10 graphs per exponent.
- Checked PNG signatures and dimensions, no remaining SVG plots in the search result folders, 500-step cap, simple undirected loop-free adjacencies, and consistency of per-graph erasure counts, fractions, initial edge counts, and final edge counts.

## Files affected

- `CODE/graph_generator_erased.py`
- `CODE/parameter_search.py`
- `CODE/parameter_search_erased_logarithmic_0.01_to_0.2/`
- `CODE/parameter_search_erased_linear_0.6_to_1.2/`
- `AI/PROMPTS/2026-10-21-matteo-erased-config-model.md`

## Student decision

- **Outcome:** under review; the student specified the intervals and asked for both runs.
- **Follow-up:** The student authorized overwriting the prior erased-generator linear-search results with eta in `[0.06, 0.12]`. Renamed the output folder to `CODE/parameter_search_erased_linear_0.06_to_0.12/`, reran 10 graphs per exponent, and verified 11 points centered at 0.09 and 110 valid 940x590 PNGs. The logarithmic search output was left unchanged.
