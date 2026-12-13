# Testing an Astro project

Configuration and examples behind the commands of the [Astro skill](../SKILL.md). What to test and how to name scenarios come from [testing](../../testing/SKILL.md) and [scenarios](../../testing/references/scenarios.md).

## Layout

| Folder | Runner | Holds |
| --- | --- | --- |
| `tests/unit` | Vitest | Modules, and components rendered through the Container API |
| `tests/acceptance` | Vitest | Scenarios observable in a module's result or in rendered HTML |
| `tests/properties` | Vitest | Property tests |
| `tests/mutation` | Vitest | Tests written to kill mutants |
| `e2e` | Playwright | Scenarios that need a browser, and the QA scripts |

Run one folder with `npx vitest run tests/<folder>`. Scripts in `package.json`:

```json
{
  "build": "astro check && astro build",
  "preview": "astro preview",
  "test": "vitest run",
  "test:e2e": "playwright test"
}
```

## Vitest

`vitest.config.ts` loads the project's Astro configuration through `getViteConfig`. Its optional second argument overrides Astro settings for the tests, such as `site`.

```ts
/// <reference types="vitest/config" />
import { getViteConfig } from 'astro/config';

export default getViteConfig({
  test: {
    include: ['tests/**/*.test.ts'],
    coverage: {
      provider: 'v8',
      include: ['src/**/*.{ts,astro}'],
    },
  },
});
```

- `include` keeps Vitest away from `e2e/`. Its default pattern matches Playwright's `*.spec.ts` files, which then fail with "Playwright Test did not expect test() to be called here".
- Coverage needs `@vitest/coverage-v8` at the same version as `vitest`. Its default reporters do not write LCOV: add `'lcov'` to `coverage.reporter` when a `coverage` script feeds crapper.

## Components through the Container API

The Container API renders an Astro component to a string inside Vitest.

```ts
import { experimental_AstroContainer as AstroContainer } from 'astro/container';
import { expect, test } from 'vitest';
import PriceTag from '../../src/components/PriceTag.astro';

test('Price tag 1: a hundred units show the bulk price', async () => {
  const container = await AstroContainer.create();

  const html = await container.renderToString(PriceTag, {
    props: { unitCents: 1000, quantity: 100 },
  });

  expect(html).toContain('Bulk price');
});
```

- Render options: `props`; `slots`, with `default` or named slots; `request`, for `Astro.url` and `Astro.request`; `params`, for dynamic routes; `locals`; and `partial: false`, to render a full page instead of a fragment.
- `renderToResponse` returns a `Response`, for status codes and headers. `renderComponent`, added in Astro 7.3.5, renders a component imported with the `?container` query together with its inline styles and scripts.
- Components of a UI framework need its renderer: `getContainerRenderer` from `@astrojs/<framework>/container-renderer`, and `loadRenderers` from `astro:container`.
- Assert what a person perceives, such as text, labels and attributes, rather than incidental markup.

## Acceptance tests

One test per approved scenario, named after it, such as `Price calculator 1: ten units get the volume price`.

- A scenario observable in a module's result or in rendered HTML goes to `tests/acceptance`: arrange the Given, perform the When once, assert the Then.
- A scenario that needs a browser, such as typing, a client script or navigation, goes to `e2e/`, with each part in a `test.step`, which the report shows:

```ts
import { expect, test } from '@playwright/test';

test('Price calculator 1: ten units get the volume price', async ({ page }) => {
  await test.step('Given the price calculator', async () => {
    await page.goto('/');
  });
  await test.step('When the visitor enters 10 units', async () => {
    await page.getByLabel('Quantity').fill('10');
  });
  await test.step('Then the total shows the volume price', async () => {
    await expect(page.getByRole('status')).toHaveText('€90.00');
  });
});
```

## Property tests

`@fast-check/vitest` runs fast-check properties as Vitest tests. `test.prop` takes the arbitraries and a predicate that returns a boolean or throws; `{ seed }` as its second argument replays a failing run.

```ts
import { fc, test } from '@fast-check/vitest';
import { totalCents } from '../../src/lib/price';

test.prop([fc.integer({ min: 0, max: 1_000_000 }), fc.integer({ min: 1, max: 1_000 })])(
  'a total never exceeds the gross amount',
  (unitCents, quantity) => totalCents(unitCents, quantity) <= unitCents * quantity,
);
```

## End to end with Playwright

Install it with `npm init playwright@latest`; on a machine without its browsers, run `npx playwright install --with-deps chromium`. Test the production build, which `astro preview` serves from `dist/` on port 4321: `npm run build`, then `npx playwright test`.

```ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  use: { baseURL: 'http://localhost:4321/' },
  webServer: {
    command: 'npm run preview',
    url: 'http://localhost:4321/',
    reuseExistingServer: !process.env.CI,
    env: { ASTRO_PREVIEW_BACKGROUND: '0' },
  },
});
```

`env` keeps the preview server in the foreground. When Astro 7 detects an AI coding agent on macOS or Linux, `astro preview` and `astro dev` otherwise start a background server and return at once, and Playwright stops with "Process from config.webServer exited early". `ASTRO_DEV_BACKGROUND=0` does the same for the dev server. A background server records itself in `.astro/preview.json` or `.astro/dev.json` and keeps another from starting; `status`, `logs` and `stop` after `npx astro preview` or `npx astro dev` manage it.

QA scripts follow the procedures in `spec/` and reach the product only as its users do. Locate elements by role and label, so a missing name fails the script, and add the checks in [web UI](../../ui-quality/references/web.md).
