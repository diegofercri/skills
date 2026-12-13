# Testing in Swift

Setup and examples behind the commands of the [Swift skill](../SKILL.md). What to test and how to name scenarios come from [testing](../../testing/SKILL.md) and [scenarios](../../testing/references/scenarios.md).

## Layout

| Kind | Where | Run alone with |
| --- | --- | --- |
| Unit | Suites in `Tests/<Target>Tests/`, named after what they test | `swift test`, which runs every kind |
| Acceptance | Suites named `<Feature>AcceptanceTests` | `swift test --filter AcceptanceTests` |
| Property | Suites named `<Subject>PropertyTests` | `swift test --filter PropertyTests` |
| Mutation | Suites named `<Subject>MutationTests` | `swift test --filter MutationTests` |
| UI and QA scripts | The app's UI testing target | `xcodebuild test -scheme <scheme> -destination '<destination>' -only-testing <UITestTarget>/<Suite>` |

`--filter` takes a regular expression over `<target>.<suite>/<test>`. A test target in `Package.swift`, with PropertyBased:

```swift
.testTarget(
    name: "CartTests",
    dependencies: [
        "Cart",
        .product(name: "PropertyBased", package: "swift-property-based"),
    ]
)
```

and `.package(url: "https://github.com/x-sheep/swift-property-based.git", from: "2.0.0")` among the package's dependencies.

## Swift Testing

- `import Testing`. A test is a function marked `@Test`, free or inside a type; a type that holds tests is a suite, marked `@Suite` when it needs a name or traits. Prefer a struct or an actor for a suite: the compiler then checks its concurrency safety better.
- `#expect(condition)` records a failure and goes on; `try #require(condition)` ends the test, and `try #require(optional)` unwraps a value. `#expect(throws: SomeError.self) { try f() }` checks an error.
- Setup goes in the suite's `init`; teardown needs a class or actor suite with a `deinit`.
- `@Test(arguments: [...])` runs one case per element and reports each on its own.
- Traits: `.serialized` for a suite with shared state, `.enabled(if:)` and `.disabled(if:)`, and `.tags(...)`.
- Asynchronous events go through `await confirmation { confirmed in ... }`, which records an issue unless `confirmed()` ran the expected number of times.
- `Issue.record("...")` fails a test unconditionally, and `withKnownIssue { ... }` marks a failure as known.

## Acceptance tests

One suite per feature, and one test per approved scenario, with the scenario's name as the display name. The Given, When and Then stay visible as setup, a single action and the expectation:

```swift
import Testing
@testable import Cart

@Suite struct CheckoutAcceptanceTests {
    @Test("Checkout 1: a gold customer on a weekend pays 90 percent")
    func goldCustomerOnAWeekend() {
        let pricing = Pricing(calendar: FixedCalendar(isWeekend: true))

        let total = pricing.totalCents([LineItem(sku: "A", unitCents: 5_000, quantity: 2)], tier: .gold)

        #expect(total == 9_000)
    }
}
```

## Property tests

PropertyBased runs properties inside Swift Testing, on every platform that Swift Testing supports, and shrinks a failing input to a smaller one. It needs Swift 6.2 or Xcode 26.

```swift
import Testing
import PropertyBased

@Suite struct CodecPropertyTests {
    @Test func decodingReversesEncoding() async {
        await propertyCheck(input: Gen.int(in: 0...1_000_000)) { cents in
            #expect(Codec.decode(Codec.encode(cents)) == cents)
        }
    }
}
```

- `propertyCheck(count: 500, input: ...)` sets the number of cases, and several generators give the closure several arguments.
- A failure prints the input, the shrunk input and a seed. `@Test(.fixedSeed("<seed>"))` replays it.

## UI tests and QA scripts

- A UI testing target drives the app through `XCUIApplication`: `let app = XCUIApplication()`, `app.launch()`, then queries such as `app.buttons["Add to cart"].tap()`.
- Find elements by the label a user perceives, so a missing label fails the script. Use `accessibilityIdentifier(_:)` only where no label is stable, such as text that changes with the data.
- `try app.performAccessibilityAudit()` audits the current screen (iOS 17) and fails the test on any issue: call it on every screen the script reaches.
- Run the target with `xcodebuild test`, naming a simulator in `-destination 'platform=iOS Simulator,name=<device>'`.
- Maestro flows, as the [KMP tests](../../kmp/references/tests.md#end-to-end-with-maestro) describe, also drive an iOS app on a simulator, but not on a physical iPhone.
