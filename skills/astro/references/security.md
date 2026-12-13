# Security in Astro

Where to look in an Astro project when applying the [security](../../security/SKILL.md) skill, which judges every finding. Back to the [Astro skill](../SKILL.md).

## Output

- `set:html` inserts HTML without escaping it. Give it only trusted or sanitized markup. Text goes through `{expression}`, which Astro escapes.

## Environment variables

- `import.meta.env` exposes variables with the `PUBLIC_` prefix to client code.
- Declare the other variables in `env.schema` with `envField` from `astro/config`, with `context: 'server'` and `access: 'secret'`, and import them from `astro:env/server`: they stay out of the client bundle. A `client` variable cannot be `secret`.
- `env.validateSecrets: true` checks the secret variables when the server starts.

## Actions

- Actions are public endpoints under `/_actions/`: anyone can call them, not only the pages that use them.
- Validate `input` with a Zod schema from `astro/zod`, and check authorization inside each handler, throwing an `ActionError` with the code `UNAUTHORIZED`.
- `security.actionBodySizeLimit` caps the size of a request body, 1 MB by default. Raise it only for the Actions that need it, such as uploads.

## On-demand pages

- `security.checkOrigin`, on by default, answers unsafe cross-origin requests to on-demand pages with 403 and does not render the page.
- `security.allowedDomains` lists the hosts that `X-Forwarded-Host` may name. Without it, Astro ignores that header. Keep the patterns to your own domains.
- `security.csp`, off by default, adds a Content Security Policy with hashes of the scripts and styles Astro bundles. It is not active in `astro dev`: test it with `npm run build` and `astro preview`.

## Dependencies

- `npm audit --omit=dev` limits the report to runtime dependencies, and `--audit-level` sets the lowest severity that fails the command.
- Judge each advisory by where the package runs: build-time code of a static site never meets a visitor's input.
