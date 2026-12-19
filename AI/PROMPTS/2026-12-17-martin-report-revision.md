# AI session: final report revision after TA feedback

- **Date:** 2026-12-17 (session ran from about 2026-12-14 to 2026-12-17)
- **Student(s):** Martin Verweij
- **AI tool and interface:** Claude (claude.ai web/desktop app), with the Claude Science plugin for computations and a link to Martin's computer for the repository files
- **Visible model name, if shown:** Claude Opus 5.5
- **Branch:** Part_2
- **Purpose:** Explain the mean-field part for the presentation, then revise the final report (`SIRS_epidemic_waves.tex`) along the TA's feedback of 14 Dec (Yago Moreno Alonso), check the changes, add a figure, trim the references and state the limits of the mean-field model.
- **Files or sources provided to the AI:** the report `.tex` and PDF versions (Martin's and Matteo's, several rounds); the TA's feedback e-mail (read from Martin's Gmail); the WhatsApp exchange with Matteo on the number of references; the experiment data in `CODE/final_experiment_architeture /experiment_material_2026_N=…/` (wave metrics, trajectories, calibration overlay); the presentation deck.

## Initial prompt

> check my email from yago and suggest changes to make

(Earlier in the same conversation the AI built the presentation deck and explained the mean-field model; those questions are summarised below.)

## Substantive follow-up prompts

Mean-field explanations (presentation):

> how is the jacobian constructed from the eqs of motion?
> and the eigenvalues to this give damping and oscilations?
> arent we preprogramming the result then, or does theta deriva naturally?
> give me the derivation for theta then
> what is the point of the mean field part?

Report revision:

> make a draft (contribution statement) … tex it and tell me where to paste
> yes. i think we had this before. can you look it up? (notation section)
> i think we can better change this in the text itself what do you think? (∝ in the degree pmf)
> here is the tex do it. and double check you changed nothing and give me proof by running a test (bold first definitions; later the same for blue links)
> do these too. i dont think you need my input but ask in case of doubt → i meant these (only Yago's seven small fixes)
> make a list of all changes we made and double check nothing else was changed. i want to send list to matteo
> show me figures that i might include. same style as what is in the report
> can you add the second graph to the tex (Figure 1, measurement of R)
> i dont like the smoothing figure that much tbh (smoothing figure dropped)
> do this (cite more literature) → later, after discussion with Matteo, trim the references to those needed
> ok do it (Organization subsection)
> using yagos implicit criteria read the whole document and flag more AI-like sentences
> Acknowledge where the mean-field model fails (§8.5, §10)… State that the model's period is about half the simulated one (9.7 against about 18), its plateau is too high, and its first peaks are no longer matched. Also note that the ODE's R barely separates the ensembles (0.069 against 0.064). tex it
> "Excluded zero" just means… '…and the difference in mean R was statistically significant in 10/11 realizations.'
> Maths set as plain text: … tex it
> §8.2: λ_ref and λ_comp should be λ_pivot and λ_other
> Figure 2: it still has the working title 'Calibration overlay | selected lambda_other=0.69'.
> can you push my github branch what is in the AI log

## What the AI contributed

- Explanations of the degree-based mean-field model: the derivation of Θ, the role of λ, the Jacobian at the endemic equilibrium, and how its eigenvalues α ± iω give the damping ratio ρ = e^(−2πα/ω).
- A summary of the TA's feedback and a list of the changes it asks for.
- LaTeX edits applied to the report: bold first definitions, blue links, a Notation section, the exact degree pmf instead of ∝, a contribution statement and repository link, the TA's seven small fixes, automatic labels, an Organization subsection, the mean-field limitations paragraph (§8.5) and conclusion (§10), the §9 robustness wording, math mode for symbols, λ_pivot/λ_other names in §8.2.
- Figure 1 (`fig_wave_measurement.png`): one N = 5,000, τ = 3.5 run (graph_0080) with the landmarks used to compute R; Figure 2's working title cropped off `calibration_overlay.png`.
- Numbers recomputed from the repository data: Fisher's exact test for 96/100 vs 99/100 (p = 0.369); the simulated period (about 18), plateau (0.054) and first peak (0.23) at N = 5,000; ΔR̄ near the threshold (0.040 at N = 1,000, 0.029 at N = 5,000); ODE period, ρ, R, I* and first peaks for both τ.
- Reference work: DOIs looked up and checked (one wrong DOI corrected), then the reference list trimmed to 14 entries after Martin and Matteo agreed to cite fewer papers.
- A list of sentences that read as AI-written, for the students to rewrite.

## Student decision

- **Outcome:** modified
- **What the students decided or changed:** Martin chose which suggestions to apply and gave the wording for several of them (the §9 sentence, the mean-field limitations); he rejected the smoothing figure and the first broad round of edits (only the TA's seven small fixes were kept); the reference list was trimmed on Matteo's request; several factual problems the AI flagged (§4.2.1 "trivial early extinctions", §7 "contrast grows with N", §7 reference to a missing figure, §9 incidence wording) were corrected by the students themselves.

## Verification

- Every `.tex` edit was checked with a diff against the file the students supplied, showing that only the intended lines changed, and with a test compile (no undefined references or citations).
- Matteo's parallel edits were compared word by word with the earlier versions before new edits were applied.
- All numbers added to the report were recomputed by code from the saved experiment files (`wave_metrics.json`, trajectories), not taken from the AI's reasoning.
- DOIs were resolved against Crossref; none of the cited papers is retracted.
- Martin compiled and read the resulting PDFs after each round and sent them back for checking.

## Resulting work

- **Related record IDs:** 2026-11-29-matteo-report-revision.md (on Part_1)
- **Files changed:** the final report `SIRS_epidemic_waves.tex` (edited outside this branch and submitted separately); new `fig_wave_measurement.png`; cropped `calibration_overlay.png`; this prompt record
- **Related earlier commit or pull request, if applicable:** e8ade41 (Part 2 mean-field model)
- **Remaining uncertainty:** the Figure 2 legend still says pivot/other rather than τ values; some of the TA's points were left open at submission (parts of the abstract, signposts in §4.1.1 and §4.2.1, some wording).

## Later corrections or addenda

