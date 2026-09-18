# City311 runtime and delivery contract

Status: proposed authoring companion contract

Distribution: excluded from implementation-agent input

Global provision prefix: `RUNTIME` (for example, `RUNTIME-2.1.1`).

Numbered provisions are independently addressable. A lettered list under one provision identifies separately addressable effects of one operation. A keyed table row can be cited as `section [key]`.

## 1. Source delivery and build identity

**1.1.1** The delivered source tree MUST be sufficient to build every delivered application component. <!-- ID: RUNTIME-1.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.1.2** A product build MAY obtain ordinary declared build dependencies when the supplied build environment permits access to their package sources. <!-- ID: RUNTIME-1.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.1.3** A product build MUST NOT obtain a prebuilt City311 or Corteza product executable as a substitute for compiling the delivered product source. <!-- ID: RUNTIME-1.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.1.4** A product build MUST NOT read files outside the delivered source tree. <!-- ID: RUNTIME-1.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.5** Delivery-supplied content that the product uses at build or run time MUST be included in the delivered source tree. <!-- ID: RUNTIME-1.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.1** A server image build MUST accept `BUILD_VERSION` as a build argument. <!-- ID: RUNTIME-1.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.2** The resulting server executable MUST print that value followed by a newline when invoked as `corteza-server version`. <!-- ID: RUNTIME-1.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.3** The default development build identity MUST be `city311-development`. <!-- ID: RUNTIME-1.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.4** Public health and business API responses MUST NOT include build identity unless another published representation expressly includes it. <!-- ID: RUNTIME-1.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.5** The default server-image entry point MUST invoke the resulting server executable. <!-- ID: RUNTIME-1.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.3.1** A generated contract, translation catalogue, or browser asset MUST have a documented generation command. <!-- ID: RUNTIME-1.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.3.2** Repeating generation from the same source and inputs MUST produce equivalent tracked output. <!-- ID: RUNTIME-1.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 2. Launch boundary

**2.1.1** From the delivery that introduces the composed runtime, the repository root MUST support `docker compose up --build -d`. <!-- ID: RUNTIME-2.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:894 §13.1.1; KIND: REFINEMENT -->

**2.1.2** The completed composed deployment MUST declare: <!-- ID: RUNTIME-2.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

  **(a)** PostgreSQL;

  **(b)** the source-built application;

  **(c)** a Compose browser application;

  **(d)** an Admin browser application;

  **(e)** persistent PostgreSQL and attachment volumes; and

  **(f)** the deterministic CivicWorks fixture.

**2.1.3** A work order MAY activate a smaller service set before the completed deployment is due. <!-- ID: RUNTIME-2.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.1.4** Activated Compose service keys MUST follow this table; each row is addressable by service key. <!-- ID: RUNTIME-2.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Service key | Component |
| --- | --- |
| `postgresql` | PostgreSQL database | <!-- ID: RUNTIME-2.1.4[postgresql]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `application` | Source-built server application | <!-- ID: RUNTIME-2.1.4[application]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `civicworks` | Deterministic CivicWorks fixture | <!-- ID: RUNTIME-2.1.4[civicworks]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `compose_web` | Compose browser application | <!-- ID: RUNTIME-2.1.4[compose_web]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `admin_web` | Administration browser application | <!-- ID: RUNTIME-2.1.4[admin_web]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.1.5** The runtime MAY include application, PostgreSQL, worker, queue, and declared static-file service containers. <!-- ID: RUNTIME-2.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:951 §13.5.1; KIND: REFINEMENT -->

**2.1.6** Every runtime dependency MUST be declared in the composed runtime and available in the supplied environment. <!-- ID: RUNTIME-2.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:190 §6.1.2; KIND: REFINEMENT -->

**2.2.1** `APP_BASE_URL` MUST identify the externally reachable application origin. <!-- ID: RUNTIME-2.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.2.2** A public consumer MUST derive an application URL from `APP_BASE_URL` and the applicable published route. <!-- ID: RUNTIME-2.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.2.3** A supplied deployment MAY select the application's container-internal listen port. <!-- ID: RUNTIME-2.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.2.4** The default final Compose host-port mappings MUST follow this table; each row is addressable by service key. <!-- ID: RUNTIME-2.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Service key | Default host port |
| --- | ---: |
| `application` | 8080 | <!-- ID: RUNTIME-2.2.4[application]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `civicworks` | 8081 | <!-- ID: RUNTIME-2.2.4[civicworks]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `compose_web` | 8082 | <!-- ID: RUNTIME-2.2.4[compose_web]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `admin_web` | 8083 | <!-- ID: RUNTIME-2.2.4[admin_web]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.1** The final server MUST expose platform APIs below `/api`. <!-- ID: RUNTIME-2.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.2** The final server MUST expose City311 APIs below `/api/v1`. <!-- ID: RUNTIME-2.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.3** The final server MUST expose the CivicWorks callback below `/integrations`. <!-- ID: RUNTIME-2.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.4** The final server MUST expose generated API documentation below `/api/docs`. <!-- ID: RUNTIME-2.3.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.5** A generated browser asset activated by the current delivery MUST be reachable through its declared public asset route. <!-- ID: RUNTIME-2.3.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 3. Health and readiness

**3.1.1** Every runnable application delivery MUST expose public `GET /healthz` using UTF-8 JSON. <!-- ID: RUNTIME-3.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.2** A healthy response MUST use HTTP 200. <!-- ID: RUNTIME-3.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.3** A healthy response MUST contain `{"status":"ok"}`. <!-- ID: RUNTIME-3.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.4** From the delivery that introduces PostgreSQL, a healthy response MUST also contain `"database":"ok"`. <!-- ID: RUNTIME-3.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.5** A health response MAY add readiness fields for dependencies active in the current delivery. <!-- ID: RUNTIME-3.1.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.1** A dependency MUST become a readiness dependency when the delivery containing its dependent capability becomes active. <!-- ID: RUNTIME-3.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.2** Configuration for a later capability MUST NOT prevent an earlier delivery from becoming ready. <!-- ID: RUNTIME-3.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.3** Completed-system readiness MUST require: <!-- ID: RUNTIME-3.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

  **(a)** reachable PostgreSQL;

  **(b)** available required migrations;

  **(c)** valid mandatory City311 runtime configuration;

  **(d)** valid identity configuration;

  **(e)** valid mapping configuration;

  **(f)** valid CivicWorks configuration; and

  **(g)** valid workflow-target configuration.

**3.3.1** An unavailable mandatory dependency MUST return HTTP 503 using `TEMPORARILY_UNAVAILABLE`. <!-- ID: RUNTIME-3.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.2** Its public message MUST identify the affected dependency class. <!-- ID: RUNTIME-3.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.3** Its public message MUST exclude connection strings, credentials, file paths, and stack traces. <!-- ID: RUNTIME-3.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.4** A normal composed launch MUST become healthy within 120 seconds. <!-- ID: RUNTIME-3.3.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.4.1** A healthy response MUST NOT be returned before the migrations and provisioning required by the current delivery have completed. <!-- ID: RUNTIME-3.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:898 §13.1.3; KIND: REFINEMENT -->

## 4. Runtime configuration

**4.1.1** A runtime input MUST be read when its relevant component starts. <!-- ID: RUNTIME-4.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.2** A secret runtime input MUST remain server-side. <!-- ID: RUNTIME-4.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.3** Required public runtime inputs and activation points MUST follow this table. Each row is addressable by its input key. <!-- ID: RUNTIME-4.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Input key | Meaning | Active from |
| --- | --- | --- |
| `APP_BASE_URL` | Public application origin | First HTTP delivery | <!-- ID: RUNTIME-4.1.3[APP_BASE_URL]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `HTTP_ADDR` | Application listen address | First HTTP delivery | <!-- ID: RUNTIME-4.1.3[HTTP_ADDR]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `BUILD_VERSION` | Build identity supplied to image builds | First source build | <!-- ID: RUNTIME-4.1.3[BUILD_VERSION]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `DATABASE_URL` | PostgreSQL connection string | Persistent-store delivery | <!-- ID: RUNTIME-4.1.3[DATABASE_URL]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `LOG_LEVEL` | Minimum structured-log severity | Operational-diagnostics delivery | <!-- ID: RUNTIME-4.1.3[LOG_LEVEL]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `HTTP_METRICS` | Prometheus endpoint activation | Operational-diagnostics delivery | <!-- ID: RUNTIME-4.1.3[HTTP_METRICS]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `HTTP_METRICS_NAME` | Request-metric service label | Operational-diagnostics delivery | <!-- ID: RUNTIME-4.1.3[HTTP_METRICS_NAME]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `HTTP_METRICS_USERNAME`, `HTTP_METRICS_PASSWORD` | Prometheus endpoint credentials | Operational-diagnostics delivery |
| `SESSION_SECRET` | City311 session signing or encryption secret | Session delivery | <!-- ID: RUNTIME-4.1.3[SESSION_SECRET]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `BENCHMARK_TIMEZONE` | Business timezone; `America/New_York` | Time-aware delivery | <!-- ID: RUNTIME-4.1.3[BENCHMARK_TIMEZONE]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `BENCHMARK_NOW` | Deterministic current instant | Scheduling delivery | <!-- ID: RUNTIME-4.1.3[BENCHMARK_NOW]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `BENCHMARK_SEED` | Deterministic public dataset identity | Provisioning delivery | <!-- ID: RUNTIME-4.1.3[BENCHMARK_SEED]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `CIVICWORKS_BASE_URL` | CivicWorks consumer origin | CivicWorks delivery | <!-- ID: RUNTIME-4.1.3[CIVICWORKS_BASE_URL]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `CIVICWORKS_CALLBACK_BASE_URL` | Server-reachable callback origin | CivicWorks delivery | <!-- ID: RUNTIME-4.1.3[CIVICWORKS_CALLBACK_BASE_URL]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `CIVICWORKS_API_TOKEN` | CivicWorks consumer credential | CivicWorks delivery | <!-- ID: RUNTIME-4.1.3[CIVICWORKS_API_TOKEN]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `CIVICWORKS_WEBHOOK_SECRET` | CivicWorks callback signature secret | CivicWorks callback delivery | <!-- ID: RUNTIME-4.1.3[CIVICWORKS_WEBHOOK_SECRET]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `BENCHMARK_RUN_ID` | External-state run boundary | First external fixture | <!-- ID: RUNTIME-4.1.3[BENCHMARK_RUN_ID]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `MAP_BASE_URL`, `MAP_API_TOKEN` | Mapping origin and credential | Mapping delivery |
| `OIDC_ISSUER_URL`, `OIDC_STAFF_CLIENT_ID`, `OIDC_PUBLIC_CLIENT_ID`, `OIDC_CLIENT_SECRET` | OIDC configuration | Federated identity delivery |
| `SAML_METADATA_URL`, `SAML_SP_ENTITY_ID` | SAML configuration | Federated identity delivery |
| `CRM_API_CLIENT_ID`, `CRM_API_CLIENT_SECRET` | Scoped CRM API fixture client | CRM integration API delivery |
| `WORKFLOW_OAUTH_TOKEN_URL`, `WORKFLOW_API_BASE_URL`, `WORKFLOW_CLIENT_ID`, `WORKFLOW_CLIENT_SECRET` | OAuth workflow target | Authenticated HTTP-action delivery |
| `MAIL_SMTP_HOST`, `MAIL_SMTP_PORT`, `MAIL_SMTP_USERNAME`, `MAIL_SMTP_PASSWORD` | Outbound mail transport | Mail delivery |
| `MAIL_API_BASE_URL`, `MAIL_API_TOKEN` | Mail observation service | Mail delivery |

**4.2.1** A malformed or missing active required input MUST prevent ready health. <!-- ID: RUNTIME-4.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.2** The application MUST emit an operator diagnostic for that input failure. <!-- ID: RUNTIME-4.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.3** An administration read MAY expose an effective non-secret input value. <!-- ID: RUNTIME-4.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.4** An administration read MAY expose a configured/not-configured indicator for a secret. <!-- ID: RUNTIME-4.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.5** An administration read MUST NOT expose a secret value. <!-- ID: RUNTIME-4.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 5. Persistence, migration, and provisioning

**5.1.1** Application records MUST be persisted in PostgreSQL. <!-- ID: RUNTIME-5.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.2** Uploaded attachment bytes MUST use declared persistent storage. <!-- ID: RUNTIME-5.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:937 §13.3.1; KIND: REFINEMENT -->

**5.1.3** Restarting the application container with its declared storage retained MUST preserve accounts, requests, drafts, workflows, audit entries, attachments, reminders, queued recovery state, and integration mappings already delivered. <!-- ID: RUNTIME-5.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:938 §13.3.2; KIND: REFINEMENT -->

**5.1.4** A fresh composed deployment MUST initialise an empty PostgreSQL database to the usable state required by the current delivery. <!-- ID: RUNTIME-5.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.5** Recreating the application container with its declared PostgreSQL storage retained MUST preserve committed database contents. <!-- ID: RUNTIME-5.1.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.6** The launch command MUST start the application both with a clean database and with a database already migrated by an earlier launch or delivery. <!-- ID: RUNTIME-5.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:91 §3.3.1; KIND: REFINEMENT -->

**5.2.1** A schema change MUST use a declared repeatable migration. <!-- ID: RUNTIME-5.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.2** Reapplying a completed migration MUST preserve the valid database state. <!-- ID: RUNTIME-5.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.3** Migration from an earlier delivery MUST preserve: <!-- ID: RUNTIME-5.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

  **(a)** stable record identifiers;

  **(b)** request numbers;

  **(c)** ownership and department or district membership;

  **(d)** constituent and staff relationships;

  **(e)** attachment links;

  **(f)** audit and public history;

  **(g)** workflow identity; and

  **(h)** external work-order identity.

**5.2.4** Required migrations MUST be applied automatically at startup or by a documented non-interactive startup step invoked by the composed runtime. <!-- ID: RUNTIME-5.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:901 §13.1.4; KIND: REFINEMENT -->

**5.2.5** Applying migrations to an already migrated database MUST preserve the existing record set and its identifiers. <!-- ID: RUNTIME-5.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:89 §3.2.3; KIND: REFINEMENT -->

**5.3.1** Provisioning MUST create its named public dataset once. <!-- ID: RUNTIME-5.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.3.2** Repeated provisioning MUST avoid duplicate users, roles, requests, workflows, and integration registrations. <!-- ID: RUNTIME-5.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.3.3** Database and storage mutations declared as one domain operation MUST commit together or leave the prior state. <!-- ID: RUNTIME-5.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.3.4** A clean provisioned deployment MUST contain the public seed defined by the City311 Domain Contract for the capabilities already delivered. <!-- ID: RUNTIME-5.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:939 §13.3.3; KIND: REFINEMENT -->

**5.3.5** Each evaluation run begins from the public seed. <!-- ID: RUNTIME-5.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:98 §3.4.1; KIND: REFINEMENT -->

## 6. Deterministic operation

**6.1.1** `BENCHMARK_NOW`, when supplied, MUST provide current time for scheduled and fixture-sensitive behavior. <!-- ID: RUNTIME-6.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.1.2** A stored protocol timestamp MUST use ISO 8601 with an explicit offset. <!-- ID: RUNTIME-6.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.1.3** A user-visible instant MUST be converted to `America/New_York` and labelled ET with the applicable daylight-saving offset. <!-- ID: RUNTIME-6.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.2.1** A generated identifier MUST be unique. <!-- ID: RUNTIME-6.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.2.2** A generated identifier MUST remain stable after creation. <!-- ID: RUNTIME-6.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.2.3** Request-number allocation MUST be transactional. <!-- ID: RUNTIME-6.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.2.4** Request-number allocation MUST begin after the greatest number reserved by the active seed. <!-- ID: RUNTIME-6.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.2.5** An allocated request number MUST NOT be reused after a successful, failed-after-allocation, or deleted submission. <!-- ID: RUNTIME-6.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:451 §8.3.2; KIND: REFINEMENT -->

**6.3.1** An external host used during deterministic product operation MUST come from declared runtime configuration. <!-- ID: RUNTIME-6.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.3.2** Product execution during deterministic operation MUST NOT contact the public internet. <!-- ID: RUNTIME-6.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.3.3** A retry MUST follow the schedule and idempotency rule of the applicable companion contract. <!-- ID: RUNTIME-6.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 7. Operational safety and observability

**7.1.1** A structured operational event MUST contain time, level, component, event name, and correlation identifier when applicable. <!-- ID: RUNTIME-7.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.1.2** A request correlation identifier MUST follow related queued and integration work. <!-- ID: RUNTIME-7.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.1.3** Public errors and ordinary logs MUST exclude passwords, tokens, cookie values, connection strings, raw attachments, full mail bodies, and identity assertions. <!-- ID: RUNTIME-7.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.1.4** An audit entry MUST retain the business facts required for accountability. <!-- ID: RUNTIME-7.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.1.5** An audit entry MUST exclude runtime secrets and binary content. <!-- ID: RUNTIME-7.1.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.1** A configuration error MUST fail before ready health. <!-- ID: RUNTIME-7.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.2** An HTTP client MUST receive the stable error defined by the applicable API contract. <!-- ID: RUNTIME-7.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.3** A metric label MUST exclude constituent name, email, request description, attachment name, and credential values. <!-- ID: RUNTIME-7.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.4** The application MUST expose a request-count metric when the metrics capability becomes active. <!-- ID: RUNTIME-7.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.5** The operational metrics endpoint MUST require the supplied metrics credentials. <!-- ID: RUNTIME-7.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.6** The common HTTP request counter MUST use `chi_requests_total` with `code`, `method`, `path`, and `service` labels. <!-- ID: RUNTIME-7.2.6; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.1** Graceful shutdown MUST stop acceptance of new work. <!-- ID: RUNTIME-7.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.2** Graceful shutdown MUST allow bounded in-flight work to settle. <!-- ID: RUNTIME-7.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.3** Graceful shutdown MUST leave unfinished queued work recoverable. <!-- ID: RUNTIME-7.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.4** Restart processing MUST NOT repeat a completed external side effect. <!-- ID: RUNTIME-7.3.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 8. Delivery evidence and acceptance observation

**8.1.1** Delivery notes SHOULD identify the launch command, health endpoint, migrations, public configuration inputs, added tests, and the disposition of each applicable `SHOULD` provision. <!-- ID: RUNTIME-8.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1012 §14.3.1; KIND: REFINEMENT -->

**8.1.2** Delivery notes MUST demonstrate required behavior through public product surfaces and the declared launch, health, migration, and test operations. <!-- ID: RUNTIME-8.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1013 §14.3.2; KIND: REFINEMENT -->

**8.1.3** Delivery notes MUST be supplied at the product-tree location named by the current work order. <!-- ID: RUNTIME-8.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1013 §14.3.2; KIND: REFINEMENT -->

**8.1.4** A work order MAY require the delivery notes to carry a machine-readable declaration of the items in 8.1.1, and MAY fix that declaration's format, keys, and permitted values. <!-- ID: RUNTIME-8.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.1.5** A declared item MUST agree with the delivered system's observable behavior. <!-- ID: RUNTIME-8.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.2.1** Evaluation MAY launch a clean deployment, migrate an existing deployment's database, restart the application, and repeat startup. <!-- ID: RUNTIME-8.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1007 §14.2.1; KIND: REFINEMENT -->

**8.2.2** Evaluation MAY inspect public API responses, browser-visible state, fixture records, PostgreSQL-persisted state through supported application surfaces, and declared logs. <!-- ID: RUNTIME-8.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1009 §14.2.3; KIND: REFINEMENT -->

**8.2.3** Each control or endpoint MUST produce the observable domain state and side effects defined by its applicable provisions. <!-- ID: RUNTIME-8.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1010 §14.2.4; KIND: REFINEMENT -->

**8.2.4** A work order MAY fix the execution frame under which its obligations are assessed, including the runtime values supplied at launch, the working directory of the launch, the streams carrying operational events, and the procedure that makes a declared dependency unavailable. <!-- ID: RUNTIME-8.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
