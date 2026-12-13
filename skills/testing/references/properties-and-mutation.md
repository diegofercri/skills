# Properties and mutation

## Property-based tests

A property test checks a law over many generated inputs. Look for the laws the code must keep: a value that survives format and parse, operations that are idempotent, totals that are preserved, orderings that stay stable, invariants that hold over wide input ranges. Use a property-testing library for the project's language, or a small generator helper when none fits. Run properties as their own explicit command, so a slow or failing property stays visible.

## Mutation testing

A mutation tool changes the code in small ways and checks that some test fails. A surviving mutant marks behavior that no test pins down.

[Metric tools](../../code-quality/references/metric-tools.md) describes mutator, which covers several languages. Where it does not read the project's language, use the project's own mutation tool and name it in the report.

- Mutate differentially: the tool stores the results of earlier runs and reruns only survivors and the sites in changed code. Work one file at a time. Keep the stored results through file splits, and never edit or discard them by hand.
- For each relevant survivor, add or sharpen a test that fails for that mutant. An equivalent or unreachable mutant needs a written reason, never a test written only to kill it.
- Keep tests written for mutation apart from unit and acceptance tests.
- Split a file that mixes jobs before mutating it: see [measures](../../code-quality/references/measures.md).

Coverage finds code that no test runs; mutation finds code whose behavior no test checks. Neither score is a universal release threshold.
