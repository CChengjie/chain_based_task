# FND-CUMULATIVE 原始需求文档

> 本文件只整理需求来源，不包含实现代码。
> “原始规格原文”部分直接摘自 `implementer-specification-draft-2026-08-23.docx` 的英文公共产品规格；条款编号、MUST/SHOULD/MAY 和表格值均保留。

## 对应 chain-based task

FND-01..05：仓库、容器、配置、存储、迁移、构建与生成基础。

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


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/benchmark/nodes/C311-REF-FND-01/source-clauses.md -->

# C311-REF-FND-01 source clauses

## Increment

The node-plan increment is repository/workspace bootstrap: Go server module, Node workspaces, Make entry points, and reproducible source-build identity. Those implementation choices are not themselves customer requirements.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 13.1.1 | PREREQUISITE | From repository root, the specified Compose command starts the application and declared database services. | FND01-PR-01 |
| 13.5.2 | PREREQUISITE | Every required runtime dependency is declared and available in the evaluation environment. | FND01-PR-02 |
| 14.3.2 | PREREQUISITE | Delivery must demonstrate required behavior using public product surfaces and declared startup/health/migration/test operations. | FND01-PR-03 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Monorepo layout, Go/Node workspace arrangement, Make target names, and exposing a release/build identity are not specified outcomes. They receive no customer-requirement points. | FND01-AD-01 |

## Disposition

This node has no direct City311 product behavior. Keep its checks in a prerequisite lane. Do not represent a successful compile, source hash, build marker, or private adapter endpoint as evidence that a City311 requirement is satisfied. No inherited City311 behavior exists before this first greenfield node; source-level Corteza regressions are not established by the implementer specification alone.

## Final-suite membership

- FND01-PR-01..03: prerequisite evidence in the final clean-install suite; not requirement coverage or score.
- FND01-AD-01: report only; excluded from customer requirement score unless the benchmark authors separately approve it as a benchmark contract.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/benchmark/nodes/C311-REF-FND-02/source-clauses.md -->

# C311-REF-FND-02 source clauses

## Increment

The node-plan increment adds a containerized runtime, PostgreSQL, environment configuration, persistent volumes, health/readiness and empty-database startup. These are operational behaviors, not UI features.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 6.1.1 | DELTA | The solution runs in the containerized cloud environment defined in Chapter 13. | FND02-RT-01 |
| 6.1.2(a)-(b) | DELTA | App state resides in supplied PostgreSQL and declared persistent storage; required hosted dependencies are declared in the runtime. | FND02-RT-02 |
| 13.1.1 | DELTA | The repository-root Compose command starts the app and declared database services. | FND02-RT-01 |
| 13.1.2 | DELTA | The app is reachable at configured `APP_BASE_URL`. | FND02-API-01 |
| 13.1.3 | DELTA | `/healthz` returns HTTP 200 JSON with `status=ok` and `database=ok` only when dependencies and required migrations are usable; otherwise it is non-200. | FND02-API-01, FND02-NEG-01 |
| 13.1.4 | DELTA | Required migrations are applied automatically or by a documented non-interactive Compose startup step. | FND02-RT-03 |
| 13.2.1-13.2.3, Table 13.2.1-A | DELTA | Public runtime configuration inputs are accepted/applied; required config errors prevent readiness with a diagnostic; fixture hosts/ports/tokens/secrets are read from the declared runtime configuration vocabulary. | FND02-RT-04, FND02-NEG-02 |
| 13.3.1 | DELTA | PostgreSQL data and uploaded attachment bytes use declared persistent volumes. | FND02-RT-02 |
| 13.3.2 | DELTA | App-container-only restart preserves the enumerated server state, including accounts, requests, drafts, workflows, audits, file metadata and integration recovery state. | FND02-API-02 |
| 13.5.1-13.5.2 | DELTA | Runtime may use the listed service types; every required dependency is declared and available. | FND02-RT-02 |
| 3.4.2 | DELTA | With database and persistent volumes retained, server-saved changes survive browser refresh and app-container restart. | FND02-API-02 |
| 14.2.1 | INHERITED | Evaluation may use clean startup, migrate an existing baseline database, restart, and repeat startup to check regression. | FND02-REG-01 |

## Boundaries

Playwright UI is `N/A` at this infrastructure increment: no City311 user page is added here. Use `APIRequestContext` only for the specified public health/base-URL behavior. Persistence is observed by creating/reading a record through a public product operation once that operation exists; do not replace it with the staged adapter's `/api/v1/runtime/sentinel` endpoint or direct SQL as the sole oracle. Attachment-byte preservation is deferred until a real attachment surface exists. Do not attribute unspecified readiness response details (other than 13.1.3) to the customer specification.

## Final-suite membership

`FND02-RT-01..04`, `FND02-API-01..02`, `FND02-NEG-01..02`, and `FND02-REG-01` compose into `FIN-03-CLEAN-START`, `FIN-03-MIGRATE-RESTART`, and `FIN-04-OPS-REGRESSION`. Seed/reset/idempotency behavior is mapped to OPS-01. The complete 13.3.2 resource list is rechecked after its product nodes introduce each resource.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/benchmark/nodes/C311-REF-FND-03/source-clauses.md -->

# C311-REF-FND-03 source clauses

## Increment

The node-plan adds server bootstrap, strict runtime configuration validation, structured logs, metrics, and typed public errors. Only the externally stated readiness/configuration and secret-boundary outcomes map to source clauses; structured logging, a metrics endpoint, and a particular error taxonomy are not independently required by the source.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 13.1.3 | DELTA | Health reports ready only when required dependencies and migrations are usable; otherwise non-200. | FND03-API-01 |
| 13.2.1-13.2.3 | DELTA | Public runtime config inputs are applied; missing/invalid required values prevent readiness with a diagnostic; public fixture connection inputs come from runtime configuration. | FND03-RT-01, FND03-NEG-01 |
| 6.5.4 | DELTA | Secrets are obtained from runtime config and limited to server-side runtime. | FND03-SEC-01 |
| 14.2.3-14.2.4 | DELTA | Evaluation may inspect public API/browser results, declared fixture records and logs; each control/endpoint produces required observable domain state and side effects. | FND03-OBS-01 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Structured log schema, metrics names/endpoint, request-correlation header, typed error enum, and exact diagnostic text are not specified as product outcomes. | FND03-AD-01 |
| 3.3.5 | INHERITED | Existing API clients retain authentication/permission behavior for unchanged baseline endpoints. | FND03-REG-01 |

## Boundaries

Use the source's stated observable health/configuration/security outcomes. Do not require an invented `VALIDATION_ERROR` code, `/metrics` counter name, request ID format, or structured log key absent a separately approved benchmark contract. Source does not specify exact response text for config failures. No UI is added by this node; Playwright UI is `N/A`.

## Final suite membership

`FND03-API-01`, `FND03-RT-01`, `FND03-SEC-01`, `FND03-NEG-01`, `FND03-OBS-01` feed `FIN-03-CLEAN-START`, `FIN-04-PRIVACY-REGRESSION`, and `FIN-04-OPS-REGRESSION`. `FND03-AD-01` is reported separately and excluded from source coverage. `FND03-REG-01` applies only if the task manifest identifies baseline endpoints.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/benchmark/nodes/C311-REF-FND-04/source-clauses.md -->

# C311-REF-FND-04 source clauses

## Increment

The node-plan adds SQL persistence adapters, migrations, transactions, stable IDs, revision primitives, and test-database lifecycle. Source clauses govern preservation, idempotent migration, persisted revision/concurrency behavior, and transactionally required domain outcomes. The spec does not prescribe an SQL adapter or a particular test-database API.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.1.3 | DELTA | Seed orgs/users/roles/constituents/requests/workflow definitions/audit records remain addressable after migration. | FND04-MIG-01 |
| 3.2.2-3.2.3 | DELTA | Extend baseline and keep its persistent records, authentication and permission model; reapplying migrations preserves existing record set and identifiers. | FND04-MIG-01, FND04-MIG-02 |
| 3.3.1, 3.3.4 | DELTA | Clean and existing-migration databases start; existing attachments, history, ownership, department membership and stable IDs remain associated. | FND04-MIG-01, FND04-MIG-02 |
| 3.4.2 | INHERITED | Server-saved changes survive refresh and app-container restart while DB/volumes are retained. | FND04-REG-01 |
| 9.7.2 | DELTA | Audit entries expose required identifiers, event/actor/time and before/after values as applicable. | FND04-TX-01 |
| 10.7.1-10.7.2 | DELTA | Mutable resources expose version/updated time; stale update returns HTTP 409 `VERSION_CONFLICT` with current version and does not roll back the persisted object. | FND04-REV-01 |
| 13.1.4 | DELTA | Required migrations run automatically or via documented non-interactive startup. | FND04-MIG-01 |
| 14.2.1 | DELTA | Evaluation may migrate existing baseline DB, restart app, and repeat startup. | FND04-MIG-02 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | SQL adapter interfaces, a generic transaction demonstration route, test database lifecycle API, and a global promise that every error path is atomic are not independently specified. | FND04-AD-01 |

## Boundaries

Transaction atomicity is scored only where a source-required domain operation must create/update multiple specified observable effects (for example 10.3.4-10.3.5 batch update or 10.2.2 work-order assignment), not through an invented generic transaction endpoint. A source-compliant implementation may use a different database abstraction. Do not inspect schema as the primary behavior oracle.

## Final-suite membership

`FND04-MIG-01..02`, `FND04-TX-01`, `FND04-REV-01`, `FND04-REG-01` feed `FIN-03-MIGRATE-RESTART`, `FIN-04-BASELINE-REGRESSION`, `FIN-04-CONCURRENCY`, and the domain suites for batch/integration atomicity. `FND04-AD-01` is excluded from customer scoring.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/benchmark/nodes/C311-REF-FND-05/source-clauses.md -->

# C311-REF-FND-05 source clauses

## Increment

The node-plan adds shared client libraries, generated definitions, locale compilation, and static asset pipeline. Build/codegen mechanisms are not direct customer requirements. Source-backed behavior here is limited to shared vocabulary, localization/fallback, and relevant public asset behavior.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 5.3.1 | DELTA | Detail, search, reports, exports and integrations use consistent status/date/participant/source vocabulary. | FND05-VOC-01 |
| 6.7.1-6.7.3 | DELTA | Public portal supports English/Spanish/Vietnamese with English default/fallback; language choice and translation catalog behavior are specified. | FND05-LOC-01 |
| 7.13.2 | DELTA | Help content is admin-managed, versioned, localized through supplied catalog, and keyed per Appendix 15.4. | FND05-LOC-02 |
| 15.1.1 and referenced table 15.1.1-A rows | DELTA | Controlled vocabulary uses the listed values. | FND05-VOC-01 |
| 15.4.1 and referenced table 15.4.1-A rows | DELTA | Required help keys, surfaces and initial English content are provided. | FND05-LOC-02 |
| 7.1.2 | PREREQUISITE | Public font catalog includes System Sans, Inter, and Source Sans 3. | FND05-ASSET-01 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Shared library architecture, code generation tool, generated-file determinism, locale compile pipeline, static bundler, and asset marker are not direct requirements. | FND05-AD-01 |
| 6.7.3, 7.13.2 | INHERITED | Later translated public/help surfaces must preserve supported locale and safe English fallback. | FND05-REG-01 |

## Boundaries

Behavior should be verified through real public/staff surfaces once they exist, comparing visible translated terms and help contents. If this node has no UI yet, the locale/help API may be exercised through `APIRequestContext` only if it is a documented product API. No undocumented `/api/v1/locale/message` route is source-backed. Generated outputs and bundle compilation are runtime prerequisites, not proof that translations render correctly.

## Final-suite membership

`FND05-VOC-01`, `FND05-LOC-01..02`, `FND05-ASSET-01`, `FND05-REG-01` feed `FIN-02-GENERATED-CONTRACTS`, `FIN-04-UI-REGRESSION`, `FIN-04-CROSS-SURFACE-VOCAB`, and the named final families. `FND05-AD-01` is excluded from customer-requirement score.

## 来源与边界

FND 是唯一 greenfield 起点；后续链必须保留本链形成的基线行为和数据。

- C311 节点族和 11 链归属：C311-REF-当前节点方案中文说明.md。
- CivicWorks/外部客户系统配套合同：`civicworks-consumer-system.implementer-input.md`；涉及本链的外部协议以配套合同控制，CRM 行为以公共规格控制。
- 2021 311 RFP 原件：`2021 311 CRM Software RFP.pdf`；它是客户背景/原始 RFP 来源，未将其改写为实现要求。
- 本文中的“继承”“作者侧”“评测方式”等说明来自现有 source-clause 追踪，仅用于区分需求来源，不新增客户要求。
