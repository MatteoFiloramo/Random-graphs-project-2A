# AI session: revise the second-wave detector

- **Date:** 2026-11-26
- **Student(s):** Matteo Filoramo (inferred from the preceding project-audit prompt; this prompt did not identify the participant by name)
- **AI tool and interface:** Codex desktop
- **Visible model name, if shown:** GPT-6
- **Branch:** Part_1
- **Purpose:** Assess and implement the proposed P1-anchored global-minimum peak detector, assess the 2.2 `T_wave` search interval, and check compatibility with existing trajectories and the active batch script.
- **Files or sources provided to the AI:** Active `wave_finder.py`, `experiment.py`, experiment input and saved N=5,000 trajectories/metrics; AI project records from the preceding audit; the earlier audit and report draft are recorded in `AI/PROMPTS/2026-11-26-matteo-project-audit.md`.

## Context carried from the preceding request

The student first asked: “Il progetto ha subito delle modifiche sostanziali. Analizza la cartella e aggiorna i file di AI in accordo allo stato attuale del progetto, successivamente, dopo aver verificato la logica dei file, leggi la prima stesura del report nella sezione Deliverables e verifica la compatibilità con gli script”. The report review was AUDIT-only; it was not edited.

## Substantive follow-up prompt

“Se ritieni che questa modifica sia sensata e robusta a qualsiasi casistica che ti venga in mente, dovresti implementarla nel wave_finder. Chiarischi anche se tale scelta per l'intervallo di osservazione ti sembra appropriata. L'algoritmo di *peak detection* raffinato (immune alle micro-creste sul fianco ascendente) opera sulla traiettoria lisciata $\hat{y}(t)$ secondo questa procedura sequenziale:

1. **Identificazione del primo picco ($P_1$):** Si individua il massimo iniziale dell'epidemia $t(P_1)$ e la sua ampiezza netta rispetto al valore iniziale fissato $y_0 = 0.01$, ovvero $\Delta y_1 = \hat{y}(P_1) - y_0$. Se l'epidemia non sviluppa un primo focolaio valido o si estingue prima di $T_{\text{wave}}$, la traiettoria viene esclusa o marcata come estinzione precoce.
2. **Definizione della finestra temporale di ricerca:** Si restringe l'analisi all'intervallo successivo al primo picco:

   $$W = \bigl(t(P_1),\; t(P_1) + 2.2\,T_{\text{wave}}\bigr], \qquad T_{\text{wave}} = \frac{1}{\mu} + \frac{1}{\eta}$$

   che copre circa due cicli completi di guarigione e perdita dell'immunità, escludendo fluttuazioni tardive non correlate alla seconda onda.
3. **Ancoraggio del minimo globale precedente a ogni massimo candidato:** Per ogni massimo locale $t_p \in W$ della curva lisciata $\hat{y}(t)$, si calcola il **minimo globale** incontrato tra il primo picco e quel candidato:

   $$M_1(t_p) = \arg\min_{t \in [t(P_1),\; t_p]} \hat{y}(t)$$

   In questo modo, eventuali micro-avvallamenti causati da piccole increspature sul fianco ascendente **non resettano** il minimo di riferimento, mantenendolo ancorato al vero fondo della valle post-picco.
4. **Selezione del picco con dislivello massimo e verifica della soglia:**
   - Si calcola l'escursione netta di ciascun candidato: $\Delta y_2(t_p) = \hat{y}(t_p) - \hat{y}(M_1(t_p))$.
   - Si seleziona il candidato che massimizza tale dislivello nella finestra:

     $$P_2 = \arg\max_{t_p \in W} \Delta y_2(t_p), \qquad M_1 = M_1(P_2)$$

   - Si applica infine la soglia minima fissata *a priori* pari al $2\%$ dell'ampiezza della prima onda ($\theta = 0.02\,\Delta y_1$):
     - **Se $\Delta y_2(P_2) \ge \theta$:** la seconda onda è accettata e si calcola $R = \dfrac{\hat{y}(P_2) - \hat{y}(M_1)}{\hat{y}(P_1) - y_0}$.
     - **Se $\Delta y_2(P_2) < \theta$** (oppure se non esiste alcun massimo locale in $W$): non viene rilevata alcuna seconda onda significativa e si assegna $R = 0$.”

## What the AI contributed

- Implemented the P1-anchored global-minimum rise rule, maximum-rise candidate selection, fixed 0.01 initial reference, and inclusive 2% threshold.
- Added explicit handling for early extinction, extinction-padded trajectories, plateaus, malformed time grids, and incomplete observation windows. The batch operation now refuses to summarize incomplete windows rather than treating them as no-wave results.
- Recommended a provisional default of 2.5 `T_wave` after P1 instead of 2.2, based on saved P2 delays from the previous detector. The analysis is heuristic and remains for student review; 2.2 is still selectable through `search_window_multiplier`.
- Did not change the report or overwrite saved EXP-008 metrics. The report text still needs review against the new detector if the group accepts it.

## Student decision

- **Outcome:** The student explicitly requested implementation if the rule was judged sensible. The core detector was implemented. The AI-recommended 2.5 multiplier remains provisional and has not been separately accepted by the group.
- **What the students decided or changed:** Pending review of the interval recommendation, the 2% threshold, and the planned sensitivity analysis.

## Verification

- `python3 -m py_compile` passed for the updated `wave_finder.py`.
- Deterministic synthetic checks passed for global-minimum anchoring, maximum-rise selection, inclusive threshold equality, early extinction, post-extinction artifacts, no later peak, plateau handling, and incomplete-window rejection at analyzer and batch levels.
- A temporary batch run processed all 200 archived trajectories with multiplier 2.5 and completed without incomplete windows. It did not overwrite the repository's saved metrics. The archived smoothing metadata says q=0.62 while the input/manifest say q=0.63; this pass is a compatibility check, not an official reanalysis.
- The resulting enriched records were accepted by `tester.py`. `experiment.validate_input` accepted the explicit multiplier, supplied 2.5 when the optional field was absent, and rejected a nonpositive value.
- A separate working-tree edit changed `experiment_input.json`'s `t_wave_multiplier` from 2.2 to 2.5. It was not made by the AI in this task and was left intact; the saved manifest still records 2.2. This key controls early-extinction classification, not the new search window.
- The saved old-detector P2 delays exceed 2.2 `T_wave` for 53/100 pivot and 14/100 other trajectories; 5/100 pivot delays exceed 2.5. These diagnostics do not establish sensitivity under the revised detector.

## Resulting work

- **Related record IDs:** ATT-003; DEC-007; EXP-008; planned EXP-009.
- **Files changed:** `CODE/final_experiment_architeture /wave_finder.py`; `CODE/final_experiment_architeture /experiment.py`; `CODE/final_experiment_architeture /experiment_input.json` (added `wave_search_window_multiplier`; preserved the separate existing working-tree edit to `t_wave_multiplier`); `CODE/final_experiment_architeture /EXPERIMENT_MODULE_GUIDE.md` (updated the relevant wave-finder section); `AI/PROJECT.md`; `AI/STATUS.md`; `AI/ATTEMPTS.md`; `AI/DECISIONS.md`; `AI/EXPERIMENTS.md`; this prompt record.
- **Related earlier commit or pull request, if applicable:** No commit or pull request created. The archived EXP-008 outputs were left untouched.
- **Remaining uncertainty:** The group should review whether 2.5 is suitable and run the planned 2.2/2.5/3.0 sensitivity analysis after resolving the q mismatch. The first report draft still describes the previous wave detector.

## Later corrections or addenda

Do not silently replace this account after it has been committed and pushed. If a later correction is needed, add a dated note here or create a new prompt record that links to this one.
