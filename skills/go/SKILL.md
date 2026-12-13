---
name: go
description: Go toolchain commands, idioms and pitfalls for each development phase, from tests, coverage and fuzzing to CRAP, duplication, mutation, vet and govulncheck. Use when the project has a go.mod; general design, testing and security criteria live in their own skills.
---

# Go

This skill says how to apply the criteria skills with Go's tools and idioms. Read the `go` line in `go.mod` first: it sets the language version, and an API marked below with a version needs at least that one.

## Commands

| Measure | Command |
|---|---|
| Tests | `go test ./...`, with `-count=1` to skip cached results and `-shuffle=on` to expose order dependence |
| Data races | `go test -race ./...` |
| Coverage | `go test -coverprofile=cover.out ./...`, then `go tool cover -func=cover.out` for each function |
| CRAP | crapper, which runs `go test ./... -coverprofile` itself: see [metric tools](../code-quality/references/metric-tools.md) |
| Duplication | dryer, which compares function and method bodies |
| Mutation | mutator, which runs `go test -count=1` in the mutated file's package |
| Properties | fuzz tests that assert a law: see [tests](references/tests.md) |
| Static checks | `gofmt -l .` must print nothing; `go vet ./...` and `go mod tidy -diff` (Go 1.23) must pass |
| Vulnerabilities | `govulncheck ./...`: see [security](references/security.md) |

The metric tools skip `*_test.go` files, `vendor` and `testdata`.

## Idioms

- Errors are values. Return them last, wrap them with `fmt.Errorf("load config: %w", err)` and inspect them with `errors.Is`, `errors.As` or `errors.AsType` (Go 1.26). Never discard one with `_`. Error strings start in lowercase and end without punctuation. Panic only for programmer errors.
- `context.Context` is the first parameter of every call that blocks, does I/O or crosses a boundary. Pass it down, honor cancellation and never store it in a struct. Tests take theirs from `t.Context()` (Go 1.24).
- Every goroutine has an owner that knows when it ends. `sync.WaitGroup.Go` (Go 1.25) starts and counts one in a single call.
- Define an interface in the package that uses it, with only the methods that package needs, and return concrete types. Do not add interfaces only for mocking.
- Name packages for what they provide, never `util`, `common` or `types`. A service keeps its packages under `internal/`, which other modules cannot import, and its binaries under `cmd/<name>/`.
- Prefer a nil slice (`var s []T`), unless JSON must encode `[]` rather than `null`.

## Pitfalls

- A `for` loop variable is per iteration only when `go.mod` says `go 1.22` or later. Below that, closures and goroutines share one variable.
- A nil pointer returned as an `error` is a non-nil interface. Return a literal `nil`.
- Iterate `sql.Rows` and then check `rows.Err()`. Close every `Rows` and response `Body`, usually with `defer`.
- `http.Server` has no timeouts unless you set them. Set `ReadHeaderTimeout` at least.
- `time.Now` and `time.Sleep` inside code under test make tests slow or flaky. Inject a clock, or use `testing/synctest` (Go 1.25).

## In the phase pipeline

- Specify and Acceptance tests: scenarios become Go tests, as [tests](references/tests.md) describes. Suites that need real services go behind a build tag.
- Implement: one failing test at a time with `go test ./<pkg> -run '<TestName>' -count=1`, written with the idioms above.
- Clean and Structure: gofmt, vet, crapper and dryer on the files the branch changes. `go list -f '{{.ImportPath}}: {{join .Imports " "}}' ./...` prints each package's imports, for dependency direction.
- Property tests: fuzz targets, as [tests](references/tests.md) describes.
- Mutation hardening: mutator on each changed file, then crapper with `--threshold`.
- Security hardening: [security](references/security.md).
- Verify and Review: `go build ./...`, `go vet ./...`, `go test -race ./...` and every tagged suite. Review against the idioms and pitfalls above.
