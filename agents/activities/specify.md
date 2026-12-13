## Specify

Turn the card into externally visible behavior. Do not prescribe the implementation.

- Write the scenarios in the project's specification folder, `spec/` when there is none, one file per card: `spec/<card-slug>.md`.
- Use Given/When/Then. One observable behavior per scenario, deterministic, named `<feature> <n>` with a stable number.
- Prefer examples with concrete values, and vary only the values that matter to the behavior.
- Every scenario must be able to catch some plausible but wrong implementation. Remove scenarios that only restate another one.
- Start the file with every requirement of the card and the scenarios that cover it.
- Write no production code and no tests.

Gate: every requirement maps to at least one scenario. The orchestrator then asks the user to approve the specification, and nobody implements before that.
