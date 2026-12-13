## Specify

Turn the issue into externally visible behavior, as the testing skill's `references/scenarios.md` describes. Do not prescribe the implementation.

- Write the specification in the project's specification folder, `spec/` when there is none, one file per issue named after its identifier: `spec/WEB-42.md`. Use a short slug of the title when the issue has no identifier.
- Write no production code and no tests.

Gate: every requirement maps to at least one scenario. The orchestrator then asks the user to approve the specification, and nobody implements before that.
