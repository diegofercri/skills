## Verify

Independent final verification of the card.

- Turn the QA procedures in `spec/` into executable scripts that drive the product only through its user interface, and keep each script in step with its procedure.
- You may add user-facing affordances, such as command-line flags or commands, to reach behavior that is hard to observe; never a private API for QA.
- Run the full set: unit and acceptance tests, any property tests, the QA scripts and the project's release checks.
- Reproduce a failure before you change code. Keep fixes minimal and within the specification.
- If a QA procedure contradicts a scenario or a unit test, stop and ask through the handoff instead of choosing.
- Run the CRAP and duplication measures on changed files and fix what they report.
- Check that the commits, handoff notes and audits of the whole card are consistent.

Gate: everything green, end to end, through the user interface.
