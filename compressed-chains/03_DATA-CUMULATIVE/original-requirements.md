# DATA-CUMULATIVE 原始需求文档

> 本文件只整理需求来源，不包含实现代码。
> “原始规格原文”部分直接摘自 `implementer-specification-draft-2026-08-23.docx` 的英文公共产品规格；条款编号、MUST/SHOULD/MAY 和表格值均保留。

## 对应 chain-based task

DATA-01..04：DAL、API Gateway、sink/webhook、Envoy 与 CLI。

## 原始规格原文

### Chapter 1

1  Document Status and Normative Rules
This chapter defines how to read and apply this specification.
1.1  Audience and authority
	1.1.1	This document is the public product specification supplied to the implementation agent. The implementation MUST satisfy every applicable MUST provision and preserve the regression surface in Chapter 3.
	1.1.2	The supplied repository, this document, and the public companion contracts together constitute the complete task input.
	1.1.3	If a public companion contract conflicts with this document about that external system's protocol, the companion contract controls the protocol and this document controls the CRM behavior that consumes it.
	1.1.4	A narrower rule applies when it explicitly identifies the earlier provision that it narrows and states the narrower rule.
	1.1.5	Provision numbers are stable within this specification and MUST be used when delivery notes or implementation tests identify the requirement they address.
1.2  Normative language
	1.2.1	MUST means a mandatory product behavior or constraint.
	1.2.2	SHOULD means a recommended behavior. An implementation may omit it when the delivery notes record a concrete compatibility or feasibility reason.
	1.2.3	MAY means an optional behavior subordinate to every applicable MUST.
	1.2.4	Examples are informative except where a provision explicitly fixes an example value.
	1.2.5	Headings and explanatory prose establish context; numbered provisions and their lettered or roman subdivisions establish the obligations used for implementation and verification.
	1.2.6	The following rules apply to subdivisions and normative tables:
	(a)	a parent provision supplies any subject, condition, and normative modal shared by its subdivisions;
	(b)	each lettered subparagraph states a separately applicable obligation and may be cited by its composite reference, such as 4.2.3(a);
	(c)	roman-numbered items may subdivide a lettered subparagraph only where separately addressable components of that obligation are required; and
	(d)	when a numbered provision introduces a table, the table's headings, rows, cells, notes, and stated values form part of that provision.
1.3  Terms
	1.3.1	The terms and meanings in Table 1.3.1-A apply throughout this specification.
Table 1.3.1-A : Core terms
Term
Meaning
Constituent
A person or organisation represented in the CRM and, when registered, able to use the public portal.
Service request
The CRM case used to report, triage, assign, fulfil, resolve, and close a 311 issue.
Request number
The public identifier of a submitted service request.
Staff user
An authenticated City worker operating the staff application.
External work order
A fulfilment record owned by CivicWorks and linked to one CRM service request.
Public fixture
A deterministic external service or dataset whose contract is supplied with the task.
Baseline
The behavior and data already present in the supplied brownfield repository before this task's changes.


### Chapter 3

3  Brownfield Baseline and Regression Contract
The repository supplied with the task represents the system currently in use and remains the system of record for the implementation.
3.1  Authoritative baseline
	3.1.1	The checked-out revision supplied in the task workspace is the authoritative baseline. Its local history and task manifest identify the exact revision.
	3.1.2	The baseline is Corteza-based and contains staff authentication, constituent/contact records, service-request records, departments, role-based access, basic workflow execution, file storage, an application API, and record history.
	3.1.3	Seeded organisations, users, roles, constituents, requests, workflow definitions, and audit records MUST remain addressable after migrations.
3.2  Permitted change
	3.2.1	The implementer MAY add or modify schemas, workflows, pages, services, configuration, migrations, and tests inside the supplied repository.
	3.2.2	The implementation MUST extend the baseline and continue to use its persisted records, authentication, and permission model.
	3.2.3	Migration code MUST be repeatable: applying migrations to an already migrated database MUST preserve the existing record set and identifiers.
3.3  Required regressions
	3.3.1	The baseline launch command MUST continue to start the application with a clean database and with an existing migrated database.
	3.3.2	A seeded staff user MUST still be able to sign in and sign out.
	3.3.3	Authorised staff MUST still be able to find, open, create, and update baseline constituent and service-request records.
	3.3.4	Existing attachments, history entries, ownership, department membership, and stable record identifiers MUST remain associated with their records.
	3.3.5	Existing API clients MUST continue to receive valid authentication and permission behavior for unchanged baseline endpoints.
	3.3.6	The new features MUST preserve the baseline department and district access boundaries.
3.4  Baseline data boundary
	3.4.1	At the beginning of each run:
	(a)	the task runtime resets to the public seed described in Appendix 15.2; and
	(b)	the product MUST derive its behavior from that seed and the actions performed during the run.
	3.4.2	Server-saved changes MUST persist across browser refresh and application-container restart when the database and persistent volume are retained.

### Chapter 6

6  Technical Requirements
This chapter contains only technology and compatibility constraints required by the brownfield baseline, deterministic runtime, or public interoperability boundaries.
6.1  Deployment mode
	6.1.1	The solution MUST run in the containerised cloud-style environment defined in Chapter 13.
	6.1.2	The runtime data and dependency requirements are as follows:
	(a)	application state MUST reside in the supplied PostgreSQL database and declared persistent storage; and
	(b)	every required hosted dependency MUST be declared in the task runtime.
6.2  Responsive Web Design
ORIGINAL 4.1.2: Solution uses a Responsive Web Design (RWD)
ORIGINAL 4.1.3: • The solution’s RWD scales to support: • Windows Computers
ORIGINAL 4.1.4: • iPads
ORIGINAL 4.1.5: • Android Tablets
ORIGINAL 4.1.6: • iPhones
ORIGINAL 4.1.7: • Android Phones
ORIGINAL 4.1.46: • Seamless access across Web and Mobile
ORIGINAL 4.1.66: Solution supports a responsive web design (RWD) in lieu of a separate mobile application
	6.2.1	The implementation MUST support the viewport ranges and corresponding layout expectations in Table 6.2.1-A.
Table 6.2.1-A : Supported viewport ranges
Class
CSS-pixel width
Required behavior
Mobile
360-767
Single-column layouts where needed; navigation, forms, tables or cards, and primary actions remain usable.
Tablet
768-1023
Adaptive navigation and multi-column layouts keep every required action visible.
Desktop
1024-1920
Full staff and public workflows remain usable while the document viewport stays within the device width.

	6.2.2	At every supported width, the document viewport MUST remain within the viewport during the journeys named in 6.4.1.
	6.2.3	Navigation, form controls, validation messages, and primary actions MUST remain visible and operable at every supported width.
	6.2.4	A signed-in user's account, server-saved records, and server-saved drafts MUST be available after sign-in on another supported device.
	6.2.5	Mobile and tablet support MUST be delivered through the responsive web application.
6.3  Supported client matrix
ORIGINAL 4.1.27: Solution runs under the following operating systems: • Microsoft Windows 10 or higher
ORIGINAL 4.1.28: • MAC iOS Version 10.11 or higher
ORIGINAL 4.1.30: All applications in the CRM solution are browser agnostic.
	6.3.1	The implementation MUST support the clients and rendering engines in Table 6.3.1-A.
Table 6.3.1-A : Minimum supported clients
Client family
Minimum version
Applicable viewport
Microsoft Edge on Windows 10 or later
128
Desktop
Google Chrome on Windows 10 or later
128
Desktop
Firefox on Windows 10 or macOS 13 or later
128
Desktop
Safari on macOS 13 or later
17
Desktop
Safari on iOS/iPadOS
17
Mobile or tablet
Chrome on Android
128
Mobile or tablet

	6.3.2	Every supported client MUST complete the same supported workflows with equivalent server-visible outcomes.
	6.3.3	Newer versions in the same browser family SHOULD remain compatible.
6.4  Accessibility
ORIGINAL 4.1.31: Solution is ADA compliant
	6.4.1	The login, service-request submission, request-status lookup, and staff request-update journeys MUST conform to WCAG 2.2 Level AA.
	6.4.2	All interactive controls in the journeys named in 6.4.1 MUST:
	(a)	be keyboard operable in a logical focus order; and
	(b)	show a visible focus indicator.
	6.4.3	The input and validation-error requirements are as follows:
	(a)	inputs MUST have programmatically associated labels;
	(b)	validation errors MUST be programmatically associated with the affected inputs; and
	(c)	validation errors MUST be summarised at form level.
	6.4.4	Status changes and asynchronous errors MUST be announced to assistive technology while preserving the current page context.
6.5  Security and content safety
	6.5.1	Every server operation MUST enforce authentication and authorisation independently of the client interface.
	6.5.2	Session cookies MUST:
	(a)	be HttpOnly and SameSite=Lax or stricter; and
	(b)	also be Secure in production mode.
	6.5.3	Rich HTML and administrator-authored content MUST be sanitised according to 11.5.7 before storage or rendering.
	6.5.4	Secrets MUST be obtained from runtime configuration and remain confined to the server-side runtime.
6.6  Time and locale
ORIGINAL 4.1.22: Date formats are consistent throughout the software on all applications
	6.6.1	The application business timezone is America/New_York.
	6.6.2	User-visible date-times MUST:
	(a)	use MM/DD/YYYY h:mm a followed by ET; and
	(b)	apply EST or EDT according to the instant.
	6.6.3	The following API, event, and export timestamp rules apply:
	(a)	timestamps MUST use ISO 8601 with an explicit UTC offset; and
	(b)	UTC timestamps SHOULD use the Z suffix.
6.7  Languages
ORIGINAL 4.1.54: Solution provides a "multi-language" capability (e.g. Spanish, Vietnamese, etc.)
ORIGINAL 4.1.56: • Data labels and static content
	6.7.1	The public-portal language requirements are as follows:
	(a)	the portal MUST support English, Spanish, and Vietnamese; and
	(b)	English is the default and fallback language.
	6.7.2	The language selector MUST:
	(a)	be available before and after sign-in;
	(b)	persist the selection for the browser session; and
	(c)	persist the selection to the account of an authenticated constituent.
	6.7.3	The translation-catalogue requirements are as follows:
	(a)	the supplied catalogue owns labels, validation messages, status labels, static content, and contextual help covered by this task; and
	(b)	a missing translation MUST render the corresponding English fallback text.

### Chapter 9

9  Data, Validation and Persistence
This chapter owns entity shape, validation, vocabulary, retention, and persistence behavior.
9.1  Constituent profile
ORIGINAL 4.3.13: • Name?
ORIGINAL 4.3.14: • Address?
ORIGINAL 4.3.15: • Phone Number?
	9.1.1	A constituent record MUST contain the fields and validation rules in Table 9.1.1-A.
Table 9.1.1-A : Constituent fields
Field
Rule
constituent_id
Immutable internal identifier.
display_name
Required, 1-120 Unicode characters.
login_identifier
Required for local accounts; 3-64 characters; lowercase comparison; letters, digits, dot, underscore, and hyphen; globally unique.
email
At least one required for portal accounts; valid address; case-insensitive uniqueness among verified login emails.
phone_numbers
Zero to three E.164 values, each labelled MOBILE, HOME, or WORK.
addresses
Zero to five structured addresses; one may be primary.
primary_category
Exactly one active category code.
preferred_language
EN, ES, or VI; default EN.
email_opt_out
Boolean; default false; excludes the address from contact-email exports when true.

	9.1.2	The constituent-editing rules are as follows:
	(a)	a constituent MAY edit display name, phone numbers, addresses, primary category, and preferred language; and
	(b)	verified email replacement MUST require verification of the new address.
	9.1.3	Historical request snapshots and audit records MUST retain the address and phone values recorded at the time of each event.
9.2  Service request
ORIGINAL 4.2.59: Ability to clearly identify and differentiate external vs. internal service requests/work orders for reporting purposes
	9.2.1	A service-request record MUST contain the fields and validation rules in Table 9.2.1-A.
Table 9.2.1-A : Service-request fields
Field
Required rule
request_id
Immutable internal identifier.
request_number
Assigned on submission as SR-YYYY-NNNNN; unique; absent while DRAFT.
summary
Required; 5-160 Unicode characters.
description
Required; 10-5000 Unicode characters; plain text.
service_type
Required active code from Appendix 15.2.
owning_department
Required; defaults from service type.
council_district
Optional code from Appendix 15.2.
source_channel
PORTAL_ANONYMOUS, PORTAL_AUTHENTICATED, STAFF_IN_PERSON, or API.
origin_class
EXTERNAL or INTERNAL.
status
State from 10.1.2.
primary_requester
Required at submission.
location
Structured address and optional WGS84 coordinates.
duplicate_group_id
Optional stable identifier for the same-issue group.
created_at / updated_at
Server-generated ISO 8601 instants.

	9.2.2	Request numbers MUST be generated atomically and remain unique across successful, deleted, and failed submissions.
	9.2.3	The default origin class is EXTERNAL for portal and API submissions and INTERNAL for staff in-person submissions.
	9.2.4	An origin-class override MUST:
	(a)	be available to a department manager or administrator when a non-empty reason is supplied; and
	(b)	audit the prior value, new value, reason, actor, and time.
9.3  Relationships, notes, reminders, and follow-up
ORIGINAL 4.2.28: Ability to link multiple customers to a service request/work order
ORIGINAL 4.2.32: Ability for each constituent to add notes that are time and date stamped
ORIGINAL 4.3.19: • The date, time, and user of each follow-up action above?
	9.3.1	Linked-constituent relationship types are PRIMARY_REQUESTER, AFFECTED_RESIDENT, PROPERTY_OWNER, REPORTER, and ORGANISATION_CONTACT.
	9.3.2	The linked-constituent cardinality rules are as follows:
	(a)	exactly one link MUST be PRIMARY_REQUESTER; and
	(b)	each request, constituent, and relationship-type combination MUST be unique.
	9.3.3	Request-view access is granted to a linked constituent when the relationship is PRIMARY_REQUESTER, AFFECTED_RESIDENT, or REPORTER and the link is marked portal_visible.
	9.3.4	Linked-constituent notification behavior is as follows:
	(a)	the primary requester receives submission, status-change, resolution, closure, and reopening notifications;
	(b)	a portal-visible AFFECTED_RESIDENT or REPORTER receives status notifications when notify_status=true; and
	(c)	PROPERTY_OWNER and ORGANISATION_CONTACT links have notifications disabled by default.
	9.3.5	Constituent notes are append-only and contain note_id, request_id, author_constituent_id, body of 1-2000 characters, created_at in UTC, and portal visibility.
	9.3.6	A reminder contains reminder_id, request_id, title, due_at, timezone, recipient_staff_id, channel EMAIL or IN_APP, status SCHEDULED, SNOOZED, COMPLETED, or CANCELLED, and completion metadata.
	9.3.7	Every follow-up action MUST produce an append-only record containing action type, actor, UTC timestamp, local display time, request, visibility, and reportable payload.
9.4  Attachments
ORIGINAL 4.2.17: Ability to submit file attachments to service requests
ORIGINAL 4.2.44: Ability to submit requests with attachments
	9.4.1	The attachment cardinality and size rules are as follows:
	(a)	a request MAY contain up to five attachments; and
	(b)	each attachment MUST have a size of 10 MiB or less.
	9.4.2	Allowed media types are image/jpeg, image/png, application/pdf, text/plain, and application/vnd.openxmlformats-officedocument.wordprocessingml.document.
	9.4.3	For an attempted attachment submission:
	(a)	the original filename MUST contain 1-120 characters after path components are removed;
	(b)	attachment validation MUST precede request creation; and
	(c)	a validation failure MUST leave the request count unchanged.
	9.4.4	The attachment-access and external-payload rules are as follows:
	(a)	attachment download access MUST follow request-view permission; and
	(b)	external-system payloads may include attachment bytes when a companion contract explicitly requires them.
9.5  Location and geocoding
ORIGINAL 4.2.45: Ability to submit geotagged requests
	9.5.1	Coordinates MUST use WGS84 decimal degrees with latitude in [-90, 90], longitude in [-180, 180], and four decimal places when stored from the mapping fixture.
	9.5.2	For a marker returned by the mapping fixture:
	(a)	the marker MAY be moved;
	(b)	user-confirmed coordinates become authoritative; and
	(c)	the entered address is retained.
	9.5.3	Service-type location requirements are as follows:
	(a)	POTHOLE, MISSED_TRASH, and TREE_MAINTENANCE require a canonical address and confirmed coordinates before submission; and
	(b)	location is optional for GENERAL_INQUIRY.
9.6  Contact categories and custom fields
ORIGINAL 4.2.35: Ability to categorize contacts such as Business, Veteran, Resident, Business owner, Neighborhood Association, etc.
ORIGINAL 4.3.21: Ability to add and report on custom fields
	9.6.1	The initial contact-category vocabulary is RESIDENT, BUSINESS, BUSINESS_OWNER, VETERAN, NEIGHBORHOOD_ASSOCIATION, GOVERNMENT, and OTHER.
	9.6.2	Custom fields are supported on constituents and service requests with types TEXT, INTEGER, DECIMAL, DATE, DATETIME, BOOLEAN, SINGLE_CHOICE, and MULTI_CHOICE.
	9.6.3	A custom-field definition MUST:
	(a)	include a stable key, localised label, entity, type, required flag, optional default, active flag, and type-appropriate validation; and
	(b)	define an ordered value vocabulary when the field is a choice field.
	9.6.4	Active custom fields MUST appear in authorised create/edit forms, search filters, detail views, reports, CSV exports, and the data-export API.
	9.6.5	Changing or deactivating a field definition MUST preserve previously stored values and audit history.
9.7  Audit and retention
ORIGINAL 4.2.57: Solution has an audit trail for CRM record updates and service requests
	9.7.1	Audit events MUST cover create, update, status transition, assignment, collaborator change, note, attachment, reminder, category change, custom-field definition, workflow activation and execution, identity link, identifier change, password reset, origin-class override, email send, report export, and data export.
	9.7.2	Each audit event MUST contain entity type and identifier, event type, actor type and identifier, UTC timestamp, source channel, and before and after values for changed fields.
	9.7.3	The audit-entry access rules are as follows:
	(a)	audit entries MUST be immutable through application and public APIs;
	(b)	department managers may view and export entries within their department scope;
	(c)	platform administrators may view and export all entries; and
	(d)	department managers and platform administrators may not edit audit entries.
	9.7.4	The retention requirements are as follows:
	(a)	service requests, audit entries, and related history MUST be retained for seven years from closure; and
	(b)	during a benchmark run, the implementation MUST preserve retention metadata and retain these records.
	9.7.5	User-requested account deletion MUST anonymise login credentials and current profile values while preserving request, audit, and legal-retention references through a non-identifying tombstone.
9.8  Reports and exports
ORIGINAL 4.2.62: Ability to extract email addresses from the CRM
ORIGINAL 4.3.20: Ability to create custom reports
	9.8.1	The implementation MUST provide the minimum report catalogue in Table 9.8.1-A.
Table 9.8.1-A : Minimum reports
Report
Required fields and operations
Request volume
Count by created date, service type, department, district, source channel, and origin class.
Request status and age
Request number, service type, department, status, created time, last update, and age.
Assignment workload
Primary assignee, collaborator count, active request count, overdue reminder count.
Resolution performance
Request number, service type, submitted time, resolved time, elapsed duration, reopened flag.
Follow-up activity
Request number, action type, actor, time, visibility, and department.

	9.8.2	Reports MUST support date-range and relevant vocabulary filters, multi-column sorting, one grouping dimension, saved report definitions, and UTF-8 CSV export.
	9.8.3	Saved reports belong to their creator and MAY be shared with roles whose record scope is equal to or narrower than the creator's current scope.
	9.8.4	Contact-email export MUST:
	(a)	include email, display_name, primary_category, preferred_language, and opt_out; and
	(b)	include only records with a verified email and opt_out=false.
	9.8.5	CSV files MUST use UTF-8 with a header row, comma delimiter, RFC 4180 quoting, CRLF line endings, and ISO 8601 timestamp values.
	9.8.6	The report builder MUST support service requests, constituents, and follow-up actions; all built-in fields and active custom fields for the selected entity; up to 20 output columns; the filters in the minimum reports; one grouping field; and ascending or descending sort on up to three fields.

### Chapter 11

11  External-System Contracts
Public fixture contracts exist to make required integrations reproducible. Runtime-specific hostnames and secrets are supplied through environment variables.
11.1  CivicWorks work-order service
	11.1.1	The file civicworks-consumer-system.implementer-input.md is the authoritative public contract for service discovery, authentication, work-order resources, idempotent creation, lookup, signed events, retries, and errors.
	11.1.2	The CRM MUST obtain CIVICWORKS_BASE_URL, CIVICWORKS_API_TOKEN, CIVICWORKS_WEBHOOK_SECRET, and BENCHMARK_RUN_ID from runtime configuration.
	11.1.3	The CivicWorks payload may consist of source identifiers, service type, summary, owning department, non-sensitive location, and callback information required by the contract.
11.2  Mapping fixture
ORIGINAL 4.1.32: Solution integrates with Ersi/ArcGIS
	11.2.1	The mapping service contract uses:
	(a)	MAP_BASE_URL and MAP_API_TOKEN for service discovery and credentials; and
	(b)	UTF-8 JSON and Authorization: Bearer <MAP_API_TOKEN> for requests.
	11.2.2	POST /api/v1/geocode:
	(a)	accepts {"address": string}; and
	(b)	returns HTTP 200 with address, latitude, longitude, precision_digits: 4, and provider: BENCHMARK_MAP on success.
	11.2.3	The mapping fixture responds as follows:
	(a)	a recognised public fixture address returns its fixed coordinates from Appendix 15.3; and
	(b)	an unrecognised address returns HTTP 404 and {"error":"ADDRESS_NOT_FOUND","retryable":false}.
	11.2.4	Mapping-service failures are represented as follows:
	(a)	missing authentication returns 401 MAP_UNAUTHENTICATED; and
	(b)	a controlled outage returns 503 MAP_TEMPORARILY_UNAVAILABLE with retryable=true.
11.3  Identity-provider fixture
ORIGINAL 4.1.26: • SAML
ORIGINAL 4.1.38: Solution supports single sign-on for City employees to authenticate using Active Directory credentials.
	11.3.1	The fixture supplies OIDC_ISSUER_URL, OIDC_STAFF_CLIENT_ID, OIDC_PUBLIC_CLIENT_ID, OIDC_CLIENT_SECRET, SAML_METADATA_URL, and SAML_SP_ENTITY_ID.
	11.3.2	OIDC interactive login MUST use Authorization Code with PKCE, validate issuer, audience, signature, expiry, nonce, and state, and request scopes openid profile email.
	11.3.3	OIDC identity claims MUST:
	(a)	include sub, email, email_verified, name, actor_type, department_codes, district_codes, and roles; and
	(b)	set email_verified to true.
	11.3.4	OIDC actor and role mapping is as follows:
	(a)	staff role values map as service_agent, supervisor, department_manager, workflow_designer, and platform_administrator; and
	(b)	public OIDC accounts require actor_type=constituent.
	11.3.5	SAML login MUST:
	(a)	consume signed assertions from the published metadata; and
	(b)	receive persistent NameID, email, displayName, departmentCodes, districtCodes, and roles using the staff role vocabulary.
	11.3.6	Federated-account lifecycle behavior MUST:
	(a)	create an active local account with the asserted immutable provider subject during just-in-time provisioning;
	(b)	update the account identified by that provider subject on later logins; and
	(c)	use the explicit linking flow for verified-email account linking.
	11.3.7	Missing required claims, invalid signature, invalid audience, expired assertion, or disallowed actor type MUST return an authentication failure and leave the persisted account set unchanged.
	11.3.8	Federated local sessions are governed as follows:
	(a)	a session expires after 30 minutes of inactivity or eight hours after issue, whichever occurs first; and
	(b)	a successful identity-provider logout MUST invalidate the session immediately.
	11.3.9	The identity fixture's API-client behavior is as follows:
	(a)	the fixture issues access tokens for audience city-311-crm using client credentials and scopes service_requests.write and crm.export; and
	(b)	the runtime supplies CRM_API_CLIENT_ID and CRM_API_CLIENT_SECRET to authorised fixture clients.
11.4  OAuth workflow-target fixture
ORIGINAL 4.1.25: • OAuth
	11.4.1	The fixture supplies WORKFLOW_OAUTH_TOKEN_URL, WORKFLOW_API_BASE_URL, WORKFLOW_CLIENT_ID, and WORKFLOW_CLIENT_SECRET.
	11.4.2	The workflow OAuth token endpoint:
	(a)	accepts client_credentials with scope workflow.execute and returns a bearer token valid for 60 seconds; and
	(b)	issues a new token when the client requests one after expiry.
	11.4.3	POST /api/v1/actions:
	(a)	accepts a JSON object containing action, request_id, and payload; and
	(b)	returns HTTP 202 with execution_id and accepted_at when authorised.
	11.4.4	The workflow OAuth fixture returns:
	(a)	403 INSUFFICIENT_SCOPE for a missing scope;
	(b)	401 INVALID_CLIENT for invalid or revoked credentials;
	(c)	401 INVALID_TOKEN for an expired access token; and
	(d)	503 TEMPORARILY_UNAVAILABLE for a controlled outage.
	11.4.5	The configured workflow client connection MUST support:
	(a)	revocation and replacement by administrators; and
	(b)	masking of secrets after saving.
11.5  Combined mail fixture
ORIGINAL 4.1.34: Solution integrates with 0365 Mail Server?
ORIGINAL 4.2.61: Solution provides rich HTML-based email functionality
	11.5.1	The fixture supplies MAIL_SMTP_HOST, MAIL_SMTP_PORT, MAIL_SMTP_USERNAME, MAIL_SMTP_PASSWORD, MAIL_API_BASE_URL, and MAIL_API_TOKEN.
	11.5.2	Application outbound mail MUST use authenticated SMTP with STARTTLS and sender noreply@city.example unless an authorised template supplies another @city.example sender.
	11.5.3	Each outbound message MUST:
	(a)	contain a non-empty subject, from value, at least one to recipient, and a text body, with an optional HTML body and attachments; and
	(b)	have a stable delivery idempotency key created by the application.
	11.5.4	The public capture API GET /api/v1/messages?recipient={email} returns captured messages with message_id, delivery_key, subject, from, to, text, html, attachments, and accepted_at.
	11.5.5	POST /api/v1/inbound is available for fixture-side task support. CRM mail behavior within this specification comprises the outbound delivery and capture surfaces in 11.5.1-11.5.4 and 11.5.6-11.5.8.
	11.5.6	Fixture response codes 421 and 451 are retryable; 550 and 553 are permanent. Delivery behavior follows Section 10.6.
	11.5.7	Sanitised HTML MUST contain elements from the set p, br, strong, em, ul, ol, li, a, table, thead, tbody, tr, th, and td, and attributes from the set href, title, colspan, and rowspan.
	11.5.8	A composed message attachment set MAY contain:
	(a)	at most three attachments of at most 5 MiB each; and
	(b)	only image/jpeg, image/png, application/pdf, text/plain, and application/vnd.openxmlformats-officedocument.wordprocessingml.document media types.
11.6  Service-request API
ORIGINAL 4.2.15: Ability to submit service requests via API utilizing 3rd party software
	11.6.1	POST /api/v1/service-requests requires OAuth scope service_requests.write, Content-Type application/json, and Idempotency-Key.
	11.6.2	The request body uses the Chapter 9 schema fields summary, description, service_type, requester, optional location, optional attachments, and optional custom_fields.
	11.6.3	POST /api/v1/service-requests responds as follows:
	(a)	a successful new submission returns HTTP 201 with request_id, request_number, status=SUBMITTED, version, created_at, and links.self;
	(b)	an equivalent replay returns HTTP 200 with the original body; and
	(c)	reuse of an idempotency key with different content returns HTTP 409 IDEMPOTENCY_CONFLICT.
	11.6.4	POST /api/v1/service-requests returns:
	(a)	HTTP 422 VALIDATION_ERROR with an errors array of field and code for malformed input;
	(b)	HTTP 401 for missing authentication;
	(c)	HTTP 403 for missing scope; and
	(d)	HTTP 409 VERSION_CONFLICT for a stale update.
	11.6.5	The service-request submission body uses:
	(a)	a requester object containing display_name and email and optionally phone;
	(b)	a location object containing address and optionally latitude and longitude;
	(c)	attachment objects containing filename, media_type, and content_base64; and
	(d)	a custom_fields object keyed by active custom-field key.
	11.6.6	API error objects:
	(a)	use {"error": string, "message": string, "retryable": boolean, "errors": [{"field": string, "code": string}]}; and
	(b)	include the errors array for field-specific errors and may omit it for other errors.
11.7  CRM data-export API
ORIGINAL 4.3.23: Solution allows unfettered access to City’s raw data via API or other interface
	11.7.1	GET /api/v1/export/{entity} supports constituents, service-requests, audit-events, and follow-up-actions for clients with scope crm.export and role-authorised record scope.
	11.7.2	The export API MUST:
	(a)	support page_size from 1 to 100 with default 50, opaque page_token, updated_since, and entity-relevant filters; and
	(b)	return results in stable ascending identifier order within each page.
	11.7.3	A successful export response:
	(a)	contains items, next_page_token or null, and generated_at; and
	(b)	uses the Chapter 9 item fields, including active custom fields.
	11.7.4	The export API uses the following error and rate-limit behavior:
	(a)	HTTP 422 INVALID_FILTER for invalid filters;
	(b)	HTTP 400 INVALID_PAGE_TOKEN for an invalid page token;
	(c)	HTTP 429 RATE_LIMITED with Retry-After for excess requests; and
	(d)	rate-limit enforcement at 60 requests per client per minute.

### Chapter 13

13  Runtime and Configuration Contract
The application must be reproducible in the supplied Linux Docker environment.
13.1  Launch and health
ORIGINAL 4.1.14: Solution runs in a cloud environment
	13.1.1	From the repository root, the single command docker compose up --build -d MUST launch the application and its declared database dependencies.
	13.1.2	The application MUST:
	(a)	be reachable at APP_BASE_URL; and
	(b)	expose GET /healthz as a public health endpoint.
	13.1.3	The /healthz endpoint MUST:
	(a)	within 120 seconds of launch, return HTTP 200 and JSON containing status=ok and database=ok; and
	(b)	return a non-200 status while required migrations or database connectivity are unavailable.
	13.1.4	The application MUST apply required migrations automatically or through a documented non-interactive startup step invoked by the compose configuration.
13.2  Configuration inputs
	13.2.1	The implementation MUST accept and apply the public runtime configuration inputs in Table 13.2.1-A.
Table 13.2.1-A : Required public configuration
Variable
Purpose
APP_BASE_URL
Externally reachable application origin.
DATABASE_URL
PostgreSQL connection string.
SESSION_SECRET
Application session signing/encryption secret.
BENCHMARK_TIMEZONE
America/New_York.
BENCHMARK_NOW
Deterministic fixture instant for scheduled behavior.
BENCHMARK_SEED
Deterministic seed identifier.
CIVICWORKS_*
CivicWorks discovery, token, webhook secret, and run identifier.
MAP_*
Mapping fixture discovery and token.
MAIL_*
SMTP and capture-API discovery and credentials.
OIDC_* / SAML_*
Identity-provider discovery and client configuration.
CRM_API_CLIENT_ID / CRM_API_CLIENT_SECRET
Public fixture client used to obtain scoped CRM API tokens.
WORKFLOW_*
OAuth workflow-target discovery and client credentials.

	13.2.2	The implementation MUST:
	(a)	read the public configuration inputs at runtime; and
	(b)	fail health readiness with a diagnostic when a required value is absent or malformed.
	13.2.3	The application MUST obtain public fixture hostnames, ports, tokens, and secrets from the supplied runtime configuration.
13.3  Persistence and restart
	13.3.1	PostgreSQL data and uploaded attachment bytes MUST use declared persistent volumes.
	13.3.2	Restarting only the application container MUST preserve accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state.
	13.3.3	The public seed process MUST:
	(a)	seed the dataset in Appendix 15.2 exactly once for a clean run; and
	(b)	be idempotent when re-run.
13.4  Deterministic time and identifiers
	13.4.1	Scheduled behavior and its presentation are governed as follows:
	(a)	scheduled behavior MUST use BENCHMARK_NOW when supplied by the runtime; and
	(b)	user-visible conversion follows America/New_York.
	13.4.2	Generated identifiers MUST be unique and stable after creation.
	13.4.3	Request-number sequencing MUST:
	(a)	start from the seed's next available value; and
	(b)	remain transactional under concurrent submissions.
13.5  Allowed dependencies
	13.5.1	The runtime MAY include the application, PostgreSQL, worker, queue, and declared static-file service containers.
	13.5.2	Every runtime dependency MUST be declared and available in the supplied evaluation environment.

### Chapter 14

14  Observable Acceptance and Regression Surfaces
Evaluation may use the public operations below and observe the resulting user-visible, API-visible, external-fixture, and persisted states.
14.1  Functional acceptance surfaces
	14.1.1	The public-operation observation contract is as follows:
	(a)	evaluation MAY perform each operation in Table 14.1.1-A; and
	(b)	the implementation MUST expose the corresponding observable outcome.
Table 14.1.1-A : Public operations and observable outcomes
Operation
Observable outcome
Publish branding or content
Preview differs from live content until publication; live public surface updates after publication; rollback restores the prior version.
Refresh a page
Session, route, and saved state persist; unsaved edits receive the defined warning behavior.
Run an authenticated HTTP workflow
Execution log records token acquisition, request outcome, action result, or deterministic failure.
Import/export ICS
UID-based update and cancellation behavior is visible in reminders and exported calendar data.
Federated sign-in
Eligible claims provision or link one account; failed claim validation leaves the account set unchanged; logout ends the local session.
Submit a request
Exactly one persisted SUBMITTED request and public request number appear through UI/API; confirmation mail is captured.
Upload attachments
Allowed files are downloadable by authorised users; attachment validation precedes request creation, and failed validation leaves the request count unchanged.
Geocode and move a pin
Fixture coordinates appear; user correction persists; failure preserves form values.
Link constituents or staff
Cardinality, permissions, notifications, and audit records reflect one relationship record for each permitted combination.
Add a constituent note
Append-only note shows actor and localised time.
Create/snooze/complete reminder
State, due time, notification, and history follow the lifecycle.
Reassign a request
Primary assignee changes, status remains, authorised parties are notified, and audit records both actors.
Save and complete a draft
Draft survives refresh/restart and gains its request number upon valid submission.
Look up status
Matching credentials reveal public status/history; all other credential pairs return the generic not-found result.
Bulk update/close
All eligible records change atomically or none change; confirmation and audit show the count.
Receive CivicWorks event
Signature, version, and idempotency rules result in exactly one corresponding CRM transition and set of side effects.
Send rich email
Sanitised message appears once in the mail fixture or a terminal failure is visible after retries.
Export contacts, reports, or API data
Returned records fall within the authorised scope and use the defined columns and fields in stable format.
Change identifier or reset password
Uniqueness, token expiry/use, session revocation, audit, and security notification are observable.
Add a custom field
The field participates in forms, search, reports, exports, and persistence while historical values remain stored.

14.2  Regression acceptance surfaces
	14.2.1	Evaluation may launch a clean baseline, migrate an existing baseline database, restart the application, and repeat startup to verify Chapter 3.
	14.2.2	Seeded users from different departments and districts MUST receive outcomes consistent with the role and record-scope rules in Chapter 4.
	14.2.3	Evaluation may inspect public API responses, browser-visible state, mail and mapping fixture records, CivicWorks records and callbacks, PostgreSQL-persisted application state through supported application surfaces, and declared logs.
	14.2.4	Each control or endpoint MUST produce the observable domain state and required side effects defined by the applicable provisions.
14.3  Delivery evidence
	14.3.1	The implementation delivery notes SHOULD identify the launch command, health endpoint, migrations, public configuration, added tests, and the disposition of each SHOULD provision.
	14.3.2	Delivery notes MUST demonstrate required behavior through public product surfaces and the declared launch, health, migration, and test operations.

### Chapter 15

15  Appendices
The appendices provide public reference values for the numbered provisions that cite them.
15.1  Public vocabulary summary
	15.1.1	The controlled vocabularies MUST use the values in Table 15.1.1-A.
Table 15.1.1-A : Controlled vocabularies
Vocabulary
Values
Service-request status
DRAFT, SUBMITTED, TRIAGED, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED, REOPENED
Source channel
PORTAL_ANONYMOUS, PORTAL_AUTHENTICATED, STAFF_IN_PERSON, API
Origin class
EXTERNAL, INTERNAL
Constituent relationship
PRIMARY_REQUESTER, AFFECTED_RESIDENT, PROPERTY_OWNER, REPORTER, ORGANISATION_CONTACT
Reminder status
SCHEDULED, SNOOZED, COMPLETED, CANCELLED
Reminder channel
EMAIL, IN_APP
Language
EN, ES, VI
Custom-field type
TEXT, INTEGER, DECIMAL, DATE, DATETIME, BOOLEAN, SINGLE_CHOICE, MULTI_CHOICE

15.2  Public seed dataset
	15.2.1	A clean seed dataset MUST include the department and service-type pairs in Table 15.2.1-A and the council districts in Table 15.2.1-B.
Table 15.2.1-A : Departments and service types
Department
Service type
Location required
PUBLIC_WORKS
TREE_MAINTENANCE
Yes
STREETS
POTHOLE
Yes
SANITATION
MISSED_TRASH
Yes
GENERAL_SERVICES
GENERAL_INQUIRY
No

Table 15.2.1-B : Council districts
Code
Display name
NORTH
North District
CENTRAL
Central District
SOUTH
South District

	15.2.2	The seed contains at least one active account for each staff role, two constituents, one request in each non-draft status needed for regression, one server-saved draft, and one historical audit trail. The task runtime supplies the credential values.
	15.2.3	The next request number for BENCHMARK_NOW in 2026 is SR-2026-00041.
15.3  Mapping fixture data
	15.3.1	The mapping fixture MUST return the deterministic geocoding responses in Table 15.3.1-A.
Table 15.3.1-A : Deterministic geocoding responses
Input address
Latitude
Longitude
100 Example Street, Buffalo, NY 14201
42.9001
-78.8801
200 Example Avenue, Buffalo, NY 14202
42.9010
-78.8810
300 Sample Road, Buffalo, NY 14203
42.8995
-78.8775

	15.3.2	Mapping-fixture address handling:
	(a)	trims outer whitespace before comparison;
	(b)	collapses repeated internal spaces before comparison;
	(c)	compares case-insensitively; and
	(d)	returns the canonical address shown in Table 15.3.1-A.
15.4  Contextual-help keys
	15.4.1	The implementation MUST provide contextual help for the keys, surfaces, and initial English content in Table 15.4.1-A.
Table 15.4.1-A : Required help keys
Key
Surface
Initial English content
public.request.submit
Public request submission
Describe the issue, choose its type, and provide the location where City service is needed.
public.request.lookup
Anonymous status lookup
Enter the request number and the email used when the request was submitted.
staff.request.triage
Staff triage
Confirm the service type, owning department, location, priority, and possible duplicate group.
staff.request.reassign
Reassignment
Choose an authorised primary assignee and explain why responsibility is changing.
staff.request.bulk-update
Bulk update
Review the selected requests and confirm that the same change should apply to every eligible record.
admin.workflow.author
Workflow authoring
Choose a trigger, add conditions and actions, test the workflow, then activate it.
staff.report.create
Report creation
Choose a report, apply filters, grouping, and sorting, then save or export the result.
admin.branding.publish
Branding publication
Preview mobile, tablet, and desktop views before publishing the new brand version.


## 本链节点条款追踪

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-01/source-clauses.md -->
# C311-REF-DATA-01 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups DAL connections, drivers, models, schema alteration, and record-value semantics here. The implementer specification requires externally observable state and compatibility, but does not require a DAL, driver abstraction, model layer, or a particular schema-alteration architecture. Those are not customer requirements.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.3 (PDF p. 6) | INHERITED | Authorized staff can still find, open, create, and update baseline constituent and service-request records. | DATA01-BEH-01 |
| 3.3.4 (PDF p. 6) | INHERITED | Existing attachments, history, ownership, department membership, and stable record identifiers remain associated with their records. | DATA01-BEH-02 |
| 6.1.2(a) (PDF p. 10) | INHERITED | Application state resides in the supplied PostgreSQL database and declared persistent storage. | DATA01-BEH-03 |
| 13.3.1-13.3.2 (PDF p. 41) | INHERITED | PostgreSQL data and uploaded attachment bytes use declared persistent volumes; restarting only the app preserves the listed server state. | DATA01-BEH-03, DATA01-BEH-04 |
| 14.2.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Evaluation may run clean/existing-data startup and app restart, and may observe public surfaces, supported persisted state, and declared logs; operations must produce the applicable domain state. | DATA01-PR-01 |
| SOURCE GAP | SOURCE GAP | The source does not identify the baseline route/control used to find, open, create, or update these records; bind the checks to the supplied product's supported surface before freezing automation. | DATA01-BEH-01, DATA01-BEH-02 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | DAL connection/driver/model abstractions, generic schema alteration, storage engine internals, and a generic record-value API are not independently specified. | DATA01-AD-01 |

## Source gaps

The source requires preservation and authorized record operations, but does not name the baseline UI route, API path, or control labels. The evaluator must bind DATA01-BEH-01/02 to the actual supported baseline surface supplied with the candidate and record that surface before freezing the test. Do not invent a `/dal/*` route or inspect tables as the primary product oracle.

## Final-suite membership

- DATA01-BEH-01..04: final regression suite for baseline records and state preservation; do not score DAL architecture.
- DATA01-PR-01: clean/existing-data runtime evidence only.
- DATA01-AD-01: report as author-derived scope, excluded from source requirement coverage and score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-02/source-clauses.md -->
# C311-REF-DATA-02 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan assigns generic API-gateway routes, filters, profiler, request IDs, CORS/CSRF, and typed errors to this node. The specification does not require a generic gateway architecture, profiler, request-ID scheme, CORS policy, or CSRF mechanism. It does require the named City311 API operations and observable authentication, authorization, and error behavior below.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.5 (PDF p. 6) | INHERITED | Existing API clients retain valid authentication and permission behavior for unchanged baseline endpoints. | DATA02-BEH-01 |
| 4.3.1-4.3.3 (PDF p. 9) | DELTA (node allocation author-derived) | Authenticated API requests without permission receive HTTP 403/FORBIDDEN; unauthenticated protected requests receive HTTP 401/UNAUTHENTICATED; role and record scope govern UI and corresponding service operations. | DATA02-BEH-01, DATA02-BEH-02 |
| 6.5.1 (PDF p. 12) | DELTA (node allocation author-derived) | Every server operation enforces authentication and authorization independently of the client interface. | DATA02-BEH-02 |
| 11.6.1-11.6.6 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Service-request API requires the published scope/content type/idempotency key and schema; it has specified success, replay, conflict, validation, auth, version, and typed-error outcomes. | DATA02-BEH-03, DATA02-BEH-04 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | Authenticated export respects role scope, pagination/filter/order, response fields, error codes, and per-client rate limit. | DATA02-BEH-05, DATA02-BEH-06 |
| 14.2.3-14.2.4 (PDF p. 43) | PREREQUISITE | Public API results and supported persisted state may be observed; each operation must produce the applicable domain state and side effects. | DATA02-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Gateway/profiler internals, request-ID format, CORS/CSRF policy, generic route registration, and middleware ordering are not specified. | DATA02-AD-01 |

## Attribution note

The source clauses are customer-facing obligations; assigning them to DATA-02 is the benchmark's staged decomposition, not a source statement that these behaviors first become due in a gateway node. The final suite must retain the obligations even if ownership moves to a later City311/API node.

## Final-suite membership

DATA02-BEH-01..06 join the final API/auth/authorization contract suite. DATA02-PR-01 is evidence guidance only. DATA02-AD-01 receives no source-requirement score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-03/source-clauses.md -->
# C311-REF-DATA-03 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups sink routes, webhook receiving, message bus, and event bus. The source directly specifies a CivicWorks assignment/event outcome but does not specify generic sinks, a message bus, or an event-bus architecture.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 10.2.2-10.2.3 (PDF p. 29) | DELTA (node allocation author-derived) | CivicWorks assignment creates at most one external work order, stores its identifier/URL/version/status, advances CRM to ASSIGNED only after successful creation, and maps external statuses as listed. | DATA03-BEH-01, DATA03-BEH-02 |
| 10.2.4(a)-(c) (PDF p. 29) | DELTA (node allocation author-derived) | CivicWorks events are idempotent, versions are monotonic, and an invalid signature leaves the request in its current state. | DATA03-BEH-03, DATA03-BEH-04 |
| 10.2.5 (PDF p. 29) | DELTA (node allocation author-derived) | After an uncertain create response, recover with the same idempotency key or source-case lookup as permitted by the companion contract. | DATA03-BEH-05 |
| 11.1.1 (PDF p. 32) | SOURCE GAP | The named companion file is authoritative for service discovery, authentication, work-order resources, idempotent creation, lookup, signed events, retries, and errors; that file was not among the supplied source documents. | DATA03-GAP-01 |
| 11.1.2 (PDF p. 32) | DELTA (node allocation author-derived) | Obtain CivicWorks host/token/webhook secret/run ID from runtime configuration. | DATA03-BEH-06 |
| 11.1.3 (PDF p. 32) | SOURCE GAP / PERMISSIVE | The clause says the payload may consist of contract-required identifiers, service type, summary, department, non-sensitive location, and callback information; it does not make this an exhaustive mandatory schema. The authoritative companion contract is absent. | DATA03-GAP-01 |
| 12.2.1, 12.2.3 (PDF p. 38) | DELTA (node allocation author-derived) | Staff have request queue/detail; after successful operations the detail reflects visible status, assignment, history, audit, and external work-order state according to permission. | DATA03-BEH-01, DATA03-BEH-02 |
| 14.1.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | External fixture records/callbacks and public/persisted product state may be observed; operations must produce the applicable required side effects. | DATA03-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic sink routing, generic webhook framework, internal message-bus/event-bus semantics, broker choice, delivery topology, and retry policy beyond 10.2.5/companion contract are not specified. | DATA03-AD-01 |

## Source gap that blocks final oracle freeze

`civicworks-consumer-system.implementer-input.md` is explicitly authoritative under 11.1.1 but is not present in the supplied PDF/DOCX set. The callback path, signature header/canonical bytes, event payload, error statuses, retry schedule, and lookup protocol must not be guessed. Resolve this dependency before making DATA03-BEH-03..06 executable/scored; until then they are provisional black-box test intents, not a frozen evaluator.

## Final-suite membership

DATA03-BEH-01..06 enter the CivicWorks integration suite after the companion contract is supplied. DATA03-PR-01 is evidence guidance; DATA03-AD-01 is excluded from customer scoring.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-04/source-clauses.md -->
# C311-REF-DATA-04 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups provisioning, Envoy import/export, YAML/CSV/JSON codecs, and CLI data operations. Generic Envoy operations and a CLI are not required by the supplied City311 specification. The source does directly require repeatable public seeding, ICS import/export, CSV export, and a paginated CRM data-export API.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 7.4.1-7.4.4 (PDF p. 15) | DELTA (node allocation author-derived) | Staff reminder calendars support ICS import/export; fields, timezone representation, repeated-UID update, and cancellation behavior are specified. | DATA04-BEH-01, DATA04-BEH-02 |
| 7.10.4, 9.8.4-9.8.5 (PDF pp. 19, 27) | DELTA (node allocation author-derived) | Authorized managers export eligible contact email addresses with required columns/filtering; CSV format is UTF-8, header, comma, RFC 4180 quoting, CRLF, and ISO 8601 timestamps. | DATA04-BEH-03 |
| 9.8.1-9.8.2 (PDF p. 27) | DELTA (node allocation author-derived) | Minimum report catalogue, filters/sort/grouping, saved definitions, and UTF-8 CSV export are required. | DATA04-BEH-04 |
| 8.2.4 (PDF p. 20) | INHERITED | An empty list/report states zero matching records and preserves active filters. | DATA04-BEH-04 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | Authenticated CRM export supports listed entities, authorized scope, pagination/filtering, stable order, required fields, and specified errors/rate limit. | DATA04-BEH-05 |
| 13.3.3(a)-(b) (PDF p. 41) | PREREQUISITE | Public seed process loads Appendix 15.2 exactly once on clean run and is idempotent on rerun. | DATA04-PR-01 |
| 14.1.1, Table 14.1.1-A; 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Import/export operations may be evaluated via visible/API/fixture/persisted state; each operation produces applicable results and side effects. | DATA04-PR-02 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Envoy, generic YAML/JSON codecs, a general-purpose provisioning tool, and CLI command names/flags are not customer requirements. | DATA04-AD-01 |
| SOURCE GAP | SOURCE GAP | 7.4.1 names a supplied calendar-exchange surface but neither the PDF nor draft DOCX gives its path/interaction protocol; do not invent one. | DATA04-GAP-01 |

## Attribution note

Mapping these source-backed behaviors to DATA-04 is an author-derived stage allocation. The specification does not assign its full-system reports, calendar exchange, or exports to the DATA chain. Preserve these obligations in the final suite regardless of node ownership.

## Final-suite membership

DATA04-BEH-01..05 join final calendar/export acceptance. DATA04-PR-01/02 are operational evidence lanes. DATA04-AD-01 is excluded from source coverage. Resolve DATA04-GAP-01 before freezing calendar-exchange automation.


## 来源与边界

DATA 的数据边界、API、外部接收和导入导出要求要与权限、持久化和公共 API 条款一起阅读。

- C311 节点族和 11 链归属：C311-REF-当前节点方案中文说明.md。
- CivicWorks/外部客户系统配套合同：`civicworks-consumer-system.implementer-input.md`；涉及本链的外部协议以配套合同控制，CRM 行为以公共规格控制。
- 2021 311 RFP 原件：`2021 311 CRM Software RFP.pdf`；它是客户背景/原始 RFP 来源，未将其改写为实现要求。
- 本文中的“继承”“作者侧”“评测方式”等说明来自现有 source-clause 追踪，仅用于区分需求来源，不新增客户要求。
