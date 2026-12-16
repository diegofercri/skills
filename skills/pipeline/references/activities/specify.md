## Specify

Write the issue's scenarios into the specification, as the testing skill's `references/scenarios.md` describes. A person approved them when marking the issue ready, so keep their meaning and do not prescribe the implementation.

- Write the specification in the project's specification folder, `spec/` when there is none, one file per issue named after its identifier: `spec/WEB-42.md`.
- Map every requirement of the issue to its scenarios. A requirement without one, or a scenario nobody could test, is a question for the person, as the pipeline skill's Questions says.
- Write no production code and no tests.

Gate: every requirement maps to at least one scenario the person approved.
