# AI session: eta parameter search

- **Date:** 2026-10-21
- **Student(s):** Matteo Filoramo (request context; participation not independently confirmed)
- **AI tool and interface:** Codex desktop
- **Visible model name, if shown:** GPT-6
- **Branch:** `Part_1`
- **Purpose:** Implement and execute a reproducible two-exponent SIRS parameter search using the repository graph generator and simulator.
- **Files or sources provided to the AI:** `AGENTS.md`, `AI/PROJECT.md`, `AI/STATUS.md`, `AI/ATTEMPTS.md`, `AI/DECISIONS.md`, `AI/SOURCES.md`, `AI/EXPERIMENTS.md`, `CODE/graph_generator.py`, `CODE/epidemy_simulator.py`, and the referenced conversation preview.

## Initial prompt

> Continuing from “Genera tester parameter search”: Inspect the current repository and its agent/project instructions. Implement `parameter_search.py` using the existing `graph_generator.py` and `simulator.py`, ensuring parameter_search calls graph_generator with correct arguments and accepts a parameter controlling the number of graphs (run with 10). Generate two batches for exponent parameters 2.5 and 3.5, seed 2026, initial infected fraction 0.05; compute lambda = 2*sum(degrees)/(sum(degrees**2)-sum(degrees)) and eta_c from the provided formula eta_c ∝ (1/N) * E[D^3] / (E[D^2] - E[D]/lambda), documenting/resolving the proportionality constant based on repository/model conventions. Try 11 log-spaced eta values from eta_c/10 to 10*eta_c including center eta_c. Save results under parameter_search_results with a subfolder per eta parameter ID and 10 overlay plots per folder (exponent 2.5 red, 3.5 blue), fixed axes x=[0,100], y=[0,0.3]. Execute the script and report results and any assumptions or failures. Respect repo instructions; don't overwrite user-owned docs.

## Substantive follow-up prompts

> The referenced earlier conversation requested ten plots in each eta-ID folder, with the 2.5 trajectory red and the 3.5 trajectory blue, and described the graph count as an execution input. Its screenshot/formula attachment was unavailable in the cached conversation preview.

> Both simulations must use the same lambda and eta. Use twice the larger exponent-specific lambda (expected to be the 3.5 value), and center the common eta grid on the 3.5 eta_c (described as the higher value). Keep rate-to-probability conversion, rerun and overwrite the results, and put the actual lambda and eta in every graph header.

> Replace the proportionality constant in eta_c by lambda, save result images as PNG rather than SVG, and verify whether eta_c for exponent 3.5 is greatest in every scenario.

> Center the eta search on eta_c for exponent 2.5, span [eta_c/2, 2*eta_c], and show the first 500 steps.

## What the AI contributed

- Added `CODE/parameter_search.py`. It imports and calls `generate_graphs` directly for each exponent, with `n=1000`, `m=graph_count`, and seed 2026 by default; computes lambda from the generated degree sequence; builds the eleven-point eta grid; calls `simulate_sirs`; and writes paired SVG overlays, per-graph JSON, graph batches, and a root summary.
- Used (C=1) in the supplied proportional eta formula because no coefficient was specified in the repository's model notes or simulator. The result is stored explicitly in metadata; this is a declared normalization assumption, not a coefficient established by project theory.
- The follow-up uses the same lambda rate for both exponents: twice the larger computed value, 2 * 0.7061812024 = 1.4123624047. It uses one shared eta grid centered on the exponent-3.5 eta_c as explicitly requested. With the supplied formula and current graph batches, eta_c(2.5)=0.3877274697 while eta_c(3.5)=0.00987915633, so the 3.5 value is numerically lower despite the prompt's description of it as higher.
- The existing simulator expects one-step probabilities. The runner converts both theoretical rates to one-step probabilities (1-exp(-rate)) for a unit step, and the plots list lambda, eta, and their converted simulator probabilities. This mapping does not make the simulator a continuous-time SIRS process; its recovery convention remains one full step.

## Student decision

- **Outcome:** still under review
- **What the students decided or changed:** The (C=1) normalization, per-exponent eta grids, and rate-to-probability conversion should be reviewed before using these outputs as project evidence.

## Verification

- The requested command `python3 CODE/parameter_search.py 10` completed with exit code 0; after aligning rate conversion for both parameters, the run was repeated with `--overwrite` on this session's own generated results.
- After the follow-up change, the same command with `--overwrite` completed with exit code 0. The 11 folders each contain 10 plots; all 110 SVGs parse, and the per-graph JSON confirms identical simulator lambda and eta values for the two exponents in each overlay.
- The output summary reports 10 graphs per exponent, N=1,000, seed 2026, initial fraction 0.05, and 11 eta positions. The realized sequences produced lambda=0.0820830929 and eta_c=0.3877274697 for exponent 2.5; lambda=0.7061812024 and eta_c=0.00987915633 for exponent 3.5.
- Checked that all 11 eta-ID folders contain 10 SVGs each, all 110 SVG files parse as XML, and the generated graph batches contain 10 adjacency JSONs each. Successful execution does not establish model validity, graph-chain mixing, or a theoretical critical threshold.

## Resulting work

- **Related record IDs:** New experiment entry proposed for `AI/EXPERIMENTS.md`; not yet added to that user-maintained record.
- **Files changed:** `CODE/parameter_search.py`; `CODE/parameter_search_results/`; this prompt record.
- **Related earlier commit or pull request, if applicable:** None.
- **Remaining uncertainty:** The exact proportionality coefficient and interpretation of eta_c were not found in repository materials. The fixed finite-time simulations and current discrete-time model do not establish continuous-time SIRS conclusions.

## Later corrections or addenda

- **2026-10-21 follow-up:** The student replaced the earlier (C=1) choice with the shared simulation lambda in both the prefactor and denominator of eta_c: `lambda * E[D^3] / (N * (E[D^2] - E[D]/lambda))`. The resulting eta_c values are 0.2927724615 for exponent 2.5 and 0.0107907090 for 3.5, so 3.5 is not greatest; exponent 2.5 is greater for the generated sequences. The shared eta grid remains centered on the 3.5 eta_c because the student explicitly requested that exponent previously.
- Replaced the generated SVG overlays and graph-generator SVG previews with 110 PNG overlay plots (11 folders × 10 graphs), rendered using macOS AppKit. Verified PNG signatures and 940×590 dimensions, zero SVGs remain in `CODE/parameter_search_results/`, and per-graph JSON confirms equal simulator lambda/eta across exponents.
- The latest rerun keeps 11 log-spaced eta points, now from 0.1463862308 to 0.5855449230 centered at eta_c(2.5)=0.2927724615. Simulation and x-axis limits are 500 steps. All 110 PNGs were regenerated and their per-graph JSON records show the 500-step cap and shared parameters.
- **Files updated:** `CODE/parameter_search.py`; `CODE/parameter_search_results/`.
- **2026-10-21 follow-up:** Replaced the eta_c-centered search interval with 11 inclusive logarithmic points spanning eta=0.001 through eta=0.3. The 2.5 and 3.5 simulations continue to share each eta and lambda value, preserve the rate-to-probability conversion, and run for up to 500 steps. The generated PNG previews are overwritten.
- **2026-10-21 follow-up:** Preserved the prior logarithmic search by renaming its results directory to `CODE/parameter_search_logarithmic_0.001_to_0.3`. Added support for selecting linear or logarithmic eta spacing and explicit endpoints. Ran a separate 11-point linear search from 0.06 to 0.12, which has midpoint 0.09, saving outputs under `CODE/parameter_search_linear_0.06_to_0.12`. Both searches use the same graph seed, count, shared lambda/eta per pair, rate-to-probability conversion, 500-step cap, and PNG overlays. Verified 110 valid 940x590 PNGs in each folder; the old results remain intact.
