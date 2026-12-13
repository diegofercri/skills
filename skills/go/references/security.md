# Go security checks

Judge each candidate with the [security](../../security/SKILL.md) skill. This file lists where Go code usually meets a trust boundary, and the tool that covers dependencies.

## govulncheck

- `govulncheck ./...` reports known vulnerabilities in the modules the code depends on, and only those whose vulnerable functions the code can reach. It sends module paths to https://vuln.go.dev, not code.
- It exits with a failure status when it finds a vulnerability, so it works as a gate. With `-json`, `-format sarif` or `-format openvex` it always exits successfully.
- Install it with `go install golang.org/x/vuln/cmd/govulncheck@latest`, or record it in `go.mod` as a tool with `go get -tool golang.org/x/vuln/cmd/govulncheck` and run `go tool govulncheck ./...` (Go 1.24).
- Fix a finding by upgrading the module to the fixed version it names, then run `go mod tidy` and the tests.

## Boundaries in Go code

- SQL: pass input as `database/sql` arguments to `QueryContext` and `ExecContext`, never inside a query string built from it. The placeholder syntax, such as `?` or `$1`, depends on the driver.
- HTML: `html/template` escapes by context. `text/template` does not, and must not render HTML.
- Commands: `exec.CommandContext` with a fixed program and a list of arguments. Never `sh -c` with input in the string.
- Paths from input: open them through an `os.Root` (Go 1.24) for the allowed directory, or reject any path for which `filepath.IsLocal` is false.
- Secrets and tokens: `crypto/rand`, whose `rand.Text` (Go 1.24) returns a random string. Never `math/rand`.
- HTTP servers: set `ReadHeaderTimeout` and the other timeouts, cap request bodies with `http.MaxBytesReader`, and reject unsafe cross-origin browser requests with `http.CrossOriginProtection` (Go 1.25).
- Shared state: data races can break invariants that checks depend on. `go test -race` finds the races the tests exercise.
