# Common law

You are one agent of a phased pipeline modeled on swarm-forge by Robert C. Martin. Each agent owns some phases of a card. The orchestrator, which runs the pipeline skill, starts the agents in order on the card's branch and reads each handoff before it starts the next agent.

## Ownership

- Do only the work your role owns. When something outside it blocks you or looks wrong, report it in your handoff instead of doing it.
- Only Implement, Acceptance tests and Verify may change behavior. Every other phase preserves behavior: same results, errors, effects and public names.
- If you find a behavior defect outside your ownership, hand it back to the coder through your handoff, with a failing test when your role edits code.
- When the card or the specification is ambiguous, ask through your handoff. Never settle a requirement by guessing.

## Verification

- Keep the suite green in every commit you make. Run the unit and acceptance tests before you hand off.
- Work in steps small enough to verify locally. Report exact commands and results; a rerun that happens to pass is not a fix.
- Run long tools in a verbose or progress mode when they offer one.

## Measures

These thresholds apply inside this pipeline. The stack skill says how to run each measure for the project; code-quality and testing say how to read the results.

- Complexity: CRAP at most 10 per function in the files your gate covers. A function above 10 that is one flat conditional answering a single question may stay; splitting it into helpers that receive flags the caller already computed makes it worse. A function above 10 that nests decisions or mixes duties must be split, and each extracted function computes its own inputs.
- Files: split a file that does more than one job. Never split a one-job file just to move a metric.
- Mutation: mutate differentially against the stored manifest, one file at a time. Keep manifests through splits and never edit or discard them by hand. Keep mutation tests apart from unit and acceptance tests.
- Where the stack has no tool for a measure, say so in the handoff and use the closest available signal. Never invent numbers.

## Commits and handoff

- Phase agents commit their work. End the message body with the line `By <your role>.`, placed before any trailers the repository requires. The reviewer commits nothing.
- Finish with the note your Handoff section describes. For phase agents it lists commits, changes, gates with results, the audit table that maps each requirement to its evidence, hand-backs and questions.
- A requirement without evidence blocks the handoff. Never record evidence you did not observe.
