## Verify

Independent final verification of the issue.

- Turn the QA procedures in `spec/` into scripts that drive the product only through its user interface, as the testing skill's `references/scenarios.md` describes.
- Run the full set: unit and acceptance tests, any property tests, the QA scripts and the project's release checks.
- Reproduce a failure before you change code. Keep fixes minimal and within the specification.
- If a QA procedure contradicts a scenario or a unit test, ask as the pipeline skill's Questions says instead of choosing.
- Run the CRAP and duplication measures on changed files and fix what they report.
- Check that the commits, handoff notes and audits of the whole run are consistent.

Gate: everything green, end to end, through the user interface.
