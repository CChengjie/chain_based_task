# City311 domain contract

Status: proposed authoring companion contract

Distribution: excluded from implementation-agent input

Contract version: 3.1.0

Numbered provisions are independently addressable. A keyed table row can be cited as `section [key]`. A table cell that states several field properties defines one field contract; its properties can be cited by name.

## 1. Time, identifiers, and language

**1.1.1** A protocol or export timestamp MUST use ISO 8601 with an explicit UTC offset. <!-- ID: DOMAIN-1.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.2** A UTC protocol or export timestamp SHOULD use the `Z` suffix. <!-- ID: DOMAIN-1.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.3** A user-visible timestamp MUST use `MM/DD/YYYY h:mm a ET`. <!-- ID: DOMAIN-1.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.4** User-visible conversion MUST apply the EST or EDT offset for the instant. <!-- ID: DOMAIN-1.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.1** An internal identifier MUST be opaque to clients. <!-- ID: DOMAIN-1.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.2** An internal identifier MUST remain immutable after creation. <!-- ID: DOMAIN-1.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.3** A submitted request number MUST have the form `SR-YYYY-NNNNN`. <!-- ID: DOMAIN-1.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.4** A draft MUST NOT have a public request number. <!-- ID: DOMAIN-1.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.3.1** Supported language codes MUST be `EN`, `ES`, and `VI`. <!-- ID: DOMAIN-1.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.3.2** `EN` MUST be the default and fallback language. <!-- ID: DOMAIN-1.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 2. Controlled vocabulary and routing

**2.1.1** Closed City311 vocabularies MUST follow this table. Each row is independently addressable by vocabulary key. <!-- ID: DOMAIN-2.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Vocabulary key | Values |
| --- | --- |
| `service_request_status` | `DRAFT`, `SUBMITTED`, `TRIAGED`, `ASSIGNED`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`, `REOPENED` | <!-- ID: DOMAIN-2.1.1[service_request_status]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `source_channel` | `PORTAL_ANONYMOUS`, `PORTAL_AUTHENTICATED`, `STAFF_IN_PERSON`, `API` | <!-- ID: DOMAIN-2.1.1[source_channel]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `origin_class` | `EXTERNAL`, `INTERNAL` | <!-- ID: DOMAIN-2.1.1[origin_class]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `relationship_type` | `PRIMARY_REQUESTER`, `AFFECTED_RESIDENT`, `PROPERTY_OWNER`, `REPORTER`, `ORGANISATION_CONTACT` | <!-- ID: DOMAIN-2.1.1[relationship_type]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `reminder_status` | `SCHEDULED`, `SNOOZED`, `COMPLETED`, `CANCELLED` | <!-- ID: DOMAIN-2.1.1[reminder_status]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `reminder_channel` | `EMAIL`, `IN_APP` | <!-- ID: DOMAIN-2.1.1[reminder_channel]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `language` | `EN`, `ES`, `VI` | <!-- ID: DOMAIN-2.1.1[language]; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1011 §15.1.1; KIND: REFINEMENT -->
| `phone_label` | `MOBILE`, `HOME`, `WORK` | <!-- ID: DOMAIN-2.1.1[phone_label]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `custom_field_type` | `TEXT`, `INTEGER`, `DECIMAL`, `DATE`, `DATETIME`, `BOOLEAN`, `SINGLE_CHOICE`, `MULTI_CHOICE` | <!-- ID: DOMAIN-2.1.1[custom_field_type]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `contact_category` | `RESIDENT`, `BUSINESS`, `BUSINESS_OWNER`, `VETERAN`, `NEIGHBORHOOD_ASSOCIATION`, `GOVERNMENT`, `OTHER` | <!-- ID: DOMAIN-2.1.1[contact_category]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `service_type` | `TREE_MAINTENANCE`, `POTHOLE`, `MISSED_TRASH`, `GENERAL_INQUIRY` | <!-- ID: DOMAIN-2.1.1[service_type]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `department_code` | `PUBLIC_WORKS`, `STREETS`, `SANITATION`, `GENERAL_SERVICES` | <!-- ID: DOMAIN-2.1.1[department_code]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `district_code` | `NORTH`, `CENTRAL`, `SOUTH` | <!-- ID: DOMAIN-2.1.1[district_code]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `application_role` | `public_visitor`, `constituent`, `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer`, `integration_client` | <!-- ID: DOMAIN-2.1.1[application_role]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `actor_role` | `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer` | <!-- ID: DOMAIN-2.1.1[actor_role]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `audit_actor_type` | `constituent`, `staff`, `integration_client`, `system` | <!-- ID: DOMAIN-2.1.1[audit_actor_type]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `authenticated_actor_class` | `any_authenticated_actor`, `constituent`, `staff` | <!-- ID: DOMAIN-2.1.1[authenticated_actor_class]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `resource_relationship` | `linked_request_constituent`, `resource_owner`, `reminder_recipient` | <!-- ID: DOMAIN-2.1.1[resource_relationship]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `request_action` | `TRIAGE`, `ASSIGN`, `START_PROGRESS`, `RESOLVE`, `CLOSE`, `REQUEST_REOPEN`, `APPROVE_REOPEN` | <!-- ID: DOMAIN-2.1.1[request_action]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `reminder_action` | `SNOOZE`, `COMPLETE`, `CANCEL` | <!-- ID: DOMAIN-2.1.1[reminder_action]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `civicworks_status` | `ASSIGNED`, `IN_PROGRESS`, `PARTIALLY_COMPLETED`, `COMPLETED` | <!-- ID: DOMAIN-2.1.1[civicworks_status]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `integration_kind` | `CIVICWORKS`, `MAPPING`, `WORKFLOW_OAUTH`, `MAIL`, `IDENTITY` | <!-- ID: DOMAIN-2.1.1[integration_kind]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `identity_provider` | `oidc`, `saml` | <!-- ID: DOMAIN-2.1.1[identity_provider]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `oauth_scope` | `crm.export`, `service_requests.write`, `workflow.execute` | <!-- ID: DOMAIN-2.1.1[oauth_scope]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `operation_status` | `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED` | <!-- ID: DOMAIN-2.1.1[operation_status]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `export_entity` | `constituents`, `service-requests`, `audit-events`, `follow-up-actions` | <!-- ID: DOMAIN-2.1.1[export_entity]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.1.2** English service-request status display labels MUST follow this table. Each row is independently addressable by status value. <!-- ID: DOMAIN-2.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:871 §12.3.3; KIND: REFINEMENT -->

| Status value | English display label |
| --- | --- |
| `DRAFT` | Draft |
| `SUBMITTED` | Submitted |
| `TRIAGED` | Triaged |
| `ASSIGNED` | Assigned |
| `IN_PROGRESS` | In progress |
| `RESOLVED` | Resolved |
| `CLOSED` | Closed |
| `REOPENED` | Reopened |

**2.1.3** An API representation MUST use the uppercase vocabulary value rather than its display label. <!-- ID: DOMAIN-2.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:871 §12.3.3; KIND: REFINEMENT -->

**2.1.4** Service-request states MUST carry the meanings in this table. Each row is independently addressable by status value. <!-- ID: DOMAIN-2.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:630 §10.1.1; KIND: REFINEMENT -->

| Status value | Meaning |
| --- | --- |
| `DRAFT` | Server-saved pre-submission record; a public request number is assigned on submission. |
| `SUBMITTED` | Accepted from a portal, staff, or API channel. |
| `TRIAGED` | Service type, ownership, priority, and location reviewed. |
| `ASSIGNED` | A primary staff assignee or external fulfilment owner exists. |
| `IN_PROGRESS` | Fulfilment work is active. |
| `RESOLVED` | Work is reported complete but may still be reviewed or reopened. |
| `CLOSED` | The request is administratively complete. |
| `REOPENED` | A resolved or closed request has been returned to active handling. |

**2.1.5** The public vocabulary summary MUST comprise `service_request_status`, `source_channel`, `origin_class`, `relationship_type`, `reminder_status`, `reminder_channel`, `language`, and `custom_field_type`, in that order. <!-- ID: DOMAIN-2.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1020 §15.1.1; KIND: REFINEMENT -->

**2.2.1** Initial service-type routing and location rules MUST follow this table. Each row is independently addressable by service-type key. <!-- ID: DOMAIN-2.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Service-type key | Owning department | Canonical address | Confirmed coordinates |
| --- | --- | --- | --- |
| `TREE_MAINTENANCE` | `PUBLIC_WORKS` | Required | Required | <!-- ID: DOMAIN-2.2.1[TREE_MAINTENANCE]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `POTHOLE` | `STREETS` | Required | Required | <!-- ID: DOMAIN-2.2.1[POTHOLE]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `MISSED_TRASH` | `SANITATION` | Required | Required | <!-- ID: DOMAIN-2.2.1[MISSED_TRASH]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `GENERAL_INQUIRY` | `GENERAL_SERVICES` | Optional | Optional | <!-- ID: DOMAIN-2.2.1[GENERAL_INQUIRY]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.3.1** Council-district display names MUST follow this table. Each row is independently addressable by district code. <!-- ID: DOMAIN-2.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1042 §15.2.1; KIND: REFINEMENT -->

| District code | Display name |
| --- | --- |
| `NORTH` | North District |
| `CENTRAL` | Central District |
| `SOUTH` | South District |

## 3. Constituent

**3.1.1** A constituent representation MUST follow this field table. Each row is independently addressable by field key. <!-- ID: DOMAIN-3.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Field key | Contract |
| --- | --- |
| `constituent_id` | Immutable internal identifier. | <!-- ID: DOMAIN-3.1.1[constituent_id]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `display_name` | Required; 1–120 Unicode characters. | <!-- ID: DOMAIN-3.1.1[display_name]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `login_identifier` | Required for a local account; 3–64 letters, digits, dot, underscore, or hyphen; compared in lowercase; globally unique. | <!-- ID: DOMAIN-3.1.1[login_identifier]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `emails` | At least one for a portal account; syntactically valid; verified login email is unique case-insensitively. | <!-- ID: DOMAIN-3.1.1[emails]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `phone_numbers` | Zero to three E.164 values, each with a phone label. | <!-- ID: DOMAIN-3.1.1[phone_numbers]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `addresses` | Zero to five structured addresses; at most one primary. | <!-- ID: DOMAIN-3.1.1[addresses]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `primary_category` | Exactly one active category code. | <!-- ID: DOMAIN-3.1.1[primary_category]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `preferred_language` | `EN`, `ES`, or `VI`; default `EN`. | <!-- ID: DOMAIN-3.1.1[preferred_language]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `email_opt_out` | Boolean; default false; true excludes the address from contact-email export. | <!-- ID: DOMAIN-3.1.1[email_opt_out]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `custom_fields` | Values admitted by active constituent field definitions. | <!-- ID: DOMAIN-3.1.1[custom_fields]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.1** A constituent MUST be able to change display name, phone numbers, addresses, primary category, and preferred language. <!-- ID: DOMAIN-3.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.2** Replacement of a verified email MUST complete only after verification of the new address. <!-- ID: DOMAIN-3.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.3** A historical request snapshot MUST retain contact values recorded for that event. <!-- ID: DOMAIN-3.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:494 §9.1.3; KIND: REFINEMENT -->

**3.2.4** An audit event MUST retain contact values required to explain its historical change. <!-- ID: DOMAIN-3.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:494 §9.1.3; KIND: REFINEMENT -->

**3.3.1** An administrator MUST be able to add a contact category. <!-- ID: DOMAIN-3.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:394 §7.8.5; KIND: REFINEMENT -->

**3.3.2** An administrator MUST be able to rename a contact category. <!-- ID: DOMAIN-3.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:394 §7.8.5; KIND: REFINEMENT -->

**3.3.3** A contact category in use MUST remain active until its contacts are reassigned. <!-- ID: DOMAIN-3.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:394 §7.8.5; KIND: REFINEMENT -->

## 4. Service request and location

**4.1.1** A service-request representation MUST follow this field table. Each row is independently addressable by field key. <!-- ID: DOMAIN-4.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Field key | Contract |
| --- | --- |
| `request_id` | Immutable internal identifier. | <!-- ID: DOMAIN-4.1.1[request_id]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `request_number` | Unique public number assigned on submission; absent for a draft. | <!-- ID: DOMAIN-4.1.1[request_number]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `summary` | Required; 5–160 Unicode characters. | <!-- ID: DOMAIN-4.1.1[summary]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `description` | Required; 10–5000 Unicode characters; plain text. | <!-- ID: DOMAIN-4.1.1[description]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `service_type` | Required active service type. | <!-- ID: DOMAIN-4.1.1[service_type]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `owning_department` | Required; initially derived from service type. | <!-- ID: DOMAIN-4.1.1[owning_department]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `council_district` | Optional controlled district. | <!-- ID: DOMAIN-4.1.1[council_district]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `source_channel` | Required source value. | <!-- ID: DOMAIN-4.1.1[source_channel]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `origin_class` | Required origin value. | <!-- ID: DOMAIN-4.1.1[origin_class]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `status` | Required lifecycle state. | <!-- ID: DOMAIN-4.1.1[status]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `primary_requester` | Exactly one at submission. | <!-- ID: DOMAIN-4.1.1[primary_requester]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `location` | Structured address with optional WGS84 coordinates. | <!-- ID: DOMAIN-4.1.1[location]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `duplicate_group_id` | Optional stable same-issue group identifier. | <!-- ID: DOMAIN-4.1.1[duplicate_group_id]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `version` | Positive server-maintained optimistic-concurrency value. | <!-- ID: DOMAIN-4.1.1[version]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `created_at`, `updated_at` | Server-generated timestamps. |
| `custom_fields` | Values admitted by active request field definitions. | <!-- ID: DOMAIN-4.1.1[custom_fields]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.2.1** A portal or integration submission MUST default `origin_class` to `EXTERNAL`. <!-- ID: DOMAIN-4.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.2.2** A staff in-person submission MUST default `origin_class` to `INTERNAL`. <!-- ID: DOMAIN-4.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:531 §9.2.3; KIND: REFINEMENT -->

**4.2.3** A department manager or platform administrator MAY override origin when supplying a non-empty reason. <!-- ID: DOMAIN-4.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.2.4** An origin override MUST audit previous value, new value, actor, reason, and time. <!-- ID: DOMAIN-4.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:676 §10.2.6; KIND: REFINEMENT -->

**4.3.1** A structured address MUST contain line 1, city, region, postal code, and country. <!-- ID: DOMAIN-4.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.2** A structured address MAY contain line 2. <!-- ID: DOMAIN-4.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.3** Coordinates MUST use WGS84 decimal degrees. <!-- ID: DOMAIN-4.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:567 §9.5.1; KIND: REFINEMENT -->

**4.3.4** Latitude MUST be between −90 and 90 inclusive. <!-- ID: DOMAIN-4.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.5** Longitude MUST be between −180 and 180 inclusive. <!-- ID: DOMAIN-4.3.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.6** Coordinates returned by the mapping fixture MUST be stored to four decimal places. <!-- ID: DOMAIN-4.3.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:567 §9.5.1; KIND: REFINEMENT -->

**4.3.7** User-confirmed moved coordinates MUST become authoritative for the request. <!-- ID: DOMAIN-4.3.7; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.8** Confirming moved coordinates MUST preserve the entered address. <!-- ID: DOMAIN-4.3.8; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 5. Relationships, notes, reminders, and attachments

**5.1.1** Every submitted request MUST have exactly one `PRIMARY_REQUESTER` relationship. <!-- ID: DOMAIN-5.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.2** A request, constituent, and relationship-type combination MUST be unique. <!-- ID: DOMAIN-5.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.3** A `PRIMARY_REQUESTER`, `AFFECTED_RESIDENT`, or `REPORTER` relationship MUST grant portal viewing when `portal_visible` is true. <!-- ID: DOMAIN-5.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:543 §9.3.3; KIND: REFINEMENT -->

**5.1.4** The primary requester MUST receive submission and lifecycle notifications. <!-- ID: DOMAIN-5.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.5** A portal-visible affected resident or reporter MUST receive status notifications when `notify_status` is true. <!-- ID: DOMAIN-5.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.6** `PROPERTY_OWNER` and `ORGANISATION_CONTACT` relationships MUST have notifications disabled by default. <!-- ID: DOMAIN-5.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:544 §9.3.4; KIND: REFINEMENT -->

**5.2.1** A constituent note MUST be append-only. <!-- ID: DOMAIN-5.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.2** A constituent note MUST contain note identifier, request identifier, author constituent, body, UTC creation time, and portal visibility. <!-- ID: DOMAIN-5.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:548 §9.3.5; KIND: REFINEMENT -->

**5.2.3** A constituent-note body MUST contain 1–2000 characters. <!-- ID: DOMAIN-5.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.4** A staff note MUST identify its staff actor and visibility. <!-- ID: DOMAIN-5.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.1** A reminder MUST contain stable identifier, request, title, due instant, timezone, one recipient, one channel, status, and completion metadata. <!-- ID: DOMAIN-5.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:549 §9.3.6; KIND: REFINEMENT -->

**5.3.2** Snooze MUST replace the due instant with a later instant. <!-- ID: DOMAIN-5.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.3** Snooze MUST record the previous due instant. <!-- ID: DOMAIN-5.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.4** Complete and cancel MUST be terminal reminder transitions. <!-- ID: DOMAIN-5.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.5** Repeated complete or cancel MUST be idempotent. <!-- ID: DOMAIN-5.3.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.6** A due reminder MUST create one logical email delivery or in-application notification across retries. <!-- ID: DOMAIN-5.3.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.1** A request MAY contain at most five attachments. <!-- ID: DOMAIN-5.4.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.2** One request attachment MUST be no larger than 10 MiB. <!-- ID: DOMAIN-5.4.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.3** Accepted request-attachment media types MUST be `image/jpeg`, `image/png`, `application/pdf`, `text/plain`, and `application/vnd.openxmlformats-officedocument.wordprocessingml.document`. <!-- ID: DOMAIN-5.4.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:557 §9.4.2; KIND: REFINEMENT -->

**5.4.4** An attachment basename MUST contain 1–120 characters. <!-- ID: DOMAIN-5.4.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.5** Attachment validation MUST complete before request creation. <!-- ID: DOMAIN-5.4.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.6** Attachment download authority MUST follow current request-view authority. <!-- ID: DOMAIN-5.4.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.7** A failed attachment validation MUST leave the request count unchanged. <!-- ID: DOMAIN-5.4.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:558 §9.4.3; KIND: REFINEMENT -->

**5.5.1** Every follow-up action MUST produce an append-only follow-up record. <!-- ID: DOMAIN-5.5.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:550 §9.3.7; KIND: REFINEMENT -->

**5.5.2** A follow-up record MUST contain action type, actor, UTC timestamp, local display time, request, visibility, and reportable payload. <!-- ID: DOMAIN-5.5.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:550 §9.3.7; KIND: REFINEMENT -->

## 6. Service-request lifecycle

**6.1.1** Allowed lifecycle edges MUST be: <!-- ID: DOMAIN-6.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

  **(a)** `DRAFT -> SUBMITTED`;

  **(b)** `SUBMITTED -> TRIAGED`;

  **(c)** `TRIAGED -> ASSIGNED`;

  **(d)** `ASSIGNED -> IN_PROGRESS`;

  **(e)** `IN_PROGRESS -> RESOLVED`;

  **(f)** `RESOLVED -> CLOSED`;

  **(g)** `RESOLVED -> REOPENED`;

  **(h)** `CLOSED -> REOPENED`;

  **(i)** `REOPENED -> ASSIGNED`; and

  **(j)** `REOPENED -> IN_PROGRESS`.

**6.1.2** A lifecycle transition MUST validate actor authority, required fields, current state, and expected version in one transaction. <!-- ID: DOMAIN-6.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.1.3** A transition using an edge absent from 6.1.1 MUST return `INVALID_STATUS_TRANSITION`. <!-- ID: DOMAIN-6.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.1.4** A rejected transition MUST leave the request unchanged. <!-- ID: DOMAIN-6.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.2.1** CivicWorks status mapping MUST follow this table. Each row is independently addressable by CivicWorks status key. <!-- ID: DOMAIN-6.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| CivicWorks status | CRM status |
| --- | --- |
| `ASSIGNED` | `ASSIGNED` | <!-- ID: DOMAIN-6.2.1[ASSIGNED]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `IN_PROGRESS` | `IN_PROGRESS` | <!-- ID: DOMAIN-6.2.1[IN_PROGRESS]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `PARTIALLY_COMPLETED` | `IN_PROGRESS` | <!-- ID: DOMAIN-6.2.1[PARTIALLY_COMPLETED]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `COMPLETED` | `RESOLVED` | <!-- ID: DOMAIN-6.2.1[COMPLETED]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.2.2** CivicWorks completion received while CRM is `ASSIGNED` MUST apply `ASSIGNED -> IN_PROGRESS -> RESOLVED` atomically. <!-- ID: DOMAIN-6.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.2.3** Redelivered completion while CRM is `RESOLVED`, `CLOSED`, or `REOPENED` MUST be acknowledged without a new lifecycle transition. <!-- ID: DOMAIN-6.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 7. Same-issue and bulk rules

**7.1.1** Automatic same-issue candidacy MUST require the same service type, coordinates within 50 metres, and submission within 24 hours. <!-- ID: DOMAIN-7.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.1.2** A supervisor MAY confirm or remove candidate group membership. <!-- ID: DOMAIN-7.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.1** A bulk selection MUST belong to one department. <!-- ID: DOMAIN-7.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.2** A bulk selection MUST belong to one duplicate group. <!-- ID: DOMAIN-7.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.3** Bulk-editable fields MUST be primary assignee, priority, status, and one staff-visible note. <!-- ID: DOMAIN-7.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.4** Bulk closure MUST accept only `RESOLVED` requests. <!-- ID: DOMAIN-7.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.5** Every bulk item MUST carry its expected version. <!-- ID: DOMAIN-7.2.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.6** A bulk validation or concurrency failure MUST identify the failing request. <!-- ID: DOMAIN-7.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:689 §10.3.5; KIND: REFINEMENT -->

**7.2.7** A failed bulk operation MUST leave every selected request unchanged. <!-- ID: DOMAIN-7.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:689 §10.3.5; KIND: REFINEMENT -->

## 8. Credentials and sessions

**8.1.1** A password MUST contain 12–128 characters. <!-- ID: DOMAIN-8.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.1.2** A password MUST contain characters from at least three of uppercase, lowercase, digit, and symbol. <!-- ID: DOMAIN-8.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.1.3** Password change MUST require the current password. <!-- ID: DOMAIN-8.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.1.4** Successful password change MUST revoke every other session. <!-- ID: DOMAIN-8.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.2.1** Password-reset request MUST return the same public response for every email. <!-- ID: DOMAIN-8.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.2.2** An eligible password-reset request MUST send one reset link. <!-- ID: DOMAIN-8.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.2.3** A reset token MUST be single-use. <!-- ID: DOMAIN-8.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.2.4** A reset token MUST expire 15 minutes after issue. <!-- ID: DOMAIN-8.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:710 §10.5.3; KIND: REFINEMENT -->

**8.2.5** A reset token MUST become invalid after successful use or issue of a newer token. <!-- ID: DOMAIN-8.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:710 §10.5.3; KIND: REFINEMENT -->

**8.2.6** Successful password reset MUST revoke all sessions. <!-- ID: DOMAIN-8.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:715 §10.5.5; KIND: REFINEMENT -->

**8.2.7** Successful password reset MUST send a security notification. <!-- ID: DOMAIN-8.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:715 §10.5.5; KIND: REFINEMENT -->

**8.2.8** A password-reset confirmation MUST distinguish `INVALID_RESET_TOKEN` from `EXPIRED_RESET_TOKEN`. <!-- ID: DOMAIN-8.2.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:711 §10.5.4; KIND: REFINEMENT -->

**8.3.1** Login-identifier change MUST require re-authentication. <!-- ID: DOMAIN-8.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.2** Successful login-identifier change MUST preserve the current session and revoke all other sessions. <!-- ID: DOMAIN-8.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.3** Successful login-identifier change MUST create an audit event and security notification containing old and new identifiers. <!-- ID: DOMAIN-8.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.4** A colliding login identifier MUST leave the identifier and sessions unchanged. <!-- ID: DOMAIN-8.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.4.1** A federated local session MUST expire after 30 minutes of inactivity or eight hours after issue, whichever occurs first. <!-- ID: DOMAIN-8.4.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 9. Audit and retention

**9.1.1** An audit event MUST contain stable identity, entity type and identifier, event type, actor type and identifier, UTC time, source channel, and applicable before and after values. <!-- ID: DOMAIN-9.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:588 §9.7.2; KIND: REFINEMENT -->

**9.1.2** An audit event MAY contain a correlation identifier or external event identifier. <!-- ID: DOMAIN-9.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**9.1.3** An audit event MUST exclude secrets, credentials, identity assertions, mail bodies, and attachment bodies. <!-- ID: DOMAIN-9.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**9.2.1** A service request, its audit events, and related public history MUST carry retention metadata for seven years after closure. <!-- ID: DOMAIN-9.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**9.2.2** Account deletion MUST remove usable credentials and current profile values. <!-- ID: DOMAIN-9.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:597 §9.7.5; KIND: REFINEMENT -->

**9.2.3** Account deletion MUST preserve retained business references through a non-identifying tombstone. <!-- ID: DOMAIN-9.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:597 §9.7.5; KIND: REFINEMENT -->

## 10. Reports and export

**10.1.1** The minimum report catalogue MUST follow this table. Each row is independently addressable by report key. <!-- ID: DOMAIN-10.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Report key | Contents |
| --- | --- |
| `request_volume` | Counts by creation date, service type, department, district, source channel, and origin class. | <!-- ID: DOMAIN-10.1.1[request_volume]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `request_status_age` | Request number, service type, department, status, creation, last update, and age. | <!-- ID: DOMAIN-10.1.1[request_status_age]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `assignment_workload` | Primary assignee, collaborator count, active request count, and overdue reminder count. | <!-- ID: DOMAIN-10.1.1[assignment_workload]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `resolution_performance` | Request number, service type, submission and resolution time, elapsed duration, and reopened indicator. | <!-- ID: DOMAIN-10.1.1[resolution_performance]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `follow_up_activity` | Request number, action type, actor, time, visibility, and department. | <!-- ID: DOMAIN-10.1.1[follow_up_activity]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.2.1** A report MUST support relevant date and vocabulary filters. <!-- ID: DOMAIN-10.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:616 §9.8.2; KIND: REFINEMENT -->

**10.2.2** A report MUST support one grouping dimension. <!-- ID: DOMAIN-10.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:616 §9.8.2; KIND: REFINEMENT -->

**10.2.3** A report MUST support up to three sort fields. <!-- ID: DOMAIN-10.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:622 §9.8.6; KIND: REFINEMENT -->

**10.2.4** A report definition MUST be saveable. <!-- ID: DOMAIN-10.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.2.5** A saved report MAY be shared only to a role whose effective scope is no wider than the creator's current scope. <!-- ID: DOMAIN-10.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:617 §9.8.3; KIND: REFINEMENT -->

**10.2.6** The report builder MUST support constituents, service requests, follow-up actions, active custom fields, and up to 20 output columns. <!-- ID: DOMAIN-10.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:622 §9.8.6; KIND: REFINEMENT -->

**10.3.1** Contact-email export MUST include verified contacts whose `email_opt_out` is false. <!-- ID: DOMAIN-10.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.3.2** Contact-email export MUST contain email, display name, primary category, preferred language, and opt-out value. <!-- ID: DOMAIN-10.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 11. Stable content and help keys

**11.1.1** Public content keys MUST be `HOME`, `SERVICE_CATALOGUE`, `HELP`, `FOOTER`, and `TERMS`. <!-- ID: DOMAIN-11.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:309 §7.1.5; KIND: REFINEMENT -->

**11.2.1** Stable contextual-help mappings MUST follow this table. Each row is independently addressable by context key. <!-- ID: DOMAIN-11.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Context key | Help key |
| --- | --- |
| `public.request.submit` | `public_request_submission` | <!-- ID: DOMAIN-11.2.1[public.request.submit]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `public.request.lookup` | `anonymous_status_lookup` | <!-- ID: DOMAIN-11.2.1[public.request.lookup]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `staff.request.triage` | `staff_triage` | <!-- ID: DOMAIN-11.2.1[staff.request.triage]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `staff.request.reassign` | `reassignment` | <!-- ID: DOMAIN-11.2.1[staff.request.reassign]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `staff.request.bulk-update` | `bulk_update` | <!-- ID: DOMAIN-11.2.1[staff.request.bulk-update]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `admin.workflow.author` | `workflow_authoring` | <!-- ID: DOMAIN-11.2.1[admin.workflow.author]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `staff.report.create` | `report_creation` | <!-- ID: DOMAIN-11.2.1[staff.report.create]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `admin.branding.publish` | `branding_publication` | <!-- ID: DOMAIN-11.2.1[admin.branding.publish]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.2.2** Initial English help content MUST follow this table. Each row is independently addressable by context key. <!-- ID: DOMAIN-11.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:429 §7.13.2; KIND: REFINEMENT -->

| Context key | Surface | Initial English content |
| --- | --- | --- |
| `public.request.submit` | Public request submission | Describe the issue, choose its type, and provide the location where City service is needed. |
| `public.request.lookup` | Anonymous status lookup | Enter the request number and the email used when the request was submitted. |
| `staff.request.triage` | Staff triage | Confirm the service type, owning department, location, priority, and possible duplicate group. |
| `staff.request.reassign` | Reassignment | Choose an authorised primary assignee and explain why responsibility is changing. |
| `staff.request.bulk-update` | Bulk update | Review the selected requests and confirm that the same change should apply to every eligible record. |
| `admin.workflow.author` | Workflow authoring | Choose a trigger, add conditions and actions, test the workflow, then activate it. |
| `staff.report.create` | Report creation | Choose a report, apply filters, grouping, and sorting, then save or export the result. |
| `admin.branding.publish` | Branding publication | Preview mobile, tablet, and desktop views before publishing the new brand version. |

## 12. Custom-field definitions

**12.1.1** A custom-field definition MUST contain a stable key, localised label, entity, type, required flag, optional default, active flag, and type-appropriate validation. <!-- ID: DOMAIN-12.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:580 §9.6.3; KIND: REFINEMENT -->

**12.1.2** A choice custom field MUST define an ordered value vocabulary. <!-- ID: DOMAIN-12.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:580 §9.6.3; KIND: REFINEMENT -->

## 13. Public seed dataset

**13.1.1** A clean seed MUST contain the departments, service types, and council districts in section 2. <!-- ID: DOMAIN-13.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1042 §15.2.1; KIND: REFINEMENT -->

**13.1.2** A clean seed MUST contain at least one active account for each `actor_role` value. <!-- ID: DOMAIN-13.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1070 §15.2.2; KIND: REFINEMENT -->

**13.1.3** A clean seed MUST contain two constituents. <!-- ID: DOMAIN-13.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1070 §15.2.2; KIND: REFINEMENT -->

**13.1.4** A clean seed MUST contain one request in each non-draft status required for regression observation. <!-- ID: DOMAIN-13.1.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1070 §15.2.2; KIND: REFINEMENT -->

**13.1.5** A clean seed MUST contain one server-saved draft. <!-- ID: DOMAIN-13.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1070 §15.2.2; KIND: REFINEMENT -->

**13.1.6** A clean seed MUST contain one historical audit trail. <!-- ID: DOMAIN-13.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1070 §15.2.2; KIND: REFINEMENT -->

**13.1.7** A clean seed MUST contain the initial published help content in 11.2.2. <!-- ID: DOMAIN-13.1.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1094 §15.4.1; KIND: REFINEMENT -->

**13.1.8** Seed-account credentials MUST be supplied by the runtime. <!-- ID: DOMAIN-13.1.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1070 §15.2.2; KIND: REFINEMENT -->

**13.1.9** Under a 2026 `BENCHMARK_NOW` value, the first newly allocated request number MUST be `SR-2026-00041`. <!-- ID: DOMAIN-13.1.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:1071 §15.2.3; KIND: REFINEMENT -->
