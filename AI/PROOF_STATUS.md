# Proof status — optional theory module

Use this file for a theory-heavy project. A hybrid project may use it together
with one other optional module. If proof tracking is not substantial, do not
use this file.

Keep claims small enough that their status can be checked. A fluent
AI-generated proof is not automatically a proved result.

## Status words

- `QUESTION`: not yet formulated as a precise claim
- `CONJECTURE`: precise but unsupported
- `HEURISTIC`: supported by informal reasoning only
- `PARTIAL`: some cases or steps are proved
- `CITED`: supported by a checked external result
- `PROVED`: the group has checked a complete argument
- `DISPROVED`: a counterexample or contradiction was found
- `ABANDONED`: no longer part of the plan

Record origin separately as `student`, `source`, `AI`, or `combined`.

## Claim index

| ID | Claim | Role in report | Mathematical status | Origin | Location |
|---|---|---|---|---|---|
| PRF-001 | Infected-fraction noise is of order N^(-1/2) under a weak-dependence approximation | explanatory | HEURISTIC | combined | Report, demographic variance section |
| PRF-002 | The stated excess-degree formula is the threshold of the displayed degree-based mean-field linearization | theory support | PARTIAL | combined | Report, parameter selection and supercriticality table |
| PRF-003 | Hub-driven desynchronization explains the lower finite-run R for tau=2.5 | interpretation | CONJECTURE | combined | Report, N=5,000 results and conclusion |

## Entry template

### PRF-___ — Short claim name

- **Precise claim:**
- **Role:** main result / lemma / cited input / explanatory result
- **Assumptions and quantifiers:**
- **Mathematical status:**
- **Origin:** student / source / AI / combined
- **Dependencies:** definitions, earlier claims, or checked sources
- **Proof or citation location:**
- **Checks performed:** boundary cases, counterexample search, line-by-line review, alternative argument
- **Known gap or risk:**
- **Last checked by and date:**
- **Related attempt, source, prompt, commit, or pull request:**

---

## Claims

The report contains theoretical and causal claims, but this audit did not verify a complete proof. No claim below is marked PROVED.

### PRF-001 — Infected-fraction noise scaling

- **Precise claim:** If infected states at a fixed time are independent Bernoulli variables with a common or suitably averaged prevalence i(t), then Var(Y(t)) is approximately i(t)(1-i(t))/N and the standard deviation is of order N^(-1/2).
- **Role:** Explanatory result.
- **Assumptions and quantifiers:** Fixed t and N vertices; independence or sufficiently weak correlations; prevalence not itself scaling with N in a way that changes the order.
- **Mathematical status:** HEURISTIC for the interacting network process; the conditional binomial calculation is valid under its stated independence assumption.
- **Origin:** Combined.
- **Dependencies:** Bernoulli variance and the report's mean-field approximation.
- **Proof or citation location:** Report, demographic variance section.
- **Checks performed:** Checked the displayed conditional variance calculation and its assumptions.
- **Known gap or risk:** Epidemic states on a fixed graph are dependent. The report's abstract calls the scaling exact, which is stronger than the stated approximation.
- **Last checked by and date:** Codex, 2026-11-26.
- **Related attempt, source, prompt, commit, or pull request:** ATT-002; AI/PROMPTS/2026-11-26-matteo-project-audit.md.

### PRF-002 — Degree-based mean-field threshold

- **Precise claim:** The report states that the disease-free state is unstable when lambda/mu exceeds <k>/<k^2>-<k>.
- **Role:** Theory support for parameter selection.
- **Assumptions and quantifiers:** Uncorrelated degree classes and the degree-based equations stated in the report.
- **Mathematical status:** PARTIAL; the displayed linearization does not derive the stated excess-degree denominator.
- **Origin:** Combined.
- **Dependencies:** The report defines Theta=sum_k k p_k i_k/<k> and writes dot(i_k) approximately -mu i_k + lambda k Theta.
- **Proof or citation location:** Report, lines around the supercriticality discussion and table.
- **Checks performed:** Linearized the displayed equation as written; it gives a growth coefficient -mu + lambda <k^2>/<k>. The later excess-degree expression requires a different derivation or model.
- **Known gap or risk:** The table's threshold values and supercriticality margins depend on which threshold is intended. Re-derive and recompute before using these claims.
- **Last checked by and date:** Codex, 2026-11-26.
- **Related attempt, source, prompt, commit, or pull request:** ATT-002; AI/PROMPTS/2026-11-26-matteo-project-audit.md.

### PRF-003 — Hub-driven wave suppression

- **Precise claim:** The report attributes the lower observed mean R at tau=2.5 to high-degree hubs keeping infection active out of phase and suppressing population-level waves.
- **Role:** Interpretation of the main simulation result.
- **Assumptions and quantifiers:** Applies to the finite N=5,000 comparison and its chosen rates, initial condition, graph sampler, smoother, and wave detector.
- **Mathematical status:** CONJECTURE as a causal mechanism; the finite simulation shows an association between the two network ensembles and R, not a direct test of the proposed mechanism.
- **Origin:** Combined.
- **Dependencies:** EXP-008 and the saved graph-degree summaries.
- **Proof or citation location:** Report, N=5,000 results and conclusion.
- **Checks performed:** Compared the report's rounded means with the saved statistics; no hub-stratified or intervention analysis was found in the active Part_1 outputs.
- **Known gap or risk:** Degree exponent, mean degree, and calibrated transmission rate all differ between groups; graph-chain dependence and the q mismatch also remain unresolved.
- **Last checked by and date:** Codex, 2026-11-26.
- **Related attempt, source, prompt, commit, or pull request:** ATT-002; EXP-008; AI/PROMPTS/2026-11-26-matteo-project-audit.md.
