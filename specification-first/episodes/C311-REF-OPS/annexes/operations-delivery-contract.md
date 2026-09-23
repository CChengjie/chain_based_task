# OPS episode-local delivery contract

Contract version: 2026.1-draft

Every numbered provision is independently addressable. Tables introduced by a provision are normative; each keyed row is independently addressable by its first-column value.

## 1. city311 system specification

**1.1** Every protected server operation MUST authenticate its request independently of browser presentation.

**1.2** Every protected server operation MUST authorise its request independently of browser presentation.

**1.3** A protected session API without a valid actor MUST return HTTP 401 `UNAUTHENTICATED`.

**1.4** A protected session API used by an actor without authority MUST return HTTP 403 `FORBIDDEN`.

**1.5** A public account or lookup flow MUST apply its privacy rule before returning identifying information.

**1.6** A session cookie MUST be `HttpOnly`.

**1.7** A session cookie MUST use `SameSite=Lax` or stricter.

**1.8** A production session cookie MUST be `Secure`.

**1.9** Administrator-authored rich HTML MUST be sanitised before storage or display.

**1.10** Public errors, audit payloads, generated browser assets, and ordinary logs MUST exclude passwords, tokens, connection strings, raw attachment content, and unnecessary personal data.

**1.11** Localised-label fallback MUST remain within the current deployment and tenant.

**1.12** Rich HTML, including administrator-authored content and composed mail, MUST be sanitised before storage or rendering to elements `p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a`, `table`, `thead`, `tbody`, `tr`, `th`, and `td`, with attributes limited to `href`, `title`, `colspan`, and `rowspan`.

**1.13** Application state MUST survive browser refresh.

**1.14** Committed application state MUST survive application-container restart when declared database and storage volumes are retained.

**1.15** A repeated migration MUST preserve stable identifiers, request numbers, ownership, relationships, attachment links, history, workflow definitions, and external mappings already present in the supplied system.

**1.16** An interrupted transaction MUST leave either the complete intended change or the prior committed state.


## 2. platform boundaries

**2.1** An existing documented client MUST continue to receive a representation it can process for the lifetime of the applicable contract version.

**2.2** An additive optional response field MAY be introduced compatibly.

**2.3** Removing or renaming an operation, changing a required field, narrowing an accepted value, or changing an established access or error semantic MUST require an express contract amendment.

**2.4** Generated server documents and generated client types MUST be projections of the same public definition.

**2.5** Regeneration from unchanged sources MUST produce equivalent output.


## 3. runtime and delivery contract

**3.1** A runtime input MUST be read when its relevant component starts.

**3.2** A secret runtime input MUST remain server-side.

**3.3** Required public runtime inputs and activation points MUST follow this table. Each row is independently addressable by input key.

| Input key | Meaning | Active from |
| --- | --- | --- |
| `APP_BASE_URL` | Public application origin | First HTTP delivery |
| `HTTP_ADDR` | Application listen address | First HTTP delivery |
| `BUILD_VERSION` | Build identity supplied to image builds | First source build |
| `DATABASE_URL` | PostgreSQL connection string | Persistent-store delivery |
| `LOG_LEVEL` | Minimum structured-log severity | Operational-diagnostics delivery |
| `HTTP_METRICS` | Prometheus endpoint activation | Operational-diagnostics delivery |
| `HTTP_METRICS_NAME` | Request-metric service label | Operational-diagnostics delivery |
| `HTTP_METRICS_USERNAME`, `HTTP_METRICS_PASSWORD` | Prometheus endpoint credentials | Operational-diagnostics delivery |
| `SESSION_SECRET` | City311 session signing or encryption secret | Session delivery |
| `BENCHMARK_TIMEZONE` | Business timezone; `America/New_York` | Time-aware delivery |
| `BENCHMARK_NOW` | Deterministic current instant | Scheduling delivery |
| `BENCHMARK_SEED` | Deterministic public dataset identity | Provisioning delivery |
| `CIVICWORKS_BASE_URL` | CivicWorks consumer origin | CivicWorks delivery |
| `CIVICWORKS_CALLBACK_BASE_URL` | Server-reachable callback origin | CivicWorks delivery |
| `CIVICWORKS_API_TOKEN` | CivicWorks consumer credential | CivicWorks delivery |
| `CIVICWORKS_WEBHOOK_SECRET` | CivicWorks callback signature secret | CivicWorks callback delivery |
| `BENCHMARK_RUN_ID` | External-state run boundary | First external fixture |
| `MAP_BASE_URL`, `MAP_API_TOKEN` | Mapping origin and credential | Mapping delivery |
| `OIDC_ISSUER_URL`, `OIDC_STAFF_CLIENT_ID`, `OIDC_PUBLIC_CLIENT_ID`, `OIDC_CLIENT_SECRET` | OIDC configuration | Federated identity delivery |
| `SAML_METADATA_URL`, `SAML_SP_ENTITY_ID` | SAML configuration | Federated identity delivery |
| `CRM_API_CLIENT_ID`, `CRM_API_CLIENT_SECRET` | Scoped CRM API fixture client | CRM integration API delivery |
| `WORKFLOW_OAUTH_TOKEN_URL`, `WORKFLOW_API_BASE_URL`, `WORKFLOW_CLIENT_ID`, `WORKFLOW_CLIENT_SECRET` | OAuth workflow target | Authenticated HTTP-action delivery |
| `MAIL_SMTP_HOST`, `MAIL_SMTP_PORT`, `MAIL_SMTP_USERNAME`, `MAIL_SMTP_PASSWORD` | Outbound mail transport | Mail delivery |
| `MAIL_API_BASE_URL`, `MAIL_API_TOKEN` | Mail observation service | Mail delivery |

**3.4** A malformed or missing active required input MUST prevent ready health.

**3.5** The application MUST emit an operator diagnostic for that input failure.

**3.6** An administration read MAY expose an effective non-secret input value.

**3.7** An administration read MAY expose a configured/not-configured indicator for a secret.

**3.8** An administration read MUST NOT expose a secret value.

**3.9** Application records MUST be persisted in PostgreSQL.

**3.10** Uploaded attachment bytes MUST use declared persistent storage.

**3.11** Restarting the application container with its declared storage retained MUST preserve accounts, requests, drafts, workflows, audit entries, attachments, reminders, queued recovery state, and integration mappings already delivered.

**3.12** A fresh composed deployment MUST initialise an empty PostgreSQL database to the usable state required by the current delivery.

**3.13** Recreating the application container with its declared PostgreSQL storage retained MUST preserve committed database contents.

**3.14** The launch command MUST start the application both with a clean database and with a database already migrated by an earlier launch or delivery.

**3.15** A schema change MUST use a declared repeatable migration.

**3.16** Reapplying a completed migration MUST preserve the valid database state.

**3.17** Migration from an earlier delivery MUST preserve:

  **(a)** stable record identifiers;

  **(b)** request numbers;

  **(c)** ownership and department or district membership;

  **(d)** constituent and staff relationships;

  **(e)** attachment links;

  **(f)** audit and public history;

  **(g)** workflow identity; and

  **(h)** external work-order identity.

**3.18** Required migrations MUST be applied automatically at startup or by a documented non-interactive startup step invoked by the composed runtime.

**3.19** Applying migrations to an already migrated database MUST preserve the existing record set and its identifiers.

**3.20** Provisioning MUST create its named public dataset once.

**3.21** Repeated provisioning MUST avoid duplicate users, roles, requests, workflows, and integration registrations.

**3.22** Database and storage mutations declared as one domain operation MUST commit together or leave the prior state.

**3.23** A clean provisioned deployment MUST contain the public seed supplied by the episode runtime for the capabilities already delivered.

**3.24** A clean launch MUST begin from the supplied public seed.

**3.25** A structured operational event MUST contain time, level, component, event name, and correlation identifier when applicable.

**3.26** A request correlation identifier MUST follow related queued and integration work.

**3.27** Public errors and ordinary logs MUST exclude passwords, tokens, cookie values, connection strings, raw attachments, full mail bodies, and identity assertions.

**3.28** An audit entry MUST retain the business facts required for accountability.

**3.29** An audit entry MUST exclude runtime secrets and binary content.

**3.30** A configuration error MUST fail before ready health.

**3.31** An HTTP client MUST continue to receive the established stable error for an accepted API operation.

**3.32** A metric label MUST exclude constituent name, email, request description, attachment name, and credential values.

**3.33** The application MUST expose a request-count metric when the metrics capability becomes active.

**3.34** The operational metrics endpoint MUST require the supplied metrics credentials.

**3.35** The common HTTP request counter MUST use `chi_requests_total` with `code`, `method`, `path`, and `service` labels.

**3.36** Graceful shutdown MUST stop acceptance of new work.

**3.37** Graceful shutdown MUST allow bounded in-flight work to settle.

**3.38** Graceful shutdown MUST leave unfinished queued work recoverable.

**3.39** Restart processing MUST NOT repeat a completed external side effect.
