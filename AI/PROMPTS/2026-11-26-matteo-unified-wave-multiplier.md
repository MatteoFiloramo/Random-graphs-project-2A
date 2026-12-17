# AI session: unify the wave and extinction multiplier

- **Date:** 2026-11-26
- **Student(s):** Matteo Filoramo (inferred from the preceding prompt logs; this prompt did not identify the participant by name)
- **AI tool and interface:** Codex desktop
- **Visible model name, if shown:** GPT-6
- **Branch:** Part_1
- **Purpose:** Merge the separate wave-search and early-extinction multipliers and anchor both criteria to the first valid peak.
- **Related prompt logs:** `AI/PROMPTS/2026-11-26-matteo-project-audit.md`; `AI/PROMPTS/2026-11-26-matteo-wave-detection.md`.

## Student prompt

“possiamo fare in modo che multiplier*T_wave sia considerato dal primo picco e non dal tempo 0 e che questo stesso criterio (se non è già così) sia utilizzato anche per la verifica di una early extinction? In particolare credo si possa semplificare l'input mergendo t_wave_multiplier e wave_search_window_multiplier”

## What the AI contributed

- Merged the settings into one `t_wave_multiplier` used for the P1-anchored search interval and the strict early-extinction deadline `t(P1)+m*T_wave`.
- Defined the no-anchor case explicitly: if a trajectory becomes extinct without a valid first peak, mark it early because the first-peak horizon cannot be formed.
- Removed `wave_search_window_multiplier` from the active input and pipeline. `experiment.py` gives a clear error if the obsolete duplicate key is still supplied.
- Updated `tester.py`'s generated report description and the relevant module-guide section to describe the shared multiplier and P1 anchor.
- Left the first report draft and archived EXP-008 outputs unchanged.

## Student decision

- **Outcome:** The student explicitly requested the shared multiplier and P1 anchor. The working input value 2.5 was retained; sensitivity of that value remains pending.
- **What the students decided or changed:** The group has not yet reviewed the no-valid-P1 rule or the planned sensitivity analysis.

## Verification

- `python3 -m py_compile` passed for `wave_finder.py`, `experiment.py`, and `tester.py`.
- Synthetic checks confirmed that the same multiplier sets the P1-relative search window and extinction deadline, extinction exactly at the deadline is not early (strict inequality), extinction without a valid P1 is marked early, and an active run without a P1 is not marked early.
- Other prior checks still passed: inclusive 2% wave threshold, global-minimum anchoring, plateau handling, post-extinction candidate filtering, and refusal to summarize incomplete windows.
- A temporary batch pass over the 200 archived trajectories completed and its records were accepted by `tester.py`; no repository outputs were overwritten. It reported 0/100 early extinctions in each role at m=2.5. The trajectories record q=0.62 while the input and manifest record q=0.63, so this was a compatibility check rather than an official reanalysis.

## Resulting work

- **Related record IDs:** ATT-004; DEC-008; EXP-008; planned EXP-009.
- **Files changed:** `CODE/final_experiment_architeture /wave_finder.py`; `CODE/final_experiment_architeture /experiment.py`; `CODE/final_experiment_architeture /experiment_input.json` (removed the duplicate multiplier, retained `t_wave_multiplier=2.5`); `CODE/final_experiment_architeture /tester.py`; `CODE/final_experiment_architeture /EXPERIMENT_MODULE_GUIDE.md`; `AI/PROJECT.md`; `AI/STATUS.md`; `AI/ATTEMPTS.md`; `AI/DECISIONS.md`; `AI/EXPERIMENTS.md`; this prompt record.
- **Related earlier commit or pull request, if applicable:** No commit or pull request created. Historical EXP-008 artifacts were left untouched.
- **Remaining uncertainty:** Review the shared 2.5 value and no-valid-P1 fallback, align the q configuration, then run the planned 2.2/2.5/3.0 sensitivity comparison before updating the manuscript or official statistics.

## Later corrections or addenda

Do not silently replace this account after it has been committed and pushed. If a later correction is needed, add a dated note here or create a new record that links to this one.
