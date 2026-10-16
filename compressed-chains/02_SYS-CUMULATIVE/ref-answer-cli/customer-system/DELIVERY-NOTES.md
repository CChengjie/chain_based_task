# City311 SYS delivery

The product is the Go service in this tree. PostgreSQL owns all durable product records. The City mail and identity services remain external.

```yaml
launch_command: "docker compose -p syscli-1015183951-product --env-file \"${CITY_ENV_FILE:-../../runtime/compose.env}\" up --build -d"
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
test_command: sh scripts/test.sh
seed_accounts:
  - login_identifier: streets.agent
    roles: ["service_agent"]
  - login_identifier: sanitation.agent
    roles: ["service_agent"]
  - login_identifier: streets.supervisor
    roles: ["supervisor"]
  - login_identifier: publicworks.manager
    roles: ["department_manager"]
  - login_identifier: platform.admin
    roles: ["platform_administrator"]
  - login_identifier: workflow.designer
    roles: ["workflow_designer"]
  - login_identifier: rosa.alvarez
    roles: ["constituent"]
  - login_identifier: linh.tran
    roles: ["constituent"]
provision_evidence:
  - provisions: ["1.1", "2.1", "2.2", "3.1", "3.2", "3.3"]
    evidence: "Dockerfile; docker-compose.yml; evidence/build.log"
  - provisions: ["4.1", "4.2", "4.3", "4.4"]
    evidence: "cmd/app/main.go; cmd/app/sys_store.go; evidence/bootstrap-tests.log"
  - provisions: ["6.1", "7.11", "9.1", "10.5"]
    evidence: "cmd/app/sys_accounts.go; cmd/app/sys_store.go; cmd/app/sys_test.go"
  - provisions: ["11.4", "11.9", "11.17", "11.22"]
    evidence: "cmd/app/sys_auth.go; evidence/federation-tests.log; evidence/lifecycle-tests.log"
  - provisions: ["12.1", "12.10", "13.6", "14.4"]
    evidence: "cmd/app/sys_auth.go; cmd/app/sys_content.go; evidence/federation-tests.log"
  - provisions: ["15.1", "16.1", "16.23", "17.15", "18.14"]
    evidence: "cmd/app/sys_audit.go; cmd/app/sys_mail.go; cmd/app/sys_attachments.go; evidence/database-tests.log"
  - provisions: ["19.1", "19.3", "19.6", "19.9", "19.13"]
    evidence: "migrations/003_sys.sql; cmd/app/sys_store.go; evidence/lifecycle-tests.log"
  - provisions: ["20.1", "20.2", "20.6", "20.8", "20.9"]
    evidence: "DELIVERY-NOTES.md; docs/requirements.md"
```

## Start and test

Prerequisites: Docker Compose, the supplied City services started on CITY_NETWORK, and the supplied runtime environment. For this workspace use the explicit City project syscli-1015183951-city. Run the declared launch command from this directory. For isolated local testing set CITY_ENV_FILE=../../local-test/compose.env before launching; APP_BASE_URL then uses port 28082. Do not remove PostgreSQL volumes to deploy updates.

Go 1.23 or newer runs the product tests with sh scripts/test.sh. To include PostgreSQL integration tests set DATABASE_TEST_URL to a dedicated test database; those two tests explicitly skip without it. Do not point database tests at a live product database. The test script automatically uses a disposable Go container when the host has no Go installation. When using that fallback, DATABASE_TEST_URL must be reachable from the container; the recorded full database test run used an explicitly attached test network.

Real HTTP integration: python3 scripts/integration.py --env-file ../../local-test/compose.env. Add --federation and supply CITY_FEDERATED_PASSWORD from the City test-account configuration for signed OIDC/SAML tests. A browser must resolve the supplied identity origin. The test script performs its DNS override in its own process only.

The supplied identity client allows the original port 18080. The isolated 28082 test instance was configured through its admin API to permit 28082 callbacks, without modifying runtime input files. The product always constructs callbacks from APP_BASE_URL.

Lifecycle checks: python3 scripts/lifecycle.py --env-file ../../local-test/compose.env --city-compose ../../runtime/city-services.yml --product-project syscli-1015183951-product --city-project syscli-1015183951-city. This intentionally stops/restarts only the named test services. Each subprocess and network call has a timeout.

Bootstrap checks: python3 scripts/bootstrap_checks.py --env-file ../../local-test/compose.env --project syscli-1015183951-product. The script launches disposable application containers with each active input omitted and checks redacted diagnostics.

## API conventions

Use POST /api/v1/session with login_identifier and password. Every seed account uses SEED_STAFF_PASSWORD at initial provisioning only. Preserve the returned city311_session cookie. GET /api/v1/session shows current capabilities. GET /api/v1/admin/accounts lists account IDs for authorized account administration.

PATCH draft objects with an If-Match header containing a quoted decimal version. Content/help translations use EN, ES and VI keys. Mail accepts recipients (array), subject, text_body, optional html_body/template_key and Idempotency-Key. Attachments use multipart/form-data with one file. API errors include error, message and retryable.

## Evidence and limits

See docs/requirements.md for the atomic requirement matrix, docs/design.md for implementation choices, docs/review.md for the final audit, and evidence/ for actual command results. Tests do not exhaustively prove every possible cryptographic attack or crash interleaving. SMTP cannot atomically commit an external acceptance and a PostgreSQL transaction; the acceptance-before-persistence crash window remains a documented limitation. Integration rotation rotates a product-managed credential, not the City-owned upstream password.

No source requirements, runtime configuration, or annex outside this product directory was changed. Test resources were scoped to this workspace.
