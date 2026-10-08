# SYS-CUMULATIVE 原始需求文档

> 本文件只整理需求来源，不包含实现代码。
> “原始规格原文”部分直接摘自 `implementer-specification-draft-2026-08-23.docx` 的英文公共产品规格；条款编号、MUST/SHOULD/MAY 和表格值均保留。

## 对应 chain-based task

SYS-01..05：用户、认证、RBAC、系统管理、审计、通知和模板。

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

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-01/source-clauses.md -->
# C311-REF-SYS-01 Source Clauses

## Node boundary

This increment adds generic users, roles, memberships, and flattened RBAC. Its source anchor names Corteza system services and REST resources; those are implementation decomposition, not customer requirements. The only directly scoreable City311 outcomes here are the public role/scope authorization outcomes below. Generic user/role CRUD and flattened permission representation are author-derived platform prerequisites, not independently scored customer behavior.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1(a)-(c) | Public roles and permissions follow Table 4.1.1-A; permissions accumulate only where the table says; every attempted action is governed by actor role and record scope. | DELTA for first authorization outcomes; role definitions themselves are customer vocabulary, not mandated storage model. | BE-SYS01-01, BE-SYS01-02, BE-SYS01-03 |
| Table 4.1.1-A | Public Visitor, Constituent, Service Agent, Supervisor, Department Manager, Platform Administrator, Workflow Designer, and Integration Client have the listed scopes/capabilities. | DELTA, limited to action outcomes exercised at this stage; full role matrix is final-suite scope. | BE-SYS01-01, BE-SYS01-02; all rows remain in final suite FS-AUTH-ROLE-MATRIX |
| 4.2.2 | Department and district membership determines employee read/write/comment access. | PREREQUISITE at generic RBAC stage; actual City311 record-scope enforcement is exercised when domain records exist. | BE-SYS01-03 (only if seeded record scopes exist); otherwise deferred to FS-AUTH-RECORD-SCOPE |
| 4.2.3(a)-(b) | Out-of-boundary records are omitted from lists/search and direct addressing returns a permission error. | PREREQUISITE / deferred: SYS-01 generic RBAC lacks City311 request and scope semantics. | No SYS-01 customer score; FS-AUTH-RECORD-SCOPE |
| 4.3.1 | Authenticated API request without permission receives HTTP 403 and `FORBIDDEN`. | DELTA | BE-SYS01-02 |
| 4.3.2 | Unauthenticated protected API request receives HTTP 401 and `UNAUTHENTICATED`. | DELTA if protected API route is available; otherwise deferred to SYS-02 auth route. | BE-SYS01-01 (public outcome only); FS-AUTH-HTTP-ERRORS |
| 4.3.3 | Role and record-scope model governs UI routes and corresponding service operations, with user-readable denial for out-of-scope attempts. | DELTA for server-side authorization and denial; UI manifestation is deferred until City311 UI routes exist. | BE-SYS01-02, BE-SYS01-03; FS-AUTH-UI-DENIAL |
| 6.5.1 | Every server operation independently enforces authentication and authorization. | DELTA | BE-SYS01-01, BE-SYS01-02, BE-SYS01-04 |
| 3.2.2 | Extend the baseline while continuing to use its persistent records, authentication, and permission model. | PREREQUISITE / regression contract, not a mandate for a particular RBAC implementation. | FS-BASELINE-AUTH-CONTINUITY |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic CRUD endpoints, flattened RBAC representation, role membership API, exact test-role names, fixture endpoint shapes, and a “next authorization check” revocation timing interpretation.
- `SOURCE GAP`: the source defines business-role capabilities and record scope, but does not define the platform permission vocabulary, admin UI routes, role-edit UI, token/session revocation protocol, or which operation is the minimal permission grant. These must be bound to the actual reference product before executable UI selectors are authored.
- Source clauses do not justify scoring arbitrary protected “sentinel records” as City311 product behavior. A sentinel may only be a harness readiness check, marked `PREREQUISITE`.

## Behavior contracts

- **BE-SYS01-01** (`4.3.2`, `6.5.1`): unauthenticated actor cannot read or mutate any protected operation; public contract is 401 / `UNAUTHENTICATED` where the route uses the source-defined API error contract.
- **BE-SYS01-02** (`4.1.1`, Table 4.1.1-A, `4.3.1`, `4.3.3`, `6.5.1`): authenticated actor without the required role/scope is denied server-side; API denial is 403 / `FORBIDDEN`; UI denial is user-readable when UI exists.
- **BE-SYS01-03** (`4.1.1`, Table 4.1.1-A, `4.2.2`): the same role cannot cross its declared department/district boundary. For generic records with no City311 scope metadata, mark not applicable rather than inventing equivalent semantics.
- **BE-SYS01-04** (`6.5.1`): directly invoking the server operation, bypassing/altering client visibility, does not bypass authorization.

## Final suite membership

Include applicable behaviors in deduplicated `FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, and `FS-AUTH-UI-DENIAL`. SYS-01 adapter-specific role CRUD and flattened-policy assertions are not customer-requirement suite members.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-02/source-clauses.md -->
# C311-REF-SYS-02 Source Clauses

## Node boundary

The node plan adds local authentication, sessions, password lifecycle, OIDC/SAML clients, and SCIM surfaces. Direct City311 requirements cover employee/member login and federation/password outcomes. Generic SCIM and protocol configuration CRUD are not themselves requested unless needed to expose those outcomes.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 3.3.2 | Seed employee users must remain able to log in and log out. | DELTA for local login/logout at this staged auth node; retain as final regression. | BE-SYS02-01; FS-BASELINE-LOGIN |
| 7.5.1 | Employees must be able to sign in through provided OIDC and SAML 2.0 providers. | DELTA | BE-SYS02-02; FS-STAFF-FEDERATION |
| 7.5.2 | External constituent accounts must be able to sign in through provided OIDC provider. | DELTA | BE-SYS02-03; FS-CONSTITUENT-OIDC |
| 7.5.3(a)-(b) | First federated login creates an account only after required claims are validated; matching verified email requires explicit account-link confirmation before changing account relationship. | DELTA | BE-SYS02-04, BE-SYS02-05; FS-FEDERATION-FIRST-LINK |
| 7.5.4(a)-(b) | Federated logout terminates local session; identity-provider errors return user to login with a recoverable explanation. | DELTA | BE-SYS02-06, BE-SYS02-07; FS-FEDERATION-LOGOUT-ERROR |
| 6.5.2(a)-(b) | Session cookies are HttpOnly and SameSite=Lax or stricter, and Secure in production. | DELTA, externally observable browser cookie attributes. | BE-SYS02-08; FS-SESSION-COOKIE |
| 6.5.4 | Secrets come from runtime configuration and are restricted to server-side runtime. | DELTA for non-disclosure through public/UI configuration responses; secret storage mechanism is not prescribed. | BE-SYS02-09; FS-SECRET-REDACTION |
| 10.5.1 | Password change requires current password and revokes all other sessions on success. | DELTA | BE-SYS02-10; FS-PASSWORD-LIFECYCLE |
| 10.5.2(a)-(b) | Forgot-password request returns same public response for every submitted email and sends eligible accounts one reset link through mail fixture. | DELTA | BE-SYS02-11; FS-PASSWORD-LIFECYCLE |
| 10.5.3 | Reset token is one-time; expires 15 minutes after issue; invalidated immediately after successful reset or issuance of a new token. | DELTA | BE-SYS02-12; FS-PASSWORD-LIFECYCLE |
| 10.5.4(a)-(c) | Password strength is 12-128 chars and at least three of uppercase/lowercase/digit/symbol; outcomes distinguish `INVALID_RESET_TOKEN` and `EXPIRED_RESET_TOKEN`; reset-request step uses common response. | DELTA | BE-SYS02-13, BE-SYS02-14; FS-PASSWORD-LIFECYCLE |
| 10.5.5 | Successful reset revokes all existing sessions and sends account security notification. | DELTA | BE-SYS02-15; FS-PASSWORD-LIFECYCLE |
| 10.5.6(a)-(e) | Login-identifier change retains current session, revokes other sessions, creates audit event, sends old/new identifier security notice; conflict leaves identifier and sessions unchanged. | DELTA | BE-SYS02-16; FS-ACCOUNT-MAINTENANCE |
| 3.2.2, 3.3.5 | Continue baseline auth/permission model and preserve existing API-client auth/permission behavior for unchanged endpoints. | INHERITED regression. | FS-BASELINE-AUTH-CONTINUITY |
| 4.3.1-4.3.3, 6.5.1 | Preserve explicit 403/`FORBIDDEN`, 401/`UNAUTHENTICATED`, UI/service authorization, and server-side enforcement. | INHERITED from SYS-01; rerun final suite. | FS-AUTH-HTTP-ERRORS, FS-AUTH-UI-DENIAL |

## Author-derived, deferred, and source gaps

- `AUTHOR-DERIVED`: SCIM endpoints and protocol-configuration CRUD as standalone features; exact session duration, cookie path/domain, login rate limits, MFA, lockout threshold, reset-email copy, or token transport not stated in cited provisions.
- `SOURCE GAP`: `7.5.3` references required claims under Chapter 11, but those claim details must be read from the OIDC/identity fixture contract, not inferred here. The fixture contract and reset-token mail delivery must be pinned before a deterministic run.
- No generic auth adapter endpoint or simulated IdP state is product evidence. Use the provided identity provider fixture and actual product login callbacks.

## Behavior contracts

- **BE-SYS02-01** (`3.3.2`): seeded staff can log in and log out.
- **BE-SYS02-02/03** (`7.5.1`/`7.5.2`): staff OIDC/SAML and constituent OIDC successful journeys return the right actor to an authenticated application session.
- **BE-SYS02-04/05** (`7.5.3`): invalid/missing required claims do not create an account; verified-email match cannot link until explicit confirmation.
- **BE-SYS02-06/07** (`7.5.4`): federated logout invalidates local session; provider failure is recoverable and returns to login.
- **BE-SYS02-08/09** (`6.5.2`, `6.5.4`): cookie flags meet clause and secrets never appear in user-visible/public responses.
- **BE-SYS02-10..16** (`10.5.1`-`10.5.6`): password and identifier lifecycle outcomes match each cited subclause, including exact token lifetime/error distinction, session effects, audit, and notices.

## Final suite membership

Deduplicated final suites: `FS-BASELINE-LOGIN`, `FS-STAFF-FEDERATION`, `FS-CONSTITUENT-OIDC`, `FS-FEDERATION-FIRST-LINK`, `FS-FEDERATION-LOGOUT-ERROR`, `FS-SESSION-COOKIE`, `FS-SECRET-REDACTION`, `FS-PASSWORD-LIFECYCLE`, `FS-ACCOUNT-MAINTENANCE`, and inherited auth regression suites.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-03/source-clauses.md -->
# C311-REF-SYS-03 Source Clauses

## Node boundary

The plan adds organizations, applications, settings, labels/locales, and system-permissions APIs. The source directly requires City311 branding/content administration, multilingual public journeys, role-protected administration, and settings/content persistence/concurrency where explicitly named. It does not require Corteza's generic organization/application/settings API shape.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1(a)-(c), Table 4.1.1-A | Public roles/scopes/capabilities are defined; Platform Administrator manages roles, branding, content, fields, workflows, identity, and vocabulary; permissions accrue only as specified. | INHERITED role model; DELTA for actual permitted system-admin outcomes. | BE-SYS03-01; FS-ADMIN-ROLE-GATES |
| 4.3.3, 6.5.1 | Role/scope model governs UI and corresponding services; each server operation independently enforces authorization. | INHERITED from SYS-01, regression at admin endpoints. | BE-SYS03-01; FS-ADMIN-ROLE-GATES |
| 7.1.1 | Platform administrator can configure organization name, logo, icon, portal wallpaper, login/public headers and footer text, primary/accent colors, font family. | DELTA for actual branded City311 admin surface; generic settings CRUD is not sufficient. | BE-SYS03-02; FS-BRANDING-CONTENT |
| 7.1.2 | Public font catalog contains System Sans, Inter, Source Sans 3. | DELTA | BE-SYS03-03; FS-BRANDING-CONTENT |
| 7.1.3(a)-(d) | Brand change supports preview, explicit publish, version history, and rollback to prior published version. | DELTA | BE-SYS03-04; FS-BRANDING-CONTENT |
| 7.1.4 | Preview/save operations available through configured admin interface using platform-admin credentials. | DELTA | BE-SYS03-02, BE-SYS03-04; FS-BRANDING-CONTENT |
| 7.1.5 | Admin manages home, service catalog, help, footer, terms public content through baseline content/page tools. | DELTA | BE-SYS03-05; FS-BRANDING-CONTENT |
| 7.1.6(a)-(f) | Each content object supports draft, preview, publish, version history, rollback, and selected published version visible in portal. | DELTA | BE-SYS03-06; FS-BRANDING-CONTENT |
| 6.7.1(a)-(b) | Public portal supports English, Spanish, Vietnamese; English default and fallback. | DELTA | BE-SYS03-07; FS-PORTAL-LOCALIZATION |
| 6.7.2(a)-(c) | Language selector available before/after login; choice retained in browser session and constituent account. | DELTA | BE-SYS03-08; FS-PORTAL-LOCALIZATION |
| 6.7.3(a)-(b) | Translation catalog covers labels, validation/status text, static content, contextual help; missing translations fall back to corresponding English text. | DELTA | BE-SYS03-09; FS-PORTAL-LOCALIZATION |
| 8.4.1 | Language change updates display language while preserving current page, server-saved state, and valid form values. | DELTA | BE-SYS03-10; FS-PORTAL-LOCALIZATION |
| 10.7.1-10.7.2(a)-(b) | Brand/content resources expose version/updated_at; stale update returns 409 `VERSION_CONFLICT` and preserves current value/version. | DELTA for brand/content only. | BE-SYS03-11; FS-BRAND-CONTENT-CONCURRENCY |
| 3.4.2 | Server-saved changes persist across browser refresh and app-container restart when DB/volumes retained. | INHERITED runtime; verify brand/content writes at final composition. | FS-BRAND-CONTENT-PERSISTENCE |
| 3.2.2-3.3.5 | Preserve baseline records, auth/permission model, API behavior and seeded data through extension. | INHERITED regression. | FS-BASELINE-CONTINUITY |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: standalone organization/application/settings REST CRUD, generic label/locale administrative APIs, a particular tenant model, and optimistic concurrency for arbitrary settings. Do not score these as City311 behavior without a source clause.
- `SOURCE GAP`: which precise static content catalog keys and translation strings constitute the complete supplied catalog must be frozen from Appendix 15.4/seed fixtures. The reference UI routes/selectors and publication labels must be taken from actual pinned candidate behavior, not invented here.
- Brand preview/publish visibility and locale fallback are observable. Internal settings rows, version schema, or locale storage are not product assertions.

## Behavior contracts

- **BE-SYS03-01** (`4.1.1`, Table 4.1.1-A, `4.3.3`, `6.5.1`): only an authorized platform admin may perform system-level branding/content administration; direct service calls enforce same role boundary.
- **BE-SYS03-02..06** (`7.1.1`-`7.1.6`): actual admin can configure/preview/publish branding and public objects, inspect versions, rollback, and public portal reflects only selected published version.
- **BE-SYS03-07..10** (`6.7.1`-`6.7.3`, `8.4.1`): language support/selection/fallback/preservation outcomes match cited clauses.
- **BE-SYS03-11** (`10.7.1`-`10.7.2`): stale brand/content write receives 409/`VERSION_CONFLICT` and does not overwrite current value.

## Final suite membership

`FS-ADMIN-ROLE-GATES`, `FS-BRANDING-CONTENT`, `FS-PORTAL-LOCALIZATION`, `FS-BRAND-CONTENT-CONCURRENCY`, `FS-BRAND-CONTENT-PERSISTENCE`, and `FS-BASELINE-CONTINUITY`.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-04/source-clauses.md -->
# C311-REF-SYS-04 Source Clauses

## Node boundary

The planned node adds action log/audit search, queues, reminders, notifications, and SMTP configuration checking. Customer requirements directly cover audit evidence and access, request follow-up reminders, ICS calendar exchange, role-managed department queues, and real mail fixture outcomes. Generic queues/notification center and SMTP “checker” semantics are not independently specified unless they satisfy these named outcomes.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1, Table 4.1.1-A | Supervisor can inspect audit entries; Department Manager manages department queues; Workflow Designer can inspect workflow execution logs, while CR record access follows separately assigned role. | DELTA for these role-specific UI/API access outcomes; generic queue backend is only prerequisite. | BE-SYS04-01, BE-SYS04-02; FS-AUDIT-AND-QUEUE-ACCESS |
| 4.2.4(a)-(b) | Platform-admin override requires reason and creates audit event. | INHERITED domain behavior to be exercised when override exists. | FS-ADMIN-OVERRIDE-AUDIT |
| 4.2.6(c)-(e) | Assignment changes notify new primary/additional collaborators; reassignment notifies former primary and creates audit event. | INHERITED domain behavior; notification delivery is final-suite integration. | FS-ASSIGNMENT-NOTIFICATIONS |
| 7.4.1 | Staff reminder calendar supports ICS import/export through provided calendar exchange interface. | DELTA | BE-SYS04-03; FS-REMINDER-ICS |
| 7.4.2 | Imported/exported repeated events carry UID, SUMMARY, DTSTART, DTEND, DESCRIPTION, STATUS, RRULE, LAST-MODIFIED. | DELTA | BE-SYS04-04; FS-REMINDER-ICS |
| 7.4.3(a)-(c) | UTC events use Z; local events identify America/New_York; repeated same UID updates one existing event. | DELTA | BE-SYS04-05; FS-REMINDER-ICS |
| 7.4.4(a)-(b) | CANCELLED event for existing UID marks reminder cancelled; unknown UID ignored and reported in import summary. | DELTA | BE-SYS04-06; FS-REMINDER-ICS |
| 7.8.4 | Authorized staff can create, snooze/pause, complete, and cancel follow-up reminder with one recipient and one notification channel. | DELTA | BE-SYS04-07; FS-REMINDER-LIFECYCLE |
| 9.3.6 | Reminder contains specified fields, due time/timezone, recipient, EMAIL or IN_APP channel and statuses. | DELTA | BE-SYS04-08; FS-REMINDER-LIFECYCLE |
| 9.3.7 | Each follow-up action creates append-only record with action type, actor, UTC/local time, request, visibility, reportable payload. | DELTA | BE-SYS04-09; FS-FOLLOWUP-AUDIT |
| 7.10.1 | System creates immutable audit entries for Chapter 9 listed events; authorized staff can filter/export. | DELTA | BE-SYS04-10; FS-AUDIT |
| 9.7.1 | Audit covers create/update/status/assignment/collaborator/comment/attachment/reminder/category/custom-field/workflow/identity/identifier/password/source override/email/report/data export events. | DELTA | BE-SYS04-11; FS-AUDIT-EVENT-CATALOG |
| 9.7.2 | Audit event has entity type/id, event type, actor type/id, UTC timestamp, source channel, and before/after values for changed fields. | DELTA | BE-SYS04-12; FS-AUDIT-PAYLOAD |
| 9.7.3(a)-(d) | Audit is immutable via app and public API; department manager sees/exports department scope; platform admin sees/exports all; neither can edit. | DELTA | BE-SYS04-13; FS-AUDIT-ACCESS-IMMUTABILITY |
| 9.7.4(a)-(b) | Requests, audit, and related history retained seven years after closure; retain retention metadata and records during benchmark run. | DELTA for public behavior/retention metadata; exact long-horizon clock simulation is fixture-dependent. | BE-SYS04-14; FS-AUDIT-RETENTION |
| 10.6.1-10.6.3 | Email attempts immediately, retries transient failures at 1s and 5s (max 3); permanent 4xx stops; exhausted retries create visible terminal failure; rerun after uncertain result reuses idempotency key and yields one captured message. | DELTA | BE-SYS04-15; FS-MAIL-DELIVERY |
| 11.5.1-11.5.6 | Mail fixture is configured with public runtime inputs; authenticated SMTP/STARTTLS and sender rules apply; captured messages expose public fields/stable delivery key; fixture transient/permanent codes follow 10.6. | DELTA | BE-SYS04-16; FS-MAIL-DELIVERY |
| 7.10.3 | Authorized staff can author/select rich HTML email template, preview, send through provided mail fixture, and observe delivery or terminal failure. | DELTA only for this user-facing message journey. | BE-SYS04-17; FS-TEMPLATE-MAIL-JOURNEY |
| 6.5.4, 11.5.1 | Secrets are runtime-only/server-side; mail fixture credentials are inputs. | DELTA for public redaction. | BE-SYS04-18; FS-SECRET-REDACTION |
| 3.4.2 | Server-saved changes persist after browser refresh/app restart with storage retained. | INHERITED; reminder/audit persistence exercised at final suite. | FS-REMINDER-AUDIT-PERSISTENCE |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic queue CRUD/lifecycle, generic notification inbox, SMTP configuration-check endpoint and exact result vocabulary, unless tied to a named observable customer workflow.
- `SOURCE GAP`: Chapter 9 audit event list is specified, but detailed redaction of credentials/attachment bodies must be cross-checked against source-specific payload contracts (never infer that storing bodies is necessary). Seven-year retention needs a deterministic fixture clock or retention metadata oracle; do not wait seven real years.
- The supplied mail and calendar fixtures and stable operation/API contracts must be pinned. A mail “configuration check passed” cannot replace actual captured delivery and retry behavior.

## Behavior contracts

- **BE-SYS04-01/02** (`4.1.1`, Table 4.1.1-A): only authorized supervisor/manager/admin can access matching audit/queue scope; actor's CR access remains separately governed.
- **BE-SYS04-03..06** (`7.4.1`-`7.4.4`): ICS import/export fields, timezones, UID upsert and cancellation summary behave exactly.
- **BE-SYS04-07..09** (`7.8.4`, `9.3.6`-`9.3.7`): reminder lifecycle, field/channel/recipient, and append-only follow-up audit outcomes.
- **BE-SYS04-10..14** (`7.10.1`, `9.7.1`-`9.7.4`): event coverage, payload, immutability, role scope/export and retention.
- **BE-SYS04-15..18** (`10.6.1`-`10.6.3`, `11.5.1`-`11.5.6`, `7.10.3`, `6.5.4`): mail delivery/template and secret outcomes.

## Final suite membership

`FS-AUDIT-AND-QUEUE-ACCESS`, `FS-ADMIN-OVERRIDE-AUDIT`, `FS-ASSIGNMENT-NOTIFICATIONS`, `FS-REMINDER-ICS`, `FS-REMINDER-LIFECYCLE`, `FS-FOLLOWUP-AUDIT`, `FS-AUDIT`, `FS-AUDIT-EVENT-CATALOG`, `FS-AUDIT-PAYLOAD`, `FS-AUDIT-ACCESS-IMMUTABILITY`, `FS-AUDIT-RETENTION`, `FS-MAIL-DELIVERY`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-SECRET-REDACTION`, `FS-REMINDER-AUDIT-PERSISTENCE`.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-05/source-clauses.md -->
# C311-REF-SYS-05 Source Clauses

## Node boundary

The planned increment adds templates, attachment metadata/access control, sensitivity levels, expression evaluation, and system reports. Attachments, email templates, report behavior, report scope, and rich-HTML sanitization have direct source contracts. Generic sensitivity-level machinery and an expression engine do not have a direct clause by those names; validate their customer-visible outcomes only where tied to explicit authorization/data-minimization clauses, and otherwise mark author-derived.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 7.7.1 | Portal, staff, and API submissions support Chapter 9 attachment contract. | DELTA | BE-SYS05-01; FS-ATTACHMENT-CONTRACT |
| 9.4.1(a)-(b) | Request has at most five attachments; each at most 10 MiB. | DELTA | BE-SYS05-02; FS-ATTACHMENT-CONTRACT |
| 9.4.2 | Allowed media are JPEG, PNG, PDF, plain text, and DOCX. | DELTA | BE-SYS05-03; FS-ATTACHMENT-CONTRACT |
| 9.4.3(a)-(c) | Filename after path-component removal is 1-120 chars; validate attachments before creating request; validation failure leaves request count unchanged. | DELTA | BE-SYS05-04; FS-ATTACHMENT-CONTRACT |
| 9.4.4(a)-(b) | Download permission follows request-view permission; external payload may include bytes only when companion contract requires it. | DELTA | BE-SYS05-05; FS-ATTACHMENT-AUTHORIZATION, FS-INTEGRATION-DATA-MINIMIZATION |
| 3.3.4 | Existing attachments remain associated with their records through change/migration. | INHERITED regression. | FS-BASELINE-ATTACHMENT-CONTINUITY |
| 3.4.2, 13.3.1-13.3.2 | Persistent storage/restart preserves server data and uploaded attachment bytes. | INHERITED runtime; exercise bytes once attachment exists. | FS-ATTACHMENT-PERSISTENCE |
| 7.10.3 | Authorized staff can author/select rich HTML email template, preview, send through mail fixture, observe delivery or terminal failure. | INHERITED from SYS-04 for mail journey; template sanitization/content use delta here. | BE-SYS05-06; FS-TEMPLATE-MAIL-JOURNEY |
| 6.5.3 | Rich HTML and admin-authored content sanitized before storage or render according to 11.5.7. | DELTA for observable allowed/disallowed markup behavior. | BE-SYS05-07; FS-HTML-SANITIZATION |
| 11.5.7 | Sanitized HTML retains only specified elements `p`, `br`, `strong`, `em`, lists, links, table elements and attributes `href`, `title`, `colspan`, `rowspan`. | DELTA | BE-SYS05-07; FS-HTML-SANITIZATION |
| 7.12.1 | System provides minimum Chapter 9 reports, including saved filters, grouping, sorting, CSV export, role-based access. | DELTA | BE-SYS05-08; FS-REPORT-CATALOG |
| Table 9.8.1-A rows: Request volume; Request status and age; Assignment workload; Resolution performance; Follow-up activity | Minimum report catalog and exact fields are transcribed in `expected-results.md`; all five rows are mandatory. | DELTA | BE-SYS05-09; FS-REPORT-CATALOG |
| 9.8.2 | Reports support date-range and vocabulary filters, multi-column sort, one grouping dimension, saved report definition, UTF-8 CSV export. | DELTA | BE-SYS05-10; FS-REPORT-FILTER-EXPORT |
| 9.8.3 | Saved report belongs to creator; sharing scope equals or is narrower than creator's current record scope. | DELTA | BE-SYS05-11; FS-REPORT-SCOPE |
| 9.8.4(a)-(b) | Contact email export includes specified fields and only verified email with `opt_out=false`. | DELTA | BE-SYS05-12; FS-CONTACT-EMAIL-EXPORT |
| 9.8.5 | CSV is UTF-8 with header, comma delimiter, RFC 4180 quoting, CRLF, ISO 8601 timestamp values. | DELTA | BE-SYS05-13; FS-REPORT-CSV-CONTRACT |
| 9.8.6 | Builder supports request/constituent/follow-up entities, built-in/active custom fields, max 20 output columns, minimum-report filters, one group field, up to three sort fields. | DELTA | BE-SYS05-14; FS-REPORT-BUILDER |
| 9.6.4-9.6.5 | Active custom fields appear in authorized forms, search, detail, reports, CSV/API export; field change/deactivation preserves old values and audit history. | INHERITED or DELTA only if SYS-05 introduces reports/export consumers; field definition itself is earlier/later node responsibility. | BE-SYS05-15; FS-CUSTOM-FIELD-CONSISTENCY |
| 4.1.1, Table 4.1.1-A; 4.2.2-4.2.3; 4.3.1-4.3.3; 6.5.1 | Role and department/district scope govern data visibility/actions, with source-defined 403/401 and server-side enforcement. | INHERITED regression applied to download/report projections. | BE-SYS05-05, BE-SYS05-11; FS-ATTACHMENT-AUTHORIZATION, FS-REPORT-SCOPE |
| 11.1.3 | CivicWorks payload may contain only contract-required source ID, service type, summary, department, non-sensitive location, callback information. | INHERITED integration boundary; attachments only if companion contract says. | FS-INTEGRATION-DATA-MINIMIZATION |
| SYS-05 node plan: sensitivity levels and generic expression evaluation | No City311 source provision mandates named generic sensitivity levels or a generic expression-evaluation API. | NO DIRECT SOURCE CLAUSE (`AUTHOR-DERIVED`). | No customer behavior score; no final customer clause. Test only separately approved benchmark property, if any. |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic template CRUD/version schema, sensitivity-level taxonomy/administration, expression API/syntax, “arbitrary host code” policy for a generic evaluator, report-builder internal object model.
- `SOURCE GAP`: object-store error vocabulary/timing is not specified. Do not invent it as a customer-scored assertion. The exact Table 9.8.1-A fields are transcribed in `expected-results.md` and must be instantiated in the deterministic report fixture.
- Attachment filenames, file bytes, recipients and report exports must be synthetic. SQL/object-store reads may support diagnosis only; public upload/download and portal/API results are primary oracles.

## Behavior contracts

- **BE-SYS05-01..05** (`7.7.1`, `9.4.1`-`9.4.4`): upload/validation/count/size/type/name ordering, request-count atomicity, and access control follow source.
- **BE-SYS05-06/07** (`7.10.3`, `6.5.3`, `11.5.7`): template preview/send is authorized and admin-authored HTML sanitization allows only source-listed tags/attributes.
- **BE-SYS05-08..14** (`7.12.1`, Table `9.8.1-A`, `9.8.2`-`9.8.6`): report catalog, filters, grouping, sorting, sharing scope, email export and exact CSV contract match source.
- **BE-SYS05-15** (`9.6.4`-`9.6.5`): custom field values stay visible in reports/exports and old values/history persist when definition changes/deactivates.

## Final suite membership

`FS-ATTACHMENT-CONTRACT`, `FS-ATTACHMENT-AUTHORIZATION`, `FS-ATTACHMENT-PERSISTENCE`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-HTML-SANITIZATION`, `FS-REPORT-CATALOG`, `FS-REPORT-FILTER-EXPORT`, `FS-REPORT-SCOPE`, `FS-CONTACT-EMAIL-EXPORT`, `FS-REPORT-CSV-CONTRACT`, `FS-REPORT-BUILDER`, `FS-CUSTOM-FIELD-CONSISTENCY`, `FS-INTEGRATION-DATA-MINIMIZATION`, and `FS-BASELINE-ATTACHMENT-CONTINUITY`.


## 来源与边界

SYS 的具体需求集中于角色/权限、身份登录、系统管理、审计、提醒、邮件和模板相关原文；通用平台 API 形状不是客户原文。

- C311 节点族和 11 链归属：C311-REF-当前节点方案中文说明.md。
- CivicWorks/外部客户系统配套合同：`civicworks-consumer-system.implementer-input.md`；涉及本链的外部协议以配套合同控制，CRM 行为以公共规格控制。
- 2021 311 RFP 原件：`2021 311 CRM Software RFP.pdf`；它是客户背景/原始 RFP 来源，未将其改写为实现要求。
- 本文中的“继承”“作者侧”“评测方式”等说明来自现有 source-clause 追踪，仅用于区分需求来源，不新增客户要求。
