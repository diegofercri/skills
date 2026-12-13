## Specify

Turn the card into externally visible behavior, as the testing skill's `references/scenarios.md` describes. Do not prescribe the implementation.

- Write the specification in the project's specification folder, `spec/` when there is none, one file per card: `spec/<card-slug>.md`.
- Write no production code and no tests.

Gate: every requirement maps to at least one scenario. The orchestrator then asks the user to approve the specification, and nobody implements before that.
