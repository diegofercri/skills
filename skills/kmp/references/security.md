# Security in Kotlin Multiplatform

Where to look in a KMP project when applying the [security](../../security/SKILL.md) skill, which judges every finding. Back to the [KMP skill](../SKILL.md). The iOS app's own settings, such as App Transport Security and the Keychain, are in [security in Swift](../../swift/references/security.md).

## Dependencies

- Lock versions: `dependencyLocking { lockAllConfigurations() }` in the module's `build.gradle.kts`, then `./gradlew :shared:dependencies --write-locks`, writes `shared/gradle.lockfile`. Commit it. The lock holds versions in place: a lower version declared in the version catalog still resolved to the locked one in the check, and Gradle's documentation says a higher one fails resolution. Rerun `--write-locks` after every dependency change, and review the lockfile's diff.
- Verify artifacts: `./gradlew --write-verification-metadata sha256 help` resolves every resolvable configuration and writes `gradle/verification-metadata.xml` with a checksum for each artifact. A checksum that later differs fails the build. Writing the file trusts whatever the repositories serve at that moment, and dependencies resolved only while a task runs can be missing from it, so commit it, rerun it when dependencies change, and review the diff like code.
- `osv-scanner scan source -r .` checks `gradle.lockfile`, `buildscript-gradle.lockfile` and `gradle/verification-metadata.xml` against the OSV database. Judge each advisory by where the library runs: a test or build dependency never ships in the app.

## Android

- Android Lint runs with `./gradlew lint` in the Android app module and checks the manifest and resources as well as code. `abortOnError`, on by default, stops the build on errors. A baseline, `lint { baseline = file("lint-baseline.xml") }`, hides existing issues: a new entry in it is a finding to justify.
- Cleartext HTTP is off by default for apps that target API level 28 or higher. The network security configuration, `android:networkSecurityConfig="@xml/network_security_config"` in the manifest, can turn it back on: `cleartextTrafficPermitted="true"` needs a reason, limited to the domains that need it. Its `debug-overrides` apply only when the app is debuggable.
- Keys live in the Android Keystore system (`KeyStore.getInstance("AndroidKeyStore")`), where their material cannot be exported.
- Exported components, deep links and web views are boundaries: see [desktop, mobile and local IPC](../../security/DESKTOP-MOBILE-AND-LOCAL-IPC.md).

## Shared code

- Secrets and tokens reach `commonMain` through an interface whose implementations use the platform store: the Android Keystore system on Android and the Keychain on iOS. No secret goes into common constants, resources or the build configuration, which ship in every app.
- Validate input from the network, deep links and files in `commonMain`, so one test in `commonTest` covers every platform.
