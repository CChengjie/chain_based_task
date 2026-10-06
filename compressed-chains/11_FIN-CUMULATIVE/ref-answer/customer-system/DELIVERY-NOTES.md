# Cumulative 11 Final Composition Reference Delivery Notes

Build command: `go build ./...`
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
  - CIVICWORKS_CALLBACK_BASE_URL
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
  - MAP_BASE_URL
  - MAP_API_TOKEN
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
  - provisions: ["3.1", "3.2", "3.3", "4.1", "4.2", "4.3", "4.4"]
    evidence: "./generate --write and ./generate --check regenerate and verify manifest/API/client/vocabulary/help/translation material from the actual Go definitions and compiled catalogues. python3 verification/verify_delivery.py --base-url APP_BASE_URL reads actual public health, API document, vocabulary and help surfaces; it returns nonzero for inconsistent outcomes. Nested dispatch families and field schemas are not fully expanded."
  - provisions: ["3.4", "3.5", "3.6", "3.7", "5.1", "5.2", "5.3"]
    evidence: "The declared Docker Compose command starts the inherited complete product and database, automatic repeatable migrations, and retained volumes. go test ./... and verification/test_ops_archive_product.py exercise actual inherited delivery boundaries. Complete clean/migrated behavior requires supplied runtime services and remains separately observed by evaluator."

```

FIN machine-readable command declarations (outside the AUT contractual YAML):

build_command: go build ./...
generate_command: ./generate --write
generate_check_command: ./generate --check
verification_command: python3 verification/verify_delivery.py --base-url "$APP_BASE_URL"
should_dispositions: []

The single fenced YAML retains exactly the AUT 16.2 top-level keys. Its unqualified provision_evidence locators refer to the current FIN work order. Inherited, separately qualified source mappings and real verification commands remain below; a current FIN declaration does not certify an older contract with the same number.

configuration_inputs lists the inherited application inputs and the City311 mapping and callback inputs, including optional adapter controls and SSL_CERT_FILE for TLS trust. Optional controls are not required startup inputs. BUILD_VERSION is also set during the image build; no secret values are documented here. Compose-only infrastructure controls such as CITY_NETWORK, APP_PORT and POSTGRES_PASSWORD are supplied separately and are not application reads.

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

## RPT reporting and privacy delivery

Reusable report operations: GET/POST /api/v1/staff/reports, GET /api/v1/staff/reports/{id}, GET/POST /api/v1/staff/reports/{id}/run, POST /api/v1/staff/reports/{id}/share, GET /api/v1/staff/reports/{id}/export, GET /api/v1/staff/reports/{id}/csv, GET /api/v1/staff/report-builder, GET /reports.

`go test ./cmd/app -run TestRPT -count=1` checks RPT 4.1–4.12 and 5.1–5.2, including limits, save/read, live scope, sharing and deterministic sorting. `go test ./cmd/app -run TestRPTBrowserSaveReloadRunExportAndStates -count=1` covers 8.1–8.3 and 8.5 via real browser save/reload, server read, actual report rows and CSV. The browser uses the actual session CSRF for writes. The external City-specific report adapter is administrator-only until its entity has a verified scope mapping; configured outbound calls are bounded.

Additional RPT limitations: the reusable account/audit model does not specify a closed-record entity governed by a seven-year closure retention rule. This conditional slice is not independently certified, and no fabricated closure fixture is provided. Contact email eligibility requires a trusted verified identity source. See RPT supplements for the API observation slices. Full workorder semantic coverage is separate from current executable assertion pass rate.

RPT privacy operations: POST /api/v1/staff/privacy/accounts/{account_id}/delete requires explicit confirmation and current account-owner or administrator authority. GET the same prefix's /profile and /references exposes the authorised anonymised current profile and opaque tombstone references after completion; the deleted owner's sessions and reset credentials are revoked, so an administrator must perform subsequent observations. Existing verified provider-subject bindings remain reserved to an inactive account. Both the original signed subject and a new signed subject claiming the deleted internal account key are rejected; `go test ./cmd/app -run TestRPTDeletedIdentityCannotBeOverwrittenByNewSignedSubject -count=1` exercises actual Code/PKCE, signed tokens/JWKS, public deletion and both subsequent subject attempts for RPT 7.2–7.5 and 8.4–8.5.

GET /api/v1/staff/reports/contact-emails applies current manager scope and opt-out status and trusts only email identities established through verified FED bindings. A nonempty local email address is insufficient and is excluded. This conservative boundary does not independently verify local email addresses or introduce a mail-verification workflow.

Integration client administration: POST /api/v1/admin/integration-clients registers a real identity-provider client_id, granted_scopes and scope_account_id; POST /api/v1/admin/integration-clients/{id}/scope updates the bound account authority. These operations do not issue tokens or configure the external provider. Legacy supplied registry entries without explicit scope metadata retain their existing deployment-wide authority; newly registered clients require a live authorised scope account. Each export validates the signed bearer, active grants and current roles/department/district scope. Cursor continuation after scope changes returns INVALID_PAGE_TOKEN and requires a new snapshot. `go test ./cmd/app -run TestRPTIntegrationRegisteredLiveScopeFiltersContinuation -count=1` covers RPT 6.1–6.9; inherited DATA export/rate tests and actual evaluation evidence cover the remaining 60/61 request observations.

Deleted internal account keys are also reserved at the inherited POST /api/v1/system/users boundary: an otherwise authorised administrator receives 409 CONFLICT when attempting to recreate that deleted key. This prevents the original retained provider binding from being rebound through local user creation. The same deletion/two-subject test covers this public operation; ordinary nondeleted user creation keeps its supplied behaviour.


## WEB browser delivery

The composed product serves the public, staff and administration browser pages from the configured deployment origin. Browser authentication uses real opaque sessions and the server-issued CSRF value. WEB source is cmd/app/16_web_ui.go; inherited RPT pages and API contracts remain part of the cumulative delivery.

WEB verification command: `go test ./cmd/app -run TestWEB -count=1`. This verifies the specific browser/HTTP checks named by the tests against WEB 3.1–3.3, 4.1–4.10, 5.4–5.11, 6.1–6.6, 7.1–7.8 and 8.2–8.13; it is not full client-family or WCAG certification. `go test ./cmd/app -run TestWEBLogoAlternativeTextFollowsPublication -count=1` verifies WEB 7.1, 7.3 and 7.5: alternative text follows draft, publication, history, rollback and restart persistence. The complete node evaluation remains evaluation/run.sh, with all declaration receipts and limitations kept in its evidence directory.

WEB operational limitations: actual Windows/Firefox/Safari/iOS/Android family certification requires compatible real client transports with the required OS/version; Chromium emulation cannot establish those outcomes. Accessibility checks cover the observed labels, focus, contrast, dialogs and keyboard interactions rather than exhaustive WCAG 2.2 AA. Unavailable server operations must show a stable unavailable view and must never fabricate a persisted request or identity outcome. Full RPT conditional retention and the previously indexed cumulative semantic gaps remain limitations until separate executable evidence is supplied. External font services are not required for deterministic operation; available font names must not be interpreted as proof that every typeface's licensed binary has been supplied.


## City311 accepted report and export delivery

`go test ./cmd/app -run "TestC311AcceptedReport|TestC311SignedScopedExport" -count=1` checks workorder 2.1-2.5, 3.2 and 3.5 via accepted report creation/run/CSV, canonical Compose state and signed live-scope exports. The server exposes service-requests and constituents through the inherited builder/catalogue and export machinery. This is a bounded observation slice; dynamic custom-field closure, follow-up-actions and every City aggregation remain limitations documented in C311-ACCEPTED-REPORT-EXPORT-005.

## City311 domain and real integrations

`go test ./cmd/app -run TestC311 -count=1` verifies canonical Compose requests, scoped transitions, portal drafts and public status privacy, signed client grants, live report/export authority, durable confirmation queue and real HTTP mapping/CivicWorks adapters. Browser regression verifies actual draft save/reload/submit and request lookup. Integration configuration is forwarded by the delivered Compose file: MAP_BASE_URL, MAP_API_TOKEN, CIVICWORKS_BASE_URL, CIVICWORKS_API_TOKEN, CIVICWORKS_WEBHOOK_SECRET and CIVICWORKS_CALLBACK_BASE_URL. Tokens are supplied externally. No evaluator control credential belongs in the application environment.

The indexed supplements C311-BROWSER-DOMAIN-003, C311-EXTERNAL-FIXTURES-004, C311-ACCEPTED-REPORT-EXPORT-005 and C311-CLIENT-GRANTS-006 describe bounded verification and limits. The inherited anonymous CMP request shape conflicts with the new annex's universal bearer wording and is retained for cumulative compatibility; City requests with requester data require a real signed bearer. Concurrent constituent creation, dynamic custom-field closure, follow-up actions and the entire annex are not certified by these tests. Full evaluation receipts are reported separately and include skipped assertions in the denominator.

## City311 current evaluator journey boundaries

The supplementary indices C311-CURRENT-CONTRACT-AUDIT-008 and C311-REAL-EXTERNAL-JOURNEYS-009 record the current evaluator's source-pinned scenarios. Mapping remains a proposal: an explicit normal request submission uses the returned coordinates before the durable record is compared. Confirmation mail is accepted through real authenticated STARTTLS and the existing durable queue. Fixture administration stays private to the evaluator. The named-outcome catalogue includes real consumer requests and actual SMTP replies; these bounded scenarios do not certify every semantic provision in the annex. Native TestC311MappingProposalRequiresExplicitConfirmation and TestC311ConfirmationActualSMTPDurableAcceptanceAndReplay exercise these boundaries and restart persistence.


## OPS backup and recovery

Backup command: `./backup ARCHIVE --compose-file COMPOSE_FILE --compose-project PROJECT --compose-env-file RUNTIME_ENV`
Restore command: `./restore ARCHIVE --compose-file COMPOSE_FILE --compose-project PROJECT --compose-env-file RUNTIME_ENV`

Run these non-interactive commands from the delivered customer-system directory with Python 3 and the local Docker Compose plugin. `OPS_COMPOSE_FILE`, `OPS_COMPOSE_PROJECT`, and `OPS_COMPOSE_ENV_FILE` can supply the same arguments; the Compose project must be explicitly named. Compose services are `application` and `postgresql`, with the same volumes and runtime configuration as the normal composed launch. No runtime configuration file is archived. Commands emit only a completion or a generic failure diagnostic, never subordinate command output or configuration values.

Backup validates the database and attachment store, stops the application to establish a consistent cross-store boundary, captures a genuine PostgreSQL custom-format dump, captures every attachment file, and derives a recovery relationship snapshot from the committed PostgreSQL product state. The database includes accounts, business records, audit history, workflows, reminders, queued operations and integration mappings. Archives include a SHA256 manifest and are written through a private temporary file followed by atomic rename. The application is restarted after capture, including failed captures. OPS 3.7–3.10 and 3.12 govern these outcomes.

Restore validates all archive members, their hashes, the PostgreSQL format and safe attachment paths before touching stores. Its explicitly declared target must have an empty PostgreSQL public schema and empty attachment volume; prepare the database only and keep the target application stopped. It restores database state in a single PostgreSQL transaction, recovers attachment bytes and starts the ordinary application. SQL or storage recovery failure leaves the application stopped, so the command cannot claim ready health. This covers OPS 3.11(a)–(f), 3.13 and annex operations-delivery-contract 3.9–3.19. The target public origin and secrets come from its fresh runtime configuration rather than its backup.

Verification command: `python3 verification/test_ops_archive.py` exercises these actual commands against isolated real PostgreSQL and attachment volumes, checks restored IDs/state/bytes and rejects corrupted, unsafe, missing-store and populated-target partitions. Its local container fixture does not certify every inherited product API; the full evaluator separately checks those APIs. This command maps to OPS 3.7–3.13 and annex 1.15 and 3.9–3.19.

Operational limitations: Backup intentionally quiesces the application while capturing stores, and requires local Compose access. Restore supports a clean target using the same declared product schema, not arbitrary live database replacement or downgrade. Persistent product state may include password hashes and product-issued sessions; archives are sensitive operator artifacts with mode 0600. Runtime secrets supplied outside persistent state are not captured. Multi-host storage, object-store bytes outside the declared attachment volume, and interruption of restoration between PostgreSQL completion and attachment completion require further operational orchestration; a failed restore remains unavailable and should be retried into fresh stores.

Controlled-clock operational continuity: when a valid `BENCHMARK_NOW` is supplied, normal backup relaunch and clean restore obtain the actual durable workflow, execution and session clock high-water instants from PostgreSQL. They advance that boundary by locally measured monotonic elapsed time and recreate only the application with a private Compose override; source Compose and runtime files are not edited. The original supplied baseline is indexed in the manifest. Restore rejects an explicitly earlier baseline than that archived launch input, and malformed configured instants remain errors. Uncontrolled host-clock deployments retain the host clock. RFC3339Nano database instants are rounded upward only when translating to Python microsecond precision, so relaunch does not move behind the committed clock. Normal application startup rollback and malformed-input guards remain unchanged. This continuity policy addresses the declared operational restart and recovery commands, not arbitrary startup configuration changes.

Controlled-clock verification command: `python3 verification/test_ops_archive_product.py`. It builds this real product, launches isolated PostgreSQL/application/volumes, creates an actual workflow through the public API under a supplied clock, runs backup and clean restore, then authenticates the original session and compares account/workflow representations on both the source relaunch and target. It rejects deliberately earlier and malformed restore inputs. This command maps to OPS 3.4, 3.7–3.13 and annex 3.11–3.19. The separate `verification/test_ops_archive.py` checks raw store/unsafe-archive partitions. Neither local regression substitutes for the complete evaluator.

## FIN generated delivery and verification

FIN workorder3.1–3.3 and final-delivery-contract1.2–1.10,2.1–2.7: `./generate --write` regenerates public material and the complete `DELIVERY-MANIFEST.tsv`; `./generate --check` is read-only and returns nonzero for stale or damaged generated files, manifest hashes, membership or ordering. The manifest uses UTF-8, `path/sha256/classification` columns, lower-case actual byte hashes, ascending UTF-8 byte-order paths and every regular delivered file except itself. Symbolic links are not regular files. No source-equivalence to a different candidate is used for this check. Run regeneration after deliberately changing the delivered source or documentation; these commands do not contact undeclared internet services.

The actual Go ServeMux registrations and reachable handler method guards are the public definition used to generate `generated/public-api.json` and `generated/client.ts`. The running `/api/docs` serves the embedded identical definition; the generated client path/method types, parameter interpolation and HTTP calls use that same definition. Client calls retain ordinary cookie/explicit-header authority and do not bypass server validation. The generated client uses JSON value types and explicit method/path typing; it does not claim full request-field schema types. Dynamic prefix dispatch is represented by `{resource_path}` with `x-route-family`, and operation-specific nested branches are not independently enumerated. FIN annex2.1/2.2 therefore have an explicit remaining completeness limitation for nested operations, not an invented guarantee.

`generated/controlled-vocabularies.json` calls the actual compiled `vocabularies("EN")` used by the public server, with status/default-language labels. Translation and contextual-help artefacts are produced from the same embedded public/system catalogue bytes and actual `sysHelpContexts` used by the product. Server-saved publication changes remain ordinary runtime data rather than source generation inputs. Regeneration from unchanged delivered definitions is deterministic and has no time/ID fields.

FIN workorder3.6–3.7,4.2–4.4 and annex4.1–4.7: `python3 verification/verify_delivery.py --base-url "$APP_BASE_URL"` first checks generated delivery artefacts and then reads real health, `/api/docs`, public controlled vocabularies and all declared contextual-help keys. No response is synthesized; unexpected outcomes and connectivity failure return nonzero. `go test ./cmd/app -run TestFIN -count=1` checks native HTTP document/vocabulary correspondence and unsupported document methods. `go test ./...` is the repeatable assembled product test command. These verification commands disclose only status and operation names, not credential or business bodies. They do not certify every public journey, browser client matrix, WCAG review or all field-schema contracts.

No SHOULD provisions are present in the current FIN workorder or final-delivery-contract annex; `should_dispositions: []` records that disposition rather than promoting optional earlier requirements into mandatory outcomes. Inherited limitations and verification commands above remain applicable. This delivery replaces the earlier staged synthetic final-smoke endpoint with actual generated artefacts and public-surface evidence; there is no privileged evaluator-only success endpoint.

FIN annex1.3–1.10,2.7,4.1–4.3 verification: `python3 verification/test_fin_generated_delivery.py` executes the actual generation check on an isolated delivered-tree copy and rejects damaged client output, an unindexed regular file, incorrect manifest column order, and a generated symlink escaping the product root; the intact copy must verify before and after the partitions. It leaves the original delivery unchanged and produces no runtime credentials.

## Qualified cumulative verification index

This index preserves the inherited source identities rather than treating matching decimal numbers across work orders as the same requirement. All checks below describe their observed slice and retain the preceding limitations.

| Source work order or annex | Actual command / existing evidence index | Observation scope |
| --- | --- | --- |
| `02_SYS-CUMULATIVE/R/work-order.md` 13.1–13.40 | `go test ./cmd/app -run TestSYSPublication -count=1` | Actual draft, publication, rollback and restart relations; see Verification and public operations. |
| `05_AUT-CUMULATIVE/R/work-order.md` 3.1–3.6, 7.1–7.8, 12.1–12.7 | `go test ./cmd/app -run TestAUT -count=1` | Inherited automation observations indexed above; no full crash-window certification. |
| `08_WEB-CUMULATIVE/R/work-order.md` 3.1–3.3, 4.1–4.10, 5.4–5.11, 6.1–6.6, 7.1–7.8, 8.2–8.13 | `go test ./cmd/app -run TestWEB -count=1` | Existing browser/HTTP checks listed in WEB browser delivery; no full WCAG certification. |
| `09_C311-CUMULATIVE/R/work-order.md` 3.2–3.13, 4.1–4.4 | `go test ./cmd/app -run TestC311 -count=1`; City311 delivery sections above | Existing City311 source/API and declared delivery observation slices inherited from B; no universal semantic certification. |
| `10_OPS-CUMULATIVE/R/work-order.md` 3.4, 3.7–3.13; operations-delivery-contract annex 3.11–3.19 | `python3 verification/test_ops_archive_product.py` | Actual isolated store/archive/restore public identity checks; see OPS durable backup and recovery. |
| `11_FIN-CUMULATIVE/R/work-order.md` 3.1–3.3, 3.6–3.7, 4.2–4.4; final-delivery-contract annex 1.3–1.10, 2.7, 4.1–4.3 | `./generate --write`; `./generate --check`; `python3 verification/test_fin_generated_delivery.py`; `python3 verification/verify_delivery.py --base-url "$APP_BASE_URL"` | Actual generated material, manifest, negative corruption and public delivery checks described in FIN generated delivery and verification. |

FED signed-provider and CMP record permission regression commands and their bounded public surfaces remain in the preceding inherited verification sections. Their presence is an index, not a claim that every source provision has executable coverage or passes.
