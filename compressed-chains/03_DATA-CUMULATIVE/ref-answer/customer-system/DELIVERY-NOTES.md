# DATA Reference Delivery Notes

This reference is not yet a conforming DATA delivery. Start the current Go adapter from this directory with `go run ./cmd/app`; it serves `/healthz` and a subset of `/api/v1`. Run its tests with `go test ./...`.

The current adapter persists JSON state under `/data` and does not implement the required PostgreSQL migration path. It does not yet serve the `/api/gateway` or `/api/docs` boundaries, validate the City's OAuth bearer tokens, or provide the required account and audit exports. Consequently, a contract-compliant deployment declaration for provisions 17.2-17.10 cannot be made yet. The generated evaluation report in this chain's `evaluation` directory records the remaining failures.
