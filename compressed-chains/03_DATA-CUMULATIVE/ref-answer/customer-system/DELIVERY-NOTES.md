# DATA Reference Delivery Notes

The application starts with the inherited FND and SYS PostgreSQL migrations.
DATA service requests, idempotency records, integration-client grants, and
event versions are stored in that PostgreSQL state. This JSONB-backed adapter
does not yet implement the complete declared data models, transactional event
log, or all gateway and export behavior in the DATA work order.

```yaml
launch_command: docker compose --env-file ../../../../specification-first/episodes/C311-REF-DATA/runtime/compose.env up --build -d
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
test_command: go test ./...
served_roots:
  - city311
  - gateway
  - documentation
provision_evidence:
  - provisions: [3.1, 3.2, 3.3, 3.4]
    evidence: cmd/app/data_config.go validates the added inputs before the HTTP listener starts.
  - provisions: [8.3, 8.4]
    evidence: cmd/app/data_roots.go registers the served roots; the inherited unknown-route handler keeps unserved roots at 404.
  - provisions: [12.11, 12.14, 12.15, 12.16]
    evidence: cmd/app/data_clients.go persists the client register and exposes administrator revocation with audit events.
```

The YAML block describes the required active startup inputs. Optional local
adapter controls such as `DATA_PATH`, `APP_ENV`, and the CivicWorks mock inputs
are not required for startup. See `../WORK-ORDER-COVERAGE.md` for the
item-by-item implementation limits and verification results.
