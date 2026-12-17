# AI prompt record — seed-named experiment output

- **Date:** 2026-12-08
- **Participating student:** Matteo Filoramo (inferred from current project context)
- **AI tool and interface:** Codex desktop
- **Visible model name:** GPT-6
- **Branch:** `Part_1`
- **Files affected:** `CODE/final_experiment_architeture /experiment.py`; this prompt record
- **Purpose:** Name the experiment output folder from the master seed, graph size, and pivot/other exponents.

## Student prompt

> già che ci sei, fai sì che il nome della cartella sia experiment\_{seed}\_N=*{N}\_*[{tau_pivot},{tau_other}], non modificare altro

## AI contribution and review status

- Updated experiment output naming to `experiment_{seed}_N={N}_[{tau_pivot},{tau_other}]`, using the configured master seed, nodes per graph, and model-role exponents. The output directory is now derived from these settings rather than the input's `output_directory` value.
- The run still replaces an existing output folder with the same derived name, preserving the prior rerun behavior.
- Student acceptance status: requested implementation; student should review before relying on regenerated outputs.
- Checks: Python syntax parsed successfully; no simulation was run.
- No commit or pull request yet.
