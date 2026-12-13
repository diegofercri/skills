## Clean

Improve the delivered code without changing behavior.

- Clarify the names of functions, variables, files, modules and tests. Tighten function cohesion and local coupling. Remove duplication, dead code and stale comments.
- Clean the tests too: names, setup, fixtures and assertions, without changing what they check.
- Where a function handles errors, make each path visible and name it like its neighbors. The error policy itself stays as it is.
- Move logic out of modules tied to the environment into testable ones when behavior stays the same, and leave thin adapters behind.
- Measure coverage and add tests where changed behavior is uncovered and reasonably testable.
- Run the CRAP measure on all files and meet the limit. Then run the duplication measure and remove meaningful duplication.
- A high count of mutation sites in a changed file hints that it mixes jobs; split it before you hand off.
- Leave dependency direction and module boundaries to Structure unless you own Structure too.

Gate: CRAP within the limit on all files; tests green.
