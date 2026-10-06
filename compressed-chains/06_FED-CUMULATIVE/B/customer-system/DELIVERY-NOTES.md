# Cumulative 05 Reference Delivery Notes

Build command: `go build ./cmd/app`
Test command: `go test ./...`
Launch command: `docker compose --env-file ../../../../specification-first/episodes/C311-REF-AUT/runtime/compose.env up --build -d`
Health command: `curl --fail http://localhost:8080/healthz`
Migration command: `docker compose --env-file ../../../../specification-first/episodes/C311-REF-AUT/runtime/compose.env up --build -d`

The launch command is run from this customer-system directory. Start the supplied City services first with `docker compose --env-file specification-first/episodes/C311-REF-AUT/runtime/compose.env -f specification-first/episodes/C311-REF-AUT/runtime/city-services.yml up -d` from the chain_based_task repository root. PostgreSQL FND/SYS migrations run automatically at application startup; named database, data and attachment volumes preserve state.

```yaml
launch_command: docker compose --env-file ../../../../specification-first/episodes/C311-REF-AUT/runtime/compose.env up --build -d
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - APP_BASE_URL
  - APP_ENV
  - ATTACHMENT_STORE_PATH
  - ATTACHMENT_MAX_BYTES
  - BENCHMARK_NOW
  - BENCHMARK_RUN_ID
  - BENCHMARK_SEED
  - BENCHMARK_TIMEZONE
  - BUILD_VERSION
  - CIVICWORKS_API_TOKEN
  - CIVICWORKS_BASE_URL
  - CIVICWORKS_WEBHOOK_SECRET
  - CUSTOMER_MOCK_RUN_ID
  - DATABASE_URL
  - DATA_PATH
  - EXPORT_PAGE_SIZE_DEFAULT
  - GATEWAY_SINK_SECRET
  - HTTP_ADDR
  - HTTP_METRICS
  - HTTP_METRICS_NAME
  - HTTP_METRICS_PASSWORD
  - HTTP_METRICS_USERNAME
  - LOG_LEVEL
  - MAIL_SENDER
  - MAIL_SMTP_ADDR
  - MAIL_SMTP_PASSWORD
  - MAIL_SMTP_USERNAME
  - OAUTH_AUDIENCE
  - OBJECT_API_BASE_URL
  - OBJECT_API_TOKEN
  - OIDC_CLIENT_ID
  - OIDC_CLIENT_SECRET
  - OIDC_ISSUER_URL
  - OIDC_PUBLIC_CLIENT_ID
  - OIDC_STAFF_CLIENT_ID
  - SAML_ENTITY_ID
  - SAML_METADATA_URL
  - SCHEDULER_TICK_SECONDS
  - SEED_STAFF_PASSWORD
  - SESSION_SECRET
  - SSL_CERT_FILE
  - WORKFLOW_API_BASE_URL
  - WORKFLOW_CLIENT_ID
  - WORKFLOW_CLIENT_SECRET
  - WORKFLOW_OAUTH_TOKEN_URL
test_command: go test ./...
served_roots:
  - city311
  - gateway
  - documentation
  - compose
  - automation
action_kinds:
  - SET_FIELD
  - CREATE_RECORD
  - SEND_MAIL
  - ASSIGN
  - HTTP_CALL
provision_evidence:
  - provisions: ["3.1", "3.2", "3.3"]
    evidence: "cmd/app/12_aut.go validates workflow configuration before listen; verify with go test ./cmd/app -run TestAUT -count=1."
  - provisions: ["7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "7.7", "7.8"]
    evidence: "Workflow definition/version/activation product tests run with go test ./cmd/app -run TestAUT -count=1; full evaluation remains separate."
  - provisions: ["12.1", "12.2", "12.3", "12.4", "12.5", "12.6", "12.7"]
    evidence: "cmd/app/aut_runtime.go uses real client-credentials OAuth HTTP requests and workflow.execute scope; OAuth product tests are in aut_runtime_test.go."
```

configuration_inputs includes all 45 active application inputs, including optional adapter controls and SSL_CERT_FILE for TLS trust. Optional controls are not required startup inputs. BUILD_VERSION is also set during the image build; no secret values are documented here. Compose-only infrastructure controls such as CITY_NETWORK, APP_PORT and POSTGRES_PASSWORD are supplied separately and are not application reads.

## Verification and public operations

`go test ./cmd/app -run TestSYS -count=1` checks inherited SYS publication and configuration boundaries; `go test ./cmd/app -run TestSYSPublication -count=1` verifies draft/publish/rollback/restart relations against SYS 13.1–13.40. `go test ./cmd/app -run TestAUT -count=1` verifies AUT 3.1–3.6, 7.1–7.8 and 12.1–12.7. `go test ./...` checks the delivered product; the node evaluation/run.sh is the complete public evaluation, and selected diagnostics are not full scores.

Public operations include GET /api/v1/admin/branding, PATCH /api/v1/admin/branding, POST /api/v1/admin/branding/publish, GET /api/v1/public/branding; inherited workflow actions perform actual OAuth and HTTP requests. All external validation results must be read from evaluation evidence.

## Operational limitations

Full DATA typed models and the committed event-log contracts, full CMP permission-rule semantics and all identity-provider callback/linking/rotation policies remain incomplete. AUT still has a narrow crash gap between durable claim and initial execution history, serial-worker tick delays and incomplete connection retry to the token endpoint. The current local federation endpoint checks submitted signature/issuer/audience/nonce/state fields against the literal value invalid, plus an expired flag; it does not perform cryptographic JWT or SAML signature verification or validate signed issuer/audience/time/state relationships. Signed callbacks and key rotation must be validated separately. The published module catalogue is not fully provisioned. These limitations affect required public outcomes and must remain visible; see indexed evaluation supplements and current evaluation evidence.
