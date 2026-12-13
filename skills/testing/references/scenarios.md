# Scenarios, acceptance tests and QA procedures

## Scenarios

A specification describes behavior that can be observed from outside, not the implementation.

- Write each scenario as Given, When, Then: one observable behavior, deterministic, with a stable name such as `<feature> <n>`.
- Prefer concrete example values, and vary only the values that matter to the behavior.
- Every scenario must be able to catch some plausible but wrong implementation. Remove a scenario that only restates another.
- Open the specification with the requirements of the issue or request, each mapped to the scenarios that cover it. A requirement without a scenario is a gap to report, not a detail to fill in.

## Acceptance tests

Turn every approved scenario into an executable acceptance test with the project's test tools, named after its scenario and kept apart from the unit tests. Acceptance tests complement unit tests; they never replace them.

## QA procedures and scripts

A QA procedure checks a feature end to end the way its users reach it.

- Describe user-visible workflows step by step: inputs, outputs and observable states.
- Everything goes through the product's user interface: screens, the command line, or commands the product offers its users. Never call internal APIs.
- Write it for someone who cannot read the code.

A QA script automates one procedure and keeps its steps. When behavior is hard to observe, add a user-facing affordance, such as a command-line flag, never a private hook for testing. When a procedure contradicts a scenario or a test, the contradiction is a question for whoever owns the requirement; the script does not settle it.
