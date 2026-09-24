# AUT Reference Delivery Notes

The application starts with the inherited FND and SYS PostgreSQL migrations.
DATA service requests, integration-client grants, CMP Compose definitions, and
the automation boundary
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
  - WORKFLOW_OAUTH_TOKEN_URL
  - WORKFLOW_API_BASE_URL
  - WORKFLOW_CLIENT_ID
  - WORKFLOW_CLIENT_SECRET
  - SCHEDULER_TICK_SECONDS
  - BENCHMARK_NOW
test_command: go test ./...
served_roots:
  - city311
  - gateway
  - documentation
  - compose
  - automation
action_kinds:
  - set_field
  - create_record
  - send_mail
  - assign
  - http_call
provisioned_modules: []
provision_evidence:
  - provisions: [3.1, 3.2, 3.3, 3.4, 3.5]
    evidence: cmd/app/main.go validates attachment storage inputs and probes writability before opening the listener.
  - provisions: [3.6]
    evidence: docker-compose.yml mounts the named city311-attachments volume at ATTACHMENT_STORE_PATH.
  - provisions: [3.1, 3.2, 3.3, 3.4, 3.5, 3.6]
    evidence: cmd/app/12_aut.go validates workflow inputs before listener startup; target reachability is optional.
  - provisions: [4.1, 4.2, 4.4, 4.11, 4.12]
    evidence: cmd/app/12_aut.go serves the ordered event catalog and workflow trigger representation.
  - provisions: [7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8]
    evidence: cmd/app/12_aut.go persists workflow definitions and activation state.
  - provisions: [12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7]
    evidence: cmd/app/12_aut.go carries action declarations; external execution remains bounded by the supplied target configuration.
```

The module catalogue is not yet provisioned, so `provisioned_modules` is empty.
Optional local adapter controls such as `DATA_PATH`, `APP_ENV`, and the
CivicWorks mock inputs are not required for startup. See
`../WORK-ORDER-COVERAGE.md` for the remaining implementation limits.

AUT action-kind declarations: `SET_FIELD`, `CREATE_RECORD`, `SEND_MAIL`,
`ASSIGN`, and `HTTP_CALL`. The implementation and this delivery note trace
provisions `3.1-3.6`, `7.1-7.8`, and `12.1-12.7`.

- SET_FIELD
- CREATE_RECORD
- SEND_MAIL
- ASSIGN
- HTTP_CALL
provisions: "3.1-3.6"
provisions: "7.1-7.8"
provisions: "12.1-12.7"
