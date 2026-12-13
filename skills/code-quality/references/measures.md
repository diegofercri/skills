# Complexity and duplication measures

A measure points at code worth reading. It does not decide on its own what to change.

[Metric tools](metric-tools.md) covers crapper, dryer and mutator, which produce these measures for several languages. Where they do not read the project's language, use the project's own tools and name them in the report.

## CRAP

CRAP combines a function's cyclomatic complexity (CC) with the share of it that tests cover: CRAP = CC² × (1 − coverage)³ + CC, with coverage between 0 and 1. A fully covered function scores its complexity and an uncovered one scores CC² + CC, so a high score has two causes with different fixes:

- Simple but untested: add tests for its decisions. Do not restructure it to move the number.
- Complex even when covered: restructure it.

Before restructuring, look at the shape of the decisions:

- A flat conditional that answers a single question, such as mapping a value to a result, may stay as it is. Splitting it into helpers that receive flags the caller already computed makes it harder to read and barely lowers the score.
- Nested decisions or mixed duties call for a split. Each extracted function computes its own inputs from what it receives, so its name and its tests describe one decision.

Without a CRAP tool, pair the linter's cyclomatic complexity with the coverage report for each function, and say which signals you combined.

## Duplication

A duplication tool reports similar code; each report is a candidate, not a defect. Judge it with the reuse rule in [code quality](../SKILL.md). Duplicated test setup that hides the condition under test is a test problem: see [test design](../../testing/references/design.md).

## Files

A file should do one job. Split a file that mixes jobs, such as parsing and policy, or several unrelated policies. Never split a file that does one job only to move a metric. A changed file with far more mutation sites than its neighbors often mixes jobs: check it before mutating it.
