# Measures in Swift

Coverage recipes behind the measures of the [Swift skill](../SKILL.md). [Metric tools](../../code-quality/references/metric-tools.md) has the setup and flags of crapper, dryer and mutator, and [measures](../../code-quality/references/measures.md) says how to read them. Taken from the source of SwiftPM 6.4.3 and of the crapper and mutator commits in `sources.json`; none of it ran during the check.

## Coverage

- In a package, `swift test --enable-code-coverage` runs the tests and exports a JSON report, unless a test failed. `swift test --show-codecov-path` prints that report's path without running anything.
- crapper and mutator read every `*.json` under `target/coverage/swift/`: llvm-cov's export after `swift test`, which has regions, or `xccov`'s report from Xcode, which has one summary per function. crapper runs the tests itself unless it gets `--use-existing-coverage`.
- Where the tests cannot run, as with an iOS app on Linux, produce the JSON on a Mac, put it under `target/coverage/swift/`, and score it with `--use-existing-coverage`.

## An Xcode project or an iOS app

crapper runs `xcodebuild test -enableCodeCoverage YES -resultBundlePath ...` on the shared scheme that sorts first in `xcshareddata/xcschemes`, and passes no destination. An iOS scheme needs one, so run the tests yourself:

```sh
rm -rf target/coverage/swift/Test.xcresult
xcodebuild test -project App.xcodeproj -scheme App \
  -destination 'platform=iOS Simulator,name=<device>' \
  -enableCodeCoverage YES -resultBundlePath target/coverage/swift/Test.xcresult
xcrun xccov view --report --json target/coverage/swift/Test.xcresult \
  > target/coverage/swift/xccov.json
crapper --use-existing-coverage App
```

- For an app built from a workspace, pass `-workspace App.xcworkspace` in place of `-project`. Without a shared scheme, or when `xcodebuild` fails, crapper prints a warning and scores the project at 0% coverage.
- crapper deletes the old result bundle before each run; the first line does the same.
- An `xccov` report has no regions. crapper scores each function from its covered and executable lines, but mutator counts a site as covered only on the line where a covered function starts. Mutate the files of an Xcode-only target with `--no-coverage`, or move their logic into a package.

## mutator

- `mutator Sources/Cart/Pricing.swift` mutates one file and runs `swift test` in its package. Snapshots go to `.metrics/mutate/`, as for every language.
- A file outside any package runs with `xcodebuild test`: `mutator --xcode-scheme App --xcode-destination 'platform=iOS Simulator,name=<device>' App/Pricing.swift`. Both commands need macOS and Xcode.
- Swift mutants: the Java set, plus `===` and `!==`, `??` turned into `||`, each condition of `if`, `guard`, `while` and `repeat-while` negated, and logical `!` and unary `-` deleted. Force unwraps, `?.` and `if case` are not mutated.
