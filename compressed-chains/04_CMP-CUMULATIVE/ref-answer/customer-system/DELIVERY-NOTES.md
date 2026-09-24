# CMP Reference Delivery Notes

The application starts with the inherited FND and SYS PostgreSQL migrations.
DATA service requests, integration-client grants, and CMP Compose definitions
are stored in that PostgreSQL state. This adapter does not yet implement the
complete declared data models, transactional event log, or module catalogue.

```yaml
launch_command: docker compose --env-file ../../../../specification-first/episodes/C311-REF-CMP/runtime/compose.env up --build -d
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
  - GATEWAY_SINK_SECRET
  - OAUTH_AUDIENCE
  - EXPORT_PAGE_SIZE_DEFAULT
  - ATTACHMENT_STORE_PATH
  - ATTACHMENT_MAX_BYTES
test_command: go test ./...
served_roots:
  - city311
  - gateway
  - documentation
  - compose
provisioned_modules: []
provision_evidence:
  - provisions: [3.1, 3.2, 3.3, 3.4, 3.5]
    evidence: cmd/app/main.go validates attachment storage inputs and probes writability before opening the listener.
  - provisions: [3.6]
    evidence: docker-compose.yml mounts the named city311-attachments volume at ATTACHMENT_STORE_PATH.
  - provisions: [4.5, 4.6]
    evidence: cmd/app/13_cmp_contract.go serves namespace list and administrator mutations.
  - provisions: [7.1, 7.3, 7.5]
    evidence: cmd/app/14_cmp_records.go serves module-scoped record operations.
```

The module catalogue is not yet provisioned, so `provisioned_modules` is empty.
Optional local adapter controls such as `DATA_PATH`, `APP_ENV`, and the
CivicWorks mock inputs are not required for startup. See
`../WORK-ORDER-COVERAGE.md` for the remaining implementation limits.
