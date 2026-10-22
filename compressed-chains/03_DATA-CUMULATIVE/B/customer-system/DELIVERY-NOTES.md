# SYS Reference Delivery Notes

The Compose deployment builds the delivered Go source and runs it with PostgreSQL.
The external City network supplies SMTP and identity services. Set the runtime
variables from the supplied compose.env before launch. Startup runs the embedded,
ordered SQL migrations, imports earlier SYS JSON state once, provisions the City
directory and content without replacing existing records, and then becomes healthy.
Account, attachment, session, reset-token, settings and audit records have separate
PostgreSQL tables. Mutating HTTP responses are released only after their database
transaction commits. Stored audit records have no mutation API.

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
  - login_identifier: streets.agent
    roles: [service_agent]
  - login_identifier: sanitation.agent
    roles: [service_agent]
  - login_identifier: streets.supervisor
    roles: [supervisor]
  - login_identifier: publicworks.manager
    roles: [department_manager]
  - login_identifier: platform.admin
    roles: [platform_administrator]
  - login_identifier: workflow.designer
    roles: [workflow_designer]
  - login_identifier: rosa.alvarez
    roles: [constituent]
  - login_identifier: linh.tran
    roles: [constituent]
provision_evidence:
  - provisions: [4.1, 4.2, 4.3, 4.4]
    evidence: cmd/app/12_sys_config.go validates required startup inputs before opening the listener.
  - provisions: [3.1, 3.2, 3.3]
    evidence: docker-compose.yml declares the application, database, and city network.
  - provisions: [19.9, 19.10, 19.12, 19.13, 20.5]
    evidence: cmd/app/sys_storage.go and migrations apply ordered schema changes and import legacy state; cmd/app/sys_directory.go provisions the supplied City directory. cmd/app/sys_database_test.go exercises PostgreSQL persistence.
```

Run the test command from this directory. See
`REQUIREMENT-CHECKLIST.md` for the item-by-item implementation limits and
`tests/VALIDATION.md` for executed verification evidence.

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
