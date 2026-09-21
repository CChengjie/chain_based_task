# City311 data services and API gateway delivery notes

The declaration below is the machine-readable delivery record for work order DATA. It replaces the
people, access, and administration delivery's declaration; that delivery's `seed_accounts` key is not
among the top-level keys provision 17.2 fixes, so it is not carried forward. The provisioned accounts
themselves are unchanged and are still defined by `annexes/city-directory.json`.

This delivery adds the data-access layer, failure isolation, records and revisions, deterministic
lists, asynchronous operations, the API gateway and its served roots, the gateway protections, domain
events, signed sink reception, integration clients, the paged export API, import convergence, the
command-line operations, and the generated API description.

```yaml
launch_command: docker compose --env-file ../../runtime/compose.env up --build -d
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
test_command: make test
served_roots:
  - city311
  - gateway
  - documentation
provision_evidence:
  - provisions: ["1.1", "1.2", "1.3"]
    evidence: The whole delivered tree; server/app/routes.go registers every operation the accepted system served.
  - provisions: ["2.1", "2.2", "2.11"]
    evidence: Dockerfile; docker-compose.yml; server/app/store.go; server/app/city_state.go
  - provisions: ["2.3", "2.4", "2.5", "2.6"]
    evidence: server/app/server.go (health, prepareStore)
  - provisions: ["2.7", "2.8", "2.9", "2.10", "2.12", "2.13", "2.14", "2.15"]
    evidence: server/app/gateway.go (errorBoundary); server/app/logger.go; server/app/metrics.go; server/app/config.go
  - provisions: ["2.16", "2.17", "2.18", "2.19"]
    evidence: server/app/protections.go (authenticate, authorise); server/app/gateway.go (serveRoute)
  - provisions: ["2.20", "2.21"]
    evidence: server/app/sysdata/city-directory.json; server/app/sysdata/translation-catalogue.json; server/app/catalogue/translation-catalogue.json
  - provisions: ["3.1", "3.2", "3.3", "3.4"]
    evidence: server/app/config.go; server/app/server_test.go (TestNewConfigurationInputs)
  - provisions: ["4.1", "4.2", "4.3", "4.4", "4.5", "4.11", "4.12", "4.13", "4.14", "4.15", "4.16", "4.17", "4.18"]
    evidence: server/app/dal.go; server/app/dal_records.go; server/app/models.go
  - provisions: ["4.6", "4.7", "4.8"]
    evidence: server/app/dal_values.go; server/app/server_test.go (TestFieldTypeHandling, TestValidationEntriesFollowTheContract)
  - provisions: ["5.1", "5.3", "5.4", "5.5", "5.6"]
    evidence: server/app/dal_records.go (atomic); server/app/importer.go
  - provisions: ["6.1", "6.2", "6.3", "6.4", "6.5", "6.6"]
    evidence: server/app/data_http.go (expectedVersion, recordUpdate); server/app/dal_records.go (Update)
  - provisions: ["6.7", "6.8", "6.9", "6.14", "6.18", "6.19", "6.20", "6.21"]
    evidence: server/app/dal_records.go (List, ParseFilters, ParseSort); server/app/data_http.go (recordList)
  - provisions: ["6.10", "6.11", "6.12", "6.13", "6.15"]
    evidence: server/app/paging.go; server/app/server_test.go (TestPageTokensAreOpaqueAndRecognised)
  - provisions: ["6.16", "6.17", "6.22", "6.23", "6.24", "6.25", "6.26", "6.27", "6.28", "6.29"]
    evidence: server/app/dal_records.go (ParseFilters); server/app/data_http.go (recordList)
  - provisions: ["7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "7.7", "7.8", "7.9", "7.10"]
    evidence: server/app/operations.go; server/app/data_http.go (operationRead); server/app/importer.go (importHandler)
  - provisions: ["8.1", "8.2"]
    evidence: server/app/gateway.go (Gateway, Dispatch, serveRoute); server/app/routes.go
  - provisions: ["8.3", "8.4"]
    evidence: server/app/gateway.go (servedRoots, rootFor); server/app/server_test.go (TestServedRootsTable)
  - provisions: ["8.5", "8.6", "8.7", "8.8", "8.9", "8.10", "8.11", "8.12", "8.13", "8.14", "8.15"]
    evidence: server/app/gateway.go (errorBoundary); server/app/public.go (writeValidationError); server/app/server_test.go (TestStableErrorLists)
  - provisions: ["9.1", "9.2", "9.13", "9.14", "9.15", "9.16", "9.17", "9.18", "9.19", "9.20", "9.21"]
    evidence: server/app/protections.go (csrfToken, checkCSRF); server/app/city_federation.go; server/app/city_http.go (sessionRead)
  - provisions: ["9.3", "9.4", "9.5"]
    evidence: server/app/protections.go (applyCORS, writePreflight); server/app/server_test.go (TestCORSAdmitsOneOrigin)
  - provisions: ["9.6", "9.7", "9.8", "9.9"]
    evidence: server/app/protections.go (rateLimiter, checkRate); server/app/server_test.go (TestRateLimiter)
  - provisions: ["9.10", "9.11", "9.12"]
    evidence: server/app/protections.go (routeListing); server/app/gateway.go (serveRoute)
  - provisions: ["10.1", "10.2", "10.3", "10.4", "10.5", "10.6", "10.7", "10.8", "10.9", "10.10"]
    evidence: server/app/events.go; server/app/dal_records.go (CreateIn, Update, Delete); server/app/data_http.go (eventList, eventRedeliver)
  - provisions: ["11.1", "11.2", "11.3", "11.4", "11.5", "11.6", "11.7", "11.8", "11.9", "11.10", "11.11", "11.12", "11.13", "11.14", "11.15", "11.16"]
    evidence: server/app/sinks.go; server/app/server_test.go (TestSinkSignature)
  - provisions: ["12.1", "12.2", "12.3", "12.4", "12.5", "12.6", "12.7", "12.8", "12.9", "12.10", "12.11", "12.12", "12.13", "12.14", "12.15", "12.16"]
    evidence: server/app/clients.go; server/app/protections.go (authenticate, authorise); server/app/data_http.go (clientList, clientRevoke, clientReinstate)
  - provisions: ["13.1", "13.2", "13.3", "13.4", "13.5", "13.6", "13.7", "13.8", "13.9", "13.10", "13.12", "13.13", "13.14", "13.15", "13.16"]
    evidence: server/app/export.go; annexes/integration-boundary.md
  - provisions: ["13.11"]
    evidence: server/app/protections.go (publishedRatePerMinute, checkRate); server/app/routes.go
  - provisions: ["14.1", "14.2", "14.3", "14.4", "14.5", "14.6", "14.7", "14.8", "14.9", "14.10"]
    evidence: server/app/importer.go
  - provisions: ["15.1", "15.2", "15.3", "15.4", "15.5", "15.6", "15.7"]
    evidence: server/cmd/corteza/main.go; server/app/cli.go
  - provisions: ["16.1", "16.2", "16.3", "16.4", "16.5", "16.6"]
    evidence: server/app/apidocs.go; server/app/server_test.go (TestDescriptionIsReproducible)
  - provisions: ["17.1", "17.2", "17.3", "17.4", "17.5", "17.6", "17.7", "17.8", "17.9", "17.10"]
    evidence: DELIVERY-NOTES.md
  - provisions: ["18.1", "18.2", "18.3", "18.4", "18.5", "18.6", "18.7", "18.8", "18.9", "18.10", "18.11"]
    evidence: docker-compose.yml; mail-trust.crt; runtime/compose.env
```

`launch_command` runs from the delivered `B/customer-system/` directory, beside the work order's
supplied `runtime/` directory, after the City's own services have been started from
`runtime/city-services.yml` (provision 18.2).

## Resident import

The HTTP and command-line import paths accept the document fixed by `annexes/integration-boundary.md`:

```json
{"model":"resident_account","records":[{"email":"resident@example.gov","login_identifier":"resident.one","display_name":"Resident","contact_category":"RESIDENT"}]}
```

The resident email is the convergence key. `GET /api/v1/session` returns the session-bound token that
state-changing session operations repeat in `X-CSRF-Token`.
