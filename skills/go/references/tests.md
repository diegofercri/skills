# Go tests

## Unit tests

- Tests sit beside the code in `*_test.go` files. A test in `package foo` reaches unexported names; one in `package foo_test` uses only the exported API, as a real caller does.
- Table-driven tests keep the cases in a slice and run each with `t.Run(tc.name, ...)`. Spaces in a subtest name become underscores, so `go test -run 'TestTotal/discount_from_ten'` reruns one case.
- Helpers call `t.Helper()`, so a failure points at the caller. Use `t.Cleanup`, `t.TempDir()` and `t.Context()` (Go 1.24) rather than hand-written teardown.
- A failure message names the input, the actual value and then the wanted one: `t.Errorf("Total(%d, %d) = %d; want %d", unit, qty, got, want)`.
- Fixtures and golden files live in `testdata/`, which the go tool ignores when it builds packages.
- `net/http/httptest` tests HTTP code: `NewRecorder` for a single handler, `NewServer` for a client against a server on the loopback interface.
- `testing/synctest` (Go 1.25) runs a test in a bubble with a fake clock: `synctest.Test` starts it and `synctest.Wait` returns once every goroutine in the bubble is blocked. Go 1.24 has it only behind `GOEXPERIMENT=synctest`, with `synctest.Run` as the entry point.

## Acceptance tests

Each approved scenario becomes one test function, or one row of a table, named after the scenario. The Given, When and Then stay visible as setup, a single action and the assertions. Drive the system through its public entry point: the exported API from a `_test` package, an HTTP handler through `httptest`, or the built binary.

Suites that need real services, such as a database started with Compose, go behind a build tag. The first line of each file is

```go
//go:build acceptance
```

and `go test -tags acceptance ./...` runs them. A test that the fast loop should only skip can check `testing.Short()` instead, while the loop runs `go test -short ./...`.

## Property tests with fuzzing

Go's fuzzing is the standard library's way to check a law over generated input. `testing/quick` is frozen and takes no new features.

- A fuzz test is `func FuzzXxx(f *testing.F)` in a `_test.go` file. `f.Add` adds seed inputs, and `f.Fuzz(func(t *testing.T, unit, qty int) { ... })` checks the law and fails with `t.Fatalf`.
- Fuzz arguments can be `string`, `[]byte`, the signed and unsigned integer types, `float32`, `float64` and `bool`. Build richer values from them inside the target, and call `t.Skip` for inputs outside the domain.
- Plain `go test` runs only the seeds, so the law stays in the regular suite. `go test -run '^$' -fuzz '^FuzzXxx$' -fuzztime 30s ./<pkg>` explores new inputs. `-fuzz` must match one target, in one package.
- A failing input is saved under `testdata/fuzz/FuzzXxx/` and replays as a regression test from then on. Commit it with the fix.
- Coverage-guided fuzzing needs amd64 or arm64.
