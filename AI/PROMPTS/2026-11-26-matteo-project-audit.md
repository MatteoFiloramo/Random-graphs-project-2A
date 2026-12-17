# AI session: project-state and report compatibility audit

- **Date:** 2026-11-26
- **Student(s):** Matteo Filoramo (inferred from repository ownership and branch context; the prompt did not identify the participant by name)
- **AI tool and interface:** Codex desktop
- **Visible model name, if shown:** GPT-6
- **Branch:** Part_1
- **Purpose:** Update project-memory records to match the current continuous-time simulation and audit the first report draft against active scripts and saved outputs.
- **Files or sources provided to the AI:** Repository files, including AI/ records, active CODE modules and run artifacts, DELIVERABLES TeX source and compiled PDF.

## Initial prompt

Il progetto ha subito delle modifiche sostanziali. Analizza la cartella e aggiorna i file di AI in accordo allo stato attuale del progetto, successivamente, dopo aver verificato la logica dei file, leggi la prima stesura del report nella sezione Deliverables e verifica la compatibilità con gli script

## Substantive follow-up prompts

No substantive follow-up prompt was received during this session.

## What the AI contributed

- Reconciled project identity, current experiment settings, graph-generation conventions, repository map, current status, experiment record, attempt log, decision log, and proof-status records with the active Part_1 files and run artifacts.
- Audited the Gillespie event rates, graph invariants, wave detector, statistical code, and report claims against the saved N=5,000 experiment.
- Identified the spline q mismatch, missing full-run N=1,000 artifacts, a mismatch between the displayed mean-field linearization and threshold formula, a mismatch between the described and implemented wave-pair selection, dependence concerns in inference, and a zero-cell odds-ratio issue.
- Noted that the report calls the 1% initial outbreak localized, although the simulator chooses initial infected vertices uniformly across the graph, and that the actual observation grid ends at 99.9 rather than 100.
- Left manuscript prose and scripts unchanged.

## Student decision

- **Outcome:** still under review
- **What the students decided or changed:** The student requested the memory updates. The group has not yet reviewed or accepted the specific audit findings or proposed follow-up actions.

## Verification

The repository root, branch, and initial working-tree state were checked. The active input, manifest, code files, graph and trajectory artifacts, wave metrics, statistics JSON, report source, and compiled report were read. All 200 saved graph files were checked for simplicity, symmetry, recorded degree sequence, and connectivity. All 200 trajectories were checked for 50 initial infections and the expected 1,000-point grid from 0 to 99.9. Means recomputed from wave_metrics.csv agreed with statistics.json and the rounded N=5,000 report table. No full 100-graph N=1,000 run matching the draft was found. No full experiment was rerun.

## Resulting work

- **Related record IDs:** ATT-002; DEC-006; EXP-008; PRF-001 through PRF-003.
- **Files changed:** AI/PROJECT.md; AI/STATUS.md; AI/ATTEMPTS.md; AI/DECISIONS.md; AI/EXPERIMENTS.md; AI/PROOF_STATUS.md; AI/SOURCES.md; this prompt record.
- **Related earlier commit or pull request, if applicable:** No commit or pull request created in this session. The existing experiment manifest records code_revision 49c1773; the current branch head is 8dd1d26.
- **Remaining uncertainty:** The input/manifest q=0.63 differs from q=0.62 in saved trajectory metadata. N=1,000 results in the draft lack matching retained artifacts. The group still needs to review the threshold derivation, dependence-aware interpretation, and wave-detector wording.

## Later corrections or addenda

Do not silently replace this account after it has been committed and pushed. If a later correction is needed, add a dated note here or create a new prompt record that links to this one.
