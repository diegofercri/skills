## Mutation hardening

- Run differential mutation on changed and new files, as the testing skill's `references/properties-and-mutation.md` describes, until no relevant survivor is left.
- Finish with the CRAP measure and then the duplication measure on changed files, fixing what each one reports before you run the next.

Gate: no relevant survivors; CRAP within the limit and no meaningful duplication in changed files.
