## Mutation hardening

- Split files that mix jobs before you mutate them; a high count of mutation sites is the hint.
- Run differential mutation on changed and new files, one at a time. Add or sharpen tests until every relevant survivor dies. An equivalent or unreachable mutant needs a written reason in the handoff, never a test written only to kill it.
- Keep hardening tests apart from unit and acceptance tests.
- Finish with the CRAP measure and then the duplication measure on changed files, fixing what each one reports before you run the next.

Gate: no relevant survivors; CRAP within the limit and no meaningful duplication in changed files.
