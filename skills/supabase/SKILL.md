---
name: supabase
description: Supabase CLI workflow for each development phase, covering migrations, Row Level Security, pgTAP tests, linting, advisors, generated types, API keys and Edge Function tests. Use when the project has supabase/config.toml; general testing and security criteria live in their own skills.
---

# Supabase

This skill covers the Supabase CLI and Postgres as Supabase exposes it. Check `supabase --version` before you rely on a flag: CLI v3 replaced `--local`, `--linked` and `--db-url` with `--remote`, and v4 removes the old flags. Commands act on the local stack unless they get `--remote`.

Work on the local stack only. `--remote`, `supabase db push`, `supabase config push` and function deploys change a shared project; running them is the user's decision.

## Commands

| Need | Command |
|---|---|
| Local stack, in Docker | `supabase start`, `supabase status` for URLs and keys, `supabase stop` |
| New migration | `supabase migration new <name>` writes `supabase/migrations/<timestamp>_<name>.sql` |
| Migration from local schema changes | `supabase db diff -f <name>` |
| Rebuild the local database | `supabase db reset` reapplies every migration, then `supabase/seed.sql`; `--no-seed` skips the seed |
| Database tests | `supabase test db` runs the pgTAP files under `supabase/tests/` with pg_prove in a container; `supabase test new <name>` creates one |
| Function lint | `supabase db lint --fail-on error` checks PL/pgSQL functions with plpgsql_check |
| Advisors | `supabase issues --type security --fail-on warning` |
| Client types | `supabase gen types --lang typescript`, or `go`, `python`, `swift` or `dart`, from the local database |
| Edge Function tests | `deno test --allow-env supabase/functions/tests/` |

`supabase gen types` has no Kotlin output: a Kotlin Multiplatform client writes its models by hand and tests them against the local stack.

## Schema and migrations

- Every schema change is a migration file. The local database is disposable: rebuild it with `supabase db reset` instead of editing it by hand.
- `supabase db push` records applied migrations in `supabase_migrations.schema_migrations` and skips them later, so editing a migration that already ran on a shared database changes nothing there. Write a new migration.
- Development data goes in `supabase/seed.sql`, or the files listed in `[db.seed] sql_paths` of `config.toml`. A data change for real environments is a migration of its own.
- If the project declares its schema in `supabase/schemas/`, generate migrations with the command its CLI version documents. Data statements never go in those files.

## Keys

- Clients, such as web pages and mobile apps, use the publishable key (`sb_publishable_...`, or the legacy `anon` key).
- The secret key (`sb_secret_...`, or the legacy `service_role` key) bypasses every Row Level Security policy. It belongs only in servers, such as a Go backend or an Edge Function, and never in a client bundle, an app, a URL or a log.
- Supabase deprecates the legacy `anon` and `service_role` keys in early 2027.

## In the phase pipeline

- Specify: write data access as scenarios per role, for example "Given a signed-in user who owns one todo, When they list todos, Then they see only that one". Each becomes a pgTAP test.
- Implement: the migration, its policies and their failing pgTAP test first, as [Row Level Security](references/rls.md) shows. Then `supabase db reset` and `supabase test db`.
- Acceptance tests: one pgTAP test per data scenario. Scenarios seen from an app run through that stack's client against the local stack with the publishable key.
- Clean and Structure: helper functions live in a schema the API does not expose. Run `supabase db lint`.
- Security hardening: the checks in [Row Level Security](references/rls.md), then `supabase issues --type security`.
- Verify: `supabase db reset`, `supabase test db`, `supabase db lint --fail-on error`, and the client types regenerated with no difference from the committed file.
- Review: each new table has RLS on, one policy for each operation and role, indexes on policy columns and tests for every role; no secret key reaches a client.
