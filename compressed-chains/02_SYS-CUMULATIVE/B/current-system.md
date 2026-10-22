# City311 current system

Description version: 2026.1

This document describes the product repository supplied with work order SYS and how it behaves today. It is a description of what the City has already accepted, not a statement of new obligations. Those are in `R/work-order.md`.

## Service setting

City311 will provide municipal non-emergency service and customer-relationship capabilities. The City receives the product source over a sequence of independently assessed deliveries. The current work order identifies the capability due in this delivery.

The City has accepted the server foundation. Nobody can yet sign in to City311, and the City's departments, districts, and staff are not represented in the product.

This delivery establishes the City's people and administration layer: the staff and constituent directory, the roles and scopes that decide who may do what, the ways people sign in and manage their credentials, the administrative control of the public brand, content, and help, the record of who changed what, the City's outbound mail, and the handling of files people attach.

## Product repository

The supplied product tree is `B/customer-system/`. It is the accepted foundation delivery.

The supplied product is an exact copy of the restored cumulative 01 reference.
Its Go server source and tests are under `cmd/app/`; `migrations/` contains
embedded, ordered SQL migrations; `annexes/translation-catalogue.json` carries
the supplied catalogue. The root holds the Dockerfile, Docker Compose file,
Go module files, and DELIVERY-NOTES.md.

The server provides the HTTP routes, startup configuration validation,
structured request logs, metrics, PostgreSQL migrations and provisioning,
public help and vocabularies, language preferences, and release identity.
These implementation paths describe the actual supplied tree; they do not
constrain the internal layout of a new implementation.

## How the accepted system is built and launched

The `Dockerfile` at the root of the tree builds the server image. The build accepts `BUILD_VERSION` as a build argument and embeds it in the executable; a build without an override uses `city311-development`. The build compiles the delivered product source and obtains its declared dependencies from their package sources. It reads nothing outside the delivered tree.

The image's entry point is the server executable. Invoking it with `version` prints the embedded build identity and a trailing newline, without starting the HTTP service.

The `docker-compose.yml` at the root of the tree brings up two services, `postgresql` and `application`, and nothing else. PostgreSQL data is held in a declared named volume, so recreating the `application` container preserves committed database contents. The `application` service receives the runtime's `DATABASE_URL`, `HTTP_ADDR`, `APP_BASE_URL`, `LOG_LEVEL`, `HTTP_METRICS`, `HTTP_METRICS_NAME`, `HTTP_METRICS_USERNAME`, and `HTTP_METRICS_PASSWORD`, and its image build receives `BUILD_VERSION`. The `postgresql` service receives `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`. The application's HTTP service is published at the host port `APP_PORT`, which is the port of `APP_BASE_URL`.

## Startup and configuration

At process start the application reads eight active inputs: `APP_BASE_URL`, `HTTP_ADDR`, `DATABASE_URL`, `LOG_LEVEL`, `HTTP_METRICS`, `HTTP_METRICS_NAME`, `HTTP_METRICS_USERNAME`, and `HTTP_METRICS_PASSWORD`. It validates every one of them syntactically before opening its listener. `APP_BASE_URL` must be an absolute `http` or `https` origin with a host and no user information, query, or fragment; `HTTP_ADDR` a TCP host-and-port whose port is between 1 and 65535; `DATABASE_URL` an absolute `postgres` or `postgresql` URL with a host and database name; `LOG_LEVEL` one of `debug`, `info`, `warn`, or `error`; `HTTP_METRICS` the value `true`; and the three remaining values non-empty.

A missing or malformed input ends the process with a non-zero status after writing one JSON object carrying `level` of `error`, `component` of `bootstrap`, `event` of `config_invalid`, and `input` naming the offending input. Other output may accompany it. A `DATABASE_URL` that is syntactically valid but unreachable does not end the process; it is treated as a dependency outage.

The server listens at `HTTP_ADDR`.

## Health and database availability

`GET /healthz` is public and returns UTF-8 JSON. When the system is well it answers HTTP 200 with `status` of `ok` and `database` of `ok`. A normal launch against an empty database reaches that state within 120 seconds, and configuration belonging to a capability that has not yet been delivered does not hold it back.

While PostgreSQL is unavailable the application keeps serving `GET /healthz`, answering HTTP 503 with an `error` of `TEMPORARILY_UNAVAILABLE`, a `retryable` of `true`, and a `message` identifying the database dependency. Health returns to HTTP 200 once PostgreSQL is available again.

## API errors

Any response of HTTP 400 or above below `/api/` is UTF-8 JSON carrying `error`, `message`, and `retryable`. An unmatched `GET` below `/api/v1/` answers HTTP 404 with `error` of `NOT_FOUND`, a non-empty `message`, and `retryable` of `false`.

## Correlation and logs

Every response carries a non-empty `X-Request-Id`. An incoming `X-Request-Id` of 1 to 64 ASCII letters, digits, periods, underscores, or hyphens is used as the correlation identifier; anything absent or outside that form is replaced by a server-generated one.

Every completed request writes one JSON log object carrying `time` as an RFC 3339 timestamp with an explicit offset, `level`, `component`, `event` of `request_completed`, `request_id`, `method`, `path`, and a numeric `status`. The `request_id` in that object is the one returned in the response header. These events go to the standard output or standard error of the `application` service.

## Metrics

With `HTTP_METRICS` set to `true`, `GET /metrics` is served under HTTP Basic authentication using `HTTP_METRICS_USERNAME` and `HTTP_METRICS_PASSWORD`. Wrong or absent credentials get HTTP 401; correct credentials get HTTP 200 in Prometheus text exposition format. The output carries the counter `chi_requests_total` with `code`, `method`, `path`, and `service` labels, where `service` is `HTTP_METRICS_NAME`, and the applicable counter rises as requests complete.

## Shutdown

On `SIGTERM` the application stops accepting new requests, gives an in-flight request a bounded opportunity to finish, and exits within 10 seconds under the supplied runtime.

## Storage, migrations, and provisioning

Product records are held in the supplied PostgreSQL database. Schema changes are applied by repeatable migrations, run automatically at startup. Applying them to an already migrated database preserves the existing records and their identifiers, and the deployment comes up healthy both against an empty database and against one migrated by an earlier launch. `GET /healthz` does not answer HTTP 200 until migrations and provisioning have finished.

A clean deployment provisions the published help content once. Restarting the application, recreating the `application` container, or running provisioning again neither duplicates nor replaces what has already been provisioned. While PostgreSQL is unavailable to migrations or provisioning, the application behaves as it does for any other database outage.

## Public help, vocabulary, and language

The application supports `EN`, `ES`, and `VI`, with `EN` as the default and the fallback. The City's translation catalogue, delivered inside the tree, is the source of the help content and of the status display labels.

`GET /api/v1/public/help/{help_key}` is public and serves eight help keys: `public_request_submission`, `anonymous_status_lookup`, `staff_triage`, `reassignment`, `bulk_update`, `workflow_authoring`, `report_creation`, and `branding_publication`. A help response is HTTP 200 and UTF-8 JSON carrying `help_key`, `context_key`, `language`, `content_language`, `content`, a positive integer `version`, and `updated_at` as an RFC 3339 timestamp with an explicit offset, where `content` is the catalogue text for that item's context key in `content_language`. An unknown help key answers HTTP 404 with `error` of `NOT_FOUND`.

`GET /api/v1/public/vocabularies` is public and answers HTTP 200 with `language` and `vocabularies`. The `vocabularies` member carries exactly `service_request_status`, `source_channel`, `origin_class`, `relationship_type`, `reminder_status`, `reminder_channel`, `language`, and `custom_field_type`, each listing its values in a fixed order. Each `service_request_status` item carries `value`, `label`, and `label_language`, where the label is the catalogue text for that status; every item of every other vocabulary carries `value` alone.

A help or vocabulary request may carry a `language` query parameter. A value of `EN`, `ES`, or `VI` selects that language; without one, the browser-session preference is used, or `EN` where none is set. The response reports the selected language as `language`. Where the catalogue has no text in the selected language, the English text is returned and `EN` is reported as the `content_language` or `label_language`.

`PATCH /api/v1/preferences/language` is public and takes a JSON body carrying `language`. A supported value answers HTTP 200 with that `language` and sets the `city311_language` cookie with `Path=/`, `HttpOnly`, `SameSite=Lax`, and no expiry attribute. A missing value answers HTTP 422 with `error` of `VALIDATION_ERROR`, a non-empty `message`, `retryable` of `false`, and an `errors` entry whose `field` is `/language` and whose `code` is `REQUIRED`; an unsupported value answers the same way with a `code` of `INVALID_VALUE`.

## What the accepted system does not have

The database holds the provisioned help content and the schema created by the delivered migrations. It holds no person, account, credential, session, role, department, district, brand, public content, audit record, message, or file.

Nothing in the delivered system authenticates a caller. Every served operation is public, and no operation distinguishes one caller from another beyond the browser language preference. Every path below `/api/v1/` other than the three named above is unmatched.

The application connects only to the supplied `postgresql` service. It holds no configuration for an identity provider, a mail service, or any other external system.

## Supplied material outside the product tree

The work order, the supplied runtime values, and the annexes reside outside the product tree. They provide delivery context, configuration, and City-supplied reference material; they contain no product implementation.

## Baseline provenance

This description derives from the original SYS current-system document. Its
repository-layout paragraph is updated for the cumulative delivery. The
product baseline is `01_FND-CUMULATIVE/ref-answer/customer-system`, copied
byte-for-byte to this task's `B/customer-system`. The predecessor work-order
and its accepted behavior govern continuity except where the current SYS
work-order explicitly changes it. `input-sources.json` at the task root
records the source documents, delivered input hashes, and baseline identity.
