# Lint, format and type checks

Setup behind the lint, format and type rows of the [Astro skill](../SKILL.md). Install only what the project lacks, at versions that accept each other: read the `peerDependencies` of each package before upgrading one.

## Types

`npx astro check` runs `astro sync`, then reports type errors in `.astro` and `.ts` files and exits 1 when there are any. It needs `@astrojs/check` and `typescript` as development dependencies. With TypeScript 7 installed, Astro 7.5 stops and asks for TypeScript 6, and `@astrojs/check` 0.9 accepts only 5 or 6. `--noSync` skips the sync, `--watch` keeps it running, and `--minimumFailingSeverity` (`error` by default) sets what fails the run. Configuration files are checked too, so a `playwright.config.ts` that reads `process.env` needs `@types/node`.

## ESLint

ESLint 10 with `eslint-plugin-astro` 3, `typescript-eslint` and, for the accessibility rules, `eslint-plugin-jsx-a11y-x`. The plugin ships only as ES modules: use `eslint.config.mjs`, or `eslint.config.js` when `package.json` sets `"type": "module"`.

```js
import eslintPluginAstro from 'eslint-plugin-astro';
import tseslint from 'typescript-eslint';

export default [
  { ignores: ['dist/', '.astro/', 'coverage/', 'test-results/', 'playwright-report/'] },
  ...tseslint.configs.recommended,
  ...eslintPluginAstro.configs.recommended,
  ...eslintPluginAstro.configs['jsx-a11y-recommended'],
  { rules: { complexity: ['error', { max: 10 }] } },
];
```

- `jsx-a11y-recommended` reports in `.astro` templates, for example an `img` without `alt` or a `div` with a click handler and no keyboard handler. `jsx-a11y-strict` is the stricter set.
- `complexity` reports each function above `max` with its value, in `.ts` files and in the functions of `.astro` files. Its default is 20. The example uses 10, the CRAP limit of the phase pipeline's common law; outside the pipeline the project chooses.

## Dependency rules

The core rule `no-restricted-imports` with `patterns` enforces which folders may import which. It applies to `.astro` frontmatter as well as to `.ts` files. Each group is an allow-list turned around: it names what a folder must not import.

```js
{
  files: ['src/lib/**/*.ts'],
  rules: {
    'no-restricted-imports': ['error', {
      patterns: [{ group: ['astro:*', '**/*.astro'], message: 'Modules in src/lib stay free of components and Astro runtime modules.' }],
    }],
  },
},
```

## Prettier

`prettier-plugin-astro` formats `.astro` files. In `.prettierrc`:

```json
{
  "plugins": ["prettier-plugin-astro"],
  "overrides": [{ "files": "*.astro", "options": { "parser": "astro" } }]
}
```

`npx prettier --check .` lists the files that differ without changing them; `--write` formats them.
