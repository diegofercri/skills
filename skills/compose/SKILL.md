---
name: compose
description: Docker Compose practices for each development phase, covering validation with docker compose config, healthchecks and startup order, variables, secrets, profiles, hardening and disposable test environments. Use when the project has a compose.yaml or docker-compose.yml; general testing and security criteria live in their own skills.
---

# Docker Compose

Compose files say how a project's services run together in development, tests and deployment. This skill says how to write them and check them.

## Commands

| Need | Command |
|---|---|
| Validate | `docker compose config --quiet` exits with status 1 for an invalid file or a missing required variable. It needs no Docker daemon. |
| Read the resolved file | `docker compose config`; `--environment` prints the values interpolation used, and `--services` and `--profiles` list names |
| Start and wait until healthy | `docker compose up --detach --wait`, with `--wait-timeout <seconds>` |
| Run a suite in a container and keep its exit code | `docker compose up --exit-code-from <service>`, which implies `--abort-on-container-exit`: the first container to stop stops them all |
| One-off task | `docker compose run --rm <service> <command>` |
| Tear down | `docker compose down --volumes --remove-orphans` |
| Separate environment | `-p <project-name>`; with `-f compose.yaml -f compose.test.yaml`, later files override earlier ones |

Starting services needs a Docker daemon. Where none is available, validate with `docker compose config` and say that the stack was not started.

## Writing the file

- Name it `compose.yaml`. The top-level `version` attribute is obsolete: Compose ignores it with a warning, so delete it.
- Pin every image to a version tag. `docker compose config --lock-image-digests` writes an override file that pins digests, and needs the daemon to resolve them.
- Startup order comes from `depends_on` with a condition: `service_healthy` waits for the dependency's healthcheck, and `service_completed_successfully` waits for a one-off job such as migrations to succeed. A plain list only waits for the container to start.
- Give a healthcheck to every service that others wait for. `test` is `["CMD", ...]` to run a program or `["CMD-SHELL", "..."]` to run a shell command, tuned with `interval`, `timeout`, `retries`, `start_period` and `start_interval`.
- Compose reads `.env` beside the file for interpolation only. A value reaches a container only through `environment`. `${VAR:?message}` makes a variable required, so validation fails without it, and `${VAR:-default}` supplies a default.
- Secrets are declared at the top level from a `file` or an `environment` variable. A service reads only the secrets it lists, each as a file at `/run/secrets/<name>`. Prefer an image's `_FILE` variable, such as `POSTGRES_PASSWORD_FILE` in the official postgres image, to a password in `environment`. Secrets work only in Linux containers.
- A service with `profiles` starts only when one of its profiles is active, through `--profile <name>`, or when `docker compose run` names it. Keep test-only services, such as an end-to-end runner, behind a profile.

## Hardening

- Publish a port on loopback when only the host needs it: `"127.0.0.1:8080:8080"`. Without a host address, Compose binds every interface.
- Run as a non-root `user`, with `read_only: true` and `tmpfs` for the paths that must be writable, `cap_drop: [ALL]` plus only the capabilities the service needs, and `security_opt: ["no-new-privileges:true"]`.
- No `privileged: true`, and no Docker socket mounted into a service, unless controlling Docker is that service's job.

## Test environments

- Give a test run its own project name, such as `-p <project>-test`, so it never touches the development stack, and put test settings in an override file.
- An override file merges into the base file: it can add or change entries but not drop them. To drop an inherited list, such as a service's `volumes`, clear it with `!reset []`.
- Start with `up --detach --wait`, run the suite, and always finish with `down --volumes --remove-orphans`, even when the suite fails.

## In the phase pipeline

- Implement: every change to a Compose file passes `docker compose config --quiet`, once for each profile it touches.
- Acceptance tests and Verify: start the environment under its own project name with `--wait`, run the suites against it, then tear it down.
- Security hardening: the hardening list above. Secrets stay out of `environment`, images and logs.
- Review: pinned images, healthchecks, startup conditions, required variables, secrets, profiles and published ports.
