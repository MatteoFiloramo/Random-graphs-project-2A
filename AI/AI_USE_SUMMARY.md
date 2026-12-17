# Final AI-use summary

This is a draft close-out summary based on the prompt records currently in the repository. The student authors should confirm it against their full interaction history before submission; it is not a substitute for the dated records in `AI/PROMPTS/`.

## Tools used

| Tool and interface | Visible model, if known | Main uses |
|---|---|---|
| Codex desktop | GPT-6 where recorded; earlier sessions may have used other visible models | Project planning support, code and simulation assistance, mathematical and statistical review, debugging, report feedback, and maintenance of AI-use records |

## Substantial contributions

- **Planning and project design:** Helped translate the project question into simulation comparisons and maintain decisions about graph generation, calibration, wave measurement, and extinction coding. See dated records in `AI/PROMPTS/`.
- **Mathematical arguments or completed proofs:** Helped derive/check the degree-based mean-field threshold, discuss finite-size noise heuristics, and review wave/statistical definitions. The HMF threshold in the final report is consistent with the displayed equations; the appendix autocorrelation derivation has been independently checked in the final close-out.
- **Code, simulations, or data processing:** Contributed to the SIRS and graph-sampling pipeline, detector/statistics logic, graph diagnostics, input/output conventions, and analysis tooling. Student authors must review the prompt logs and code history to complete the exact contribution inventory. Current run results and all scripts remain student responsibility.
- **Literature or dataset search:** Helped identify/read graph-sampling references recorded as SRC-001 through SRC-003. The final report contains a broader bibliography; this close-out did not independently verify every reference or attribution. It was verified by the students.
- **Figures, tables, or interpretation:** Assisted with experiment summaries and interpretation. The final report's numerical claims should be checked against retained inputs and raw outputs, especially where the archive gaps below apply.
- **Report drafting or editing:** Prior sessions assisted with report structure, prose, methods descriptions, and interpretation. See the individual prompt records; the 2026-12-17 close-out reviewed and updated AI records only and did not edit the manuscript.
- **Criticism, checking, or debugging:** Reviewed model implementation, saved graphs/trajectories, wave rules, bootstrap conventions, report consistency, and project provenance. The final close-out found several unresolved alignment limits noted below.

## What the group rejected or changed

- Early exploratory synchronous simulations were replaced by a continuous-time Gillespie model.
- The project moved from visual wave interpretation to an explicit smoothed-trajectory ratio and later refined its peak and extinction conventions.
- Earlier threshold wording in the report was corrected; the current degree-based mean-field threshold matches the displayed HMF linearization.
- The graph-chain $5|E|$ proposal length is treated as a finite empirical choice, not a guarantee of adequate mixing.
- The proposed hub explanation remains an interpretation rather than a proven causal result.

## How the group checked the work

Earlier records describe syntax checks, synthetic detector cases, structural checks on saved graphs and trajectories, comparisons of reported statistics with saved N=5,000 summaries, and inspection of selected literature. This final close-out read the manuscript source and records, inspected selected seed-run summary JSONs, and compared report claims to documented provenance. It did not compile/render the final PDF, re-run experiments, verify every seed folder, or independently check all derivations and citations.

## Remaining limitations



- The report describes seed 2022's interval $[-0.0464,0.0153]$ as a difference in proportions/incidence. The saved seed-2022 statistics show this is the bootstrap interval for the difference in mean $R$; because all runs have $R>0$ in both groups, the incidence difference is exactly zero in that sample. This outcome/metric wording needs author correction or confirmation.
- Sequential graph samples are not shown to be independent; ordinary Fisher/bootstrap inference does not model graph-chain dependence.
- The proposed hub mechanism is not directly isolated, and report-wide source and appendix verification remains to be done.

## Group reflection

The records show AI was useful for implementing analysis rules, maintaining a transparent history of changes, and surfacing inconsistencies between code, saved outputs, and report prose. It was also fallible: earlier drafts and records could lag behind later project changes, and numerical interpretations need to be checked against the exact saved statistic rather than inferred from similar-looking intervals. The student authors remain responsible for deciding which results to report and verifying the final claims.
