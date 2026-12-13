# Metric tools

Robert C. Martin's [crapper](https://github.com/unclebob/crapper), [dryer](https://github.com/unclebob/dryer) and [mutator](https://github.com/unclebob/mutator) measure CRAP, duplication and mutation with one set of rules for Clojure, Java, Go, TypeScript, Rust, Python and Swift. They do not read Kotlin. Each stack skill says whether they apply and which test and coverage commands they run for its language. [Measures](measures.md) and [properties and mutation](../../testing/references/properties-and-mutation.md) say how to read the results.

## Setup

- Clone the three repositories into one parent folder: mutator takes its function names from `../crapper`.
- They need Python 3.11 or later. The first run of each launcher creates a `.venv` beside it and installs the tool there.
- Run a launcher from the project root, or pass `--root <path>`. Results go to `.metrics/` in that root, and coverage reports and mutation workers go to `target/`. Keep `target/` out of version control.
- They skip dependency folders, build output and test code. The stack skill notes what that means for its language.
- `--changed` takes the files that `git status` reports, so it sees uncommitted work only. To measure everything a branch changed, pass the files as paths, for example from `git diff --name-only <base>...HEAD`.

## crapper

- `crapper` reruns the language's coverage command, prints every function worst first and writes `.metrics/crap.edn`.
- Narrow a run with paths, a fragment of a path, or `--changed`.
- `--threshold <n>` turns the run into a gate: the exit status is 2 if any function scores above `n`.
- `--use-existing-coverage` reads reports already on disk, `--coverage-command <cmd>` replaces the default coverage command, and `--no-coverage` measures complexity alone.
- If the coverage tool is missing or the tests fail, crapper does not stop: it records 0% coverage for that language. Read the run's output before you trust a score.

## dryer

- `dryer` prints candidate pairs, closest first, and writes `.metrics/dry.edn`. Each pair is a candidate to judge, not a defect.
- Narrow it like crapper. `--threshold` sets the minimum similarity (0.82 by default); `--min-lines` (4) and `--min-nodes` (20) drop small forms before comparing.

## mutator

- A first run over a whole tree runs every covered mutant and takes long. Begin with the file at hand: `mutator path/to/file`.
- Later runs are differential: they repeat the surviving mutants plus all sites inside functions edited since the last run. `--mutate-all` reruns everything.
- Lines the coverage report does not reach are not mutated. `--no-coverage` treats every site as covered.
- `--scan` lists the sites without running tests, `--test-command <cmd>` replaces the default test command, `--max-workers <n>` caps the mutants run at once, and `--verbose` prints each test command and mutant.
- In a JavaScript or TypeScript project, each worker holds a copy of the mutated file and of the JavaScript and TypeScript modules that import it, directly or through other such modules; other files link back to the project. Node and Vite resolve a linked file's imports from the original tree, so a component in another format, such as `.astro`, `.vue` or `.svelte`, loads the unmutated module, and a mutant that only its tests reach survives. Give each module tests that import it directly.
- Exit status 0 means every executed mutant was killed, 2 that the baseline tests failed, and 3 that a mutant survived. A failed baseline leaves the snapshot as it was.
- Snapshots live in `.metrics/mutate/<namespace>.edn` and make the next run differential. Keep them between runs, in version control when agents start from fresh clones, and never edit them by hand. An interrupted run leaves a backup under `target/mutator-backup/`, which the next run restores.
