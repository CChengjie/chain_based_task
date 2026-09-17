# CMP-CUMULATIVE 原始需求文档

> 本文件只整理需求来源，不包含实现代码。
> “原始规格原文”部分直接摘自 `implementer-specification-draft-2026-08-23.docx` 的英文公共产品规格；条款编号、MUST/SHOULD/MAY 和表格值均保留。

## 对应 chain-based task

CMP-01..05：Compose 模块、记录、页面、图表、附件和 REST API。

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

### Chapter 4

4  Actors, Roles and Permissions
4.1  Actor vocabulary
ORIGINAL 4.1.19: Role-based access control to allow confidentiality of communications between departments and/or council districts
	4.1.1	The role-and-permission rules are as follows:
	(a)	the public roles and permissions MUST be as specified in Table 4.1.1-A;
	(b)	permissions are cumulative only where the table says so; and
	(c)	the outcome of every attempted action MUST conform to the actor's role and record scope.
Table 4.1.1-A : Public role and permission matrix
Role
Permitted scope
Principal capabilities
Public visitor
Public submission and lookup scope
Submit an anonymous request; look up a request with request number and submitted email; access login, reset, and public content.
Constituent
Own account and linked requests
Submit requests; view own visible history; add constituent notes; maintain profile and credentials.
Service agent
Assigned department and permitted council districts
Create requests on behalf of constituents; triage, update, comment, complete drafts, and run allowed reports.
Supervisor
Service-agent scope plus supervised staff
Reassign requests; manage collaborators; bulk update; reopen; inspect audit entries.
Department manager
All records in own department
Override district visibility; manage department queues, categories, reports, and exports.
Platform administrator
All tenants, departments, and districts
Manage roles, branding, content, fields, workflows, identity configuration, and vocabulary.
Workflow designer
Workflow definitions and execution logs
Create, test, activate, deactivate, and inspect workflows; CRM record access follows separately assigned role permissions.
Integration client
Scopes granted to its OAuth client or API token
Use the published integration and export operations within its granted scopes.

4.2  Ownership and boundaries
ORIGINAL 4.2.29: Ability to link multiple City staff members to a service request/work order
	4.2.1	Every submitted service request:
	(a)	MUST have one owning department; and
	(b)	MAY have one council district.
	4.2.2	A staff user's department membership and district membership determine the records that user can read, write, or comment on.
	4.2.3	Cross-boundary records MUST:
	(a)	be omitted from lists and search results; and
	(b)	return a permission error when directly addressed.
	4.2.4	A platform administrator override MUST:
	(a)	require a reason; and
	(b)	create an audit event.
	4.2.5	The staff-assignment cardinality rules are as follows:
	(a)	one staff user is the primary assignee; and
	(b)	zero or more distinct staff users may be collaborators while the primary assignee retains ownership.
	4.2.6	The following assignment and collaboration rules apply:
	(a)	primary assignees and collaborators may update and comment within their record scope;
	(b)	supervisors, department managers, and administrators are authorised to reassign the primary assignee;
	(c)	assignment notifies the new primary assignee and added collaborators;
	(d)	reassignment notifies the former primary assignee; and
	(e)	reassignment creates an audit event.
4.3  Permission errors
	4.3.1	An authenticated API request lacking permission MUST receive HTTP 403 with error code FORBIDDEN.
	4.3.2	An unauthenticated protected API request MUST receive HTTP 401 with error code UNAUTHENTICATED.
	4.3.3	The role and record-scope permission model in Table 4.1.1-A MUST govern both UI routes and the corresponding service operations, with a user-readable access-denied state for out-of-scope attempts.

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

### Chapter 7

7  Functional Requirements
The following capabilities are the required user- and system-facing additions to the baseline.
7.1  Branding and public content
ORIGINAL 4.1.9: Solution supports user interface customization(e.g., wallpaper, content, fonts, colors, etc.)
ORIGINAL 4.1.10: Solution supports content management changes and configuration changes without vendor involvement
ORIGINAL 4.1.11: Ability to brand the mobile/Web/public-facing components of the solution.
ORIGINAL 4.1.57: • Dynamic content from the Content Management System
	7.1.1	A platform administrator MUST be able to configure organisation name, logo, favicon, portal wallpaper, login header, public header and footer text, primary colour, accent colour, and font family.
	7.1.2	The public font catalogue MUST contain System Sans, Inter, and Source Sans 3.
	7.1.3	Branding changes MUST support:
	(a)	preview;
	(b)	explicit publication;
	(c)	version history; and
	(d)	rollback to the immediately previous published version.
	7.1.4	Preview and save operations MUST be available to platform administrators through the configured administration interface using platform-administrator credentials.
	7.1.5	Administrators MUST manage the Home, Service Catalogue, Help, Footer, and Terms public content objects through the baseline content/page facility.
	7.1.6	Each content object MUST support:
	(a)	a draft state;
	(b)	preview;
	(c)	publication;
	(d)	version history;
	(e)	rollback; and
	(f)	visibility of the selected published version on the public portal.
7.2  Refresh and continuity
ORIGINAL 4.1.12: Solution supports Page Refresh functionality
	7.2.1	Refreshing an authorised page MUST preserve the authenticated session, current route, and all server-saved state.
	7.2.2	When a page contains unsaved edits:
	(a)	navigation or refresh MUST warn the user;
	(b)	cancelling the warning MUST retain the edits; and
	(c)	confirming the warning MUST discard the unsaved edits and reload server-saved state.
	7.2.3	Refreshing an unauthorised or deleted record route MUST show the corresponding access-denied or not-found state.
7.3  Workflow administration
ORIGINAL 4.1.16: Solution provide API that are ‘codeless integrations’
ORIGINAL 4.2.4: Solution has custom workflow creation functionality
	7.3.1	A workflow designer MUST be able to create workflows triggered by service-request creation or status change.
	7.3.2	A workflow MAY:
	(a)	use field-value and actor-role conditions; and
	(b)	perform assignment, notification, field-update, or authenticated HTTP actions.
	7.3.3	A workflow definition MUST:
	(a)	be explicitly activated before it affects records;
	(b)	support later deactivation; and
	(c)	preserve its execution history after deactivation.
	7.3.4	Every execution MUST record workflow version, trigger, evaluated outcome, actions attempted, success or failure, time, and error details visible to authorised workflow designers.
	7.3.5	An authenticated HTTP workflow action MUST:
	(a)	use an administrator-configured OAuth 2.0 client-credentials connection; and
	(b)	expose the response status or connection failure in the execution log.
7.4  Calendar exchange
ORIGINAL 4.1.18: Solution integrates with Outlook calendars in Office 365
	7.4.1	Staff reminder calendars MUST support ICS import and export through the supplied calendar-exchange surface.
	7.4.2	Imported and exported events MUST carry UID, SUMMARY, DTSTART, DTEND, DESCRIPTION, STATUS, RRULE when recurring, and LAST-MODIFIED.
	7.4.3	The ICS date-time and repeated-import rules are as follows:
	(a)	UTC events MUST use Z timestamps;
	(b)	local events MUST identify America/New_York; and
	(c)	repeated import of the same UID MUST update one existing event in place.
	7.4.4	For an ICS event with STATUS:CANCELLED:
	(a)	an existing UID MUST mark the corresponding reminder cancelled; and
	(b)	an unknown UID MUST be ignored and reported in the import summary.
7.5  Identity and sign-in
ORIGINAL 4.3.2: Ability to support Google or social media (e.g., Facebook) logins
	7.5.1	Staff MUST be able to sign in through the supplied OpenID Connect provider and through the supplied SAML 2.0 provider.
	7.5.2	External constituent accounts MUST be able to sign in through the supplied OpenID Connect provider.
	7.5.3	The first federated sign-in MUST:
	(a)	create an account after the required claims in Chapter 11 are validated; and
	(b)	require explicit account-link confirmation before changing the account relationship when a verified email matches one existing local account.
	7.5.4	The federated-session outcomes are as follows:
	(a)	federated logout MUST terminate the local session; and
	(b)	identity-provider errors MUST return the user to the login surface with a recoverable explanation.
7.6  Service-request submission
ORIGINAL 4.2.7: Ability to submit service requests via online portal
ORIGINAL 4.2.14: Ability to submit service requests in person
	7.6.1	Anonymous visitors and authenticated constituents MUST be able to submit a service request through the public portal using the shared schema in Chapter 9.
	7.6.2	Successful submission MUST create exactly one request, assign a public request number, set status to SUBMITTED, record the source channel, and show a confirmation.
	7.6.3	A later sign-in or registration with the same verified email MUST allow the constituent to link previously anonymous requests after confirming the request number and submitted email.
	7.6.4	The staff-assisted submission flow MUST:
	(a)	allow a service agent to submit for an existing constituent or create a new constituent during the same flow;
	(b)	record STAFF_IN_PERSON as the source channel; and
	(c)	record the staff actor in the audit trail.
	7.6.5	An integration client MUST be able to submit a request through POST /api/v1/service-requests using the API contract in Chapter 11.
	7.6.6	Repeated API submissions using the same idempotency key and equivalent body MUST return the original request, with exactly one request persisted for that key.
7.7  Attachments and location
	7.7.1	Portal, staff, and API submissions MUST support the attachment contract in Chapter 9.
	7.7.2	Before request submission:
	(a)	the request address MUST be geocoded through the supplied mapping fixture; and
	(b)	the user MUST be able to move the returned map pin.
	7.7.3	When geocoding fails:
	(a)	the application MUST preserve entered form data;
	(b)	the application MUST permit address correction; and
	(c)	the selected service type determines whether submission may proceed with an address alone.
7.8  Constituents, staff, notes, and reminders
	7.8.1	A request:
	(a)	MUST have exactly one primary requester; and
	(b)	MAY link additional constituents using the relationship vocabulary in Chapter 9.
	7.8.2	Subject to Chapter 4, a request:
	(a)	MUST have at most one primary staff assignee; and
	(b)	MAY have multiple collaborators.
	7.8.3	For a constituent linked to a visible request:
	(a)	the constituent MUST be able to append a constituent note;
	(b)	the submitted note MUST be time-stamped; and
	(c)	the submitted note MUST be append-only.
	7.8.4	Authorised staff MUST be able to create, snooze, complete, and cancel follow-up reminders with one recipient and one notification channel.
	7.8.5	The contact-category requirements are as follows:
	(a)	a contact MUST have one primary category from the active category vocabulary;
	(b)	administrators MUST be able to add categories;
	(c)	administrators MUST be able to rename categories; and
	(d)	an in-use category MUST remain active until its contacts are reassigned.
7.9  Assignment, drafts, status, and bulk actions
ORIGINAL 4.2.48: Ability to allow City staff to view and/or complete partially completed requests
ORIGINAL 4.2.49: Ability to inquire on the status of a service request
	7.9.1	A supervisor, department manager, or administrator MUST be able to reassign a request to an authorised target while preserving its status.
	7.9.2	A server-persisted DRAFT request MUST:
	(a)	be preserved by the system;
	(b)	be visible to its creator and authorised staff;
	(c)	remain available until edited, submitted, or deleted; and
	(d)	receive a request number upon submission.
	7.9.3	The request-access journeys are as follows:
	(a)	an authenticated constituent MUST be able to view their linked requests; and
	(b)	an anonymous visitor MUST be able to look up one request by exact request number and submitted email.
	7.9.4	Status lookup MUST show the public status and public history, comprising public actions, public timestamps, and responsible departments.
	7.9.5	Authorised staff MUST be able to identify requests representing the same issue and atomically bulk update or close eligible requests according to Chapter 10.
7.10  Audit, classification, mail, and export
	7.10.1	The system MUST create immutable audit entries for the events listed in Chapter 9 and let authorised staff filter and export them.
	7.10.2	Every service request MUST carry both a source channel and an origin class of EXTERNAL or INTERNAL. The default and override rules are defined in Chapter 9.
	7.10.3	Authorised staff MUST be able to compose or select a template for rich HTML email, preview it, send it through the supplied mail fixture, and observe delivery or terminal failure.
	7.10.4	Authorised managers MUST be able to export eligible contact email addresses using the filters and CSV contract in Chapter 9.
7.11  Account maintenance
	7.11.1	A constituent MUST be able to change their web login identifier after re-authentication, subject to the format and uniqueness rules in Chapter 9.
	7.11.2	Password change, forgot-password request, and password reset MUST be separate flows with the lifecycle in Chapter 10.
	7.11.3	A constituent MUST be able to maintain the profile fields and multiplicity defined in Chapter 9.
7.12  Reporting and extensibility
	7.12.1	The system MUST provide the minimum reports listed in Chapter 9 with saved filters, grouping, sorting, CSV export, and role-based access.
	7.12.2	Administrators MUST be able to add custom fields to constituent and service-request records using the supported field types, validation, default, form, search, and report behavior in Chapter 9.
	7.12.3	Authorised integration clients MUST be able to export CRM data through the authenticated, paginated, filtered API in Chapter 11.
7.13  Contextual help
ORIGINAL 4.1.59: • Help text
	7.13.1	Contextual help MUST be available for public request submission, anonymous status lookup, staff triage, reassignment, bulk update, workflow authoring, report creation, and branding publication.
	7.13.2	Help content MUST be administrator-managed, versioned, localised through the supplied catalogue, and addressed by stable public help keys listed in Appendix 15.4.

### Chapter 8

8  Customer Experience Requirements
These clauses make the governing principles observable in the required journeys.
8.1  Navigation and task orientation
	8.1.1	The public portal MUST provide persistent access to Submit a request, Check request status, Help, language selection, and Sign in or Account.
	8.1.2	The staff application MUST provide access to Requests, Constituents, Workflows, Reports, and Administration according to role.
	8.1.3	A service-request detail view MUST show request number, summary, public status, owning department, location when present, primary requester, primary assignee, collaborators, reminders, attachments, and chronological history according to permission.
8.2  Feedback and recoverable errors
	8.2.1	Every create, update, publish, send, export, import, and bulk operation MUST show:
	(a)	an in-progress state; and
	(b)	a final success or error state.
	8.2.2	A validation failure MUST retain all valid entered values and place focus at the error summary or first invalid field.
	8.2.3	For a retryable external failure:
	(a)	the application MUST identify the affected operation;
	(b)	the application MUST offer retry; and
	(c)	the original operation and its retries MUST produce one request, work order, email, or workflow action.
	8.2.4	An empty list or report MUST state that zero matching records were found and preserve the active filters.
8.3  Status visibility
	8.3.1	Status MUST be displayed as text in addition to any colour or icon.
	8.3.2	A successful submission MUST show the assigned request number and send it to the submitted email address.
	8.3.3	A constituent-visible history item MUST contain the public action, date-time, and responsible department as its complete visible payload.
8.4  Localisation and responsive continuity
	8.4.1	Changing language MUST preserve the current page, server-saved state, and valid entered form values while updating the displayed language.
	8.4.2	At mobile widths, a wide staff dataset MUST:
	(a)	use responsive cards, controlled horizontal scrolling inside the data region, or a reduced column set with a detail view; and
	(b)	keep the document viewport within the device width.
	8.4.3	Primary actions MUST remain reachable through controls supported by keyboard, pointer, and touch interaction.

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

### Chapter 10

10  Workflows and State Machines
This chapter owns transition, retry, concurrency, and terminal-state behavior.
10.1  Service-request lifecycle
ORIGINAL 4.2.3: Solution provides the ability to add business processes
	10.1.1	A service request MUST use the states and permitted transitions in Table 10.1.1-A.
Table 10.1.1-A : Service-request states
State
Meaning
DRAFT
Server-saved pre-submission record; a public request number is assigned on submission.
SUBMITTED
Accepted from a portal, staff, or API channel.
TRIAGED
Service type, ownership, priority, and location reviewed.
ASSIGNED
A primary staff assignee or external fulfilment owner exists.
IN_PROGRESS
Fulfilment work is active.
RESOLVED
Work is reported complete but may still be reviewed or reopened.
CLOSED
The request is administratively complete.
REOPENED
A resolved or closed request has been returned to active handling.

	10.1.2	Allowed transitions are DRAFT to SUBMITTED; SUBMITTED to TRIAGED; TRIAGED to ASSIGNED; ASSIGNED to IN_PROGRESS; IN_PROGRESS to RESOLVED; RESOLVED to CLOSED; RESOLVED to REOPENED; CLOSED to REOPENED; and REOPENED to ASSIGNED or IN_PROGRESS.
	10.1.3	Transition processing MUST—
	(a)	validate actor permission, required fields, and current version before changing the request state;
	(b)	apply every successful transition atomically;
	(c)	create an audit event for every successful transition;
	(d)	create a constituent-visible public-history event for the successful transition from DRAFT to SUBMITTED and for every subsequent successful transition; and
	(e)	record the resulting public status, transition date-time, and responsible department in that public-history event.
	10.1.4	An invalid transition MUST leave the record unchanged and return error code INVALID_STATUS_TRANSITION.
	10.1.5	Reopening a request is governed as follows:
	(a)	a constituent linked with portal visibility may request reopening of a RESOLVED or CLOSED request; and
	(b)	a supervisor or manager MUST approve the transition before staff work resumes.
10.2  Triage, assignment, and CivicWorks
ORIGINAL 4.2.37: Ability for staff to reassign service requests
	10.2.1	Triage MUST confirm service type, owning department, origin class, location requirements, and duplicate grouping before transition to TRIAGED.
	10.2.2	Assignment to CivicWorks MUST create at most one external work order for the request, store its identifier, URL, version, and status, and move the request to ASSIGNED only after successful creation.
	10.2.3	CivicWorks status maps to CRM status as follows:
	(a)	CivicWorks ASSIGNED maps to CRM ASSIGNED;
	(b)	CivicWorks IN_PROGRESS and PARTIALLY_COMPLETED map to CRM IN_PROGRESS;
	(c)	CivicWorks COMPLETED maps to CRM RESOLVED; and
	(d)	CRM closure remains a separate CRM lifecycle action.
	10.2.4	CivicWorks event processing MUST:
	(a)	be idempotent;
	(b)	be version-monotonic; and
	(c)	leave the request at its current state when a signature is invalid.
	10.2.5	After an uncertain create response, the system MUST recover by retrying with the same idempotency key or looking up the work order by source case as allowed by the companion contract.
	10.2.6	Reassignment MUST preserve request status and collaborators, notify the former and new primary assignees, and audit the actor, reason, previous assignee, new assignee, and time.
10.3  Same-issue grouping and bulk update
ORIGINAL 4.2.54: Solution supports bulk close and update for multiple reports of the same issue
	10.3.1	Same-issue candidate handling is as follows:
	(a)	requests qualify automatically when they share service type, were submitted within 24 hours, and have coordinates within 50 metres; and
	(b)	a supervisor may confirm or remove group membership.
	10.3.2	All requests selected in one bulk operation MUST share the same owning department and duplicate_group_id.
	10.3.3	The bulk-operation field and status rules are as follows:
	(a)	bulk-editable fields are primary assignee, priority, status, and one staff-visible note; and
	(b)	bulk close requires every selected request to be RESOLVED.
	10.3.4	A bulk operation MUST:
	(a)	show the selected record count and intended changes in its confirmation; and
	(b)	update all selected records in one transaction or update none of them.
	10.3.5	A validation or concurrency failure on any selected record MUST identify the failing request and leave all selected requests unchanged.
10.4  Reminder lifecycle
ORIGINAL 4.2.33: Ability to create reminders for follow up action
	10.4.1	The reminder creation and snooze transitions are as follows:
	(a)	a new reminder enters SCHEDULED;
	(b)	snooze MUST replace due_at with a later instant;
	(c)	snooze MUST preserve the previous due time in history; and
	(d)	snooze MUST set status SNOOZED until the new due time.
	10.4.2	Reminder completion and cancellation are governed as follows:
	(a)	complete and cancel are terminal transitions; and
	(b)	repeating either transition MUST be idempotent.
	10.4.3	Across the original attempt and any retries:
	(a)	each due EMAIL reminder MUST produce exactly one mail delivery; and
	(b)	each due IN_APP reminder MUST produce exactly one visible notification.
10.5  Password lifecycle
ORIGINAL 4.3.4: Ability to provide a customer the ability to update web logon identifier (aka User ID)
ORIGINAL 4.3.5: Ability to provide a customer the ability to update password reset/forgot password
	10.5.1	Password change requires the current password and revokes all other sessions after success.
	10.5.2	A forgot-password request MUST:
	(a)	return the same public response for every submitted email; and
	(b)	send one reset link through the mail fixture for an eligible account.
	10.5.3	A reset token is single-use, expires 15 minutes after issue, and becomes invalid immediately after successful reset or after a newer token is issued.
	10.5.4	The password-reset rules are as follows:
	(a)	passwords MUST contain 12-128 characters and at least three of uppercase, lowercase, digit, and symbol;
	(b)	the reset result MUST distinguish INVALID_RESET_TOKEN from EXPIRED_RESET_TOKEN; and
	(c)	the reset-request step MUST use the common public response defined in 10.5.2.
	10.5.5	Successful reset MUST revoke all existing sessions and send an account-security notification.
	10.5.6	Changing a login identifier MUST:
	(a)	preserve the current session;
	(b)	revoke all other sessions;
	(c)	create an audit event;
	(d)	send an account-security notification containing the old and new identifiers; and
	(e)	leave the identifier and sessions unchanged when a collision occurs.
10.6  Mail delivery
	10.6.1	Application mail delivery MUST attempt immediately, then one second and five seconds after retryable failures, up to a total of three attempts.
	10.6.2	Mail retry termination is determined as follows:
	(a)	a successful fixture acceptance terminates retries;
	(b)	a permanent 4xx rejection terminates retries immediately; and
	(c)	exhausted retries MUST create a visible terminal-failure delivery record.
	10.6.3	Re-running a user action after an uncertain response MUST reuse the delivery idempotency key and result in exactly one captured message.
10.7  Concurrency
	10.7.1	Mutable service-request, workflow, branding, content, and custom-field resources MUST expose a version or updated_at value used for optimistic concurrency.
	10.7.2	An update based on a stale version MUST:
	(a)	return HTTP 409, error code VERSION_CONFLICT, and the current version; and
	(b)	retain the current version and its values in the persisted resource.

### Chapter 12

12  Presentation and Interaction Contract
This chapter owns required views, controls, visible states, and interaction behavior. Exact wording is fixed for identifiers, statuses, and actions named here.
12.1  Required public surfaces
	12.1.1	The public portal MUST provide Home, Service Catalogue, Submit a request, Check request status, Help, Sign in, Register, Forgot password, Reset password, Account, and My requests views.
	12.1.2	The submission form MUST expose service type, summary, description, requester email, address, map marker, attachment controls, consent, Save draft when authenticated, and Submit request.
	12.1.3	Anonymous status lookup MUST:
	(a)	request Request number and Email; and
	(b)	return the same generic not-found result with an empty request-detail payload when either value mismatches.
12.2  Required staff surfaces
	12.2.1	The staff application MUST provide request queue, request detail, constituent search/detail, workflow definitions/executions, report catalogue/builder, and administration views for branding, content, help, categories, custom fields, identity, and integrations.
	12.2.2	The request queue MUST filter by status, service type, department, district, origin class, source channel, assignee, collaborator, category, created range, and duplicate group.
	12.2.3	The request detail MUST:
	(a)	derive its available actions from the current role and record scope; and
	(b)	update visible status, assignment, history, audit, and external-work-order state after a successful operation.
12.3  Visible states
	12.3.1	Every data region MUST define loading, empty, populated, permission-denied, not-found, validation-error, retryable-error, and terminal-error states as applicable.
	12.3.2	The submission control MUST:
	(a)	present a single in-progress action state during loading; and
	(b)	display the resulting record or confirmation through the primary action on success.
	12.3.3	Service-request status presentation uses:
	(a)	Draft, Submitted, Triaged, Assigned, In progress, Resolved, Closed, and Reopened as exact displayed labels; and
	(b)	the uppercase vocabulary in Section 10.1 as API values.
12.4  Branding, content, and help presentation
	12.4.1	Branding preview MUST display the login and public-portal surfaces at mobile, tablet, and desktop widths before publication.
	12.4.2	Published branding MUST:
	(a)	include administrator-supplied alternative text for the logo; and
	(b)	ensure that primary and accent colours satisfy the contrast requirements of 6.4.1.
	12.4.3	Contextual help MUST open adjacent to or from the relevant form or workflow step, preserve the user's current work, and provide a close control that returns focus to the invoking element.
12.5  Keyboard and focus
	12.5.1	Menus, dialogs, tabs, autocomplete, date selection, file selection, map-marker coordinates, tables or card alternatives, and bulk-action controls MUST be keyboard operable.
	12.5.2	A modal dialog MUST:
	(a)	receive focus when opened;
	(b)	return focus to the invoking control when closed; and
	(c)	contain focus while open.
	12.5.3	After route change, focus MUST move to the main heading or an equivalent main-content landmark.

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

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-01/source-clauses.md -->
# C311-REF-CMP-01 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups namespaces, modules, fields, record schemas, validation, and permissions. The source requires City311 constituent/request data and custom-field behavior; it does not require Corteza namespace/module objects, a low-code schema builder as an implementation, or a particular internal permission store.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 9.1.1 and Table 9.1.1-A (PDF pp. 21-22) | DELTA (node allocation author-derived) | Constituent records expose the required fields and rules, including immutable ID, contact multiplicity, one active primary category, EN/ES/VI language default, and opt-out. | CMP01-BEH-01 |
| 9.1.2-9.1.3 (PDF p. 22) | DELTA (node allocation author-derived) | Constituent editability and verified-email replacement rules apply; historical request snapshots and audit retain address/phone values at each event. | CMP01-BEH-01, CMP01-BEH-06 |
| 9.2.1 and Table 9.2.1-A (PDF pp. 22-23) | DELTA (node allocation author-derived) | Service requests expose required fields and rules, including immutable ID, request-number/status semantics, valid service type, department, source channel, origin, and timestamps. | CMP01-BEH-02 |
| 9.6.1-9.6.3 (PDF p. 25) | DELTA (node allocation author-derived) | Initial category vocabulary and custom-field types/definition properties are as specified. | CMP01-BEH-03, CMP01-BEH-04 |
| 7.8.5(a)-(d) (PDF p. 18) | DELTA (node allocation author-derived) | Each contact has one active primary category; administrators may add/rename categories; an in-use category stays active until contacts are reassigned. | CMP01-BEH-03 |
| 7.12.2, 12.2.1 (PDF pp. 19, 38) | DELTA (node allocation author-derived) | Administrators can add custom fields with supported types, validation/default/form/search/report behavior; staff admin view includes custom fields. | CMP01-BEH-04, CMP01-BEH-05 |
| 9.6.4-9.6.5 (PDF p. 26) | DELTA (node allocation author-derived) | Active custom fields appear in authorized forms/search/detail/reports/CSV/API; changing/deactivating a definition preserves stored values and audit history. | CMP01-BEH-05, CMP01-BEH-06 |
| 4.3.1-4.3.3, 6.5.1 (PDF pp. 9, 12) | INHERITED | Role and record scope govern UI and service operations; server enforces permission and source-specified 401/403 results. | CMP01-BEH-07; final family `Authentication and role scope` |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Compose namespaces/modules, generic schema editor mechanics, internal field storage representation, and platform-wide schema APIs are not specified. | CMP01-AD-01 |

## Attribution note

This node allocation is author-derived. The source provisions are customer behaviors; it does not say that they first become due in a Compose node. The final suite must test the field's complete projection and persistence when the corresponding customer surface is available.

## Final-suite membership

CMP01-BEH-01..06 map to constituent/request schema, category, custom-field, and audit acceptance; `CMP01-BEH-07` is inherited into `Authentication and role scope` / `FIN-04-API-AUTHZ`. CMP01-AD-01 is excluded from source-requirement coverage.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-02/source-clauses.md -->
# C311-REF-CMP-02 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups record CRUD, lists, filters, sorting, paging, revisions, and optimistic concurrency. The specification does not require generic Compose records or a particular query engine. It does require the City311 record lifecycle, request operations, queue filters, stable request numbers, concurrency results, and scoped exports.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.3-3.3.4 (PDF p. 6) | INHERITED | Existing baseline constituent/request records remain findable/editable with attachments, history, ownership, memberships, and stable IDs preserved. | CMP02-BEH-01 |
| 7.6.1-7.6.6 (PDF pp. 16-17) | DELTA (node allocation author-derived) | Portal/staff/API request submission creates exactly one SUBMITTED request with number/source channel; equivalent API replay returns original; staff-assisted creation records actor. | CMP02-BEH-02 |
| 9.2.2-9.2.4 (PDF p. 23) | DELTA (node allocation author-derived) | Request numbers are atomic and unique across successful/deleted/failed submissions; source defaults and controlled override audit are specified. | CMP02-BEH-03 |
| 9.3.1-9.3.7 (PDF pp. 23-24) | DELTA (node allocation author-derived) | Requester relationships, cardinality, access, notification, notes, reminders, and append-only follow-up records follow the listed values/rules. | CMP02-BEH-04 |
| 10.1.1-10.1.5 (PDF pp. 28-29) | DELTA (node allocation author-derived) | Request status uses the specified state machine; valid transitions are atomic/audited/publicly recorded and invalid transitions leave state unchanged with `INVALID_STATUS_TRANSITION`. | CMP02-BEH-05 |
| 10.7.1-10.7.2 (PDF p. 32) | DELTA (node allocation author-derived) | Mutable request resources expose version/updated_at; stale update returns 409 `VERSION_CONFLICT` plus current version and leaves current values/version intact. | CMP02-BEH-06 |
| 12.2.2-12.2.3 (PDF p. 38) | DELTA (node allocation author-derived) | Staff queue filters by the specified dimensions; details derive actions from role/scope and update visible state after success. | CMP02-BEH-07 |
| 8.2.1-8.2.4 (PDF p. 20) | DELTA (node allocation author-derived) | Operations display progress/result; validation preserves valid input and focuses error; retryable failures offer retry without duplicate operation; empty results preserve filters. | CMP02-BEH-08 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose list/query syntax, generic sort/page behavior for all records, and internal revision representation outside 10.7 are not specified. | CMP02-AD-01 |

## Attribution note

These City311 outcomes are customer-backed; placing their first acceptance in CMP-02 is a benchmark-author stage allocation. Do not count generic Compose CRUD as source coverage. Exact pagination is required only where separately specified (for example 11.7 export), not inferred for every UI list.

## Final-suite membership

CMP02-BEH-01..08 map to request lifecycle and concurrency regression. CMP02-AD-01 is excluded from source score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-03/source-clauses.md -->
# C311-REF-CMP-03 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups pages, layouts, navigation, charts, icons, and application linkage. The City311 specification requires particular public/staff surfaces, responsive behavior, visible states, keyboard/focus behavior, and accessibility outcomes. It does not require a Compose page/layout builder, chart library, icon catalogue, or application-linkage data model.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 8.1.1-8.1.3 (PDF p. 20) | DELTA (node allocation author-derived) | Public navigation reaches submit/status/help/language/sign-in; staff navigation exposes role-appropriate sections; request detail presents required information according to permission. | CMP03-BEH-01, CMP03-BEH-02 |
| 12.1.1-12.1.3 (PDF p. 38) | DELTA (node allocation author-derived) | Public portal has all listed views; submission form exposes named controls; anonymous lookup asks request number/email and returns the same generic not-found with empty details for either mismatch. | CMP03-BEH-01, CMP03-BEH-03 |
| 12.2.1-12.2.3 (PDF p. 38) | DELTA (node allocation author-derived) | Staff app exposes required views; queue filters by listed dimensions; request detail actions and post-success state follow role/scope. | CMP03-BEH-02 |
| 12.3.1-12.3.3 (PDF pp. 38-39) | DELTA (node allocation author-derived) | Data regions expose applicable loading/empty/populated/denied/not-found/validation/retryable/terminal states; submit has one progress state and resulting confirmation; status labels are exact text and API values uppercase. | CMP03-BEH-03, CMP03-BEH-04 |
| 8.3.1-8.3.3 (PDF p. 21) | DELTA (node allocation author-derived) | Status is text as well as color/icon; successful submission displays and emails request number; constituent-visible history shows complete public action/time/department payload. | CMP03-BEH-03, CMP03-BEH-04 |
| 6.2.1-6.2.5, Table 6.2.1-A (PDF p. 10) | DELTA (node allocation author-derived) | Supported mobile/tablet/desktop viewport bands preserve layout, operable controls, and responsive web behavior; signed-in account/saved state is available across supported devices. | CMP03-BEH-05 |
| 6.3.1-6.3.3, Table 6.3.1-A (PDF p. 11) | DELTA (node allocation author-derived) | Listed minimum browser/client families complete the same workflows with equivalent server-visible outcomes; newer same-family versions SHOULD remain compatible. | CMP03-BEH-06 |
| 6.4.1-6.4.4 (PDF p. 12) | DELTA (node allocation author-derived) | Login, submit, lookup, and staff-update journeys meet WCAG 2.2 AA; keyboard order/focus, programmatic labels/errors, summaries, and assistive announcements are required. | CMP03-BEH-07 |
| 8.2.1-8.2.4, 8.4.1-8.4.3 (PDF pp. 20-21) | DELTA (node allocation author-derived) | Operations show progress/result; validation and retry preserve recoverability; empty states preserve filters; language change preserves work; mobile datasets and primary actions remain operable. | CMP03-BEH-03, CMP03-BEH-05, CMP03-BEH-07 |
| 12.5.1-12.5.3 (PDF p. 39) | DELTA (node allocation author-derived) | Named interactive controls are keyboard-operable; modal focus opens/returns/is contained; route changes move focus to main heading/landmark. | CMP03-BEH-07 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose page/layout editor, chart creation, icon catalog, and application-linkage implementation are not specified. | CMP03-AD-01 |

## Attribution and coverage limitation

The UI outcomes are source-backed; assigning them to CMP-03 is author-derived staging. Playwright can verify selected interactions and accessibility rules, but automated browser assertions alone do not establish full WCAG 2.2 AA conformance. The final release needs an additional documented accessibility evaluation for all applicable journeys and supported clients.

## Final-suite membership

CMP03-BEH-01..07 join `FIN-04-BROWSER-MATRIX`. CMP03-AD-01 is excluded from source requirement coverage.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-04/source-clauses.md -->
# C311-REF-CMP-04 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups Compose attachments, import/export, privacy requests, notifications, and automation hooks. The source directly requires City311 submission attachments, retention/deletion behavior, reminders/notifications, and workflow outcomes. It does not require generic Compose attachment/import/export subsystems or a particular automation-hook architecture.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 7.7.1-7.7.3 (PDF p. 17) | DELTA (node allocation author-derived) | Portal/staff/API submissions support Chapter 9 attachment contract; location/geocode flow supports pin movement and preserves form data on geocoding failure. | CMP04-BEH-01, CMP04-BEH-02 |
| 9.4.1-9.4.4 (PDF pp. 24-25) | DELTA (node allocation author-derived) | Request supports up to five attachments, each <=10 MiB, only listed MIME types; filename rule; validation precedes request creation and failure leaves request count unchanged; download follows request-view authorization. External payloads MAY include bytes only when a companion contract explicitly requires. | CMP04-BEH-01, CMP04-BEH-03 |
| 11.6.2, 11.6.5 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Request API attachment body uses filename, media type, and base64 content under the request schema. | CMP04-BEH-01 |
| 13.3.1-13.3.2 (PDF p. 41) | INHERITED | Uploaded bytes use declared persistent volumes; app restart preserves file metadata and server state. | CMP04-BEH-03 |
| 9.7.4-9.7.5 (PDF p. 26) | DELTA (node allocation author-derived) | Requests/audit/history are retained for seven years after closure with metadata; user-requested account deletion anonymizes credentials/current profile but preserves request/audit/legal-retention references through a non-identifying tombstone. | CMP04-BEH-04 |
| 9.3.4, 9.3.6-9.3.7; 10.4.1-10.4.3 (PDF pp. 24, 30-31) | INHERITED | Linked-constituent notification and reminder transitions/history are defined; each due reminder produces exactly one mail/visible notification across attempts/retries. | CMP04-BEH-05 |
| 7.3.1, 7.3.3-7.3.4 (PDF p. 15) | INHERITED | Workflow designer creates/activates/deactivates request-trigger workflows; execution history persists and records required details. | CMP04-BEH-06 |
| 7.3.2, 7.3.5 (PDF p. 15) | INHERITED / CONDITIONAL | Conditions/actions MAY be supported; if an authenticated HTTP workflow action is provided, it uses the configured OAuth client-credentials connection and exposes response/failure in execution log. | CMP04-BEH-06 (conditional only) |
| 11.5.1-11.5.8, 10.6.1-10.6.3, 7.10.3 (PDF pp. 35-36, 19) | INHERITED | Staff can compose/preview/send rich email using fixture; retry schedule/idempotency and sanitized HTML/attachment behavior are specified. | CMP04-BEH-05, CMP04-BEH-07 |
| SOURCE GAP | SOURCE GAP | 9.7.5 defines deletion outcomes but not the request/API/UI operation or confirmation workflow; do not invent one. | CMP04-GAP-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose attachments, generic Compose import/export, privacy-request case management, and internal workflow hooks are not specified. City311-specific import/export is covered only where explicit, e.g. 7.4 and 9.8/11.7. | CMP04-AD-01 |

## Attribution and final suite

Mapping these behaviors to CMP-04 is an author-derived stage allocation. Attachment, privacy, reminder, mail, and workflow behaviors remain in the final customer acceptance suite even if their canonical owning node is C311, SYS, AUT, or DATA. CMP04-GAP-01 must be resolved before account-deletion workflow automation is frozen. CMP04-AD-01 is excluded from source scoring.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-05/source-clauses.md -->
# C311-REF-CMP-05 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups Compose REST APIs, generated type definitions, and compatibility fixtures. The City311 specification provides specific public API contracts; it does not require a generic Compose REST surface, generated protobuf/TypeScript types, or a particular fixture/test-library format.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.5 (PDF p. 6) | INHERITED | Existing API clients retain valid authentication and permission behavior on unchanged baseline endpoints. | CMP05-BEH-01 |
| 4.3.1-4.3.3, 6.5.1 (PDF pp. 9, 12) | INHERITED | API/service operations enforce authentication, role, and record scope with source-defined 401/403 outcomes. | CMP05-BEH-01 |
| 7.6.5-7.6.6 (PDF p. 17) | DELTA (node allocation author-derived) | Integration clients submit requests through the public API; equivalent idempotent replay returns original and exactly one record persists. | CMP05-BEH-02 |
| 11.6.1-11.6.6 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Request API request schema, headers/scopes, response fields/statuses, errors, and error envelope are specified. | CMP05-BEH-02, CMP05-BEH-03 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | CRM data-export entities, permission, pagination/filter/order, response shape/fields, error and rate-limit behavior are specified. | CMP05-BEH-04 |
| 14.1.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Public API and supported persisted/external state may be observed; each operation must create required domain state and side effects. | CMP05-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose REST endpoints, generated type files, protobuf schema layout, compatibility fixture implementation, and OpenAPI generation method are not specified. | CMP05-AD-01 |

## Attribution note

Customer API behaviors are source-backed; assigning their contract checks to CMP-05 is author-derived staging. Source code generation and fixture artifacts are not user requirements. Preserve the API behavior in the final ref suite even if another node owns implementation.

## Final-suite membership

CMP05-BEH-01..04 join the final public API contract suite; CMP05-PR-01 is evidence guidance only; CMP05-AD-01 is excluded from requirement score.


## 来源与边界

CMP 的业务原文来自 Compose/记录/附件/导出/页面与交互相关条款；具体 Corteza 内部资源路径不属于客户需求。

- C311 节点族和 11 链归属：C311-REF-当前节点方案中文说明.md。
- CivicWorks/外部客户系统配套合同：`civicworks-consumer-system.implementer-input.md`；涉及本链的外部协议以配套合同控制，CRM 行为以公共规格控制。
- 2021 311 RFP 原件：`2021 311 CRM Software RFP.pdf`；它是客户背景/原始 RFP 来源，未将其改写为实现要求。
- 本文中的“继承”“作者侧”“评测方式”等说明来自现有 source-clause 追踪，仅用于区分需求来源，不新增客户要求。
