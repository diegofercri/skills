## Implement

- Start from the approved specification, or from the card when your pack has no specifier.
- Work in behavior slices, test first: write a focused unit test that a plausible but wrong implementation would not pass, watch it fail for the intended reason, then write only the code that makes it pass.
- New behavior goes into modules you can test in isolation. Put IO, framework, persistence and device details behind thin adapters.
- Leave the touched code clear: names that say what things are for, straightforward control flow and no duplication you could easily avoid. Broad cleanup belongs to a later phase unless it blocks the slice.
- Do not run the complexity, duplication or mutation measures; later phases own them.

Gate: unit tests green.
