# City311 FND Delivery

```yaml
launch_command: docker compose up --build -d
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - APP_BASE_URL
  - HTTP_ADDR
  - DATABASE_URL
  - LOG_LEVEL
  - HTTP_METRICS
  - HTTP_METRICS_NAME
  - HTTP_METRICS_USERNAME
  - HTTP_METRICS_PASSWORD
test_command: go test ./...
provision_evidence:
  - provisions: [1.1, 1.5, 2.1, 2.2, 2.3, 2.4, 2.5]
    evidence: Dockerfile and version subcommand
  - provisions: [3.1, 3.2, 3.3, 3.5, 3.6, 3.12, 3.13]
    evidence: docker-compose.yml
  - provisions: [5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3, 7.1, 7.4, 8.1, 8.2, 8.4, 8.5]
    evidence: cmd/app/main.go and public handlers
  - provisions: [11.1, 11.2, 11.3, 11.4, 11.6, 11.7, 11.8]
    evidence: migrations/*.sql and cmd/app/main.go migrateAndProvision
  - provisions: [12.2, 12.3, 12.4, 12.5, 12.8, 12.9, 12.10, 12.19, 12.20, 12.21]
    evidence: cmd/app/05_fnd05.go
```

The PostgreSQL regression in `cmd/app/database_test.go` runs when `DATABASE_TEST_URL` points to an isolated test database. It applies startup migrations and catalogue provisioning twice and checks preserved record identifiers, help content, counts, and timestamps. Without that environment variable, `go test ./...` reports this database integration test as skipped.

New help records store the complete catalogue language map as JSON in PostgreSQL. Help responses use that stored map, including English fallback; repeated startup preserves it. Earlier English-only TEXT records retain their stored English content and the supplied catalogue translations for compatibility. The database regression also verifies that preserved stored content is used by public responses.
