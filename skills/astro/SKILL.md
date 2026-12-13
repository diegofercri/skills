---
name: astro
description: Run tests, measures and checks in Astro projects with Vitest and the Container API, Playwright, astro check, ESLint, Prettier, crapper, dryer, mutator and jscpd, and avoid Astro's security and UI pitfalls. Use in a project that has an astro.config file; the testing, code-quality, architecture, security and ui-quality skills hold the general criteria.
---

# Astro

How to run each test, measure and check in an Astro project, and where the ecosystem bites. What a test should catch, how to read a measure and what counts as a defect come from [testing](../testing/SKILL.md), [code quality](../code-quality/SKILL.md), [architecture](../architecture/SKILL.md), [security](../security/SKILL.md) and [UI quality](../ui-quality/SKILL.md).

Checked on 2026-12-13 with Astro 7.5, Vitest 5.1, Playwright 1.66, ESLint 10 and TypeScript 6. Read the project's `package.json` and lockfile first; where a version differs, confirm a flag in that tool's documentation before relying on it.

## Logic lives in TypeScript modules

The measure tools read `.ts` and `.js` files, and most of them skip `.astro` files. Put decisions, calculations and validation in modules under `src/` with plain inputs and outputs. A component's frontmatter reads its props, calls those modules and chooses what to render. A client `<script>` imports the same modules and only wires events: Vitest never runs it, so only end-to-end tests reach its code. Islands of a UI framework follow the same rule.

| Tool | What it reads in a `.astro` file |
| --- | --- |
| Vitest coverage (v8) | Lines and branches of the frontmatter, without per-function entries |
| ESLint `complexity` | Functions, including those in `<script>`, but not top-level frontmatter code |
| jscpd | Frontmatter and template blocks |
| crapper, dryer, mutator, StrykerJS | Nothing |

## Commands

[Testing an Astro project](references/testing.md) has the configuration and examples behind these commands, and [tooling](references/tooling.md) the lint, format and type-check setup.

| Measure | Command | Notes |
| --- | --- | --- |
| Unit tests | `npx vitest run tests/unit` | Modules, and components through the Container API |
| Acceptance tests | `npx vitest run tests/acceptance`; browser scenarios with `npx playwright test` | One test per scenario, named after it |
| Property tests | `npx vitest run tests/properties` | fast-check through `@fast-check/vitest` |
| Coverage | `npx vitest run --coverage` | Needs `@vitest/coverage-v8`; files no test loads appear only when `coverage.include` lists them |
| CRAP | `crapper src` | `.ts` and `.js` functions only |
| Duplication | `dryer src`, then `npx jscpd src` | dryer compares functions; jscpd also compares templates |
| Mutation | `mutator <module>` | One module at a time; no tool mutates `.astro` files |
| End to end | `npm run build`, then `npx playwright test` | Against `astro preview`, in the foreground: see background mode below |
| Types | `npx astro check` | Exits 1 on errors; `tsc` ignores `.astro` files |
| Lint | `npx eslint .` | `eslint-plugin-astro` with `typescript-eslint` |
| Format | `npx prettier --check .` | `prettier-plugin-astro` |
| Dependencies | `npm audit --omit=dev` | Runtime dependencies; [security in Astro](references/security.md) says how to read them |

## Measures

[Metric tools](../code-quality/references/metric-tools.md) covers the setup, flags and snapshots of crapper, dryer and mutator. In an Astro project:

- Pass `src` as the path, so configuration files and `public/` stay out. The three tools skip `.astro` files and test files.
- crapper takes TypeScript coverage from `npm run coverage` when that script exists, reading an `lcov.info` under `coverage/`, so the script must write LCOV. Otherwise, in a Vitest project, it runs Vitest with LCOV for the files it measures and installs a missing `@vitest/coverage-v8` without touching `package.json`; without Vitest, it wraps `npm test` in c8.
- mutator runs `npm test` from the nearest `package.json`, so that script must run Vitest once, as `vitest run`, and nothing slower such as Playwright; `--test-command` replaces it. Its workers copy only the JavaScript and TypeScript modules that import the mutated module, so a `.astro` component keeps loading the original: a mutant that only a component test reaches survives. Give each module tests that import it directly.
- For functions in `.astro` files, ESLint's `complexity` rule is the closest signal. CRAP never falls below a function's complexity, so in the pipeline set the rule's `max` to the CRAP limit: a function above it fails whatever its coverage. Top-level frontmatter code has no function to score, one more reason to move its decisions into a module.
- jscpd reads `.astro` templates, where dryer cannot look. Treat its clones as candidates, as with dryer.

## Pitfalls

- The tools agree on Node.js 22 from 22.23.4, 24 from 24.16, or 26 from 26.3: Astro 7.5 needs 22.23.4 or later, and Vitest 5 and `eslint-plugin-astro` 3 leave out the odd-numbered lines. Read `engines` before blaming the code.
- When Astro 7 detects an AI coding agent on macOS or Linux, `astro dev` and `astro preview` start in [background mode](https://docs.astro.build/en/guides/build-with-ai/#background-mode): they log JSON and return at once. Stop every server you start with `npx astro dev stop` or `npx astro preview stop`; for Playwright, see [testing](references/testing.md#end-to-end-with-playwright).
- Vitest's default file pattern also matches Playwright's `*.spec.ts` files and fails on them; restrict Vitest to `tests/`.
- `astro check` refuses TypeScript 7 and asks for 6, `@astrojs/check` 0.9 accepts 5 or 6, and `typescript-eslint` 8.75 accepts versions below 6.1. Keep `typescript` on 6 while those ranges hold, although TypeScript 7 is out.
- `eslint-plugin-astro` 3 needs ESLint 10, which `eslint-plugin-jsx-a11y` 6.10 does not accept. The plugin's accessibility configs work with `eslint-plugin-jsx-a11y-x`.
- A `<script>` with any attribute other than `src`, or with `define:vars`, is inline: Astro does not bundle it, resolve its imports, process its TypeScript or deduplicate it. Pass server values to a script through `data-*` attributes.
- With `<ClientRouter />`, bundled scripts run once per full page load. Set up page behavior in a listener for `astro:page-load`, which fires after every navigation.
- Astro 7's compiler fails the build on unclosed tags and no longer repairs invalid nesting, such as a `div` inside a `p`, which the browser then renders differently. Close the tags and fix the nesting.
- `compressHTML` defaults to `'jsx'` in Astro 7, which drops the whitespace between inline elements written on separate lines. Write `{" "}` where a space must stay.
- The Container API is experimental: it may break even in a minor or patch release. Check [its reference](https://docs.astro.build/en/reference/container-reference/) after every Astro upgrade.

## Security

[Security in Astro](references/security.md) lists the sinks and settings to check: `set:html`, `PUBLIC_` variables and `astro:env`, Actions, the `security` options for on-demand pages and `npm audit`. The [security](../security/SKILL.md) skill judges what they turn up.

## UI

Build the [UI quality](../ui-quality/SKILL.md) criteria with Astro's pieces, and check them as [web UI](../ui-quality/references/web.md) describes.

- `<Image />` and `<Picture />` from `astro:assets` require `alt`, empty for a decorative image, and set the dimensions of images in `src/`, which keeps the layout from shifting. Images in `public/` are served as they are: give them `width` and `height` yourself.
- `<ClientRouter />` from `astro:transitions` announces each new page to screen readers, reading its `<title>` first, and turns its animations off under `prefers-reduced-motion`.
- The dev toolbar's Audit app flags common accessibility and performance issues while the dev server runs. It complements the web checks and does not replace them.

## In the phase pipeline

- Implement: a failing test in `tests/unit` first, run with `npx vitest run tests/unit`, then the code; decisions go into `.ts` modules and components only render.
- Acceptance tests: `tests/acceptance` through modules and the Container API, and `e2e/` with `test.step` for scenarios that need a browser.
- Clean: `npx vitest run --coverage`, then `crapper src`, `dryer src` and `npx jscpd src`. Decisions left in frontmatter or in a client `<script>` move into `.ts` modules, where the measures reach them.
- Structure: `no-restricted-imports` rules in the ESLint configuration enforce which folders may import which, in `.ts` files and `.astro` frontmatter alike. No cycle check has been verified for this stack, so read the imports for cycles.
- Property tests: `npx vitest run tests/properties`.
- Mutation hardening: `mutator` on each changed or new module, then crapper, dryer and jscpd on the files the branch changes, passed as paths.
- Security hardening: [security in Astro](references/security.md), with `npm audit --omit=dev`.
- Verify: `npm run build`, every Vitest folder, the QA scripts with `npx playwright test` and the [web UI](../ui-quality/references/web.md) checks, `npx eslint .`, `npx prettier --check .`, then crapper and dryer on the files the branch changes. Stop every server you started.
- Review: the pitfalls above, for changes to Astro files.
