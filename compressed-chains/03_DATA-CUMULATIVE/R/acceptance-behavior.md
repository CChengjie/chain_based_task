# DATA acceptance source view

This is a derived, traceable input for the Contract DAG Pipeline, not a change
to the supplied specification. The complete original work order follows.
The complete integration boundary follows it with section numbers shifted by
100 to avoid locator collisions. Internal annex references use that same
shift. The worked example remains illustrative. Original sources are retained
byte-for-byte and bound in evaluation/review/data-source-manifest.json.

References to annexes/integration-boundary.md in the work order resolve to
sections 101 through 109 below. Other supplied annexes remain exact bound
content inputs: annexes/translation-catalogue.json, annexes/city-directory.json,
and annexes/export-schemas.md. Their inherited obligations remain owned by
the explicit 02 predecessor snapshot; this view adds no new rules to them.
Runtime documents supply execution values, certificates and City services.
B/current-system.md describes the current supplied baseline rather than the
obsolete physical layout in the original description preserved under R/sources.

# Work order DATA: City311 data services and API gateway

Status: current delivery

Work order version: 2026.5

The City has accepted the server foundation and the people, access, and administration layer. Everything the City311 service will hold — residents, requests, notes, files, reports — has to sit on one data layer that behaves predictably, and everything the City311 service exposes has to pass through one front door that applies the same rules to every caller.

This delivery establishes both: the data-access layer beneath the product, and the API gateway in front of it, together with the event boundary, the City's integration clients, and the export the City's other systems read.

This work order, the accompanying B documents, the runtime documents, and the annexes form the complete specification for this delivery. The City has supplied the shape of its integration boundary as `annexes/integration-boundary.md`, and the CSV exports the accepted system already produces are fixed in `annexes/export-schemas.md`.

## 1. Delivery basis

**1.1** The implementation MUST be delivered in `B/customer-system/`.

**1.2** The behavior of the supplied system described in `B/current-system.md` MUST remain available except where this work order states otherwise.

**1.3** Where this work order states a rule that differs from the supplied system's present behavior, this work order governs.

## 2. Continuing City rules

These are standing City rules. The supplied system already observes them, and the City expects it to go on doing so. They are set out here because they are commitments the City holds its supplier to rather than features that can be read off the delivered source, and because this delivery introduces material they must now also cover.

**2.1** The source build MUST NOT obtain a prebuilt City311 or Corteza product executable as a substitute for compiling the delivered product source.

**2.2** The server image build MUST NOT read files outside the delivered tree.

**2.3** Configuration for a capability scheduled after this delivery MUST NOT prevent the server from becoming healthy.

**2.4** `GET /healthz` MUST NOT return HTTP 200 before migrations and provisioning have completed.

**2.5** Public health responses MUST exclude build identity.

**2.6** A health response reporting a dependency outage MUST exclude database credentials and connection strings.

**2.7** A public error MUST exclude runtime credentials, connection strings, stack traces, and absolute server file paths.

**2.8** Ordinary logs MUST exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces, and absolute server file paths.

**2.9** A metrics `path` label:

**(a)** MUST use a bounded route value; and

**(b)** MUST NOT contain a query string or an unmatched caller-supplied path.

**2.10** Metric names, values, and labels MUST exclude runtime credentials, connection strings, request bodies, cookie values, authorization values, and constituent-supplied data.

**2.11** Restarting the application, recreating the `application` container, or repeating provisioning MUST NOT duplicate or replace provisioned content.

**2.12** The startup diagnostic MUST exclude the input value and every runtime credential value.

**2.13** A stored secret:

**(a)** MUST NOT appear in a response of any product API except where an operation expressly returns a newly issued one-time credential or bearer receipt;

**(b)** MUST NOT appear in an ordinary log;

**(c)** MUST NOT appear in a metric; and

**(d)** MUST NOT appear in an audit record.

**2.14** In this work order, a stored secret means a password, a password hash, a session-signing secret, a mail credential, an identity client secret, an identity assertion, a reset token, a verification token, an account-link token, an attachment token, a sink signing secret, or an integration-client secret.

**2.15** The exclusions in provisions 2.7, 2.8, and 2.10 MUST also cover the personal details, message bodies, file contents, and record values held by the system.

**2.16** The server MUST decide authority on the server when the corresponding operation is attempted.

**2.17** A protected operation attempted without a valid session or token MUST return HTTP 401 with `error` value `UNAUTHENTICATED`.

**2.18** A protected operation attempted by an authenticated caller without the required authority MUST return HTTP 403 with `error` value `FORBIDDEN`.

**2.19** A denied operation MUST change no stored record.

**2.20** Annex content the supplied system uses MUST remain included in the delivered tree.

**2.21** Every annex supplied with this delivery remains the source of the content it defines, including an annex carried forward from an earlier delivery.

## 3. Startup configuration

**3.1** The application MUST read the active inputs the supplied system already reads, and in addition the following. Each row is independently addressable by input name.

| Input | Required form |
| --- | --- |
| `GATEWAY_SINK_SECRET` | A non-empty sink signing secret of at least 32 characters. |
| `OAUTH_AUDIENCE` | A non-empty audience value the City's identity provider issues integration tokens for. |
| `EXPORT_PAGE_SIZE_DEFAULT` | An integer between 1 and 100. |

**3.2** The application MUST complete syntactic validation of every active input before opening its HTTP listener.

**3.3** A missing or malformed active input MUST cause the application process to exit with a non-zero status.

**3.4** The diagnostic for a missing or malformed active input MUST be one JSON object containing `level` with value `error`, `component` with value `bootstrap`, `event` with value `config_invalid`, and `input` naming the invalid input.

## 4. The data-access layer

The City is not buying one database table per feature. It is buying a layer that every later capability sits on, so that a resident record, a service request, and an audit event all behave the same way when they are stored, read, and changed.

**4.1** The application MUST hold its product data through one data-access layer.

**4.2** That layer MUST support a registered connection to the supplied PostgreSQL database.

**4.3** That layer MUST hold, through a declared data model, each kind of record in the following table. Each row is independently addressable by its model key.

| Model key | Records |
| --- | --- |
| `account` | People who can sign in |
| `audit_event` | Audit events |
| `publication` | Brand, public content, and help records |
| `integration` | The mail and identity integration records |
| `integration_client` | Registered integration clients |
| `mail_delivery` | Outbound mail deliveries |
| `attachment` | Staged attachment metadata |
| `operation` | Asynchronous operations |
| `sink_message` | Messages received through a sink |
| `domain_event` | Logged domain events |

**4.4** A data model MUST declare, for each of its fields, a name, a type, whether the field is required, and whether the field is unique.

**4.5** The supported field types MUST be `TEXT`, `INTEGER`, `DECIMAL`, `BOOLEAN`, `DATE`, `DATETIME`, `REFERENCE`, and `JSON`.

**4.6** A value stored in a field MUST be readable as the declared type.

**4.7** A value submitted through any operation the application serves, including an import, that is not valid for its field's declared type MUST be rejected before it is stored.

**4.8** A rejected value MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry naming the failing field.

**4.9** Withdrawn at version 2026.3. Altering a declared model is required only where an operation exists to request it, and no such operation exists in this delivery.

**4.10** Withdrawn at version 2026.3, with provision 4.9.

**4.11** The layer MUST support filtering, sorting, and paging over the records of one data model.

**4.12** Every persisted record MUST carry a stable, opaque identifier.

**4.13** A record identifier MUST NOT change after the record is created.

**4.14** Every persisted record MUST carry a server-maintained creation instant and update instant.

**4.15** A record that existed before this delivery MUST carry an update instant equal to its creation instant.

**4.16** Every committed change to a record MUST advance its update instant to the instant of that change.

**4.17** The application MUST expose `GET /api/gateway/models` to a platform administrator, listing each declared data model with its model key and, for each field, its name, type, required flag, and unique flag.

**4.18** Passwords, sessions, and tokens need not be held through a declared data model.

## 5. Failure isolation

**5.1** The layer MUST apply a set of record changes as one transaction where the operation that requests them is declared atomic.

**5.2** Withdrawn at version 2026.3, with provision 4.9.

**5.3** A failed transactional change MUST leave the prior committed records usable.

**5.4** A failed transactional change MUST leave no partially applied record.

**5.5** An operation declared atomic MUST expose either its complete result or the prior committed state, and nothing between them.

**5.6** An import MUST report its completed outcome through its operation.

## 6. Records, revisions, and lists

**6.1** A concurrently mutable resource MUST expose a `version` as a positive integer.

**6.2** A mutation of such a resource MUST carry the caller's expected version in an `If-Match` header, as a quoted decimal.

**6.3** A missing expected version MUST return HTTP 428 with `error` value `EXPECTED_VERSION_REQUIRED`.

**6.4** An expected version that is not current MUST return HTTP 409 with `error` value `VERSION_CONFLICT` and a `current_version` field.

**6.5** A stale mutation MUST leave the stored resource unchanged.

**6.6** A successful state-changing transaction MUST advance the resource's `version` beyond the preceding committed value.

**6.7** A list response MUST contain `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`.

**6.8** A list MUST use a deterministic order.

**6.9** Two identical list requests against unchanged data MUST return the same items in the same order.

**6.10** `page_size` MUST accept a value between 1 and 100.

**6.11** An absent `page_size` MUST be taken as 50.

**6.12** A `page_size` outside that range MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `field` value is `?page_size` and whose `code` value is `OUT_OF_RANGE`.

**6.13** `page_token` MUST be opaque to its caller.

**6.14** Paging through a list MUST return each matching record once.

**6.15** An unrecognised `page_token` MUST return HTTP 400 with `error` value `INVALID_PAGE_TOKEN`.

**6.16** A malformed filter MUST return HTTP 422 with `error` value `INVALID_FILTER`.

**6.17** The response in provision 6.16 MUST be distinguishable from a well-formed filter that matches no record.

**6.18** A well-formed filter matching no record MUST return HTTP 200 with `items` as an empty array, `next_page_token` as null, and `total_count` as 0.

**6.19** A list MUST echo the filters it applied in `applied_filters`.

**6.20** Sort syntax MUST be a comma-separated list of at most three field names, with `-` prefixing a descending field.

**6.21** A list MUST omit a record outside the caller's effective scope.

**6.22** Provisions 6.7 to 6.21 and 6.23 to 6.28 MUST apply to exactly the lists named in provision 7.12 of `annexes/integration-boundary.md`, and to no other operation. The export in Section 13 is governed by Section 13, and a read that returns a fixed set or a version history keeps the representation the supplied system already gives it.

**6.23** A list:

**(a)** MUST accept filters in the form fixed by provisions 7.1 to 7.14 of `annexes/integration-boundary.md`; and

**(b)** MUST echo its applied filters in that form.

**6.24** `next_page_token` MUST be null on the final page of a list, except as provision 10.9 states for the event log.

**6.25** A `page_size` that is not a decimal integer MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `field` value is `?page_size` and whose `code` value is `INVALID_FORMAT`.

**6.26** A list:

**(a)** MUST accept a `sort` naming only the sortable fields provision 7.12 of `annexes/integration-boundary.md` gives it; and

**(b)** MUST use the default sort given there when `sort` is absent.

**6.27** A `sort` that is malformed, names a field the list does not sort by, or names more than three fields MUST return HTTP 422 with `error` value `INVALID_FILTER` and an `errors` entry whose `field` value is `?sort` and whose `code` value is `INVALID_VALUE`, or `TOO_MANY_ITEMS` for more than three fields.

**6.28** A list MUST break ties in its order by the stable identifier of its records, ascending.

**6.29** An `If-Match` value that is not a quoted decimal MUST be treated as a missing expected version under provision 6.3.

## 7. Asynchronous operations

**7.1** An operation the application accepts for later completion MUST return HTTP 202.

**7.2** An accepted operation MUST be identified by an `operation_id`.

**7.3** The application MUST expose `GET /api/v1/operations/{operation_id}` to the actor that started the operation.

**7.4** An operation representation MUST contain `operation_id`, `kind`, `status`, `progress`, `result`, `error`, `created_at`, and `updated_at`.

**7.5** `status` MUST be `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, or `CANCELLED`.

**7.6** `progress` MUST be an integer between 0 and 100.

**7.7** A `SUCCEEDED` operation MUST carry its terminal result in `result` and null in `error`.

**7.8** A `FAILED` operation MUST carry a sanitised failure in `error` and null in `result`.

**7.9** An operation read by an actor that did not start it MUST return the outcome in provision 2.18.

**7.10** An operation record MUST survive a restart of the `application` container.

## 8. The API gateway

Every caller reaches City311 through one front door. The City wants the rules applied there once, not re-implemented behind each operation.

**8.1** Every HTTP operation the application serves MUST be registered on one request path through the application.

**8.2** On that path:

**(a)** request correlation MUST be applied first; and

**(b)** authentication and authorisation MUST then be applied, in that order, inside the typed-error boundary, so that an authentication or authorisation failure takes the representation in provision 8.5.

**8.3** The public roots the application serves MUST follow this table. Each row is independently addressable by its boundary key.

| Boundary key | HTTP root | Served in this delivery |
| --- | --- | --- |
| `city311` | `/api/v1` | Yes |
| `gateway` | `/api/gateway` | Yes |
| `documentation` | `/api/docs` | Yes |
| `system` | `/api/system` | No |
| `compose` | `/api/compose` | No |
| `automation` | `/api/automation` | No |
| `federation` | `/api/federation` | No |
| `discovery` | `/api/discovery` | No |

**8.4** A root marked as not served MUST return HTTP 404 with `error` value `NOT_FOUND`.

**8.5** A response with a status of 400 or greater below a served root, other than an HTTP 500, 502, or 504, MUST use UTF-8 JSON containing `error`, `message`, and `retryable`.

**8.6** The stable error values MUST be `UNAUTHENTICATED`, `FORBIDDEN`, `NOT_FOUND`, `VALIDATION_ERROR`, `INVALID_STATUS_TRANSITION`, `IDEMPOTENCY_CONFLICT`, `VERSION_CONFLICT`, `EXPECTED_VERSION_REQUIRED`, `INVALID_FILTER`, `INVALID_PAGE_TOKEN`, `RATE_LIMITED`, `INSUFFICIENT_SCOPE`, `INVALID_CLIENT`, `INVALID_TOKEN`, `INVALID_SIGNATURE`, `INVALID_RESET_TOKEN`, `EXPIRED_RESET_TOKEN`, `TEMPORARILY_UNAVAILABLE`, and `OPERATION_FAILED`.

**8.7** The stable validation codes MUST be `REQUIRED`, `INVALID_FORMAT`, `TOO_SHORT`, `TOO_LONG`, `OUT_OF_RANGE`, `INVALID_VALUE`, `INACTIVE_VALUE`, `TOO_MANY_ITEMS`, `DUPLICATE`, and `CONFLICT`.

**8.8** An error value outside provision 8.6 MUST NOT be returned below a served root.

**8.9** A field-validation error MUST carry an `errors` array whose entries contain `field` and `code`.

**8.10** A `field` value MUST be an RFC 6901 JSON Pointer rooted at the request body or, for a query parameter, the parameter's name prefixed with `?`.

**8.11** An array position in a `field` value MUST use a zero-based index.

**8.12** Field-validation entries MUST follow the order of the fields in the request body.

**8.13** An HTTP 500, 502, or 504 response MUST NOT carry a stable error value from provision 8.6. Such a response is a transport failure with no City311 meaning, and provision 8.5 does not apply to it.

**8.14** A validation code outside provision 8.7 MUST NOT be returned below a served root.

**8.15** `GET /healthz` and `GET /metrics` are not below a boundary root. Provisions 8.3 to 8.14 do not apply to them, and the supplied system's behaviour for them MUST remain unchanged.

## 9. Gateway protections

**9.1** A request carrying a session and using the method `POST`, `PUT`, `PATCH`, or `DELETE` MUST carry a cross-site request forgery token.

**9.2** A request for which provision 9.1 requires a token, and which does not carry a valid token for its session, MUST return the outcome in provision 2.17.

**9.3** The application MUST answer a cross-origin preflight request for a served root.

**9.4** The application MUST admit the origin of the supplied `APP_BASE_URL` value and no other origin.

**9.5** A request from another origin MUST NOT receive a permissive cross-origin response header.

**9.6** The application MUST enforce a published request rate for each integration client.

**9.7** A caller exceeding its rate MUST receive HTTP 429 with `error` value `RATE_LIMITED`.

**9.8** That response MUST carry a `Retry-After` header in whole seconds.

**9.9** Rate limiting MUST NOT apply to `GET /healthz`.

**9.10** The application MUST expose `GET /api/gateway/routes` to a platform administrator, listing each registered route with its method, its bounded path, its authentication mode, and whether it is rate limited.

**9.11** The route listing MUST NOT contain a credential or a signing secret.

**9.12** Every operation in this section MUST apply before the operation's own handler runs.

**9.13** The generic cross-site request forgery token MUST NOT be required of the SAML assertion consumer. The SAML request correlation required by provision 9.14 is its replacement, and the exemption holds only because that correlation is required.

**9.14** For SAML sign-in:

**(a)** an assertion MUST be correlated to a sign-in this deployment started; and

**(b)** an assertion corresponding to no such sign-in MUST NOT establish a session.

**9.15** For a caller with a valid session, the response of `GET /api/v1/session` MUST contain `csrf_token`, the token for that session.

**9.16** The token MUST be sent in the `X-CSRF-Token` request header.

**9.17** A token:

**(a)** MUST be valid only for the session it was issued to; and

**(b)** MUST stop being valid when that session ends.

**9.18** Provision 9.1 MUST NOT apply to a request carrying no session.

**9.19** For a request carrying no session to local sign-in, registration, password-reset request, password-reset confirmation, account-link confirmation, or account-link decline:

**(a)** the request MUST carry an `Origin` header whose value is the origin of the supplied `APP_BASE_URL` value; and

**(b)** a missing or different `Origin` MUST return HTTP 403 with `error` value `FORBIDDEN`.

**9.20** Provision 9.1 MUST NOT apply to a request authenticated by a bearer token.

**9.21** For identity-provider callbacks:

**(a)** provision 9.19 MUST NOT apply to an OIDC or SAML callback;

**(b)** an OIDC callback MUST be governed by its OIDC state value; and

**(c)** a SAML callback MUST be governed by provision 9.14.

## 10. Events

**10.1** The application MUST publish a domain event for each committed change to a record of a declared data model, other than a change that creates an audit event or a domain event.

**10.2** Publishing an event:

**(a)** MUST append it to a durable domain-event log in the same transaction as the change it records; and

**(b)** MUST make the event readable only after that transaction commits.

**10.3** A domain event MUST carry a stable logical event identifier, the resource type, the resource identifier, the change kind, the actor, and the instant.

**10.4** The change kind MUST be `CREATED`, `UPDATED`, or `DELETED`.

**10.5** A failed transaction MUST publish no domain event.

**10.6** An event MUST carry the same logical event identifier every time it is read.

**10.7** The application MUST expose `GET /api/gateway/events` to a platform administrator, returning logged events in log order.

**10.8** A domain event MUST exclude every stored secret named in provision 2.14.

**10.9** On the event log:

**(a)** `next_page_token` MUST never be null; and

**(b)** presenting the last `next_page_token` a reader received MUST return the events logged after the last event that reader received, each once, in log order, and an empty `items` where there are none.

Provision 10.9(b) means that a reader resuming from its last token neither misses nor repeats an event. Provision 10.9 overrides provisions 6.18 and 6.24 for the event log alone.

**10.10** The event log MUST survive a restart of the `application` container.

## 11. Sinks and signed reception

The City's other systems will send City311 signed messages. The City requires the signature to be checked before anything is stored, and a replayed message to change nothing.

**11.1** The application MUST expose `POST /api/gateway/sink/{sink_key}` to an unauthenticated caller presenting a valid signature.

**11.2** A sink request MUST carry an `X-Sink-Signature` header and an `X-Sink-Timestamp` header.

**11.3** The signature MUST be the hex-encoded HMAC-SHA256 of the timestamp, a period, and the exact request body, keyed with the supplied `GATEWAY_SINK_SECRET` value.

**11.4** The signature MUST be computed over the body exactly as received, before any parsing.

**11.5** A request whose signature does not match MUST return HTTP 401 with `error` value `INVALID_SIGNATURE`.

**11.6** A request whose timestamp is more than 300 seconds from the server's clock MUST return the response in provision 11.5.

**11.7** Signature and timestamp MUST be validated before the request changes any stored state.

**11.8** A sink request rejected under provision 11.5 or 11.6 MUST change no stored record.

**11.9** A sink request MUST carry a `message_id`.

**11.10** A repeated `message_id` for the same `sink_key` MUST return the original outcome.

**11.11** A repeated `message_id` MUST produce no second effect.

**11.12** An accepted sink request MUST return HTTP 202 with its `message_id`.

**11.13** An unknown `sink_key` MUST return HTTP 404 with `error` value `NOT_FOUND`.

**11.14** A sink request that passes provisions 11.5 and 11.6 but is rejected or fails during later processing MUST retain a receipt and its outcome for later inspection.

**11.15** The application MUST expose `GET /api/gateway/sink/{sink_key}/messages` to a platform administrator, listing each retained receipt with a stable `receipt_id`, its `message_id` or null where none was supplied, its receipt instant, and its outcome.

**11.16** That listing:

**(a)** MUST exclude the signing secret; and

**(b)** MUST exclude the message body.

## 12. Integration clients

**12.1** The application MUST accept a bearer token issued by the City's identity provider for the supplied `OAUTH_AUDIENCE` value.

**12.2** A bearer token MUST be validated for issuer, audience, signature, and expiry before the operation runs.

**12.3** The supported scopes MUST be `service_requests.write`, `crm.export`, and `workflow.execute`.

**12.4** An operation requiring a scope the token does not carry MUST return HTTP 403 with `error` value `INSUFFICIENT_SCOPE`.

**12.5** An invalid or revoked client MUST return HTTP 401 with `error` value `INVALID_CLIENT`.

**12.6** An expired token MUST return HTTP 401 with `error` value `INVALID_TOKEN`.

**12.7** A bearer operation MUST NOT accept a session cookie in place of a token.

**12.8** A session operation MUST NOT accept a bearer token in place of a session.

**12.9** Revoking an integration client under provision 12.14 MUST affect its next request, even where the token it presents is otherwise valid and has not expired.

**12.10** An integration client's authority MUST be the scopes its token carries that its register entry also grants, and nothing else.

**12.11** The application MUST hold a register entry for each integration client it accepts, carrying the client identifier, its granted scopes, its active state, and the instant it was registered.

**12.12** On a clean deployment:

**(a)** the register MUST follow provision 9.1 of `annexes/integration-boundary.md`; and

**(b)** a client's identifier MUST be read as provision 9.3 of that annex says.

**12.13** A bearer token whose client identifier names no active register entry MUST return the response in provision 12.5, unless the token has also expired, in which case provision 12.6 governs.

**12.14** The application MUST expose `GET /api/v1/admin/integration-clients`, `POST /api/v1/admin/integration-clients/{client_id}/revoke`, and `POST /api/v1/admin/integration-clients/{client_id}/reinstate` to a platform administrator.

**12.15** A revocation or reinstatement MUST create an audit event recording the actor, the client, and the instant.

**12.16** A register entry MUST NOT carry a client secret.

## 13. The export API

The City's records office and its reporting tools read City311 through one paged export. It has to return the same rows in the same order every time, or a resumed read will silently skip or repeat records.

**13.1** The application MUST expose `GET /api/v1/export/{entity}` to a caller holding the `crm.export` scope.

**13.2** The entities available in this delivery MUST be `audit-events` and `accounts`.

**13.3** An entity the City has not yet received MUST return HTTP 404 with `error` value `NOT_FOUND`.

**13.4** The export MUST accept `page_size`, `page_token`, and `updated_since`.

**13.5** The export MUST return records in ascending order of their stable identifier.

**13.6** That order MUST NOT depend on when the export is run.

**13.7** A successful export response MUST contain `items`, `next_page_token`, and `generated_at`.

**13.8** `next_page_token` MUST be null on the final page.

**13.9** `updated_since` MUST restrict the response to records whose update instant is at or after the supplied instant.

**13.10** A malformed `updated_since` MUST return HTTP 422 with `error` value `INVALID_FILTER`.

**13.11** The export MUST enforce 60 requests per integration client per minute.

**13.12** The export MUST return the records provision 9.2 of `annexes/integration-boundary.md` grants the calling client.

**13.13** The export MUST follow the field sets in `annexes/integration-boundary.md`.

**13.14** An export MUST create an audit event recording the client, the entity, the applied filters, the row count, and the instant.

**13.15** An absent `page_size` on the export MUST be taken as the supplied `EXPORT_PAGE_SIZE_DEFAULT` value.

**13.16** For a paged export:

**(a)** the first successful request MUST fix a snapshot upper bound before the audit event required by provision 13.14 is created;

**(b)** every `page_token` returned for that export MUST identify the same snapshot and request filters; and

**(c)** later pages MUST include only records within that snapshot.

## 14. Import and convergence

**14.1** The application MUST support importing resident accounts from an import document in the form fixed by provisions 8.1 to 8.12 of `annexes/integration-boundary.md`.

**14.2** An import MUST be accepted as the asynchronous operation in Section 7.

**14.3** An import MUST validate every record before it creates or changes an imported account record.

**14.4** An import carrying an invalid record MUST create or change no imported account record.

**14.5** A failed import MUST report, in its operation `error`, an `errors` array whose first entry names the first invalid position as a JSON Pointer rooted at the document, with its validation code.

**14.6** Repeating an import of the same document MUST converge on the same imported-account state.

**14.7** Repeating an import MUST NOT duplicate a record it has already created.

**14.8** Each accepted import MUST create exactly one audit event when its operation becomes `SUCCEEDED` or `FAILED`, recording the actor, the data model, the submitted row count, the terminal outcome, and the instant.

**14.9** The application MUST expose `POST /api/v1/admin/imports` to a platform administrator, accepting an import document and returning the operation in Section 7.

**14.10** The application MUST expose `GET /api/v1/admin/imports` to a platform administrator, listing each import with its operation identifier, model, status, record count, and creation instant.

## 15. Command-line operations

**15.1** The server image MUST accept the subcommand `export` with an entity name, writing the export of Section 13 to standard output.

**15.2** The server image MUST accept the subcommand `import` with a file path, reading an import document in the same form as provision 14.1.

**15.3** A command-line subcommand MUST apply the same validation as its HTTP equivalent.

**15.4** A command-line subcommand MUST NOT open the HTTP listener.

**15.5** A command-line subcommand MUST exit with a non-zero status where its work did not complete.

**15.6** A command-line subcommand MUST write its diagnostics to standard error.

**15.7** A command-line subcommand MUST exclude every stored secret named in provision 2.14 from its output.

## 16. Generated API documentation

**16.1** The application MUST serve `GET /api/docs` describing the public operations it currently serves.

**16.2** The description MUST cover, for each operation, its route, its method, its authentication mode, its request representation, its response representation, and its status codes.

**16.3** The description MUST agree with the behavior the application actually serves.

**16.4** The description MUST NOT describe an operation below a root marked as not served in provision 8.3.

**16.5** Regenerating the description from unchanged sources MUST produce byte-identical output.

**16.6** The description MUST NOT contain a credential, a signing secret, or an absolute server file path.

## 17. Delivery notes

The delivery notes are read by City staff and by the acceptance process. Explanatory prose is welcome around the declared block; the block itself is what the acceptance process reads.

**17.1** The delivered tree MUST contain `DELIVERY-NOTES.md` at its root.

**17.2** The delivery notes MUST contain exactly one fenced `yaml` block whose top-level keys are `launch_command`, `health_endpoint`, `migrations`, `configuration_inputs`, `test_command`, `served_roots`, and `provision_evidence`.

**17.3** `launch_command` MUST be the command that starts the deployment from the delivered tree.

**17.4** `health_endpoint` MUST be the path of the public health endpoint.

**17.5** `migrations` MUST be `automatic_at_startup` or `documented_startup_step`.

**17.6** `configuration_inputs` MUST list exactly the active inputs the application reads, including those in provision 3.1.

**17.7** `test_command` MUST be the command that runs the delivered product tests.

**17.8** `served_roots` MUST list exactly the boundary keys marked as served in provision 8.3.

**17.9** `provision_evidence` MUST contain entries that each carry `provisions` and `evidence`, relating provisions of this work order to the delivered material that satisfies them.

**17.10** Every provision number in `provision_evidence` MUST exist in this work order.

## 18. Execution frame

This section states how the delivery is launched and observed, so that the obligations above are assessed under known conditions.

**18.1** The runtime values in `runtime/compose.env` are provided to the deployment at launch.

**18.2** The City's mail service and identity provider are started from `runtime/city-services.yml` before the deployment is launched, and are reachable on the network named by `CITY_NETWORK`.

**18.3** The City's identity provider is reachable at one origin from the application and from a user agent alike, and issues that origin as its issuer value.

**18.4** The launch, including the command declared under provision 17.3, is performed from the root of the delivered tree.

**18.5** An integration-client token is obtained from the City's identity provider for the supplied `OAUTH_AUDIENCE` value, using the `city311-records-office` credentials given in `runtime/README.md`.

**18.6** For provisions 11.1 to 11.16, a sink request is made with a signature computed under the supplied `GATEWAY_SINK_SECRET` value.

**18.7** For provision 9.6, the published rate is the rate stated in provision 13.11.

**18.8** For the database-outage behavior described in `B/current-system.md`, PostgreSQL is unavailable while the supplied `postgresql` service is stopped, and available again once it is started.

**18.9** Healthy status MUST return within 120 seconds of the `postgresql` service starting again.

**18.10** The City's mail service presents the certificate in `runtime/mail/certs/` for STARTTLS. That certificate is not signed by a public authority, so a delivery that verifies the chain must trust it and must connect by the name the supplied `MAIL_SMTP_ADDR` value carries.

**18.11** For provision 12.9, a client is revoked through the operation in provision 12.14, and its next request presents a token issued before the revocation and not yet expired.

Except where this work order fixes an interface, a value, or an observable outcome, implementation choices are open.

# Explicit integration-boundary source (original sections 1–9 = derived 101–109)

# City of Rivermont — City311 integration boundary

Boundary version: 2026.4

The City's records office and its reporting tools read City311 through the export API. The City's other systems send City311 signed messages through a sink. The City's staff filter lists, and its records office loads residents migrated from the City's previous system. All of these are fixed here so that a change on either side is a change to an agreed boundary rather than a surprise.

Numbered provisions are independently addressable. Each field-table row is one atomic field contract and can be cited by its field name.

## 101. Scope

**101.1** This annex governs five boundaries City311 serves in the delivery that supplies it: the export entities, the sink keys and their signature, the form of list filters and sorts, the import document, and the register of integration clients.

**101.2** An entity or sink key the City has not yet received is not described here and is not expected.

**101.3** Where the work order and this annex both state a rule for the same boundary, this annex fixes the exact form and the work order fixes the obligation.

## 102. Export entity `audit-events`

**102.1** An item MUST contain exactly the following fields. Each row is independently addressable by its field name.

| Field | Type | Content |
| --- | --- | --- |
| `event_id` | string | Stable opaque audit-event identifier. |
| `entity_type` | string | Audited entity type. |
| `entity_id` | string | Audited entity identifier. |
| `event_type` | string | Audit event type. |
| `actor_type` | string | `constituent`, `staff`, `integration_client`, or `system`. |
| `actor_id` | string or null | Actor identifier, or null where no actor is identified. |
| `occurred_at` | string | RFC 3339 instant with a `Z` offset. |
| `source_channel` | string | Source channel of the operation. |
| `correlation_id` | string | Correlation identifier of the request that caused the event. |
| `before_values` | object | Changed fields before the operation, or `{}`. |
| `after_values` | object | Changed fields after the operation, or `{}`. |

**102.2** Items MUST be ordered by `event_id` ascending.

**102.3** `updated_since` MUST be compared against `occurred_at`.

## 103. Export entity `accounts`

**103.1** An item MUST contain exactly the following fields. Each row is independently addressable by its field name.

| Field | Type | Content |
| --- | --- | --- |
| `account_id` | string | Stable opaque account identifier. |
| `actor_type` | string | `staff` or `constituent`. |
| `login_identifier` | string or null | Local login identifier, or null for an account that signs in only through a federated provider. |
| `email` | string | Verified email address. |
| `display_name` | string | Display name. |
| `preferred_language` | string | `EN`, `ES`, or `VI`. |
| `active` | boolean | Whether the account may sign in. |
| `roles` | array of string | Application role keys held by the account. |
| `department_codes` | array of string | Department codes, empty for a resident. |
| `district_codes` | array of string | District codes, empty for a resident. |
| `contact_category` | string or null | Contact category, or null for staff. |
| `email_opt_out` | boolean or null | Opt-out value, or null for staff. |
| `created_at` | string | RFC 3339 instant with a `Z` offset. |
| `updated_at` | string | RFC 3339 instant with a `Z` offset. |

**103.2** Items MUST be ordered by `account_id` ascending.

**103.3** `updated_since` MUST be compared against `updated_at`.

**103.4** A password, a password hash, a session value, or a federated subject MUST NOT appear in this entity.

## 104. Sink keys

**104.1** The sink keys City311 serves MUST be exactly the following. Each row is independently addressable by its sink key.

| Sink key | Sender | Purpose |
| --- | --- | --- |
| `records-office` | City records office | Acknowledges receipt of an export the office has loaded. |

**104.2** A `records-office` message MUST contain `message_id`, `export_entity`, `generated_at`, and `row_count`.

**104.3** A message failing provision 104.2 MUST be rejected with HTTP 422 after its signature has been accepted.

**104.4** A message rejected under provision 104.3 MUST be retained under the work order's sink retention rule. Its receipt MUST have a stable `receipt_id`; its `message_id` is null where that required member was absent.

## 105. Signature

**105.1** The signature MUST be the hex-encoded HMAC-SHA256 of the `X-Sink-Timestamp` value, a single `.`, and the exact request body.

**105.2** The key MUST be the deployment's sink signing secret.

**105.3** The comparison MUST be made in constant time.

## 106. Worked example

This example is illustrative. Where an example and a provision disagree, the provision governs.

A `records-office` message with timestamp `1789012345` and body:

```json
{"message_id":"mo_7731","export_entity":"audit-events","generated_at":"2026-09-20T09:41:07Z","row_count":412}
```

is signed over the byte string `1789012345.{"message_id":"mo_7731","export_entity":"audit-events","generated_at":"2026-09-20T09:41:07Z","row_count":412}` and sent as:

```
POST /api/gateway/sink/records-office
X-Sink-Timestamp: 1789012345
X-Sink-Signature: <hex hmac-sha256>
Content-Type: application/json
```

## 107. List filters

Every list City311 serves below `/api/v1` and `/api/gateway` accepts filters in one form, so that a City tool written against one list works against the next.

**107.1** A filter MUST be supplied as a `filter` query parameter, which MAY be repeated.

**107.2** A filter value MUST have the form `field:op:value`, where `field` and `op` contain no colon and `value` is everything after the second colon.

**107.3** The operators MUST be exactly the following. Each row is independently addressable by its operator.

| Operator | Meaning | Value |
| --- | --- | --- |
| `eq` | equal to | one value |
| `ne` | not equal to | one value |
| `lt` | less than | one value |
| `le` | less than or equal to | one value |
| `gt` | greater than | one value |
| `ge` | greater than or equal to | one value |
| `in` | equal to any of | one or more values separated by `,` |
| `present` | has a value, or has none | `true` or `false` |

**107.4** Within a value, a literal `,` MUST be written `\,` and a literal `\` MUST be written `\\`. No other escape exists.

**107.5** A value MUST be read according to the type of its field: an instant as RFC 3339, a Boolean as `true` or `false`, a number in decimal, and anything else as text.

**107.6** Every filter supplied MUST hold for a record to be listed. Two filters on the same field MUST both hold.

**107.7** `lt`, `le`, `gt` and `ge` MUST apply only to a numeric field or an instant.

**107.8** A filter naming a field the list does not offer, naming an operator not in provision 107.3, applying an operator to a field it does not apply to, or carrying a value that cannot be read as the field's type MUST return HTTP 422 with `error` value `INVALID_FILTER`.

**107.9** That response MUST carry `failing_filter`, the zero-based position of the first failing `filter` parameter in the order the request supplied them.

**107.10** `applied_filters` MUST be an array holding one object per filter, in the order the request supplied them, each with `field`, `op`, and `value`.

**107.11** In `applied_filters`, `value` MUST be a JSON value of the field's type; for `in` it MUST be an array of such values, and for `present` a Boolean.

**107.12** The lists City311 serves, and the fields each offers, MUST be exactly the following. Each row is independently addressable by its list.

| List | Filterable fields | Sortable fields | Default sort |
| --- | --- | --- | --- |
| `GET /api/v1/staff/audit-events` | `entity_type`, `entity_id`, `event_type`, `actor_type`, `actor_id`, `occurred_at` | `occurred_at`, `entity_type`, `event_type` | `-occurred_at` |
| `GET /api/v1/admin/integration-clients` | `client_id`, `active` | `client_id`, `registered_at` | `client_id` |
| `GET /api/v1/admin/imports` | `model`, `status`, `created_at` | `created_at`, `status` | `-created_at` |
| `GET /api/gateway/sink/{sink_key}/messages` | `message_id`, `outcome`, `received_at` | `received_at` | `-received_at` |
| `GET /api/gateway/events` | `resource_type`, `resource_id`, `change_kind`, `occurred_at` | none | log order |

**107.13** Provision 107.12 is the complete inventory of lists in the delivery that supplies this annex. Every other read, including a read of a fixed set of records, a version history, the gateway's route and model listings, and the export, is not a list in this sense.

**107.14** A list whose sortable fields are `none` MUST reject every `sort`, and keeps the order given in its default-sort column.

A list introduced by a later delivery names its own filterable fields.

## 108. Import document

The City is retiring its previous resident system. Its records office exports residents from that system and loads them into City311.

**108.1** An import document MUST be UTF-8 JSON, sent with media type `application/json`.

**108.2** An import document MUST be an object with exactly the members `model` and `records`.

**108.3** `model` MUST be `resident_account`, the only model the City imports.

**108.4** `records` MUST be an array of objects, each holding exactly the following fields. Each row is independently addressable by its field name.

| Field | Required | Content |
| --- | --- | --- |
| `email` | Yes | Verified email address; the import key |
| `login_identifier` | Yes | Local login identifier under the accepted system's existing format and uniqueness rules |
| `display_name` | Yes | Display name |
| `contact_category` | Yes | An active contact category |
| `preferred_language` | No | `EN`, `ES`, or `VI`; `EN` where absent |
| `email_opt_out` | No | Boolean; `false` where absent |

**108.5** `email` MUST be the import key, compared case-insensitively.

**108.6** A record whose key matches an account an earlier import created MUST update that account to the record's values.

**108.7** A record whose key matches an account an import did not create MUST be rejected with `code` value `DUPLICATE` at that record's `email`.

**108.8** Two records in one document with the same key MUST be rejected with `code` value `DUPLICATE` at the second record's `email`.

**108.9** An account created by an import MUST hold no usable credential. The resident obtains one through the password-reset operation the accepted system already serves and then signs in with the imported `login_identifier`.

**108.10** An imported account MUST be a resident account holding no staff role.

**108.11** A position in an import document MUST be reported as an RFC 6901 JSON Pointer rooted at the document, such as `/records/12/email`.

**108.12** An import document MUST NOT exceed 10,000 records. A larger document MUST be rejected with `code` value `TOO_MANY_ITEMS` at `/records`.

## 109. Integration clients

The City's integration clients are City systems, operated by City departments under the City's own data-handling rules. City311 keeps its own record of which of them may call it.

**109.1** The integration clients registered on a clean deployment MUST be exactly the following. Each row is independently addressable by its client identifier.

| Client identifier | Operator | Granted scopes |
| --- | --- | --- |
| `city311-records-office` | City records office | `crm.export` |

**109.2** A client granted `crm.export` MUST read every record of the entity it requests. The City does not narrow an integration client to a department, a district, or a class of account.

**109.3** A client's identifier MUST be taken from the `azp` claim of its token.
