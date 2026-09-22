# Work order FND: City311 server foundation

Status: current delivery

Work order version: 2026.2

The City requires the complete server foundation for City311: a source-built server component, its persistent PostgreSQL deployment, the operational diagnostics that must be in place before business APIs are introduced, a repeatable migration and provisioning foundation, and the localised public help and vocabulary on which the portal will be built. This work order, the accompanying B documents, the runtime documents, and the annex form the complete specification for this delivery.

The supplied runtime selects the application origin, the listen address, the database names and credentials, the value of `DATABASE_URL`, and the logging and metrics values used in this delivery. The City has also supplied its public translation catalogue as `annexes/translation-catalogue.json`.

## 1. Source delivery and launch

**1.1** The implementation MUST be delivered in `B/customer-system/`.

**1.2** The delivered source tree MUST be sufficient to build the runnable City311 server component.

**1.3** The source build MAY obtain ordinary declared build dependencies from their package sources.

**1.4** The source build MUST NOT obtain a prebuilt City311 or Corteza product executable as a substitute for compiling the delivered product source.

**1.5** A `Dockerfile` at the root of the delivered tree MUST build the server image in the supplied runtime.

**1.6** The server MUST use the `HTTP_ADDR` value supplied by the runtime as its listen address.

**1.7** The server image build MUST NOT read files outside the delivered tree.

**1.8** Annex content used by the application MUST be included in the delivered tree.

**1.9** Provision 1.7 constrains the files the build reads from the delivered tree; it does not restrict the build dependencies permitted by 1.3.

## 2. Release identity

**2.1** The server image build MUST accept `BUILD_VERSION` as a build argument.

**2.2** The server image build MUST embed the supplied `BUILD_VERSION` value in the resulting server executable.

**2.3** A build without a `BUILD_VERSION` override MUST use `city311-development`.

**2.4** The server image's default entry point MUST invoke the resulting server executable.

**2.5** Invoking that entry point with `version` MUST:

**(a)** print the embedded build identity; and

**(b)** terminate the output with a newline.

**2.6** Public health responses MUST exclude build identity.

## 3. Composed deployment

**3.1** A `docker-compose.yml` at the root of the delivered tree MUST support `docker compose up --build -d` with the runtime values of provision 14.1.

**3.2** The composed deployment MUST define a service named `postgresql`.

**3.3** The composed deployment MUST define a service named `application`.

**3.4** The composed deployment MUST start with only the `postgresql` and `application` services active.

**3.5** PostgreSQL data MUST use a declared named volume.

**3.6** The `application` service MUST use the supplied `DATABASE_URL` value for its PostgreSQL connection.

**3.7** The image build for `application` MUST receive the supplied `BUILD_VERSION` value.

**3.8** The `application` service MUST receive the supplied `HTTP_ADDR` value.

**3.9** The `application` service MUST receive the supplied `APP_BASE_URL` value.

**3.10** The `application` service MUST receive the supplied `LOG_LEVEL`, `HTTP_METRICS`, `HTTP_METRICS_NAME`, `HTTP_METRICS_USERNAME`, and `HTTP_METRICS_PASSWORD` values.

**3.11** The `postgresql` service MUST use the supplied `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` values.

**3.12** The composed deployment MUST publish the `application` service's HTTP service so that it is reachable at the supplied `APP_BASE_URL` origin.

**3.13** The supplied `APP_PORT` value is the host port at which the `application` service is published, and is the port of the supplied `APP_BASE_URL`.

## 4. Startup configuration

**4.1** The application MUST read the following active inputs when its process starts. Each row is independently addressable by input name.

| Input | Required form |
| --- | --- |
| `APP_BASE_URL` | An absolute `http` or `https` origin with a host and without user information, query, or fragment. |
| `HTTP_ADDR` | A TCP host-and-port listen address whose port is between 1 and 65535. |
| `DATABASE_URL` | An absolute `postgres` or `postgresql` URL containing a host and database name. |
| `LOG_LEVEL` | One of `debug`, `info`, `warn`, or `error`. |
| `HTTP_METRICS` | The Boolean value `true`. Any other value is malformed in this delivery. |
| `HTTP_METRICS_NAME` | A non-empty service label. |
| `HTTP_METRICS_USERNAME` | A non-empty metrics credential. |
| `HTTP_METRICS_PASSWORD` | A non-empty metrics credential. |

**4.2** The application MUST complete syntactic validation of every active input before opening its HTTP listener.

**4.3** A missing or malformed active input MUST cause the application process to exit with a non-zero status.

**4.4** The diagnostic for a missing or malformed active input MUST be one JSON object containing:

**(a)** `level` with value `error`;

**(b)** `component` with value `bootstrap`;

**(c)** `event` with value `config_invalid`; and

**(d)** `input` naming the invalid input.

**4.5** The invalid-configuration diagnostic MUST exclude the input value and all runtime credential values.

**4.6** Failure to connect to a syntactically valid `DATABASE_URL` MUST use the dependency-unavailability behavior in Section 5 rather than terminating the running process.

**4.7** Other output MAY accompany the diagnostic required by provision 4.4.

## 5. Health and database availability

**5.1** The running server MUST expose public `GET /healthz` using UTF-8 JSON.

**5.2** A healthy response MUST use HTTP 200.

**5.3** A healthy response MUST contain `status` with value `ok`.

**5.4** A healthy response MUST contain `database` with value `ok`.

**5.5** A normal launch against an empty database MUST become healthy within 120 seconds.

**5.6** Configuration for a capability scheduled after this delivery MUST NOT prevent the server from becoming healthy.

**5.7** The application process MUST continue serving `GET /healthz` while PostgreSQL is unavailable.

**5.8** `GET /healthz` MUST return HTTP 503 while PostgreSQL is unavailable.

**5.9** The unavailable-health body MUST contain:

**(a)** `error`;

**(b)** `message`; and

**(c)** `retryable`.

**5.10** The unavailable-health `error` value MUST be `TEMPORARILY_UNAVAILABLE`.

**5.11** The unavailable-health `retryable` value MUST be `true`.

**5.12** The unavailable-health `message` MUST identify the database dependency.

## 6. Typed API errors

**6.1** A response with a status of 400 or greater for a path below `/api/` MUST use UTF-8 JSON containing `error`, `message`, and `retryable`.

**6.2** An unmatched `GET` request below `/api/v1/` MUST return HTTP 404.

**6.3** The response under provision 6.2 MUST contain:

**(a)** `error` with value `NOT_FOUND`;

**(b)** a non-empty `message`; and

**(c)** `retryable` with value `false`.

**6.4** A public error MUST exclude runtime credentials, connection strings, stack traces, and absolute server file paths.

## 7. Correlation and structured logs

**7.1** Every HTTP response MUST contain a non-empty `X-Request-Id` header.

**7.2** An incoming `X-Request-Id` consisting of 1–64 ASCII letters, digits, periods, underscores, or hyphens MUST be used as the response correlation identifier.

**7.3** An absent or invalid incoming correlation identifier MUST be replaced with a non-empty server-generated identifier.

**7.4** Every completed HTTP request MUST produce one JSON log object containing:

**(a)** `time` as an RFC 3339 timestamp with an explicit offset;

**(b)** `level`;

**(c)** `component`;

**(d)** `event` with value `request_completed`;

**(e)** `request_id`;

**(f)** `method`;

**(g)** `path`; and

**(h)** numeric `status`.

**7.5** The `request_id` in the completion event MUST equal the corresponding response header.

**7.6** Ordinary logs MUST exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces, and absolute server file paths.

## 8. Request metrics

**8.1** The application MUST expose `GET /metrics` when `HTTP_METRICS` is `true`.

**8.2** `GET /metrics` MUST use HTTP Basic authentication with `HTTP_METRICS_USERNAME` and `HTTP_METRICS_PASSWORD`.

**8.3** Missing or incorrect metrics credentials MUST receive HTTP 401.

**8.4** Correct metrics credentials MUST receive HTTP 200 in Prometheus text exposition format.

**8.5** Metrics output MUST expose the counter `chi_requests_total` with `code`, `method`, `path`, and `service` labels.

**8.6** The `service` label under provision 8.5 MUST equal `HTTP_METRICS_NAME`.

**8.7** The applicable counter value MUST increase after the application completes an HTTP request.

**8.8** A metrics `path` label:

**(a)** MUST use a bounded route value; and

**(b)** MUST NOT contain a query string or unmatched caller-supplied path.

**8.9** Metric names, values, and labels MUST exclude runtime credentials, connection strings, request bodies, cookie values, authorization values, and constituent-supplied data.

## 9. Process shutdown

**9.1** On `SIGTERM`, the application MUST stop accepting new requests.

**9.2** The application MUST allow an in-flight request a bounded opportunity to finish.

**9.3** The application MUST exit within 10 seconds of receiving `SIGTERM` under the supplied runtime.

## 10. Persistence and operational boundaries

**10.1** Recreating the `application` container while retaining the `postgresql` service and its volume MUST preserve committed database contents.

**10.2** The unavailable-health response MUST exclude database credentials and connection strings.

**10.3** During normal execution, the application MUST make no network connection other than its connection to the supplied `postgresql` service.

## 11. Migrations and provisioning

**11.1** The application MUST store its product records in the supplied PostgreSQL database.

**11.2** Schema changes MUST be applied through repeatable migrations.

**11.3** Required migrations MUST be applied automatically at startup or by a documented non-interactive startup step invoked by the root `docker-compose.yml`.

**11.4** Applying migrations to an already migrated database MUST preserve the existing records and their identifiers.

**11.5** The deployment MUST become healthy both with an empty database and with a database migrated by an earlier launch.

**11.6** A clean deployment MUST provision the published help content in Section 12 exactly once.

**11.7** Restarting the application, recreating the `application` container, or repeating provisioning MUST NOT duplicate or replace provisioned help content.

**11.8** `GET /healthz` MUST NOT return HTTP 200 before migrations and provisioning have completed.

**11.9** While PostgreSQL is unavailable to migrations or provisioning, the application MUST follow provisions 5.7 through 5.12.

## 12. Localised help and public vocabulary

**12.1** The supplied translation catalogue MUST be the source of the help content and status display labels returned by the application.

**12.2** The application MUST support the languages `EN`, `ES`, and `VI`.

**12.3** `EN` MUST be the default and fallback language.

**12.4** The application MUST expose public `GET /api/v1/public/help/{help_key}` for each help key in this table. Each row is independently addressable by help key.

| Help key | Catalogue context key | Surface |
| --- | --- | --- |
| `public_request_submission` | `public.request.submit` | Public request submission |
| `anonymous_status_lookup` | `public.request.lookup` | Anonymous status lookup |
| `staff_triage` | `staff.request.triage` | Staff triage |
| `reassignment` | `staff.request.reassign` | Reassignment |
| `bulk_update` | `staff.request.bulk-update` | Bulk update |
| `workflow_authoring` | `admin.workflow.author` | Workflow authoring |
| `report_creation` | `staff.report.create` | Report creation |
| `branding_publication` | `admin.branding.publish` | Branding publication |

**12.5** A help response MUST use HTTP 200 and UTF-8 JSON containing:

**(a)** `help_key`;

**(b)** `context_key`;

**(c)** `language`;

**(d)** `content_language`;

**(e)** `content`;

**(f)** `version` as a positive integer; and

**(g)** `updated_at` as an RFC 3339 timestamp with an explicit offset.

**12.6** `content` MUST be the catalogue text for the help item's context key in `content_language`.

**12.7** An unknown help key MUST return HTTP 404 with `error` value `NOT_FOUND`, a non-empty `message`, and `retryable` value `false`.

**12.8** The application MUST expose public `GET /api/v1/public/vocabularies`.

**12.9** A vocabulary response MUST use HTTP 200 and UTF-8 JSON containing `language` and `vocabularies`.

**12.10** `vocabularies` MUST contain exactly these members, each listing its values in the order shown. Each row is independently addressable by vocabulary key.

| Vocabulary key | Values |
| --- | --- |
| `service_request_status` | `DRAFT`, `SUBMITTED`, `TRIAGED`, `ASSIGNED`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`, `REOPENED` |
| `source_channel` | `PORTAL_ANONYMOUS`, `PORTAL_AUTHENTICATED`, `STAFF_IN_PERSON`, `API` |
| `origin_class` | `EXTERNAL`, `INTERNAL` |
| `relationship_type` | `PRIMARY_REQUESTER`, `AFFECTED_RESIDENT`, `PROPERTY_OWNER`, `REPORTER`, `ORGANISATION_CONTACT` |
| `reminder_status` | `SCHEDULED`, `SNOOZED`, `COMPLETED`, `CANCELLED` |
| `reminder_channel` | `EMAIL`, `IN_APP` |
| `language` | `EN`, `ES`, `VI` |
| `custom_field_type` | `TEXT`, `INTEGER`, `DECIMAL`, `DATE`, `DATETIME`, `BOOLEAN`, `SINGLE_CHOICE`, `MULTI_CHOICE` |

**12.11** Each `service_request_status` item MUST contain `value`, `label`, and `label_language`.

**12.12** Each item of every other vocabulary MUST contain `value`.

**12.13** A status `label` MUST be the catalogue text for its status value in `label_language`.

**12.14** A help or vocabulary request MAY supply a `language` query parameter.

**12.15** A `language` query value of `EN`, `ES`, or `VI` MUST select that language.

**12.16** Without a supported `language` query value, the selected language MUST be the browser-session preference set under provision 12.19, or `EN` when no preference is set.

**12.17** A help or vocabulary response's `language` MUST identify the selected language.

**12.18** When the catalogue has no text in the selected language:

**(a)** the application MUST return the English text; and

**(b)** the application MUST identify `EN` as its `content_language` or `label_language`.

**12.19** The application MUST expose public `PATCH /api/v1/preferences/language` accepting a JSON body containing `language`.

**12.20** A supported `language` value MUST return HTTP 200 with UTF-8 JSON containing that `language`.

**12.21** A supported `language` value MUST set the `city311_language` cookie to that value with `Path=/`, `HttpOnly`, `SameSite=Lax`, and no `Expires` or `Max-Age` attribute.

**12.22** A missing `language` value MUST return HTTP 422 with:

**(a)** `error` value `VALIDATION_ERROR`;

**(b)** a non-empty `message`;

**(c)** `retryable` value `false`; and

**(d)** an `errors` array containing an entry with `field` value `/language` and `code` value `REQUIRED`.

**12.23** An unsupported `language` value MUST return the response in provision 12.22 with `code` value `INVALID_VALUE`.

## 13. Delivery notes

The delivery notes are read by City staff and by the acceptance process. Explanatory prose is welcome around the declared block; the block itself is what the acceptance process reads.

**13.1** The delivered tree MUST contain `DELIVERY-NOTES.md` at its root.

**13.2** The delivery notes MUST contain exactly one fenced `yaml` block whose top-level keys are `launch_command`, `health_endpoint`, `migrations`, `configuration_inputs`, `test_command`, and `provision_evidence`.

**13.3** `launch_command` MUST be the command that starts the deployment from the delivered tree.

**13.4** `health_endpoint` MUST be the path of the public health endpoint.

**13.5** `migrations` MUST be `automatic_at_startup` or `documented_startup_step`.

**13.6** `configuration_inputs` MUST list exactly the active inputs named in provision 4.1.

**13.7** `test_command` MUST be the command that runs the delivered product tests.

**13.8** `provision_evidence` MUST contain entries that each carry `provisions` and `evidence`, relating provisions of this work order to the delivered material that satisfies them.

**13.9** Every provision number in `provision_evidence` MUST exist in this work order.

## 14. Execution frame

This section states how the delivery is launched and observed, so that the obligations above are assessed under known conditions.

**14.1** The runtime values in `runtime/compose.env` are provided to the deployment at launch.

**14.2** The launch, including the command declared under provision 13.3, is performed from the root of the delivered tree.

**14.3** The operational events required by provisions 4.4 and 7.4 MUST be written to the standard output or standard error of the `application` service.

**14.4** For provisions 5.7 through 5.12, PostgreSQL is unavailable while the supplied `postgresql` service is stopped, and available again once it is started.

**14.5** The behavior required by provisions 5.7 through 5.12 MUST be observable within 30 seconds of that service stopping.

**14.6** Healthy status MUST return within 120 seconds of that service starting again.

Except where this work order fixes an interface, a value, or an observable outcome, implementation choices are open.
