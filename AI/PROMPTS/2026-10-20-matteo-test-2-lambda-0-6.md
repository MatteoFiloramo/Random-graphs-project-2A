# AI follow-up: test_2 with lambda=0.6

- **Date:** 2026-10-20
- **Student:** Matteo Filoramo (from active project context)
- **AI tool/interface:** Codex desktop
- **Visible model:** GPT-6
- **Branch:** Part_1
- **Request:** Repeat the test_2 simulations with lambda=0.6.
- **Interpretation:** Reuse the same N=10,000 graphs for tau=2.5 and 3.5; retain mu=0.01, initial fraction 0.01, max_time=10,000, and process seed 20261021.
- **Contribution:** Simulated both saved adjacency lists and wrote structured JSON, SVG curves, and summary under CODE/test_2/simulation_results_lambda_0_6/.
- **Result:** Tau 2.5 extinguished after 12 updates; tau 3.5 after 27 updates. Each began with 100 infecteds and ended at 0%.
- **Validation:** Checked graph/result sizes, parameters, initial infection count, extinction, and SVG XML.
- **Limitations:** One graph and one trajectory per tau; current simulator is discrete-time. Results are exploratory.
- **Files affected:** Outputs under CODE/test_2/simulation_results_lambda_0_6/, AI/EXPERIMENTS.md (EXP-004), AI/STATUS.md, this prompt record.
