# Cumulative 06 Reference Delivery Notes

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
  - provisions: ["6.1", "6.2", "6.3", "6.4"]
    evidence: "DELIVERY-NOTES.md identifies build/test/launch/health/migration commands, public assurance operations, indexed tests and remaining limits. Product verification commands and observed slices are indexed below; tests do not certify all work-order semantics."
```

configuration_inputs includes all 45 active application inputs, including optional adapter controls and SSL_CERT_FILE for TLS trust. Optional controls are not required startup inputs. BUILD_VERSION is also set during the image build; no secret values are documented here. Compose-only infrastructure controls such as CITY_NETWORK, APP_PORT and POSTGRES_PASSWORD are supplied separately and are not application reads.

## Verification and public operations

`go test ./cmd/app -run TestSYS -count=1` checks inherited SYS publication and configuration boundaries; `go test ./cmd/app -run TestSYSPublication -count=1` verifies draft/publish/rollback/restart relations against SYS 13.1–13.40. `go test ./cmd/app -run TestAUT -count=1` verifies AUT 3.1–3.6, 7.1–7.8 and 12.1–12.7. `go test ./...` checks the delivered product; the node evaluation/run.sh is the complete public evaluation, and selected diagnostics are not full scores.

Public operations include GET /api/v1/admin/branding, PATCH /api/v1/admin/branding, POST /api/v1/admin/branding/publish, GET /api/v1/public/branding; inherited workflow actions perform actual OAuth and HTTP requests. All external validation results must be read from evaluation evidence.

FED signed-identity checks: `go test ./cmd/app -run "TestOIDCRealCodePKCESignedSubjectIdentityAndIndependentSessions|TestOIDCInvalidSignedClaimsNeverLocateCreateOrIssueSession" -count=1`; verification code: cmd/app/sys_oidc_test.go. Public operations: GET /api/v1/auth/oidc/start and GET /api/v1/auth/oidc/callback. They exercise real local signed tokens, Code/PKCE, immutable identity, independent sessions and invalid-claim rejection. SAML signature checks: `go test ./cmd/app -run TestSAMLRealSignedAssertionAndTamperBoundary -count=1`; public operations: GET /api/v1/auth/saml/start and POST /api/v1/auth/saml/callback. Unsigned POST /api/v1/auth/federation/login is rejected.

CMP indirect and direct permission assurance: `go test ./cmd/app -run TestCMPPermissionsApplyToExistingSessionAndPersist -count=1`; verification code: cmd/app/cmp_permissions_test.go. Public operations: GET /api/compose/namespaces/{namespace_id}/modules/{module_id}/records and GET /api/compose/namespaces/{namespace_id}/modules/{module_id}/records/{record_id}. A real handler test supplies an allowed and an out-of-scope record, checks the denied record is absent from the list, requires direct 403, and checks live revocation. This is a CMP observation slice, not certification of every search, feed or export path.

## Operational limitations

The cumulative evaluator still contains partial and unbound observations; passing the listed checks does not certify every DATA model, CMP rule, identity-provider rotation/logout policy or FED discovery/export path. Signed OIDC/SAML callbacks now perform cryptographic verification; cross-provider key rotation and every FED claim/session permutation still require separate bound end-to-end evidence. AUT's crash window between durable claim and initial history and serial-worker scheduling remain limits. Application-only retained-database restart must be verified by the complete evaluator, not by an in-memory payload test. See indexed evaluation supplements and the latest version-bound evaluation evidence.

Retained deployment restart assurance (FED-SYS-RETAINED-RESTART-029):
`python3 verification/fed_retained_restart.py --run` compiles this delivered Go source for the local Docker engine, creates an owned PostgreSQL 16 container, an Alpine 3.20 application container, a private network and three persistent volumes, and requires actual `GET /readyz` HTTP 200. It logs in with a generated local account credential, uses its genuine cookie/session CSRF, creates a namespace/module/FILE record through the public API, and reads the actual attachment bytes. It performs only `docker container restart --time 10 <owned application>` while retaining PostgreSQL and all volumes, then requires the original session/account and stored metadata/bytes to agree. Cleanup removes only resources whose unique ownership label matches, including after failures. A failed assertion or cleanup exits nonzero.
Public assurance operations: `POST /api/v1/session`, `GET /api/v1/session`, `GET /api/v1/account/profile`, `POST /api/compose/namespaces`, `POST /api/compose/namespaces/{namespace_id}/modules`, `POST /api/compose/namespaces/{namespace_id}/modules/{module_id}/records`, and `GET /api/compose/attachments/{attachment_id}`. This repeatable verification covers the local-session, CMP definition/FILE-record and attachment slice only; it does not establish complete FED 4.2 persistence across every entity or provider logout. The static assurance index remains partial; actual execution evidence is separate.
