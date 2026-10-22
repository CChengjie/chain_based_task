# DATA Reference Delivery Notes

This delivery extends the supplied SYS implementation with a shared transactional
PostgreSQL data layer and one registered HTTP gateway. Embedded migrations run
before readiness. Existing SYS account identifiers, credential hashes, directory
changes, business timestamps and published history are retained on upgrade.
Declared model records and domain events commit in the same PostgreSQL transaction
as the existing business records. HTTP, CLI and workers acquire a PostgreSQL
advisory lock and refresh committed records before changing them, so a live server
observes CLI imports without being restarted.

Start the supplied City services first, attach the configured CITY_NETWORK, and
provide the deployment variables from the runtime inputs. The image compiles only
the source delivered in this tree. No future capability configuration is required.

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
  - GATEWAY_SINK_SECRET
  - OAUTH_AUDIENCE
  - EXPORT_PAGE_SIZE_DEFAULT
test_command: go test ./...
served_roots: [city311, gateway, documentation]
provision_evidence:
  - provisions: [3.1, 3.2, 3.3, 3.4]
    evidence: cmd/app/main.go, data_config.go, 12_sys_config.go and 01_fnd01.go validate active inputs before listening.
  - provisions: [4.1, 4.2, 4.3, 4.4, 4.5, 4.12, 4.13, 4.14, 4.15, 4.16, 4.17, 5.1, 5.3, 5.4, 5.5, 10.1, 10.2]
    evidence: cmd/app/data_dal.go, sys_storage.go and migrations/004_data_models.sql implement typed models and atomic state/event commits; data_dal_test.go tests rollback and concurrent process refresh.
  - provisions: [6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7, 6.8, 6.9, 6.10, 6.11, 6.12, 6.13, 6.14, 6.15]
    evidence: cmd/app/data_versions.go and data_lists.go; data_versions_test.go and data_lists_test.go cover resource revisions and list semantics.
  - provisions: [7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 7.9, 7.10, 14.1, 14.2, 14.3, 14.4, 14.5, 14.6, 14.7, 14.8]
    evidence: cmd/app/data_imports.go and data_import_validation.go; data_imports_test.go covers atomic asynchronous imports and convergence.
  - provisions: [8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7, 8.8, 8.9, 8.10, 8.11, 8.12, 8.13, 8.14, 8.15, 9.1, 9.2, 9.3, 9.4, 9.5, 9.10, 16.1, 16.2, 16.3, 16.4, 16.5, 16.6]
    evidence: cmd/app/data_gateway.go and data_gateway_routes.go register gateway behavior and generate documentation; data_gateway_test.go exercises public responses.
  - provisions: [11.1, 11.2, 11.3, 11.4, 11.5, 11.6, 11.7, 11.8, 11.9, 11.10, 11.11, 11.12, 11.13, 11.14, 11.15, 11.16]
    evidence: cmd/app/data_sink.go and data_sink_test.go implement and test signed reception, replay and retained receipts.
  - provisions: [12.1, 12.2, 12.4, 12.5, 12.6, 12.9, 12.10, 12.11, 12.14, 12.15, 13.1, 13.2, 13.5, 13.7, 13.8, 13.9, 13.10, 13.11, 13.13, 13.14, 13.15, 13.16]
    evidence: cmd/app/data_bearer.go, data_clients.go and data_exports.go; bearer and export tests exercise signed JWTs, scopes, snapshots, field sets and rate limits.
  - provisions: [15.1, 15.2, 15.3, 15.4, 15.5, 15.6, 15.7]
    evidence: cmd/app/data_cli.go reuses import/export validation and DAL; tests/data_upgrade.py exercises CLI while the HTTP server remains live.

```

Run the test command from this directory. See
`REQUIREMENT-CHECKLIST.md` for the item-by-item implementation limits and
`tests/VALIDATION.md` for executed verification evidence. Existing SYS tests remain
part of the suite; historical SYS acceptance is not evidence for untested DATA rules.

Attachment staging receipts can be resolved with
`POST /api/v1/portal/attachments/resolve`, using a JSON object with an
`attachment_token` string. A successful response is HTTP 200 with
`attachment_id`, `filename`, `media_type`, byte `size`, and RFC 3339 `expires_at`.
It returns neither the receipt token nor file content. The staging receipt expires
3,600 seconds after issuance. Anonymous staging receipts are bearer receipts;
account-bound receipts require a currently valid session for the owning active
account. Unknown or expired receipts return 404; an account-bound receipt without
a valid session returns 401; a different account returns 403. Denials contain no
attachment metadata. Resolving a receipt does not grant download authority,
consume it, renew its expiry, or allow it in place of an attachment ID.
`API-CAPABILITIES.json` describes this HTTP operation declaratively for clients.

OIDC issuer identifiers retain the supplied trailing slash, if any, for discovery
and exact signed-token issuer checks. Both canonical forms have real signed
protocol regression coverage.

The bearer export rate is 60 requests per integration client per minute. The image
supports `export accounts`, `export audit-events` with `--page-size`, `--page-token`
and `--updated-since`, and `import /path/to/document.json`. An export command emits
one page and its continuation token; it does not bind an HTTP listener. Import exits
successfully only after the persisted operation succeeds. Local command execution
requires access to the deployment environment and database credentials.

A session client's CSRF token is available from `GET /api/v1/session`; send it as
`X-CSRF-Token` for session mutations. Anonymous credential operations require the
APP_BASE_URL origin. Mutable resources expose a positive `version`; use its quoted
decimal value as `If-Match`. Account password, identifier, preference and legacy
permission changes share the account version. Draft edits advance publication
versions; publication and rollback append the next version without renumbering
existing history. Import documents are separately atomic operations.
