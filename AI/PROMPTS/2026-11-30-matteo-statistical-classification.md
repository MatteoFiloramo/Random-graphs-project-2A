# AI prompt record — statistical classification update

- **Date:** 2026-11-30
- **Participating student:** Matteo Filoramo (inferred from current project context; please correct if another student initiated this request)
- **AI tool and interface:** Codex desktop
- **Visible model name:** GPT-6
- **Branch:** `Part_1`
- **Files affected:** `CODE/final_experiment_architeture /wave_finder.py`, `CODE/final_experiment_architeture /tester.py`; `AI/DECISIONS.md`, `AI/ATTEMPTS.md`, `AI/STATUS.md`, and this prompt record
- **Purpose:** Update trajectory classification and statistical inference per the student's explicit rules, then record the contribution for the project's AI audit trail.

## Student prompt

> Aggiorna la logica di classificazione delle traiettorie e di esecuzione dei test statistici nel codice secondo queste regole specifiche:
> 1. Escludi gli outlier individuati dalla peak selection del primo picco solo nella selezione del picco durante la calibrazione; includi poi tutte le traiettorie nell'analisi e nei test.
> 2. Definisci early extinction solo se la traiettoria si estingue prima della fine della finestra di ricerca della seconda onda e non rileva una seconda onda significativa (`R < 0.02`); se la seconda onda significativa precede l'estinzione, conserva R e non classificare come early extinction.
> 3. Assegna `R=0` alle early extinction e alle traiettorie sotto soglia; Fisher confronta `R >= 0.02` con `R=0`; l'unconditional bootstrap include tutti i run e il conditional bootstrap solo `R >= 0.02`.
> 4. Aggiorna contatori, riepiloghi e tabelle; mostra il numero di early extinction solo come statistica descrittiva per batch.

## AI contribution and review status

- Modified `tester.py` so calibration outlier IDs do not filter final analysis; Fisher's table tests significant-wave incidence versus zero-R incidence; both bootstrap populations follow the requested unconditional/conditional definitions; early-extinction counts are descriptive.
- Modified `wave_finder.py` so a detected significant second wave retains its measured R and overrides an early-extinction classification; batch summaries include all runs.
- Python syntax compilation succeeded. No behavior-level tests or full experiment were run. Existing archived statistics/PDFs were not regenerated.
- Student acceptance status: requested implementation; student should review the code and verify the resulting classifications and statistics before using regenerated outputs.
- No commit or pull request yet.
