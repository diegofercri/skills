# Security in Swift

Where to look in a Swift app or package when applying the [security](../../security/SKILL.md) skill, which judges every finding. Back to the [Swift skill](../SKILL.md).

## Secrets on the device

- The Keychain is the place for small secrets such as passwords, tokens and keys. `SecItemAdd`, `SecItemCopyMatching`, `SecItemUpdate` and `SecItemDelete` manage its items.
- `UserDefaults`, property lists and files in the app bundle are not secret storage.

## App Transport Security

- `NSAllowsArbitraryLoads` set to `YES` under `NSAppTransportSecurity` in `Info.plist` turns App Transport Security off for every domain that `NSExceptionDomains` does not list, and App Store review asks for a justification. Prefer an exception for the one domain that needs it, and treat a new `NSAllowsArbitraryLoads` as a finding to justify.
- From iOS 10, `NSAllowsArbitraryLoads` is ignored when `NSAllowsArbitraryLoadsForMedia`, `NSAllowsArbitraryLoadsInWebContent` or `NSAllowsLocalNetworking` is present.

## Dependencies

- Commit `Package.resolved` in an app, so every build resolves the same versions; `swift package resolve --force-resolved-versions` uses exactly those. A library's `Package.resolved` binds nothing for the projects that use it.
- `swift package show-dependencies --format json` lists the dependency tree. No vulnerability scanner that reads `Package.resolved` has been verified for this collection, and OSV-Scanner's list of lockfiles has no Swift entry. Review each dependency's published advisories, and say in the handoff that no scanner ran. The security skill's [supply chain and release](../../security/SUPPLY-CHAIN-AND-RELEASE.md) file covers what to check beyond known advisories.

## Boundaries

URL schemes, universal links, web views and the pasteboard are boundaries: see [desktop, mobile and local IPC](../../security/DESKTOP-MOBILE-AND-LOCAL-IPC.md).
