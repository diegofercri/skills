## Property tests

- Use the stack's property-testing tool, or a small helper when none fits.
- Assess property coverage first. Where it is thin, look for laws the code must keep and test them: a value that survives format and parse, operations that are idempotent, totals that are preserved, orderings that stay stable, invariants that hold over wide input ranges.
- Run them as their own explicit command in the verification suite.

Gate: properties pass and run in the suite.
