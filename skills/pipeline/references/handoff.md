# Handoff note

Every phase agent ends its run with this note as its final message. The orchestrator passes it verbatim to the next agent.

## Format

```text
Handoff: <role>, pack of <n>
Card: <title or issue reference>
Commits:
- <short sha> <subject>
Changed:
- <file or module>: <what changed, in one line>
Gates:
- <command>: <result, with counts such as highest CRAP, surviving mutants or failing tests>
Audit:
| Requirement | Evidence |
| --- | --- |
| <requirement from the card or the specification> | <test name, command and result, or commit> |
Hand-backs: <defect outside my ownership, with its failing test> or none
Questions: <ambiguity the user must settle> or none
Next: <next role> or orchestrator
```

## Rules

- One audit row per requirement of the card, in the specification's words when there is one. A phase that preserves behavior shows that the evidence still holds after its changes.
- Evidence is something the reader can rerun or open: a test name with the command that ran it, a measured value, a commit. "Done" or "verified" is not evidence.
- Report failures and skipped gates as they are. A missing tool is a skipped gate, not a pass.
- Keep the note short, one line per item. Details belong in commits and tests.
