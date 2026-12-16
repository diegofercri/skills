# Handoff note

Every phase agent ends its step with this note as its answer. The workflow passes it to the steps after it.

## Format

```text
Handoff: <role>, pack of <n>
Issue: <identifier> <title>
Branch: <branch>
Commits:
- <short sha> <subject>
Changed:
- <file or module>: <what changed, in one line>
Gates:
- <command>: <result, with counts such as highest CRAP, surviving mutants or failing tests>
Audit:
| Requirement | Evidence |
| --- | --- |
| <requirement from the issue or the specification> | <test name, command and result, or commit> |
Returns: <defect sent back to the coder, with its failing test> or none
Questions: <question left on the issue> or none
Follow-ups: <finding outside the issue> or none
Next: <next role>, the reviewer or none
```

## Rules

- One audit row per requirement of the issue, in the specification's words when there is one. A phase that preserves behavior shows that the evidence still holds after its changes.
- Evidence is something the reader can rerun or open: a test name with the command that ran it, a measured value, a commit. "Done" or "verified" is not evidence.
- Report failures and skipped gates as they are. A missing tool is a skipped gate, not a pass.
- Keep the note short, one line per item. Details belong in commits and tests.
