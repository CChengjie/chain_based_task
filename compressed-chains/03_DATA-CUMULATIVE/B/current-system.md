# City311 current system

Description version: DATA baseline alignment 2026-10-16

The supplied baseline is the current 02 SYS reference copied into B/customer-system.
This description identifies available implementation, not blanket certification: the
02 evaluator records 43 active, 120 partial and 9 deferred applicable Contracts,
plus 5 superseded historical Contracts. Its verified subset does not prove every
SYS requirement. R/sources/current-system-original.md preserves the original
description unchanged. The DATA work order and original annexes remain the
authority for new behavior.

This document describes the product repository supplied with work order DATA and how it behaves today. It is a description of what the City has already accepted, not a statement of new obligations. Those are in `R/work-order.md`.

## Service setting

City311 will provide municipal non-emergency service and customer-relationship capabilities. The City receives the product source over a sequence of independently assessed deliveries.

The City has accepted the server foundation and the people, access, and administration layer. Staff and residents can sign in, the City's departments and districts are represented, the public brand, content, and help are administered, and the City can see who changed what.

Nothing in the accepted system yet holds a service request, and nothing the City's other systems can call reads City311 in bulk.

## Product repository

The supplied product tree is `B/customer-system/`. It is the accepted people, access, and administration delivery, which itself extends the accepted foundation.

It contains the built Go server source under `cmd/app/`, embedded ordered SQL migrations under `migrations/`, the container build at `Dockerfile`, the deployment at `docker-compose.yml`, product tests and lifecycle checks under `tests/`, annex content, and the SYS `DELIVERY-NOTES.md`. `go test ./...` runs the Go product tests from the delivered root. Historical files under `reference-slice/` are not the built implementation.

## Build, launch, and configuration

The `Dockerfile` builds the server image from the delivered source, accepting `BUILD_VERSION` as a build argument and embedding it; a build without an override uses `city311-development`. The build reads nothing outside the delivered tree. The image's entry point is the server executable, and invoking it with `version` prints the embedded identity and a newline without starting the HTTP service.

The root `docker-compose.yml` brings up `postgresql` and `application` and nothing else. PostgreSQL data is held in a declared named volume. The `application` service joins the City's external network and reaches the City's mail service and identity provider there.

At process start the application reads and syntactically validates its active inputs before opening its listener: the origin, listen address, database URL, log level, and metrics values from the foundation, and the session secret, seed password, mail values, and identity values from the accepted people layer. A missing or malformed input ends the process with a non-zero status after one JSON object carrying `level` of `error`, `component` of `bootstrap`, `event` of `config_invalid`, and `input` naming the offending input. An unreachable database, mail service, or identity provider does not end the process.

## Health, errors, correlation, metrics, and shutdown

`GET /healthz` is public and returns HTTP 200 with `status` and `database` of `ok` when well, and HTTP 503 with `error` of `TEMPORARILY_UNAVAILABLE`, `retryable` of `true`, and a `message` identifying the database while PostgreSQL is unavailable. It does not return 200 before migrations and provisioning finish.

Any response of HTTP 400 or above below `/api/` is UTF-8 JSON carrying `error`, `message`, and `retryable`, and an unmatched `GET` below `/api/v1/` answers HTTP 404 with `NOT_FOUND`. Every response carries a non-empty `X-Request-Id`, reusing a well-formed incoming value and generating one otherwise, and every completed request writes one JSON log object carrying that identifier with the method, path, and numeric status.

`GET /metrics` is served under HTTP Basic authentication and exposes `chi_requests_total` with bounded `code`, `method`, `path`, and `service` labels. On `SIGTERM` the application stops accepting requests, lets an in-flight request finish, and exits within 10 seconds.

## Storage, migrations, and provisioning

Product records are held in the supplied PostgreSQL database. Schema changes are applied by repeatable migrations run at startup, preserving existing records and their identifiers. A clean deployment provisions the published help content, the City's departments, council districts, staff accounts and their roles and scopes, the two resident accounts, and the draft brand and public content, each exactly once; repeating provisioning neither duplicates nor replaces what is there, and does not reset a password that has since been changed.

The current store uses PostgreSQL tables for accounts, attachments, audit, sessions, reset tokens and settings, with JSON representations for selected records. Startup applies ordered embedded migrations and imports legacy SYS state once. Request responses are buffered until the database transaction commits; a persistence failure restores the preceding in-memory snapshot and returns a dependency error. There is no DATA declared-model registry, generic typed model layer or resident import path.

## People, access, and administration

The system holds an account for each person who can sign in, carrying an opaque immutable identifier, an actor type of `staff` or `constituent`, a verified email, a display name, a preferred language, an active state, and a creation instant. A local account also carries a distinct login identifier of 3 to 64 letters, digits, dots, underscores, or hyphens; it is globally unique and compared in lowercase. Resident accounts also carry a contact category and an email opt-out value.

Staff carry roles from `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, and `workflow_designer`, with department and district membership that narrows what they can read. A change to roles, membership, or active state takes effect on the next authorisation check, including within an existing session.

Authority is decided on the server when an operation is attempted. A protected operation without a valid session answers HTTP 401 with `UNAUTHENTICATED`; an authenticated caller without authority answers HTTP 403 with `FORBIDDEN`; a denied operation changes nothing. `GET /api/v1/session` returns the current actor's projection with its roles, departments, districts, and capability names, and the capability list is a presentation aid rather than the enforcement.

Local sign-in, sign-out, password change, password reset, login-identifier change, OIDC and SAML sign-in, and account linking are all served under `/api/v1/`. Sessions are carried by the `city311_session` cookie with `Path=/`, `HttpOnly`, and `SameSite=Lax`, expiring after 30 minutes idle or eight hours after issue.

The platform administrator administers the brand record, the five public content records, and the eight help records through a draft, preview, publish, version, and rollback lifecycle with `If-Match` optimistic concurrency, and administers the identity and integration configuration without any secret being returned.

Every account creation, membership change, credential change, identity binding, publication, rollback, configuration change, and mail send writes an immutable audit event carrying the entity, the event type, the actor, the instant, the source channel, the correlation identifier, and the changed values. Audit events are read at `GET /api/v1/staff/audit-events` within the caller's scope, with `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`, and exported as CSV alongside a contact export.

Outbound mail goes through the City's mail service over authenticated SMTP with STARTTLS, with sanitised HTML, a stable delivery key, `Idempotency-Key` on every send, and a fixed retry schedule. Attachments are staged, validated for size, media type, and basename before storage, and released only to the account that staged them.

## What the accepted system does not have

There is no data-access layer, no declared data model, no general list, filter, sort, or paging mechanism, and no optimistic concurrency outside the administered brand, content, help, and identity records.

There is no general asynchronous operation resource with the DATA representation and read API. Mail delivery already uses accepted/pending delivery states and can return HTTP 202; these existing responses do not establish the DATA operation contract.

There is no API gateway in the sense of one registered request path: routes are registered individually. There is no cross-origin handling, no cross-site request forgery protection, no rate limiting, and no route listing.

There is no domain event, no event publication, no sink, and no signed reception of any kind other than the SAML assertion path.

There is no bearer token, no integration client, no scope, no export API, no import path, no command-line subcommand beyond `version`, and no generated API description.

The application connects only to the supplied `postgresql` service, the supplied mail service, and the supplied identity provider.

## Supplied material outside the product tree

The work order, the supplied runtime values, and the annexes reside outside the product tree. They provide delivery context, configuration, and City-supplied reference material; they contain no product implementation.
