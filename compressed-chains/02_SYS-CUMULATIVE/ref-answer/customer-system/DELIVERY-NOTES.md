# SYS Reference Delivery Notes

The supplied Compose file starts the City311 adapter and a PostgreSQL service.
The adapter currently persists its application records in `/data/state.json`;
it does not yet run PostgreSQL schema migrations or store those records in the
database. Consequently, the migration requirement is not satisfied by this
delivery. The development defaults in Compose are not production secrets.

```yaml
launch_command: docker compose up --build
health_endpoint: /healthz
migrations: not_implemented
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
```

Run the test command from this directory. See
`../WORK-ORDER-COVERAGE.md` for the item-by-item implementation limits and
verification evidence.
