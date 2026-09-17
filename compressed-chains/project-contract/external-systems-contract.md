# City311 external-systems contract

Status: proposed authoring companion contract

Distribution: excluded from implementation-agent input

Global provision prefix: `EXTERNAL` (for example, `EXTERNAL-3.2.1`).

Numbered provisions are independently addressable. A lettered list identifies separately addressable effects. A keyed table row can be cited as `section [key]`.

## 1. Common rules

**1.1.1** An external service origin MUST come from runtime configuration. <!-- ID: EXTERNAL-1.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:935 §13.2.3; KIND: INTERFACE_BOUNDARY -->

**1.1.2** An external credential MUST come from runtime configuration. <!-- ID: EXTERNAL-1.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:935 §13.2.3; KIND: INTERFACE_BOUNDARY -->

**1.1.3** Product code MUST use the configured service location. <!-- ID: EXTERNAL-1.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:935 §13.2.3; KIND: INTERFACE_BOUNDARY -->

**1.1.4** Product code MUST NOT contact an undeclared public-internet service during deterministic operation. <!-- ID: EXTERNAL-1.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:952 §13.5.2; KIND: REFINEMENT -->

**1.1.5** Browser code MUST NOT receive a server token, webhook secret, mail credential, or identity client secret. <!-- ID: EXTERNAL-1.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:268 §6.5.4; KIND: REFINEMENT -->

**1.2.1** An external JSON payload MUST use UTF-8. <!-- ID: EXTERNAL-1.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:742 §11.1.3; KIND: INTERFACE_BOUNDARY -->

**1.2.2** An external timestamp MUST use ISO 8601 with an explicit offset. <!-- ID: EXTERNAL-1.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:742 §11.1.3; KIND: INTERFACE_BOUNDARY -->

**1.2.3** An external create or send operation MUST carry a stable idempotency key. <!-- ID: EXTERNAL-1.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:675 §10.2.5; KIND: INTERFACE_BOUNDARY -->

**1.2.4** Retry of an external create or send MUST preserve one logical side effect. <!-- ID: EXTERNAL-1.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:675 §10.2.5; KIND: INTERFACE_BOUNDARY -->

**1.3.1** Fixture administration and fault controls MUST remain outside product APIs. <!-- ID: EXTERNAL-1.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.3.2** Browser and application code MUST NOT receive fixture-control authority. <!-- ID: EXTERNAL-1.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 2. Mapping service

**2.1.1** The mapping client MUST use `MAP_BASE_URL`. <!-- ID: EXTERNAL-2.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:745 §11.2.1; KIND: INTERFACE_BOUNDARY -->

**2.1.2** It MUST send `Authorization: Bearer <MAP_API_TOKEN>` and `Content-Type: application/json`. <!-- ID: EXTERNAL-2.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:745 §11.2.1; KIND: INTERFACE_BOUNDARY -->

**2.1.3** It MUST call `POST /internal/integrations/mapping/geocode` with `{"address":string}`. <!-- ID: EXTERNAL-2.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:745 §11.2.1; KIND: INTERFACE_BOUNDARY -->

**2.1.4** Successful mapping MUST return HTTP 200 with `address`, `latitude`, `longitude`, `precision_digits:4`, and `provider:"BENCHMARK_MAP"`. <!-- ID: EXTERNAL-2.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:748 §11.2.2; KIND: REFINEMENT -->

**2.2.1** Address matching MUST trim outer whitespace. <!-- ID: EXTERNAL-2.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:748 §11.2.2; KIND: INTERFACE_BOUNDARY -->

**2.2.2** Address matching MUST collapse repeated internal whitespace. <!-- ID: EXTERNAL-2.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:748 §11.2.2; KIND: INTERFACE_BOUNDARY -->

**2.2.3** Address matching MUST compare case-insensitively. <!-- ID: EXTERNAL-2.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:748 §11.2.2; KIND: INTERFACE_BOUNDARY -->

**2.2.4** Recognised fixture addresses MUST follow this table. Each row is independently addressable by canonical address. <!-- ID: EXTERNAL-2.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1073 §15.3.1; KIND: REFINEMENT -->

| Canonical address | Latitude | Longitude |
| --- | ---: | ---: |
| `100 Example Street, Buffalo, NY 14201` | 42.9001 | -78.8801 | <!-- ID: EXTERNAL-2.2.4[100 Example Street, Buffalo, NY 14201]; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1073 §15.3.1; KIND: REFINEMENT -->
| `200 Example Avenue, Buffalo, NY 14202` | 42.9010 | -78.8810 | <!-- ID: EXTERNAL-2.2.4[200 Example Avenue, Buffalo, NY 14202]; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1073 §15.3.1; KIND: REFINEMENT -->
| `300 Sample Road, Buffalo, NY 14203` | 42.8995 | -78.8775 | <!-- ID: EXTERNAL-2.2.4[300 Sample Road, Buffalo, NY 14203]; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1073 §15.3.1; KIND: REFINEMENT -->

**2.3.1** An unknown address MUST return HTTP 404 `ADDRESS_NOT_FOUND` with `retryable:false`. <!-- ID: EXTERNAL-2.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:751 §11.2.3; KIND: REFINEMENT -->

**2.3.2** Missing or invalid mapping authentication MUST return HTTP 401 `MAP_UNAUTHENTICATED`. <!-- ID: EXTERNAL-2.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:775 §11.3.7; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.3** A controlled mapping outage MUST return HTTP 503 `MAP_TEMPORARILY_UNAVAILABLE` with `retryable:true`. <!-- ID: EXTERNAL-2.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:754 §11.2.4; KIND: INTERFACE_BOUNDARY -->

**2.4.1** Public `POST /api/v1/geocode` MUST use the same address and result representation. <!-- ID: EXTERNAL-2.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:748 §11.2.2; KIND: INTERFACE_BOUNDARY -->

**2.4.2** The public geocode route MUST retain the mapping token on the server. <!-- ID: EXTERNAL-2.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:748 §11.2.2; KIND: INTERFACE_BOUNDARY -->

## 3. CivicWorks work-order service

**3.1.1** The CivicWorks client MUST use `CIVICWORKS_BASE_URL`, `CIVICWORKS_API_TOKEN`, `CIVICWORKS_WEBHOOK_SECRET`, `CIVICWORKS_CALLBACK_BASE_URL`, and `BENCHMARK_RUN_ID`. <!-- ID: EXTERNAL-3.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:741 §11.1.2; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.2** Every CivicWorks consumer request except health MUST send: <!-- ID: EXTERNAL-3.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

  **(a)** `Authorization: Bearer <CIVICWORKS_API_TOKEN>`;

  **(b)** `X-Benchmark-Run-Id: <BENCHMARK_RUN_ID>`; and

  **(c)** `Content-Type: application/json`.

### 3.2 Creation and lookup

**3.2.1** `POST /api/v1/work-orders` MUST require `Idempotency-Key`. <!-- ID: EXTERNAL-3.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.2** A work-order create body MUST contain `source_case_id`, `service_request_number`, `service_type`, `summary`, `department_code`, and `callback_url`. <!-- ID: EXTERNAL-3.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:740 §11.1.1; KIND: INTERFACE_BOUNDARY -->

**3.2.3** A work-order create body MAY contain non-sensitive `location`. <!-- ID: EXTERNAL-3.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.4** City311 MUST construct an absolute callback URL by appending `/integrations/civicworks/events` to `CIVICWORKS_CALLBACK_BASE_URL`. <!-- ID: EXTERNAL-3.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.5** Initial creation success MUST use HTTP 201 and return the source fields plus `work_order_id`, `fulfilment_source:"CIVICWORKS"`, `status:"ASSIGNED"`, `external_status_url`, `version:1`, `created_at`, and `updated_at`. <!-- ID: EXTERNAL-3.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.6** Equivalent replay using the same idempotency key MUST return HTTP 200 with the original work order. <!-- ID: EXTERNAL-3.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:372 §7.6.6; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.7** Reuse of an idempotency key with different content MUST return HTTP 409 `IDEMPOTENCY_CONFLICT`. <!-- ID: EXTERNAL-3.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:818 §11.6.3; KIND: REFINEMENT -->

**3.2.8** `source_case_id` MUST be unique. <!-- ID: EXTERNAL-3.2.8; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.9** Equivalent creation for an existing source case MUST return the existing work order. <!-- ID: EXTERNAL-3.2.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:675 §10.2.5; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.10** Different creation content for an existing source case MUST return HTTP 409 `SOURCE_CASE_CONFLICT`. <!-- ID: EXTERNAL-3.2.10; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.11** `GET /api/v1/work-orders/{work_order_id}` MUST return the current work order. <!-- ID: EXTERNAL-3.2.11; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.12** `GET /api/v1/work-orders?source_case_id={source_case_id}` MUST return zero or one matching item. <!-- ID: EXTERNAL-3.2.12; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.13** A CivicWorks create payload MUST NOT include requester identity, contact details, notes, or attachment bytes. <!-- ID: EXTERNAL-3.2.13; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

### 3.3 Status and callback

**3.3.1** CivicWorks lifecycle edges MUST be: <!-- ID: EXTERNAL-3.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:666 §10.2.3; KIND: REFINEMENT -->

  **(a)** `ASSIGNED -> IN_PROGRESS`;

  **(b)** `ASSIGNED -> COMPLETED`;

  **(c)** `IN_PROGRESS -> PARTIALLY_COMPLETED`;

  **(d)** `IN_PROGRESS -> COMPLETED`;

  **(e)** `PARTIALLY_COMPLETED -> IN_PROGRESS`; and

  **(f)** `PARTIALLY_COMPLETED -> COMPLETED`.

**3.3.2** `COMPLETED` MUST be terminal in CivicWorks. <!-- ID: EXTERNAL-3.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.3** Work-order version MUST increase for every accepted status change. <!-- ID: EXTERNAL-3.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.4** A callback MUST send `X-CivicWorks-Event-Id` and `X-CivicWorks-Signature: sha256=<hex>`. <!-- ID: EXTERNAL-3.3.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.5** The signature MUST be `HMAC-SHA256(CIVICWORKS_WEBHOOK_SECRET, exact_request_body)`. <!-- ID: EXTERNAL-3.3.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.6** A callback event MUST contain `event_id`, `event_type:"work_order.status_changed"`, `work_order_id`, `source_case_id`, `previous_status`, `status`, `version`, and `occurred_at`. <!-- ID: EXTERNAL-3.3.6; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.7** Any HTTP 2xx response MUST acknowledge the callback. <!-- ID: EXTERNAL-3.3.7; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.8** Callback delivery MUST be at least once and reuse the same event identifier and body. <!-- ID: EXTERNAL-3.3.8; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.9** Callback attempts MUST occur immediately, one second after the first failure, and five seconds after the second failure. <!-- ID: EXTERNAL-3.3.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:723 §10.6.1; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.10** City311 MUST validate the callback signature before applying the event. <!-- ID: EXTERNAL-3.3.10; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.11** City311 MUST process one `event_id` at most once. <!-- ID: EXTERNAL-3.3.11; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.12** City311 MUST apply only a work-order version newer than its stored external version. <!-- ID: EXTERNAL-3.3.12; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.13** Invalid signature or stale external version MUST leave the CRM request unchanged. <!-- ID: EXTERNAL-3.3.13; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.4.1** CivicWorks consumer errors MUST contain `error`, `message`, and `retryable`. <!-- ID: EXTERNAL-3.4.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.4.2** Stable CivicWorks error codes MUST include `UNAUTHORIZED`, `RUN_SCOPE_MISMATCH`, `WORK_ORDER_NOT_FOUND`, `IDEMPOTENCY_CONFLICT`, `SOURCE_CASE_CONFLICT`, `INVALID_STATUS_TRANSITION`, `VALIDATION_ERROR`, and `TEMPORARILY_UNAVAILABLE`. <!-- ID: EXTERNAL-3.4.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 4. Identity providers

**4.1.1** OIDC interactive sign-in MUST use Authorization Code with PKCE. <!-- ID: EXTERNAL-4.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:761 §11.3.2; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.2** OIDC interactive sign-in MUST request `openid profile email`. <!-- ID: EXTERNAL-4.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:761 §11.3.2; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.3** The application MUST validate issuer, audience, signature, expiry, nonce, and state. <!-- ID: EXTERNAL-4.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:761 §11.3.2; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.4** Required OIDC claims MUST be `sub`, `email`, `email_verified`, `name`, `actor_type`, `department_codes`, `district_codes`, and `roles`. <!-- ID: EXTERNAL-4.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: REFINEMENT -->

**4.1.5** `email_verified` MUST be true. <!-- ID: EXTERNAL-4.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: REFINEMENT -->

**4.1.6** A public OIDC account MUST have `actor_type:constituent`. <!-- ID: EXTERNAL-4.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

**4.1.7** Staff OIDC roles MUST use `service_agent`, `supervisor`, `department_manager`, `workflow_designer`, and `platform_administrator`. <!-- ID: EXTERNAL-4.1.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:765 §11.3.4; KIND: REFINEMENT -->

**4.2.1** SAML MUST consume signed assertions from configured metadata. <!-- ID: EXTERNAL-4.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:768 §11.3.5; KIND: REFINEMENT -->

**4.2.2** Required SAML attributes MUST be persistent `NameID`, `email`, `displayName`, `departmentCodes`, `districtCodes`, and `roles`. <!-- ID: EXTERNAL-4.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:768 §11.3.5; KIND: REFINEMENT -->

**4.2.3** SAML roles MUST use the staff role vocabulary in 4.1.7. <!-- ID: EXTERNAL-4.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:768 §11.3.5; KIND: REFINEMENT -->

**4.3.1** First eligible federated sign-in MUST create one active local account bound to provider and immutable subject. <!-- ID: EXTERNAL-4.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

**4.3.2** A later sign-in MUST locate that account by provider and subject. <!-- ID: EXTERNAL-4.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

**4.3.3** A verified email matching one local account MUST require explicit linking confirmation before identities are joined. <!-- ID: EXTERNAL-4.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:355 §7.5.3; KIND: REFINEMENT -->

**4.3.4** Invalid signature, issuer, audience, expiry, required claim, or actor type MUST leave the account set unchanged. <!-- ID: EXTERNAL-4.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:775 §11.3.7; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.3.5** Federated logout MUST end the local session. <!-- ID: EXTERNAL-4.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

**4.3.6** Identity administration MUST show provider state, public endpoints, client identifiers, role mappings, and secret-configured indicators. <!-- ID: EXTERNAL-4.3.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

**4.3.7** Identity administration MUST NOT return a client secret. <!-- ID: EXTERNAL-4.3.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

**4.4.1** The identity service MUST issue client-credentials API tokens for audience `city-311-crm`. <!-- ID: EXTERNAL-4.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

**4.4.2** Supported CRM token scopes MUST be `service_requests.write` and `crm.export`. <!-- ID: EXTERNAL-4.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:762 §11.3.3; KIND: INTERFACE_BOUNDARY -->

## 5. OAuth workflow target

**5.1.1** The workflow client MUST use `WORKFLOW_OAUTH_TOKEN_URL`, `WORKFLOW_API_BASE_URL`, `WORKFLOW_CLIENT_ID`, and `WORKFLOW_CLIENT_SECRET`. <!-- ID: EXTERNAL-5.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:784 §11.4.1; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.2** The token endpoint MUST accept `client_credentials` with scope `workflow.execute`. <!-- ID: EXTERNAL-5.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:785 §11.4.2; KIND: REFINEMENT -->

**5.1.3** A workflow bearer token MUST be valid for 60 seconds. <!-- ID: EXTERNAL-5.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:785 §11.4.2; KIND: REFINEMENT -->

**5.1.4** The client MUST obtain a new token after expiry. <!-- ID: EXTERNAL-5.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.2.1** `POST /api/v1/actions` MUST require bearer scope `workflow.execute` and `Idempotency-Key`. <!-- ID: EXTERNAL-5.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.2.2** Its body MUST contain `action`, `request_id`, and `payload`. <!-- ID: EXTERNAL-5.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.2.3** Acceptance MUST use HTTP 202 and return `execution_id` and `accepted_at`. <!-- ID: EXTERNAL-5.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.2.4** Missing scope MUST return HTTP 403 `INSUFFICIENT_SCOPE`. <!-- ID: EXTERNAL-5.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.2.5** Invalid or revoked credentials MUST return HTTP 401 `INVALID_CLIENT`. <!-- ID: EXTERNAL-5.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.2.6** An expired token MUST return HTTP 401 `INVALID_TOKEN`. <!-- ID: EXTERNAL-5.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.2.7** Controlled outage MUST return HTTP 503 `TEMPORARILY_UNAVAILABLE`. <!-- ID: EXTERNAL-5.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.3.1** Workflow execution history MUST record token-acquisition outcome, response status, execution identity, and sanitised failure. <!-- ID: EXTERNAL-5.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.3.2** Credential rotation or revocation MUST affect subsequent token acquisition. <!-- ID: EXTERNAL-5.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

**5.3.3** A workflow client secret MUST remain masked after saving. <!-- ID: EXTERNAL-5.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:788 §11.4.3; KIND: INTERFACE_BOUNDARY -->

## 6. Mail service

**6.1.1** Outbound mail MUST use authenticated SMTP with STARTTLS. <!-- ID: EXTERNAL-6.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.1.2** The default sender MUST be `noreply@city.example`. <!-- ID: EXTERNAL-6.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.1.3** An authorised template MAY select another sender in the `city.example` domain. <!-- ID: EXTERNAL-6.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.2.1** A message MUST have a non-empty subject, sender, at least one recipient, and text body. <!-- ID: EXTERNAL-6.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:804 §11.5.3; KIND: REFINEMENT -->

**6.2.2** A message MAY have sanitised HTML and attachments. <!-- ID: EXTERNAL-6.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.2.3** A message MAY have at most three attachments. <!-- ID: EXTERNAL-6.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.2.4** One mail attachment MUST be at most 5 MiB. <!-- ID: EXTERNAL-6.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.2.5** Mail attachment media types MUST use the request-attachment media types in the Domain Contract. <!-- ID: EXTERNAL-6.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.2.6** Sanitised mail HTML MUST admit only `p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a`, `table`, `thead`, `tbody`, `tr`, `th`, and `td`, with `href`, `title`, `colspan`, and `rowspan`. <!-- ID: EXTERNAL-6.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:810 §11.5.7; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.3.1** Every logical send MUST have a stable delivery key. <!-- ID: EXTERNAL-6.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.3.2** Delivery attempts MUST occur immediately, one second after a retryable failure, and five seconds after the second failure. <!-- ID: EXTERNAL-6.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:723 §10.6.1; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.3.3** SMTP 421 and 451 MUST be retryable. <!-- ID: EXTERNAL-6.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.3.4** SMTP 550 and 553 MUST be terminal. <!-- ID: EXTERNAL-6.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.3.5** Successful acceptance MUST stop retries. <!-- ID: EXTERNAL-6.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

**6.3.6** Exhausted retries MUST create a visible terminal delivery record. <!-- ID: EXTERNAL-6.3.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:724 §10.6.2; KIND: REFINEMENT -->

**6.4.1** `GET /api/v1/messages?recipient={email}` MUST return captured messages to a correctly authenticated observation client. <!-- ID: EXTERNAL-6.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:807 §11.5.4; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.4.2** A captured message MUST contain `message_id`, `delivery_key`, subject, sender, recipients, text, HTML, attachment metadata, and `accepted_at`. <!-- ID: EXTERNAL-6.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:807 §11.5.4; KIND: INTERFACE_BOUNDARY (待审查) -->

**6.4.3** A product API or ordinary log MUST NOT expose the observation token or a full message belonging to another actor. <!-- ID: EXTERNAL-6.4.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:803 §11.5.2; KIND: INTERFACE_BOUNDARY -->

## 7. Calendar exchange

**7.1.1** Staff reminders MUST support ICS import and export. <!-- ID: EXTERNAL-7.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:342 §7.4.1; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.1.2** An ICS event MUST contain `UID`, `SUMMARY`, `DTSTART`, `DTEND`, `DESCRIPTION`, `STATUS`, and `LAST-MODIFIED`. <!-- ID: EXTERNAL-7.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.1.3** A recurring event MAY contain `RRULE`. <!-- ID: EXTERNAL-7.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->

**7.1.4** A UTC event MUST use a `Z` timestamp. <!-- ID: EXTERNAL-7.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->

**7.1.5** A local event MUST identify `America/New_York`. <!-- ID: EXTERNAL-7.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:344 §7.4.3; KIND: REFINEMENT -->

**7.2.1** Re-import of a known `UID` MUST update one reminder. <!-- ID: EXTERNAL-7.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->

**7.2.2** `STATUS:CANCELLED` for a known `UID` MUST cancel that reminder. <!-- ID: EXTERNAL-7.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->

**7.2.3** `STATUS:CANCELLED` for an unknown `UID` MUST change no reminder and be counted as ignored. <!-- ID: EXTERNAL-7.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->

**7.2.4** Import MUST report created, updated, cancelled, ignored, and invalid counts. <!-- ID: EXTERNAL-7.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->

**7.2.5** Export MUST contain only reminders visible to the requesting staff actor. <!-- ID: EXTERNAL-7.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->

**7.2.6** Export MUST preserve stable `UID` values. <!-- ID: EXTERNAL-7.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:343 §7.4.2; KIND: INTERFACE_BOUNDARY -->
