# Measures in Kotlin Multiplatform

Setup behind the measures of the [KMP skill](../SKILL.md). [Measures](../../code-quality/references/measures.md) and [properties and mutation](../../testing/references/properties-and-mutation.md) say how to read them. Checked with Kotlin 2.5.0 and Gradle 9.9.4 on a `jvm()` target.

## Coverage with Kover

Apply `org.jetbrains.kotlinx.kover` to the shared module. Each report task runs the JVM tests first.

- `./gradlew :shared:koverHtmlReport` writes `shared/build/reports/kover/html/index.html`, `koverXmlReport` writes `shared/build/reports/kover/report.xml` in JaCoCo's format, and `koverLog` prints the total.
- Kover measures JVM bytecode only: the `jvm()` target and Android host tests. iOS, Kotlin/Native, JS and Wasm code gets no figure.
- A `verify { rule { minBound(n) } }` block inside `kover { reports { } }` makes `koverVerify`, which `check` runs, fail below n percent. Add one only when the project has chosen a bound.

## CRAP from detekt and Kover

No CRAP tool reads Kotlin, so combine two signals for each function, as [measures](../../code-quality/references/measures.md) allows, and name both in the handoff.

1. Complexity. Keep a measurement configuration apart from the project's lint configuration, for example `config/detekt-crap.yml`:

   ```yaml
   complexity:
     CyclomaticComplexMethod:
       active: true
       threshold: 3
   ```

   Run the detekt command line, the `-all` jar of `io.gitlab.arturbosch.detekt:detekt-cli`, with only that file, so no other rule runs:

   ```sh
   java -jar detekt-cli-1.23.8-all.jar \
     --input shared/src/commonMain/kotlin,shared/src/jvmMain/kotlin \
     --config config/detekt-crap.yml --report txt:build/detekt-crap.txt
   ```

   Each line names a function and its complexity, such as `CyclomaticComplexMethod - 6/3 - [totalCents] at .../Pricing.kt:12:9`. detekt reports a function whose complexity reaches the threshold, and exits with status 2 when it reports anything. A function of complexity 2 or less cannot score above 10. detekt also counts calls to scope functions such as `let`, `apply` and `forEach`, unless the rule's `ignoreNestingFunctions` is on.

2. Coverage. In Kover's `report.xml`, a function is a `method` inside the `class` compiled from it: a member under its class, a top-level function under its file's class, such as `com/example/cart/PricingKt`, and a constructor as `<init>`. Methods carry no line numbers, and overloads share a name and differ in `desc`. Take the `LINE` counter: coverage is covered / (missed + covered). Instruction counts include bytecode the compiler adds: in the check, `totalCents` had all 6 lines and all 9 branches covered, but 70 of 77 instructions.

3. CRAP = CC² × (1 − coverage)³ + CC. A function that only iOS or native tests run has no coverage figure: report its complexity and say it is unmeasured.

## Duplication with PMD CPD

Use the `pmd` launcher of PMD 7's binary distribution:

```sh
pmd cpd --language kotlin --minimum-tokens 100 --dir shared/src
```

- 100 tokens is the value in PMD's own examples. Lower it to find shorter copies; the planted copy in the check measured 37 tokens.
- Exit status 4 means CPD found a copy and 5 that it hit a recoverable error, such as a file it could not read. `--no-fail-on-violation` reports with status 0, and `--format xml`, `csv` or `markdown` changes the report.
- For Kotlin, CPD compares tokens exactly. A copy whose locals were renamed is cut at the first renamed name: in the check, a nine-line copy came out as 5 lines.

## Mutation with PIT

gradle-pitest-plugin cannot be applied, because it needs Gradle's `java` plugin and the Kotlin Multiplatform plugin rejects it. PIT's command line works on the JVM compilation. This task, in the shared module's `build.gradle.kts`, ran with PIT 1.30.2 and Kotlin 2.5.0:

```kotlin
val pitest = configurations.create("pitest")
dependencies { pitest("org.pitest:pitest-command-line:1.30.2") }

tasks.register<JavaExec>("pitestJvm") {
    group = "verification"
    description = "Runs PIT mutation testing on the JVM target."
    val main = kotlin.jvm().compilations["main"]
    val test = kotlin.jvm().compilations["test"]
    dependsOn(test.compileTaskProvider, main.compileTaskProvider)
    val testClasspath = test.runtimeDependencyFiles!! + test.output.classesDirs + main.output.classesDirs
    classpath = pitest
    mainClass.set("org.pitest.mutationtest.commandline.MutationCoverageReport")
    argumentProviders.add(CommandLineArgumentProvider {
        listOf(
            "--reportDir", layout.buildDirectory.dir("reports/pitest").get().asFile.path,
            "--targetClasses", (project.findProperty("pitestTargets") as String?) ?: "com.example.*",
            "--targetTests", (project.findProperty("pitestTests") as String?) ?: "com.example.*",
            "--sourceDirs", listOf("src/commonMain/kotlin", "src/jvmMain/kotlin").joinToString(",") { file(it).path },
            "--classPath", testClasspath.joinToString(",") { it.path },
            "--mutableCodePaths", main.output.classesDirs.joinToString(",") { it.path },
            "--outputFormats", "HTML,XML",
            "--timestampedReports=false",
        )
    })
}
```

- Replace `com.example.*` with the module's root package. `-PpitestTargets='com.example.cart.Pricing*'` narrows the classes to mutate. Globs name JVM classes, not files: a file that declares three classes needs all three. `--targetTests` keeps every test available, because PIT otherwise runs only the tests whose names match the targets.
- Reports go to `shared/build/reports/pitest/`: `index.html`, and `mutations.xml` with each mutant's class, method, line and status.
- PIT mutates bytecode, so mutants also sit in code the compiler generates: property accessors such as `getSku`, lambdas such as `encode$lambda$0` and file classes such as `Platform_jvmKt`. Map each survivor to its Kotlin line before you judge it.
- PIT runs the JUnit 4 tests that `kotlin.test` used on the JVM in the check. Tests on the JUnit Platform also need `org.pitest:pitest-junit5-plugin` on the `pitest` configuration; that setup was not run.
- Each run covers its targets in full. Keep it to the classes of one changed file, and record each survivor's outcome in the handoff.
- PIT's output recommends the commercial Arcmutate Kotlin plugin, which was not evaluated.
