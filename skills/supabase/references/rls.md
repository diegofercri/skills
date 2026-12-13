# Row Level Security

## Rules

- Turn RLS on for every table in a schema the API exposes, such as `public`: `alter table public.todos enable row level security;`. Without it, any role with a grant reads and writes the table. With RLS on and no policy, the API returns no rows. Policies do not remove grants, so revoke the default `anon` and `authenticated` grants on projects that still have them.
- Write one policy for each operation. `select` and `delete` take `using`, `insert` takes `with check`, and `update` takes both and also needs a `select` policy: without one it changes no rows.
- Name the role with `to authenticated` or `to anon`. A policy without `to` applies to `public`, which includes `anon`.
- Compare against `(select auth.uid())`, which Postgres evaluates once per statement, whenever the value does not depend on the row. `auth.uid()` is null for anonymous requests, so never add `or auth.uid() is null`.
- Index every column a policy filters on, as the leading column of a btree index.
- Authorization data comes from `raw_app_meta_data`, which users cannot change, never from `raw_user_meta_data`, which they can.
- A `security definer` function runs with its owner's rights. Give it `set search_path = ''`, qualify every name with its schema, and keep it in a schema the API does not expose.
- Views ignore RLS by default. On Postgres 15 or later, create them `with (security_invoker = true)`.
- Storage denies every file operation until a policy on `storage.objects` allows it. Limit paths with `storage.foldername(name)`, for example to a first folder equal to the user's ID.

## Testing policies with pgTAP

A test file runs in a transaction that it rolls back, so its data never persists. Create the rows as the role that runs the tests, then switch to the role under test:

```sql
begin;
select plan(5);

-- Given two users who own one todo each
insert into public.todos (user_id, task) values
  ('11111111-1111-1111-1111-111111111111', 'mine'),
  ('22222222-2222-2222-2222-222222222222', 'theirs');

select policies_are('public', 'todos', array[
  'own todos are visible', 'users add their own todos', 'users edit their own todos']);

-- When the first user signs in
set local role authenticated;
set local request.jwt.claim.sub = '11111111-1111-1111-1111-111111111111';

-- Then they see and change only their own todo
select results_eq('select count(*) from public.todos', array[1::bigint],
  'a user sees only their own todos');
select results_eq($$ update public.todos set task = 'done' returning user_id $$,
  array['11111111-1111-1111-1111-111111111111'::uuid],
  'a user changes only their own todos');

-- And the database refuses a todo for someone else
select throws_ok(
  $$ insert into public.todos (user_id, task) values ('22222222-2222-2222-2222-222222222222', 'not mine') $$,
  '42501', null, 'a user cannot add a todo for another user');

-- An anonymous request sees nothing
reset role;
set local role anon;
select is_empty('select * from public.todos', 'anonymous requests see no todos');

select * from finish();
rollback;
```

- With an error code, `throws_ok` takes the expected message third. Pass `null` there to add a description. A violated `with check` raises `42501`.
- When `user_id` references `auth.users`, create those users first, in the same transaction.
- Prove each new test once against a broken policy: loosen the `with check`, and the test must fail.
