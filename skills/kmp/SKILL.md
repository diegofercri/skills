---
name: kmp
description: Run tests, measures and checks in Kotlin Multiplatform projects with Gradle, kotlin.test, Kover, detekt, PMD CPD, PIT, kotest-property, ktlint, Compose UI tests and Maestro, and avoid the pitfalls of shared and platform source sets. Use in a project whose build.gradle.kts applies the Kotlin Multiplatform plugin; the testing, code-quality, architecture, security and ui-quality skills hold the general criteria.
---

# Kotlin Multiplatform

How to run each test, measure and check in a Kotlin Multiplatform (KMP) project, and where the ecosystem bites. What a test should catch, how to read a measure and what counts as a defect come from [testing](../testing/SKILL.md), [code quality](../code-quality/SKILL.md), [architecture](../architecture/SKILL.md), [security](../security/SKILL.md) and [UI quality](../ui-quality/SKILL.md). The iOS app around a shared module is Swift, which the [Swift skill](../swift/SKILL.md) covers.

Checked on 2026-12-13 on Linux with Gradle 9.9.4, Kotlin 2.5.0 and a `jvm()` target, Kover 0.9.11, detekt 1.23.8, PIT 1.30.2, PMD 7.30.0, ktlint 1.8.0, kotest 6.2.7 and kotlinx-coroutines-test 1.11.0. Android, iOS and Kotlin/Native targets were not built. Read `gradle/libs.versions.toml` and the module's `build.gradle.kts` first; where a version differs, confirm a task or flag in that tool's documentation before relying on it.

The examples call the shared module `shared`. `./gradlew :shared:tasks --group verification` lists the test, coverage and check tasks it really has, which depend on its targets and plugins.

## Logic lives in commonMain

`commonMain` holds what every target shares, and platform source sets such as `androidMain`, `iosMain` and `jvmMain` hold what one platform needs. Put decisions, calculations and validation in `commonMain` behind plain inputs and outputs, and reach the platform through interfaces that each platform implements. Tests in `commonTest` then check every target's build of that logic, the JVM runs them in seconds, and the measures reach them.

| Tool | What it reads |
| --- | --- |
| Kover | Code that JVM tests run: the `jvm()` target and Android host tests. Not code that only iOS, Kotlin/Native, JS or Wasm tests reach |
| detekt | The Kotlin sources of every source set, once the plain `detekt` task is pointed at them: see Pitfalls |
| PIT | JVM bytecode of `commonMain` and `jvmMain`, exercised by the JVM tests |
| PMD CPD | Every `.kt` file under the folders you pass |
| crapper, dryer, mutator | Nothing: they do not read Kotlin |

A module without a `jvm()` target gives PIT nothing to run and Kover only its Android host tests. Adding a `jvm()` target for tests and measures changes the build, so it is the user's decision.

## Commands

[Testing a KMP project](references/tests.md) has the setup and examples behind these commands, and [measures](references/measures.md) the coverage, complexity, duplication and mutation setup.

| Measure | Command | Notes |
| --- | --- | --- |
| Unit tests | `./gradlew :shared:jvmTest` | The fast loop; `--tests '<class or pattern>'` narrows it |
| All targets | `./gradlew :shared:allTests` | Every target this machine can run; reports under `shared/build/reports/tests/` |
| iOS tests | `./gradlew :shared:iosSimulatorArm64Test` | macOS with Xcode only |
| Android device tests | `./gradlew :shared:connectedAndroidTest` | An emulator or a device; the task depends on how the module sets up Android tests |
| Acceptance tests | `./gradlew :shared:jvmTest --tests '*AcceptanceTest'` | `kotlin.test` in `commonTest`, one test per scenario |
| Property tests | `./gradlew :shared:jvmTest --tests '*PropertyTest'` | kotest-property, which runs on every target |
| Coverage | `./gradlew :shared:koverHtmlReport` or `koverXmlReport` | JVM code only |
| CRAP | detekt's complexity with Kover's coverage, per function | No CRAP tool reads Kotlin |
| Duplication | `pmd cpd --language kotlin --minimum-tokens 100 --dir shared/src` | Exit status 4 when it finds a copy |
| Mutation | `./gradlew :shared:pitestJvm -PpitestTargets='<class glob>'` | PIT through its command line, on the JVM target |
| End to end | Compose UI tests, or `maestro test <flows>` against the built app | See [tests](references/tests.md) |
| Lint | `./gradlew :shared:detekt`; `./gradlew lint` in the Android app module | Android Lint also checks the manifest and resources |
| Format | `ktlint "shared/src/**/*.kt"`, and `ktlint --format` to fix | Exit status 1 on violations |
| Dependencies | `./gradlew :shared:dependencies --write-locks`, then OSV-Scanner on the lockfiles | See [security in KMP](references/security.md) |

## Measures

[Measures](references/measures.md) has the configuration. [Metric tools](../code-quality/references/metric-tools.md) does not apply to Kotlin. In a KMP project:

- Coverage comes from Kover after the JVM tests. A function that only iOS or native tests reach is unmeasured, not uncovered: say so in the handoff.
- CRAP: detekt's `CyclomaticComplexMethod` with its threshold at 3 lists every function that can score above 10, since a function of complexity 2 scores at most 6. Take each one's line coverage from Kover's XML report, compute CC² × (1 − coverage)³ + CC, and name both signals in the handoff.
- Duplication: CPD compares Kotlin tokens exactly, names included, so a reported copy can be the start of a longer one with renamed variables. Read the whole functions it points at.
- Mutation: PIT mutates the JVM classes that `pitestTargets` names and keeps no free history between runs, so every run covers its targets in full. Name the classes of one changed file at a time.

## Pitfalls

- In a multiplatform module the plain `detekt` task, the one `check` runs, looks only in `src/main/kotlin` and the other JVM defaults, so it finds no sources and passes. Point it at them with `detekt { source.setFrom("src") }`, or run the source-set tasks, such as `detektMetadataMain` (`detektMetadataCommonMain` with several targets) and `detektJvmMain`.
- detekt 2.0, still in alpha, moves to the plugin id `dev.detekt`. These notes are for 1.23.
- gradle-pitest-plugin needs Gradle's `java` plugin, which the Kotlin Multiplatform plugin rejects ("'java' Plugin Incompatible"). Run PIT's command line from a `JavaExec` task, as [measures](references/measures.md) shows.
- PIT's history files, which made runs incremental, now need the commercial Arcmutate history plugin: without it, `--historyInputLocation` stops with "no history plugin has been installed".
- CPD defaults to Java: pass `--language kotlin`. Its `--ignore-identifiers` and `--ignore-literals` work only for Java and C++.
- Test names with spaces in backticks run on Android only from API level 30. Name `commonTest` functions in camelCase or with underscores.
- Expected and actual classes are in Beta, and the compiler warns about them unless `-Xexpect-actual-classes` is set. Where an interface would do, use one: each platform implements it, and tests pass a fake.
- A file with top-level declarations in a platform source set takes the source set as a suffix, such as `Platform.jvm.kt`, and its JVM class is then `Platform_jvmKt`. PIT and Kover name classes that way.
- In common code, return `runTest` straight from the test function, as in `fun refreshes() = runTest { ... }`: on JS it creates a promise that the runner has to receive.
- Kotlin/Native downloads its compiler dependencies from JetBrains on the first native build, so a sandbox without that access cannot build iOS or native targets. Say which targets ran.

## Security

[Security in KMP](references/security.md) covers dependency locking and verification, OSV-Scanner, Android Lint, the network security configuration and key storage on each platform. The [security](../security/SKILL.md) skill judges what they turn up, and its [desktop, mobile and local IPC](../security/DESKTOP-MOBILE-AND-LOCAL-IPC.md) file lists the mobile boundaries to check.

## UI

Build the [UI quality](../ui-quality/SKILL.md) criteria with Compose, and check them as its [Android and Apple sections](../ui-quality/references/accessibility.md) describe.

- Compose Multiplatform UI tests run from `commonTest` with `runComposeUiTest`, which is experimental: see [tests](references/tests.md).
- Give every image and icon that carries meaning a `contentDescription`, and `null` to decorative ones.
- In Android instrumented tests, `enableAccessibilityChecks()` on the Compose test rule (Compose 1.8, artifact `androidx.compose.ui:ui-test-junit4-accessibility`) runs the Accessibility Test Framework's checks on every action, and `tryPerformAccessibilityChecks()` on a node runs them on demand.

## In the phase pipeline

- Implement: a failing `kotlin.test` test in `commonTest`, run with `./gradlew :shared:jvmTest --tests '<TestClass>'`, then the code in `commonMain`; platform code stays behind interfaces.
- Acceptance tests: `*AcceptanceTest` classes in `commonTest`, one test per scenario, as [tests](references/tests.md) shows; `allTests` runs them on every target the machine has.
- Clean: `koverXmlReport`, then detekt's complexity with Kover's coverage for CRAP, then CPD, on the files the branch changes. Decisions left in platform source sets move into `commonMain`, where the tests and measures reach them.
- Structure: module dependencies live in each module's `build.gradle.kts`, and `commonMain` compiles against common libraries only. No package-level dependency check has been verified for this stack, so read the imports for direction and cycles.
- Property tests: `*PropertyTest` classes with kotest-property, run with `--tests '*PropertyTest'`.
- Mutation hardening: `pitestJvm` with `pitestTargets` naming the classes of each changed file, then CRAP and CPD on the files the branch changes.
- Security hardening: [security in KMP](references/security.md).
- Verify: `allTests`, the iOS tests on a Mac, the Android device tests, the QA scripts as Maestro flows or Compose UI tests, detekt, ktlint and Android Lint, then CRAP and CPD on the files the branch changes. List the targets that could not run.
- Review: the pitfalls above, for changes to Kotlin and Gradle files.
