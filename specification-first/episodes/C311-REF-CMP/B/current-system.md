# City311 current system

Description version: 2026.5

This document describes the product repository supplied with work order CMP and how it behaves today. It is a description of what the City has already accepted, not a statement of new obligations. Those are in `R/work-order.md`.

## Service setting

City311 will provide municipal non-emergency service and customer-relationship capabilities. The City receives the product source over a sequence of independently assessed deliveries.

The City has accepted the server foundation, the people, access, and administration layer, and the data services and API gateway beneath them. Staff and residents can sign in, the City's departments and districts are represented, the public surfaces are administered, the City can see who changed what, and the City's other systems can read City311 through a paged export and send it signed messages.

Nothing in the accepted system yet lets City staff shape the records City311 keeps.

## Product repository

The supplied product tree is `B/customer-system/`. It is the accepted data services and API gateway delivery, which extends the accepted people layer and the accepted foundation.

It contains the Go server source under `server/`, the container build at `Dockerfile`, the composed deployment at `docker-compose.yml`, the developer `Makefile`, the repository readme, the previous delivery's `DELIVERY-NOTES.md`, and an ignore rule for local build output.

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

Product data is reached through one data-access layer over a registered connection to the supplied database. The layer holds a declared data model for each kind of record, with fields typed `TEXT`, `INTEGER`, `DECIMAL`, `BOOLEAN`, `DATE`, `DATETIME`, `REFERENCE`, or `JSON`, each declaring whether it is required and whether it is unique. A value that is not valid for its type is rejected before it is stored. A model can gain a field, widen a field's type, and deactivate a field without losing stored values. Every persisted record carries a stable opaque identifier that never changes, and server-maintained creation and update instants.

A set of changes requested by an operation declared atomic is applied as one transaction. A failed schema change leaves the prior committed schema usable; a failed transactional change leaves the prior records usable and no partial record behind.

## People, access, and administration

The system holds an account for each person who can sign in, carrying an opaque immutable identifier, an actor type of `staff` or `constituent`, a verified email, a display name, a preferred language, an active state, and a creation instant. A local account also carries a distinct login identifier of 3 to 64 letters, digits, dots, underscores, or hyphens; it is globally unique and compared in lowercase. Resident accounts also carry a contact category and an email opt-out value.

Staff carry roles from `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, and `workflow_designer`, with department and district membership that narrows what they can read. A change to roles, membership, or active state takes effect on the next authorisation check, including within an existing session.

Authority is decided on the server when an operation is attempted. A protected operation without a valid session answers HTTP 401 with `UNAUTHENTICATED`; an authenticated caller without authority answers HTTP 403 with `FORBIDDEN`; a denied operation changes nothing. `GET /api/v1/session` returns the current actor's projection with its roles, departments, districts, and capability names, and the capability list is a presentation aid rather than the enforcement.

Local sign-in, sign-out, password change, password reset, login-identifier change, OIDC and SAML sign-in, and account linking are all served under `/api/v1/`. Sessions are carried by the `city311_session` cookie with `Path=/`, `HttpOnly`, and `SameSite=Lax`, expiring after 30 minutes idle or eight hours after issue.

The platform administrator administers the brand record, the five public content records, and the eight help records through a draft, preview, publish, version, and rollback lifecycle with `If-Match` optimistic concurrency, and administers the identity and integration configuration without any secret being returned.

Every account creation, membership change, credential change, identity binding, publication, rollback, configuration change, and mail send writes an immutable audit event carrying the entity, the event type, the actor, the instant, the source channel, the correlation identifier, and the changed values. Audit events are read at `GET /api/v1/staff/audit-events` within the caller's scope, with `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`, and exported as CSV alongside a contact export.

Outbound mail goes through the City's mail service over authenticated SMTP with STARTTLS, with sanitised HTML, a stable delivery key, `Idempotency-Key` on every send, and a fixed retry schedule. Attachments are staged, validated for size, media type, and basename before storage, and released only to the account that staged them.

## Data services and the API gateway

A concurrently mutable resource exposes a positive integer `version`, and a mutation carries the caller's expected version in `If-Match` as a quoted decimal. A missing expected version answers HTTP 428 with `EXPECTED_VERSION_REQUIRED`; a stale one answers HTTP 409 with `VERSION_CONFLICT` and a `current_version`, leaving the resource unchanged. A successful write advances the version.

The accepted APIs use several list forms. The audit-event operation accepts its established plain query parameters and returns `applied_filters` as an object. The integration-client, import, and sink-message reads return fixed collections and do not implement the generic filter, sort, and paging parameters. The event log uses its own cursor semantics. The data-layer record read at `GET /api/v1/data/models/{model}/records` uses the operators and envelope declared by that operation. The common list-filter form in the integration-boundary annex is available to later deliveries as a boundary contract; it is not a description of those inherited implementations.

An operation accepted for later completion answers HTTP 202 with an `operation_id`, readable at `GET /api/v1/operations/{operation_id}` by the actor that started it, carrying `kind`, `status` of `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, or `CANCELLED`, `progress`, `result`, `error`, and its timestamps. Operation records survive a restart.

Every operation is registered on one request path that applies correlation, authentication, authorisation, and the typed-error boundary in that order. The served boundary roots are `city311` at `/api/v1`, `gateway` at `/api/gateway`, and `documentation` at `/api/docs`; `system`, `compose`, `automation`, `federation`, and `discovery` answer HTTP 404. Errors below a served root use a fixed set of stable values and validation codes, with `errors` entries carrying an RFC 6901 `field` pointer and a `code`.

State-changing browser requests require a cross-site request forgery token. `GET /api/v1/csrf-token` returns the token and sets a matching `city311_csrf` cookie; a session-carrying write sends that token in `X-CSRF-Token` while returning both the session cookie and the CSRF cookie. The token also appears in the current-session response, but that response does not set the CSRF cookie. Cross-origin preflight is answered for the configured origin alone. Integration clients are rate limited, receiving HTTP 429 with `RATE_LIMITED` and a `Retry-After` header; health is never rate limited. A platform administrator reads the registered routes at `GET /api/gateway/routes`.

## Events, sinks, and integration

Every committed change to a record of a declared data model, other than the creation of an audit event or a domain event, appends a domain event to a durable log in the same transaction, readable only once that transaction commits. An event carries a stable logical event identifier, the resource type and identifier, a change kind of `CREATED`, `UPDATED`, or `DELETED`, the actor, and the instant. A failed transaction logs nothing. A platform administrator reads the log at `GET /api/gateway/events` in log order. The log survives a restart. The declared data models and their fields are listed at `GET /api/v1/data/models`, and every record carries creation and update instants, the update instant advancing on every committed change.

`POST /api/gateway/sink/{sink_key}` receives signed messages from the City's other systems. The signature is the hex HMAC-SHA256 of the timestamp, a period, and the raw body, checked before parsing and before anything is stored, with a 300-second timestamp window. A repeated `message_id` returns the original outcome and produces no second effect. A request that fails its signature or timestamp stores nothing. A request that passes them and then fails later processing keeps a receipt with a stable `receipt_id` and its outcome, its `message_id` null where none was supplied; receipts are listed for a platform administrator without their bodies.

Bearer tokens issued by the City's identity provider are accepted for the configured audience, validated for issuer, audience, signature, and expiry, and carry the scopes `service_requests.write`, `crm.export`, and `workflow.execute`. A missing scope answers HTTP 403 with `INSUFFICIENT_SCOPE`; an invalid client answers `INVALID_CLIENT`; an expired token answers `INVALID_TOKEN`. Sessions and bearer tokens are not interchangeable. A session-carrying `POST`, `PUT`, `PATCH` or `DELETE` uses the token-and-cookie flow described above; local sign-in, registration, password-reset request and confirmation, and account-link confirmation and decline carry no session and must instead present an `Origin` equal to the configured application origin, a missing `Origin` being refused; the OIDC callback is governed by its state value and the SAML callback by request correlation to a sign-in the deployment started; bearer requests are exempt. City311 keeps its own register of integration clients, identified by the token's `azp` claim; a client's authority is the scopes its token carries that its register entry also grants, and a platform administrator revokes or reinstates a client at `/api/v1/admin/integration-clients`, taking effect on its next request whatever the token's expiry. A clean deployment registers the client named by `OIDC_CLIENT_ID` (the supplied value is `city311-crm`) with the supported scope set. The identity provider's separate `city311-records-office` client is not automatically entered in the product register, so its token receives `INVALID_CLIENT` until an administrator registers that identifier.

`GET /api/v1/export/{entity}` serves `audit-events` and `accounts` to a client holding `crm.export`, ordered by stable identifier, accepting `page_size`, `page_token`, and `updated_since`, rate limited at 60 requests per client per minute, and audited. A paged export reads one snapshot, fixed at its first request before that request's audit event is written, so later pages neither gain nor lose records. A platform administrator imports resident accounts migrated from the City's previous system at `POST /api/v1/admin/imports`, as an asynchronous operation over a JSON document keyed by email, which validates every record before storing anything, reports the first invalid position as a JSON Pointer, converges on repetition, and never modifies an account an import did not create; imported residents hold no credential until they reset their password, and then sign in with the login identifier the import supplied. Each accepted import writes exactly one audit event when its operation finishes. The server image accepts `export` and `import` subcommands that apply the same validation without opening the listener. `GET /api/docs` describes the operations actually served, omits the unserved roots, and regenerates byte-identically.

## What the accepted system does not have

There is no namespace, module, field definition, or record in the composition sense. The data models the layer holds are those the delivered code declares; City staff cannot add or change one.

There is no page, layout, navigation tree, or chart. There is no record-level permission rule, no record revision history, and no record comment.

There is no attachment on a record: attachments exist only as the staged files the people layer introduced, bound to the account that staged them. There is no custom-field definition and no contact-category administration.

There is no workflow, no federation node, no report definition, and no browser implementation.

The `compose`, `system`, `automation`, `federation`, and `discovery` boundary roots answer HTTP 404.

The application connects only to the supplied `postgresql` service, the supplied mail service, and the supplied identity provider.

## Supplied material outside the product tree

The work order, the supplied runtime values, and the annexes reside outside the product tree. They provide delivery context, configuration, and City-supplied reference material; they contain no product implementation.
