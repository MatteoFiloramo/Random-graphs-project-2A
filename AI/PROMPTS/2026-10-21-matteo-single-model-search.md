# AI session: single-model eta parameter search

- **Date:** 2026-10-21
- **Student(s):** Matteo Filoramo (request context; participation not independently confirmed)
- **AI tool and interface:** Codex desktop
- **Visible model name, if shown:** GPT-6
- **Branch:** `Part_1`
- **Purpose:** Add a one-exponent eta-search runner that overlays a batch of ten graphs per eta as direct PNG figures.

## Request and chosen convention

The student asked for `parameter_search_single_model.py` to calculate lambda and eta from one model's own degree sequence, simulate one graph batch with a shared degree sequence, test eta from eta_c through 10*eta_c in increments of eta_c, and save one PNG per eta with all graph curves. They selected tau=3.5. The previous lambda convention is retained: simulation lambda is twice the model-specific degree-moment reference lambda. Eta_c uses `lambda * E[D^3] / (N * (E[D^2] - E[D]/lambda))`. The discrete-time simulator receives `1-exp(-rate)` probabilities. The requested ten eta values are eta_c, 2*eta_c, ..., 10*eta_c.

## Contribution and result

- Added `CODE/parameter_search_single_model.py`. It accepts a tau and graph count, uses `graph_generator.py` to preserve the same degree sequence across a batch, computes model-specific parameters, and saves curve JSON, adjacency data, a summary, and one PNG per eta.
- Each PNG overlays ten graph trajectories in distinct tab10 colors, with a top-right graph legend and fixed x=[0,100], y=[0,0.5] axes.
- Matplotlib was unavailable in the default Python environment. The student authorized installing it for more direct PNG creation. Version 3.11.2 and its dependencies were installed under `/private/tmp/parameter-search-matplotlib` for this run, without adding packages to the repository. The runner reports how to install matplotlib if absent.
- The initial direct AppKit implementation failed during rendering; it was replaced with matplotlib. The successful rerun overwrote only the partial tau=3.5 output from this attempt.
- For tau=3.5, N=1,000, seed 2026: reference lambda=0.7061812024; simulation lambda=1.4123624047; eta_c=0.0107907090. The eta grid spans 0.0107907090 through 0.1079070897 in ten equal increments.

## Verification

- Python compilation succeeded.
- Confirmed ten PNGs and ten curve-data JSONs; each curve-data file contains ten graph trajectories.
- Confirmed the generated graphs all have the same realized degree sequence, PNG signatures and dimensions (1800x1050), no SVG intermediates, 100-step cap, and the requested axis bounds.

## Files affected

- `CODE/parameter_search_single_model.py`
- `CODE/parameter_search_single_model_results/tau_3_5/`
- `AI/PROMPTS/2026-10-21-matteo-single-model-search.md`

## Student decision

- **Outcome:** tau=3.5 selected and run; output under review.
