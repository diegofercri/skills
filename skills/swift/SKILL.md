---
name: swift
description: Run tests, measures and checks in Swift packages and Xcode apps with SwiftPM, Swift Testing, XCTest, xcodebuild, crapper, dryer, mutator, PropertyBased, swift-format and SwiftLint, and avoid the pitfalls of Swift concurrency, SwiftUI and coverage from Xcode. Use in a project that has a Package.swift or an Xcode project; the testing, code-quality, architecture, security and ui-quality skills hold the general criteria.
---

# Swift

How to run each test, measure and check in a Swift package or an Xcode app, and where the ecosystem bites. What a test should catch, how to read a measure and what counts as a defect come from [testing](../testing/SKILL.md), [code quality](../code-quality/SKILL.md), [architecture](../architecture/SKILL.md), [security](../security/SKILL.md) and [UI quality](../ui-quality/SKILL.md). An app whose shared logic is Kotlin also uses the [KMP skill](../kmp/SKILL.md).

Checked on 2026-12-13 against the source of SwiftPM 6.4.3, swift-format, SwiftLint, PropertyBased 2.1 and the crapper, dryer and mutator commits in `sources.json`, and against Apple's documentation; no Swift toolchain or Xcode ran during the check. Read the `swift-tools-version` line of `Package.swift` and the project's shared schemes first, and confirm a flag with `swift test --help` or `xcodebuild -help` before relying on it.

## Logic lives in a package

crapper and mutator get coverage line by line only from `swift test`. From an Xcode project they get `xccov`'s summary per function, which is enough for CRAP but leaves mutator almost blind. Put decisions, calculations and validation in a Swift package, local to the app if need be, with plain inputs and outputs, so `swift test` runs them on any machine with a toolchain, Linux included. The app target keeps views, navigation and platform glue.

| Tool | What it reads |
| --- | --- |
| crapper | Functions, methods, initializers, subscripts and properties; coverage by region from `swift test`, or by function from `xccov` |
| dryer | Bodies of functions and methods, computed properties such as SwiftUI's `body`, and closures at file scope |
| mutator | `.swift` files outside test folders. With `xccov` coverage a site counts as covered only on the line where a covered function starts, so most sites are skipped |
| swift-format, SwiftLint | Every `.swift` file under the paths you pass; SwiftLint takes the current folder when given none |

## Commands

[Testing in Swift](references/tests.md) has the setup and examples behind these commands, and [measures](references/measures.md) the coverage recipes for crapper and mutator.

| Measure | Command | Notes |
| --- | --- | --- |
| Unit tests | `swift test` | Swift Testing and XCTest; `--filter <regex>` narrows by `<target>.<suite>/<test>`, `--skip <regex>` excludes |
| App tests | `xcodebuild test -scheme <scheme> -destination '<destination>'` | macOS with Xcode; `-only-testing <target>/<suite>/<test>` narrows |
| Acceptance tests | `swift test --filter AcceptanceTests` | One `@Test` per scenario, in a suite of its own |
| Property tests | `swift test --filter PropertyTests` | PropertyBased, on Swift Testing |
| Coverage | `swift test --enable-code-coverage`, then `swift test --show-codecov-path` | The second prints the path of the JSON report without running tests |
| CRAP | `crapper Sources` | Runs `swift test --enable-code-coverage` itself; an iOS scheme needs the recipe in [measures](references/measures.md) |
| Duplication | `dryer Sources` | Similar SwiftUI views show up as pairs of `body` properties |
| Mutation | `mutator <file>` | `swift test` in the file's package, otherwise `xcodebuild test` with `--xcode-scheme` and `--xcode-destination` |
| End to end | UI tests with `XCUIApplication`, or Maestro flows | See [tests](references/tests.md) |
| Format | `swift format lint --strict --recursive Sources Tests` | `swift format --in-place --recursive Sources Tests` fixes; Swift 6 toolchains include it |
| Lint | `swiftlint` | Recursive; `--strict` turns warnings into errors. `swiftlint --fix` corrects what it can and does not lint while it fixes, so run `swiftlint` again after it |
| Dependencies | `swift package show-dependencies --format json` | No verified scanner reads `Package.resolved`: see [security in Swift](references/security.md) |

## Measures

[Metric tools](../code-quality/references/metric-tools.md) covers the setup, flags and snapshots of crapper, dryer and mutator, which read Swift. In a Swift project:

- Pass `Sources` as the path, or the folders of the app's own code. crapper and mutator skip `.build`, `.swiftpm`, `DerivedData`, folders whose name ends in `Tests` and files named `*Tests.swift`. dryer skips the test code but not `.build`, where SwiftPM checks out dependencies, so a run from the root compares their sources too.
- crapper counts `if`, `guard`, loops, each `catch`, `?:`, each `switch` case, `&&`, `||`, `??` and optional chaining (`a?.b`) as decisions. A chain of optionals raises a function's complexity even though it reads as one line.
- In an Xcode project, crapper runs `xcodebuild test` on the first shared scheme without a destination, which an iOS scheme needs. Run the tests yourself with a destination and pass `--use-existing-coverage`, as [measures](references/measures.md) shows.
- For a file inside a package, mutator runs `swift test`, whether or not the tree also holds an Xcode project. Outside a package it runs `xcodebuild test` on the scheme that `--xcode-scheme` names, by default the first shared one, and an iOS run also needs `--xcode-destination 'platform=iOS Simulator,name=<device>'`. With `xccov` coverage, pass `--no-coverage` to mutate every site, and expect survivors on lines no test runs.
- mutator does not mutate `?.` or `if case`, and leaves force unwraps alone.

## Pitfalls

- `swift-tools-version: 5.x` keeps a package in the Swift 5 language mode, and 6.0 or later switches to Swift 6, where data races are compile errors. A target can set its own mode with `.swiftLanguageMode(.v6)` in `swiftSettings`.
- From tools version 6.2, `.defaultIsolation(MainActor.self)` in a target's `swiftSettings` isolates its unannotated code to the main actor; `nil` keeps it nonisolated. It suits an app target and rarely a library. Swift 6.2 also adds `@concurrent` for functions that must run concurrently, off the caller's actor.
- Swift Testing runs tests in parallel and on arbitrary tasks, while XCTest runs synchronous tests one by one on the main actor. Shared state needs `@Suite(.serialized)`, and code bound to the main thread needs `@MainActor` on the test.
- With toolchains before 6.4, an `XCTAssert` inside a helper that a `@Test` function calls records nothing, and the test passes. From 6.4 the interoperability mode depends on the toolchain and the tools version; `SWIFT_TESTING_XCTEST_INTEROP_MODE` sets it.
- `swift test --enable-code-coverage` exports no coverage when a test fails, and crapper then scores the package at 0% coverage. Read its output before trusting a score.
- `--num-workers` works only with `--parallel` and only for XCTest; `--maximum-repetitions` and `--repeat-until` work only for Swift Testing.
- `Package.resolved` pins versions only for the top-level package. A library's copy is ignored by the projects that depend on it.

## Security

[Security in Swift](references/security.md) covers the Keychain, App Transport Security, `Package.resolved` and dependency review. The [security](../security/SKILL.md) skill judges what they turn up, and its [desktop, mobile and local IPC](../security/DESKTOP-MOBILE-AND-LOCAL-IPC.md) file lists the mobile boundaries to check, such as URL schemes, universal links and web views.

## UI

Build the [UI quality](../ui-quality/SKILL.md) criteria with SwiftUI, and check them as its [Apple section](../ui-quality/references/accessibility.md) describes.

- Keep decisions out of `body`: a view reads state from plain types or an `@Observable` model (iOS 17), which tests create without a view.
- `accessibilityIdentifier(_:)` names an element for UI tests and is not visible to the user. `accessibilityLabel(_:)` is what VoiceOver reads: give one to every control whose text or image does not say what it does.
- In a UI test, `try app.performAccessibilityAudit()` on the launched `XCUIApplication` (iOS 17) audits the current screen as Accessibility Inspector does, and fails the test on any issue. Audit every screen a QA script reaches, and still try VoiceOver.

## In the phase pipeline

- Implement: a failing `@Test` first, run with `swift test --filter '<Suite>'`, then the code in the package; views only render.
- Acceptance tests: one `@Test` per scenario in an `AcceptanceTests` suite, as [tests](references/tests.md) shows; scenarios that need the app's screens become UI tests.
- Clean: crapper and dryer on the files the branch changes, passed as paths. Decisions left in views or app delegates move into the package, where the tools and tests reach them.
- Structure: package targets and their `dependencies` in `Package.swift` set the allowed direction, and the compiler enforces them. No cycle or layer checker has been verified for this stack, so read the imports for the rest.
- Property tests: `PropertyTests` suites with PropertyBased, run with `swift test --filter PropertyTests`.
- Mutation hardening: `mutator` on each changed file, then crapper and dryer on the files the branch changes.
- Security hardening: [security in Swift](references/security.md).
- Verify: `swift test`, `xcodebuild test` on each destination the app ships to, the QA scripts as UI tests or Maestro flows with the accessibility audit, `swift format lint --strict` and `swiftlint`, then crapper and dryer on the files the branch changes. Say what could not run without a Mac.
- Review: the pitfalls above, for changes to Swift files and `Package.swift`.
