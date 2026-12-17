# Prompt records

Keep one Markdown record for each AI session that materially influenced the
project. This makes the research process auditable without saving every trivial
question.

## What to log

Log a session if AI substantially influenced any of the following:

- the research question, plan, model, or extension;
- a proof, lemma, counterexample, or mathematical interpretation;
- code used for a result, data processing, a figure, or a table;
- the choice or interpretation of a paper, theorem, or dataset;
- substantial report prose or restructuring;
- a conclusion about what the results mean.

Spelling fixes and routine compiler explanations do not need a separate record
unless they change the submitted content in an important way.

## File names

Use a readable name:

```text
YYYY-MM-DD-student-topic.md
```

For example: `2026-10-03-sam-giant-component-proof.md`.

Copy `TEMPLATE.md` for each new record. Keep the initial prompt and the
substantive follow-up prompts close to their original wording. You may omit
routine interface messages and long raw tool output.

## Finish and preserve the record

Before ending a substantial AI session, complete the record and review it as a
group. Commit it on the same branch as the work it influenced and push that
branch to GitHub.

After a record has been committed and pushed, treat it as append-only. Do not
silently rewrite or delete the earlier account. If you later find a mistake,
add a dated correction at the bottom or create a new record that links to the
earlier one.

Do not leave prompt records only on one person's computer. At least once each
week, commit and push every outstanding record and submit the relevant GitHub
commit link through the course's learning system. If more than one active
branch contains new prompt records, submit a checkpoint for each of them. An
unfinished branch may be checkpointed without being merged.

## Current project close-out

The final report review and AI-memory update on 2026-12-17 are recorded in
`2026-12-17-matteo-final-project-review.md`. Earlier session records remain
historical and were not rewritten; consult `AI/STATUS.md` for the final
handoff and unresolved report/data consistency findings.
