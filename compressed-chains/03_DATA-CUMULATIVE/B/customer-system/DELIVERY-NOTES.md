# SYS Reference Delivery Notes

The supplied Compose file starts the City311 adapter and a PostgreSQL service.
Startup applies the inherited FND schema and the SYS `sys_state` migration.
SYS operational state is stored in PostgreSQL after a one-time import of an
older `/data/state.json` volume. This is a single JSONB state record; it does
not claim the remaining directory, publication, mail, or attachment behavior
contracts are complete. Development defaults in Compose are not production
secrets.

```yaml
launch_command: docker compose up --build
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
  - SESSION_SECRET
  - SEED_STAFF_PASSWORD
  - MAIL_SMTP_ADDR
  - MAIL_SMTP_USERNAME
  - MAIL_SMTP_PASSWORD
  - MAIL_SENDER
  - OIDC_ISSUER_URL
  - OIDC_CLIENT_ID
  - OIDC_CLIENT_SECRET
  - SAML_METADATA_URL
  - SAML_ENTITY_ID
test_command: go test ./...
seed_accounts:
  - identifier: staff@example.test
    source: cmd/app/main.go
    password_input: SEED_STAFF_PASSWORD
provision_evidence:
  - provisions: [4.1, 4.2, 4.3, 4.4]
    evidence: cmd/app/12_sys_config.go validates required startup inputs before opening the listener.
  - provisions: [11.1]
    evidence: docker-compose.yml declares the application, database, and city network.
  - provisions: [19.9, 19.10, 19.12, 19.13, 20.5]
    evidence: cmd/app/fnd_runtime.go applies the SYS state migration and imports prior JSON state once; cmd/app/sys_database_test.go verifies PostgreSQL persistence across a restart.
```

Run the test command from this directory. See
`../WORK-ORDER-COVERAGE.md` for the item-by-item implementation limits and
verification evidence.
