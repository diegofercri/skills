# Testing a Kotlin Multiplatform project

Setup and examples behind the commands of the [KMP skill](../SKILL.md). What to test and how to name scenarios come from [testing](../../testing/SKILL.md) and [scenarios](../../testing/references/scenarios.md).

## Layout

Tests of shared code live in `commonTest` and run on every target, so one test checks the JVM, Android and iOS builds of the same logic. Platform test source sets, such as `jvmTest` or `iosTest`, test `actual` code only.

| Kind | Classes in `commonTest` | Run alone with |
| --- | --- | --- |
| Unit | `*Test` | `./gradlew :shared:jvmTest`, which runs every kind |
| Acceptance | `*AcceptanceTest` | `./gradlew :shared:jvmTest --tests '*AcceptanceTest'` |
| Property | `*PropertyTest` | `./gradlew :shared:jvmTest --tests '*PropertyTest'` |
| Mutation | `*MutationTest` | `./gradlew :shared:jvmTest --tests '*MutationTest'` |

`./gradlew :shared:allTests` runs them on every target the machine supports, with an HTML report per test task under `shared/build/reports/tests/`. Android's reports are not merged into `allTests/index.html`.

The test dependencies, with `org.jetbrains.kotlin:kotlin-test`, `org.jetbrains.kotlinx:kotlinx-coroutines-test` and `io.kotest:kotest-property` behind the version-catalog aliases:

```kotlin
kotlin {
    sourceSets {
        commonTest.dependencies {
            implementation(libs.kotlin.test)
            implementation(libs.kotlinx.coroutines.test)
            implementation(libs.kotest.property)
        }
    }
}
```

On the JVM, the Kotlin plugin resolved `kotlin-test` to its JUnit 4 flavor in the check.

## Unit tests

- `kotlin.test` provides `@Test`, `@BeforeTest`, `@AfterTest`, `@Ignore` and assertions such as `assertEquals`, `assertContentEquals` and `assertFailsWith`, which each platform maps to its own runner.
- Code under test reaches the platform, the clock or the network through an interface, often a `fun interface`, so a test passes a lambda: with `fun interface Calendar { fun isWeekend(): Boolean }`, `Pricing { true }` prices every day as a weekend.
- Suspending code runs inside `runTest` from kotlinx-coroutines-test, which skips `delay` with virtual time and fails a test body that runs longer than 60 seconds.

## Acceptance tests

One class per feature, and one test per approved scenario, named after it with underscores. The Given, When and Then stay visible as setup, a single action and the assertion:

```kotlin
class CheckoutAcceptanceTest {
    @Test
    fun checkout_1_gold_customer_on_a_weekend_pays_90_percent() {
        val pricing = Pricing { true }

        val total = pricing.totalCents(listOf(LineItem("A", 5_000, 2)), Tier.GOLD)

        assertEquals(9_000, total)
    }
}
```

## Property tests

kotest-property works with `kotlin.test`, without the Kotest framework, and on every target. `checkAll` is a suspending function, so it runs inside `runTest`:

```kotlin
class CodecPropertyTest {
    private val items = Arb.bind(
        Arb.string(1..8, Codepoint.alphanumeric()),
        Arb.long(0L..1_000_000L),
        Arb.int(1..99),
    ) { sku, cents, quantity -> LineItem(sku, cents, quantity) }

    @Test
    fun decodeReversesEncode() = runTest {
        checkAll(Arb.list(items, 0..20)) { cart ->
            assertEquals(cart, Codec.decode(Codec.encode(cart)))
        }
    }
}
```

- A failing property prints the seed it used. `checkAll(PropTestConfig(seed = <seed>), arb) { ... }` replays it; that overload compiles with an opt-in warning for `@ExperimentalKotest`.
- kotest also saves the seed of a failing run under `~/.kotest/seeds/` and reuses it until the test passes; `PropertyTesting.writeFailedSeed = false` turns that off. Other machines never see that file, so a seed that matters goes into the test.

## UI tests with Compose Multiplatform

Compose's UI test API runs from `commonTest` on each target. Add `implementation("org.jetbrains.compose.ui:ui-test:<version>")` to `commonTest`, and `compose.desktop.currentOs` to `jvmTest` for the desktop target.

```kotlin
@OptIn(ExperimentalTestApi::class)
@Test
fun addingAnItemUpdatesTheCount() = runComposeUiTest {
    setContent { CartScreen() }

    onNodeWithTag("add").performClick()

    onNodeWithTag("count").assertTextEquals("1 item")
}
```

- `runComposeUiTest` comes from `androidx.compose.ui.test.v2` in Compose Multiplatform 1.13, and `ExperimentalTestApi` from `androidx.compose.ui.test`. The API is experimental.
- `Modifier.testTag("add")` marks a node for `onNodeWithTag`. Prefer finders by text or content description where the user reads them, so a missing label fails the test.
- Run it per target: `./gradlew :shared:jvmTest`, `:shared:iosSimulatorArm64Test`, `:shared:wasmJsTest`, and on Android `:shared:connectedAndroidTest`, which needs `androidx.compose.ui:ui-test-junit4-android` and `ui-test-manifest` in the Android app module.

## End to end with Maestro

Maestro drives the built Android or iOS app through its interface, from YAML flows, which suits QA scripts. It needs Java 17 or later; its documentation gives the install command. Flows run on emulators, simulators and physical Android devices, not on physical iOS devices.

```yaml
appId: com.example.cart
---
- launchApp
- tapOn: "Add to cart"
- assertVisible: "1 item"
```

- `maestro test <flow or folder>` runs flows. `--format JUNIT` with `--output <file>` writes a report, `--include-tags` and `--exclude-tags` pick flows, `-e KEY=value` passes a variable and `--device` picks the device.
- Select elements by the text or accessibility label a user perceives, as QA scripts require.
