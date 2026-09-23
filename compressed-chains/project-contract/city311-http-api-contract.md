# City311 HTTP API contract

Status: proposed authoring companion contract

Distribution: excluded from implementation-agent input

Contract version: 3.1.0

Base path: `/api/v1`, except `/healthz` and `/integrations/civicworks/events`

Numbered provisions are independently addressable. Every endpoint-table row is one atomic operation contract and can be cited by its method and route.

## 1. Representation and authentication

**1.1.1** A request or response MUST use UTF-8 JSON unless its operation identifies another media type. <!-- ID: HTTP-1.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.1.2** A JSON field name MUST use `snake_case`. <!-- ID: HTTP-1.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.1.3** A timestamp MUST follow the City311 Domain Contract. <!-- ID: HTTP-1.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.1.4** A client MUST ignore an unknown response field. <!-- ID: HTTP-1.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.1** Authentication-mode contract values MUST be `none`, `session_cookie_optional`, `session_cookie`, `oauth2_bearer`, `oauth2_client_credentials`, `server_api_token`, and `request_signature`. <!-- ID: HTTP-1.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.2** An optional-session operation MUST proceed as a public visitor when `city311_session` is absent, expired, or invalid. <!-- ID: HTTP-1.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.3** A protected browser operation MUST require a valid `city311_session` cookie. <!-- ID: HTTP-1.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.4** An integration bearer operation MUST require its published OAuth scope. <!-- ID: HTTP-1.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.5** A server-token operation MUST obtain its token from runtime configuration. <!-- ID: HTTP-1.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.2.6** A CivicWorks callback MUST authenticate its exact body under the External-Systems Contract. <!-- ID: HTTP-1.2.6; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.3.1** An authenticated current-actor projection MUST contain `actor_id`, `display_name`, `application_roles`, `department_codes`, `district_codes`, `capabilities`, `scopes`, and `available_routes`. <!-- ID: HTTP-1.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.3.2** An anonymous current-session response MUST contain the public-visitor projection. <!-- ID: HTTP-1.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.3.3** A capability projection MAY determine client presentation. <!-- ID: HTTP-1.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**1.3.4** The server MUST perform the authorisation decision when the corresponding operation is attempted. <!-- ID: HTTP-1.3.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 2. Success, errors, and validation

**2.1.1** An ordinary API error MUST contain `error`, `message`, and `retryable`. <!-- ID: HTTP-2.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.1.2** A field-validation error MUST also contain `errors` entries with `field` and `code`. <!-- ID: HTTP-2.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.1.3** `current_version`, `failing_request_id`, or `operation_id` MUST be included when required by the applicable operation contract. <!-- ID: HTTP-2.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

Example:

```json
{
  "error":"VALIDATION_ERROR",
  "message":"The request contains invalid fields.",
  "retryable":false,
  "errors":[{"field":"/requester/email","code":"INVALID_FORMAT"}]
}
```

**2.2.1** A field path MUST be an RFC 6901 JSON Pointer rooted at the request body. <!-- ID: HTTP-2.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.2.2** An array position in a field path MUST use a zero-based index. <!-- ID: HTTP-2.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.2.3** Field-validation entries MUST follow form order. <!-- ID: HTTP-2.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.1** Stable API error codes MUST be `UNAUTHENTICATED`, `FORBIDDEN`, `NOT_FOUND`, `VALIDATION_ERROR`, `INVALID_STATUS_TRANSITION`, `IDEMPOTENCY_CONFLICT`, `VERSION_CONFLICT`, `EXPECTED_VERSION_REQUIRED`, `INVALID_FILTER`, `INVALID_PAGE_TOKEN`, `RATE_LIMITED`, `ADDRESS_NOT_FOUND`, `MAP_UNAUTHENTICATED`, `MAP_TEMPORARILY_UNAVAILABLE`, `INVALID_RESET_TOKEN`, `EXPIRED_RESET_TOKEN`, `INVALID_EMAIL_VERIFICATION_TOKEN`, `EXPIRED_EMAIL_VERIFICATION_TOKEN`, `INSUFFICIENT_SCOPE`, `INVALID_CLIENT`, `INVALID_TOKEN`, `INVALID_SIGNATURE`, `TEMPORARILY_UNAVAILABLE`, and `OPERATION_FAILED`. <!-- ID: HTTP-2.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.3.2** Stable validation codes MUST be `REQUIRED`, `INVALID_FORMAT`, `TOO_SHORT`, `TOO_LONG`, `OUT_OF_RANGE`, `INVALID_VALUE`, `INACTIVE_VALUE`, `TOO_MANY_ITEMS`, `DUPLICATE`, `CONFLICT`, `LOCATION_REQUIRED`, and `COORDINATES_REQUIRED`. <!-- ID: HTTP-2.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.4.1** An absent credential for a protected operation MUST return HTTP 401 `UNAUTHENTICATED`. <!-- ID: HTTP-2.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:164 §4.3.2; KIND: REFINEMENT -->

**2.4.2** An authenticated actor without authority MUST receive HTTP 403 `FORBIDDEN`. <!-- ID: HTTP-2.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:163 §4.3.1; KIND: REFINEMENT -->

**2.4.3** An authenticated lookup of an absent resource MUST receive HTTP 404 `NOT_FOUND`. <!-- ID: HTTP-2.4.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.4.4** Anonymous status and account-existence-sensitive operations MUST use their published privacy response. <!-- ID: HTTP-2.4.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.4.5** Declared retryable service unavailability MUST use HTTP 503. <!-- ID: HTTP-2.4.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**2.4.6** Undeclared HTTP 500, 502, or 504 MUST be treated as a transport failure without a stable City311 domain meaning. <!-- ID: HTTP-2.4.6; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 3. Lists, concurrency, and asynchronous operations

**3.1.1** A list response MUST contain `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`. <!-- ID: HTTP-3.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.2** An empty list MUST use `items:[]`, `next_page_token:null`, and `total_count:0`. <!-- ID: HTTP-3.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.3** `page_size` MUST accept 1–100 and default to 50. <!-- ID: HTTP-3.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.4** `page_token` MUST be opaque. <!-- ID: HTTP-3.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.1.5** Sort syntax MUST be a comma-separated list of at most three field names, with `-` prefixing a descending field. <!-- ID: HTTP-3.1.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.1** A mutable service request, workflow, branding object, content object, help object, category, or custom field MUST support optimistic concurrency. <!-- ID: HTTP-3.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.2** `If-Match` MUST contain a quoted decimal version such as `"7"`. <!-- ID: HTTP-3.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.3** A missing expected version MUST return HTTP 428 `EXPECTED_VERSION_REQUIRED`. <!-- ID: HTTP-3.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.4** A stale expected version MUST return HTTP 409 `VERSION_CONFLICT` with `current_version`. <!-- ID: HTTP-3.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.2.5** A stale mutation MUST leave the stored resource unchanged. <!-- ID: HTTP-3.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.1** An accepted asynchronous operation MUST use HTTP 202. <!-- ID: HTTP-3.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.2** Its operation representation MUST contain `operation_id`, `kind`, `status`, `progress`, `result`, `error`, and timestamps. <!-- ID: HTTP-3.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.3** Operation status MUST be `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, or `CANCELLED`. <!-- ID: HTTP-3.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**3.3.4** `GET /api/v1/operations/{operation_id}` MUST expose current progress and terminal result. <!-- ID: HTTP-3.3.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 4. Idempotency and bulk behavior

**4.1.1** `Idempotency-Key` MUST be required for public portal submission, integration-client service-request creation, staff bulk work, mail send, workflow HTTP action, and CivicWorks work-order creation. <!-- ID: HTTP-4.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.2** Equivalent replay by the same actor MUST return the original logical result. <!-- ID: HTTP-4.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.3** Equivalent replay MUST NOT create a second request, work order, message, or workflow action. <!-- ID: HTTP-4.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.1.4** Reuse by another actor or with materially different content MUST return HTTP 409 `IDEMPOTENCY_CONFLICT`. <!-- ID: HTTP-4.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.1** A staff bulk item MUST contain `request_id` and `expected_version`. <!-- ID: HTTP-4.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.2** A staff bulk action MUST be `UPDATE` or `CLOSE`. <!-- ID: HTTP-4.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:412 §7.9.5; KIND: REFINEMENT -->

**4.2.3** Bulk success MUST return `updated_request_ids` and `updated_count`. <!-- ID: HTTP-4.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.4** Bulk validation or concurrency failure MUST return `failing_request_id`. <!-- ID: HTTP-4.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**4.2.5** A failed bulk operation MUST change no selected request. <!-- ID: HTTP-4.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 5. Attachment transport

**5.1.1** `POST /api/v1/portal/attachments` MUST stage one attachment. <!-- ID: HTTP-5.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.2** A successful stage MUST return `attachment_token`, `filename`, `media_type`, `size`, and `expires_at`. <!-- ID: HTTP-5.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.3** A staged attachment token MUST expire after 3,600 seconds. <!-- ID: HTTP-5.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.4** An anonymous attachment token MUST operate as a bearer receipt. <!-- ID: HTTP-5.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.1.5** An authenticated attachment token MUST also be bound to its uploader. <!-- ID: HTTP-5.1.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.1** Portal submission MUST carry staged attachment tokens. <!-- ID: HTTP-5.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.2** All supplied tokens MUST be validated and consumed atomically with request submission. <!-- ID: HTTP-5.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.3** An invalid, expired, foreign, duplicate, or consumed token MUST return HTTP 422 at `/attachment_tokens/{index}` or the staff equivalent `/request/attachment_tokens/{index}`. <!-- ID: HTTP-5.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.2.4** A failed submission MUST leave each otherwise valid stage reusable. <!-- ID: HTTP-5.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.3.1** Integration-client request creation MUST carry an inline attachment as `filename`, `media_type`, and RFC 4648 `content_base64`. <!-- ID: HTTP-5.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.4.1** Authorised attachment download MUST return `content_type`, `content_disposition`, `body`, and `body_encoding:"base64"`. <!-- ID: HTTP-5.4.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.4.2** A client MUST base64-decode `body` before constructing attachment bytes. <!-- ID: HTTP-5.4.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**5.4.3** An attachment token MUST NOT be accepted as a download identifier. <!-- ID: HTTP-5.4.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 6. Public, session, and account operations

**6.1.1** Public, session, and account operations MUST follow this table. Each row is independently addressable by method and route. <!-- ID: HTTP-6.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Method and route | Authentication | Atomic operation outcome |
| --- | --- | --- |
| `GET /healthz` | Public | Return runtime health under the Runtime and Delivery Contract. | <!-- ID: HTTP-6.1.1[GET /healthz]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/session` | Optional session | Return the anonymous or current-actor projection. | <!-- ID: HTTP-6.1.1[GET /api/v1/session]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/session` | Public | Establish a local session for valid credentials; unknown identifier and wrong password share one public failure. | <!-- ID: HTTP-6.1.1[POST /api/v1/session]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `DELETE /api/v1/session` | Session | Revoke the current session. | <!-- ID: HTTP-6.1.1[DELETE /api/v1/session]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/accounts` | Public | Accept registration using one public response for a new or already registered verified email. | <!-- ID: HTTP-6.1.1[POST /api/v1/accounts]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/account/profile` | Session | Return the current constituent profile. | <!-- ID: HTTP-6.1.1[GET /api/v1/account/profile]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `PATCH /api/v1/account/profile` | Session | Update editable profile fields. | <!-- ID: HTTP-6.1.1[PATCH /api/v1/account/profile]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/account/login-identifier` | Session | Change the identifier after re-authentication. | <!-- ID: HTTP-6.1.1[POST /api/v1/account/login-identifier]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/account/password` | Session | Change the password and revoke other sessions. | <!-- ID: HTTP-6.1.1[POST /api/v1/account/password]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/auth/password-reset/request` | Public | Return HTTP 202 with one response for every email. | <!-- ID: HTTP-6.1.1[POST /api/v1/auth/password-reset/request]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/auth/password-reset/confirm` | Public | Consume a valid reset token. | <!-- ID: HTTP-6.1.1[POST /api/v1/auth/password-reset/confirm]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/account/email-replacement` | Session | Begin new-address verification. | <!-- ID: HTTP-6.1.1[POST /api/v1/account/email-replacement]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/auth/email-replacement/confirm` | Public | Confirm a valid replacement token. | <!-- ID: HTTP-6.1.1[POST /api/v1/auth/email-replacement/confirm]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `DELETE /api/v1/account` | Session | Anonymise the account under the retention contract. | <!-- ID: HTTP-6.1.1[DELETE /api/v1/account]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `PATCH /api/v1/preferences/language` | Optional session | Set browser language and account language when authenticated. | <!-- ID: HTTP-6.1.1[PATCH /api/v1/preferences/language]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/auth/{provider}/start` | Public | Start `oidc` or `saml` sign-in. | <!-- ID: HTTP-6.1.1[GET /api/v1/auth/{provider}/start]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/auth/oidc/callback` | Public | Complete OIDC sign-in. | <!-- ID: HTTP-6.1.1[GET /api/v1/auth/oidc/callback]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/auth/saml/callback` | Public | Complete SAML sign-in. | <!-- ID: HTTP-6.1.1[POST /api/v1/auth/saml/callback]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 7. Public portal operations

**7.1.1** Public portal operations MUST follow this table. Each row is independently addressable by method and route. <!-- ID: HTTP-7.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Method and route | Authentication | Atomic operation outcome |
| --- | --- | --- |
| `POST /api/v1/portal/attachments` | Optional session | Stage one validated attachment. | <!-- ID: HTTP-7.1.1[POST /api/v1/portal/attachments]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/portal/service-requests` | Optional session | Create one submitted request from the public form. | <!-- ID: HTTP-7.1.1[POST /api/v1/portal/service-requests]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/portal/service-request-drafts` | Session | Create an incomplete server-side draft. | <!-- ID: HTTP-7.1.1[POST /api/v1/portal/service-request-drafts]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/portal/service-request-drafts/{request_id}` | Session | Retrieve the owner's draft. | <!-- ID: HTTP-7.1.1[GET /api/v1/portal/service-request-drafts/{request_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `PATCH /api/v1/portal/service-request-drafts/{request_id}` | Session | Update supplied draft fields while retaining omitted fields. | <!-- ID: HTTP-7.1.1[PATCH /api/v1/portal/service-request-drafts/{request_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `DELETE /api/v1/portal/service-request-drafts/{request_id}` | Session | Delete the owner's draft. | <!-- ID: HTTP-7.1.1[DELETE /api/v1/portal/service-request-drafts/{request_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/portal/service-request-drafts/{request_id}/submit` | Session | Validate and submit the draft. | <!-- ID: HTTP-7.1.1[POST /api/v1/portal/service-request-drafts/{request_id}/submit]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/portal/service-requests` | Session | List portal-visible linked requests. | <!-- ID: HTTP-7.1.1[GET /api/v1/portal/service-requests]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/portal/service-requests/link` | Session | Link an anonymous request after number-and-email proof. | <!-- ID: HTTP-7.1.1[POST /api/v1/portal/service-requests/link]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/portal/service-requests/{request_id}/notes` | Session | Append one constituent note. | <!-- ID: HTTP-7.1.1[POST /api/v1/portal/service-requests/{request_id}/notes]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/portal/service-requests/{request_id}/reopen` | Session | Record one constituent reopening request. | <!-- ID: HTTP-7.1.1[POST /api/v1/portal/service-requests/{request_id}/reopen]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/public/service-request-status` | Public | Return public detail for an exact pair; either mismatch returns HTTP 404 with `{"request_detail":null}`. | <!-- ID: HTTP-7.1.1[POST /api/v1/public/service-request-status]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/public/branding` | Public | Return current published branding. | <!-- ID: HTTP-7.1.1[GET /api/v1/public/branding]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/public/content/{content_key}` | Public | Return current published localised content. | <!-- ID: HTTP-7.1.1[GET /api/v1/public/content/{content_key}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/public/help/{help_key}` | Public | Return current published localised help. | <!-- ID: HTTP-7.1.1[GET /api/v1/public/help/{help_key}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/public/vocabularies` | Public | Return the public vocabulary summary with localised status labels. | <!-- ID: HTTP-7.1.1[GET /api/v1/public/vocabularies]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/geocode` | Optional session | Proxy the mapping contract while retaining its token on the server. | <!-- ID: HTTP-7.1.1[POST /api/v1/geocode]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.1** A public-submit body MUST contain `summary`, `description`, `service_type`, and `requester`. <!-- ID: HTTP-7.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:817 §11.6.2; KIND: REFINEMENT -->

**7.2.2** A public-submit body MAY contain `location`, `custom_fields`, and `attachment_tokens`. <!-- ID: HTTP-7.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.3** `requester` MUST contain display name and email. <!-- ID: HTTP-7.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.4** `requester` MAY contain phone. <!-- ID: HTTP-7.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.2.5** Successful submission MUST return `request_id`, `request_number`, `status`, `version`, `created_at`, `links.self`, and applicable attachment metadata. <!-- ID: HTTP-7.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.1** A localised public read MUST accept an optional `language` query parameter. <!-- ID: HTTP-7.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.2** A `language` value of `EN`, `ES`, or `VI` MUST select that language. <!-- ID: HTTP-7.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.3** Without a supported `language` value, a localised public read MUST use the browser-session language preference, or `EN` when no preference is set. <!-- ID: HTTP-7.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.4** A localised public read MUST report the selected language as `language`. <!-- ID: HTTP-7.3.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.5** A text missing from the selected language MUST be returned in English. <!-- ID: HTTP-7.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:288 §6.7.3; KIND: REFINEMENT -->

**7.3.6** A localised help representation MUST contain `help_key`, `context_key`, `language`, `content_language`, `content`, `version`, and `updated_at`. <!-- ID: HTTP-7.3.6; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.7** `content_language` MUST identify the language of the returned `content`. <!-- ID: HTTP-7.3.7; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.8** An unknown help key MUST return HTTP 404 `NOT_FOUND`. <!-- ID: HTTP-7.3.8; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.9** A public vocabulary representation MUST contain `language` and `vocabularies`. <!-- ID: HTTP-7.3.9; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.10** `vocabularies` MUST contain one member for each vocabulary in the Domain Contract's public vocabulary summary, keyed by vocabulary key, with its values in contract order. <!-- ID: HTTP-7.3.10; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.11** A `service_request_status` item MUST contain `value`, `label`, and `label_language`. <!-- ID: HTTP-7.3.11; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.3.12** Every other public vocabulary item MUST contain `value`. <!-- ID: HTTP-7.3.12; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**7.4.1** `PATCH /api/v1/preferences/language` MUST accept a JSON body containing `language`. <!-- ID: HTTP-7.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:284 §6.7.2; KIND: REFINEMENT -->

**7.4.2** A supported `language` value MUST set the browser-session language preference and return HTTP 200 with `language`. <!-- ID: HTTP-7.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:284 §6.7.2; KIND: REFINEMENT -->

**7.4.3** The browser-session language preference MUST use the `city311_language` cookie with `Path=/`, `HttpOnly`, `SameSite=Lax`, and no expiry attribute. <!-- ID: HTTP-7.4.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:284 §6.7.2; KIND: REFINEMENT -->

**7.4.4** A missing `language` value MUST return HTTP 422 `VALIDATION_ERROR` with field `/language` and code `REQUIRED`. <!-- ID: HTTP-7.4.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:284 §6.7.2; KIND: REFINEMENT -->

**7.4.5** An unsupported `language` value MUST return HTTP 422 `VALIDATION_ERROR` with field `/language` and code `INVALID_VALUE`. <!-- ID: HTTP-7.4.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:284 §6.7.2; KIND: REFINEMENT -->

## 8. Staff service-request operations

**8.1.1** Staff request and constituent operations MUST follow this table. Each row is independently addressable by method and route. <!-- ID: HTTP-8.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Method and route | Atomic operation outcome |
| --- | --- |
| `GET /api/v1/staff/service-requests` | Return the actor's scoped queue. | <!-- ID: HTTP-8.1.1[GET /api/v1/staff/service-requests]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests` | Create a staff-intake request for an existing or concurrently created constituent. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/staff/service-requests/{request_id}` | Return scoped detail and available actions. | <!-- ID: HTTP-8.1.1[GET /api/v1/staff/service-requests/{request_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/transitions` | Apply one permitted lifecycle action. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/transitions]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/assignment` | Reassign the primary assignee with a reason. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/assignment]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `PUT /api/v1/staff/service-requests/{request_id}/collaborators/{staff_id}` | Add one collaborator. | <!-- ID: HTTP-8.1.1[PUT /api/v1/staff/service-requests/{request_id}/collaborators/{staff_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `DELETE /api/v1/staff/service-requests/{request_id}/collaborators/{staff_id}` | Remove one collaborator. | <!-- ID: HTTP-8.1.1[DELETE /api/v1/staff/service-requests/{request_id}/collaborators/{staff_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/notes` | Append one staff note. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/notes]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/constituents` | Add one typed constituent relationship. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/constituents]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `DELETE /api/v1/staff/service-requests/{request_id}/constituents/{constituent_id}` | Remove one allowed constituent relationship. | <!-- ID: HTTP-8.1.1[DELETE /api/v1/staff/service-requests/{request_id}/constituents/{constituent_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/reminders` | Create one staff reminder. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/reminders]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/reminders/{reminder_id}/{action}` | Apply `SNOOZE`, `COMPLETE`, or `CANCEL`. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/reminders/{reminder_id}/{action}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/reopen/approve` | Approve one reopening with a reason. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/reopen/approve]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/origin-class` | Apply one reasoned origin override. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/origin-class]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/scope-override` | Apply one reasoned department/district override. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/scope-override]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/{request_id}/duplicate-group` | Confirm group membership. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/{request_id}/duplicate-group]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `DELETE /api/v1/staff/service-requests/{request_id}/duplicate-group` | Remove group membership with a reason. | <!-- ID: HTTP-8.1.1[DELETE /api/v1/staff/service-requests/{request_id}/duplicate-group]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `POST /api/v1/staff/service-requests/bulk` | Apply one atomic bulk action. | <!-- ID: HTTP-8.1.1[POST /api/v1/staff/service-requests/bulk]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/staff/constituents` | Return scoped constituent search. | <!-- ID: HTTP-8.1.1[GET /api/v1/staff/constituents]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/staff/constituents/{constituent_id}` | Return scoped constituent detail. | <!-- ID: HTTP-8.1.1[GET /api/v1/staff/constituents/{constituent_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `GET /api/v1/attachments/{attachment_id}` | Return an authorised attachment. | <!-- ID: HTTP-8.1.1[GET /api/v1/attachments/{attachment_id}]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**8.2.1** Each protected operation MUST publish a stable capability name. <!-- ID: HTTP-8.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**8.2.2** Request detail MUST publish available actions derived from current role, department, district, assignment, relationship, status, and version. <!-- ID: HTTP-8.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 9. Workflow, audit, report, mail, and calendar operations

**9.1.1** Supporting staff operations MUST follow this table. Each semicolon-separated method and route is an independently addressable operation. <!-- ID: HTTP-9.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Family key | Operations |
| --- | --- |
| `workflows` | `GET /api/v1/admin/workflows`; `POST /api/v1/admin/workflows`; `GET /api/v1/admin/workflows/{workflow_id}`; `PATCH /api/v1/admin/workflows/{workflow_id}`; `POST /api/v1/admin/workflows/{workflow_id}/test`; `POST /api/v1/admin/workflows/{workflow_id}/activate`; `POST /api/v1/admin/workflows/{workflow_id}/deactivate`; `GET /api/v1/admin/workflow-executions`; `GET /api/v1/admin/workflow-executions/{execution_id}`. | <!-- ID: HTTP-9.1.1[workflows]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `audit` | `GET /api/v1/staff/audit-events`; `POST /api/v1/staff/audit-events/export`. | <!-- ID: HTTP-9.1.1[audit]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `reports` | `GET /api/v1/staff/reports/catalogue`; `POST /api/v1/staff/reports/run`; `GET /api/v1/staff/reports`; `POST /api/v1/staff/reports`; `PATCH /api/v1/staff/reports/{report_id}`; `POST /api/v1/staff/reports/{report_id}/share`; `POST /api/v1/staff/reports/{report_id}/export`. | <!-- ID: HTTP-9.1.1[reports]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `contact_export` | `POST /api/v1/staff/contact-email-export`. | <!-- ID: HTTP-9.1.1[contact_export]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `mail` | `POST /api/v1/staff/mail/preview`; `POST /api/v1/staff/mail`; `GET /api/v1/staff/mail/{delivery_id}`. | <!-- ID: HTTP-9.1.1[mail]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `calendar` | `POST /api/v1/staff/calendar/import`; `GET /api/v1/staff/calendar/export`. | <!-- ID: HTTP-9.1.1[calendar]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `operations` | `GET /api/v1/operations/{operation_id}`. | <!-- ID: HTTP-9.1.1[operations]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**9.2.1** A workflow write MUST use optimistic concurrency. <!-- ID: HTTP-9.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**9.2.2** A workflow definition MUST contain identifier, name, trigger, active state, conditions, actions, version, and update time. <!-- ID: HTTP-9.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**9.2.3** Workflow execution history MUST contain version, trigger, outcome, attempted actions, success, time, and applicable response status and sanitised error. <!-- ID: HTTP-9.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:336 §7.3.4; KIND: REFINEMENT -->

## 10. Administration operations

**10.1.1** Administration operations MUST follow this table. Each semicolon-separated method and route is an independently addressable operation. <!-- ID: HTTP-10.1.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

| Family key | Operations |
| --- | --- |
| `branding` | `GET /api/v1/admin/branding`; `PATCH /api/v1/admin/branding`; `POST /api/v1/admin/branding/preview`; `POST /api/v1/admin/branding/publish`; `POST /api/v1/admin/branding/rollback`; `GET /api/v1/admin/branding/versions`. | <!-- ID: HTTP-10.1.1[branding]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `content` | `GET /api/v1/admin/content`; `GET /api/v1/admin/content/{content_key}`; `PATCH /api/v1/admin/content/{content_key}`; `POST /api/v1/admin/content/{content_key}/preview`; `POST /api/v1/admin/content/{content_key}/publish`; `POST /api/v1/admin/content/{content_key}/rollback`; `GET /api/v1/admin/content/{content_key}/versions`. | <!-- ID: HTTP-10.1.1[content]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `help` | `GET /api/v1/admin/help/{help_key}`; `PATCH /api/v1/admin/help/{help_key}`; `POST /api/v1/admin/help/{help_key}/preview`; `POST /api/v1/admin/help/{help_key}/publish`; `POST /api/v1/admin/help/{help_key}/rollback`; `GET /api/v1/admin/help/{help_key}/versions`. | <!-- ID: HTTP-10.1.1[help]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `categories` | `GET /api/v1/admin/contact-categories`; `POST /api/v1/admin/contact-categories`; `PATCH /api/v1/admin/contact-categories/{category_code}`. | <!-- ID: HTTP-10.1.1[categories]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `custom_fields` | `GET /api/v1/admin/custom-fields`; `POST /api/v1/admin/custom-fields`; `PATCH /api/v1/admin/custom-fields/{field_key}`. | <!-- ID: HTTP-10.1.1[custom_fields]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `identity` | `GET /api/v1/admin/identity`; `PATCH /api/v1/admin/identity`. | <!-- ID: HTTP-10.1.1[identity]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
| `integrations` | `GET /api/v1/admin/integrations`; `GET /api/v1/admin/integrations/{integration_id}`; `PATCH /api/v1/admin/integrations/{integration_id}`; `POST /api/v1/admin/integrations/{integration_id}/rotate`; `POST /api/v1/admin/integrations/{integration_id}/revoke`. | <!-- ID: HTTP-10.1.1[integrations]; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**10.2.1** Identity-configuration read MUST contain effective OIDC and SAML endpoints and public client identifiers. <!-- ID: HTTP-10.2.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**10.2.2** Identity-configuration read MUST contain enabled states, actor-role mappings, version, and a secret-configured indicator. <!-- ID: HTTP-10.2.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**10.2.3** Identity-configuration read MUST NOT return a client secret. <!-- ID: HTTP-10.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**10.2.4** Identity-configuration update MUST use optimistic concurrency. <!-- ID: HTTP-10.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**10.3.1** Integration kind MUST be `CIVICWORKS`, `MAPPING`, `WORKFLOW_OAUTH`, `MAIL`, or `IDENTITY`. <!-- ID: HTTP-10.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:69 §2.2.6; KIND: REFINEMENT -->

**10.3.2** Integration read MUST expose status and non-secret configuration. <!-- ID: HTTP-10.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**10.3.3** Credential rotation MAY return a newly created credential once. <!-- ID: HTTP-10.3.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

## 11. Integration-client and callback operations

**11.1.1** `POST /api/v1/service-requests` MUST require bearer scope `service_requests.write`. <!-- ID: HTTP-11.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:816 §11.6.1; KIND: REFINEMENT -->

**11.1.2** It MUST require JSON content and `Idempotency-Key`. <!-- ID: HTTP-11.1.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.1.3** Initial success MUST use HTTP 201. <!-- ID: HTTP-11.1.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.1.4** Equivalent replay MUST use HTTP 200 with the original body. <!-- ID: HTTP-11.1.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.1.5** The request body MUST contain `summary`, `description`, `service_type`, and `requester`. <!-- ID: HTTP-11.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:371 §7.6.5; KIND: REFINEMENT -->

**11.1.6** The request body MAY contain `location`, inline `attachments`, and `custom_fields`. <!-- ID: HTTP-11.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:371 §7.6.5; KIND: REFINEMENT -->

**11.1.7** `custom_fields` MUST be an object keyed by active custom-field key. <!-- ID: HTTP-11.1.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:371 §7.6.5; KIND: REFINEMENT -->

**11.1.8** Initial success MUST return `request_id`, `request_number`, `status` with value `SUBMITTED`, `version`, `created_at`, and `links.self`. <!-- ID: HTTP-11.1.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:371 §7.6.5; KIND: REFINEMENT -->

**11.2.1** `GET /api/v1/export/{entity}` MUST require bearer scope `crm.export`. <!-- ID: HTTP-11.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:837 §11.7.1; KIND: REFINEMENT -->

**11.2.2** Entity MUST be `constituents`, `service-requests`, `audit-events`, or `follow-up-actions`. <!-- ID: HTTP-11.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:837 §11.7.1; KIND: REFINEMENT -->

**11.2.3** Export MUST accept `page_size`, `page_token`, `updated_since`, and entity-relevant filters. <!-- ID: HTTP-11.2.3; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.2.4** Export MUST use stable ascending identifier order. <!-- ID: HTTP-11.2.4; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.2.5** Export MUST enforce 60 requests per client per minute. <!-- ID: HTTP-11.2.5; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.2.6** HTTP 429 `RATE_LIMITED` MUST include `Retry-After` in whole seconds. <!-- ID: HTTP-11.2.6; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.2.7** A successful export response MUST contain `items`, `next_page_token` or null, and `generated_at`. <!-- ID: HTTP-11.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:841 §11.7.3; KIND: REFINEMENT -->

**11.2.8** Export items MUST use the Domain Contract fields, including active custom fields. <!-- ID: HTTP-11.2.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:841 §11.7.3; KIND: REFINEMENT -->

**11.2.9** An invalid export filter MUST return HTTP 422 `INVALID_FILTER`. <!-- ID: HTTP-11.2.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:844 §11.7.4; KIND: REFINEMENT -->

**11.2.10** An invalid export page token MUST return HTTP 400 `INVALID_PAGE_TOKEN`. <!-- ID: HTTP-11.2.10; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:844 §11.7.4; KIND: REFINEMENT -->

**11.3.1** `POST /integrations/civicworks/events` MUST receive the signed CivicWorks event from the External-Systems Contract. <!-- ID: HTTP-11.3.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.3.2** Signature, event identity, source case, and external version MUST be validated before changing CRM state. <!-- ID: HTTP-11.3.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.4.1** The CRM mapping client MUST consume `POST /internal/integrations/mapping/geocode`. <!-- ID: HTTP-11.4.1; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->

**11.4.2** The CRM workflow-target client MUST consume `POST /api/v1/actions` with scope `workflow.execute`. <!-- ID: HTTP-11.4.2; SOURCE: 没找到; KIND: INTERFACE_BOUNDARY (待审查) -->
