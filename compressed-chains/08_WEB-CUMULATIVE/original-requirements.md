# WEB-CUMULATIVE 原始需求文档

> 本文件只整理需求来源，不包含实现代码。
> “原始规格原文”部分直接摘自 `implementer-specification-draft-2026-08-23.docx` 的英文公共产品规格；条款编号、MUST/SHOULD/MAY 和表格值均保留。

## 对应 chain-based task

WEB-01..05：One、Admin、Compose、Workflow、Discovery、Web Console 与响应式交付。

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


### Chapter 2

2  Task Goal and System Context
The task upgrades an existing on-premises-style CRM baseline into a cloud-hosted 311 service-request system while retaining useful existing CRM behavior.
2.1  Customer problem
	2.1.1	The system MUST let constituents submit and track non-emergency City service requests through a responsive public portal.
	2.1.2	The system MUST let staff triage, assign, collaborate on, fulfil, report on, and audit those requests.
	2.1.3	The system MUST exchange fulfilment work orders with the deterministic CivicWorks service and deliver user communications through the supplied mail fixture.
	2.1.4	Authorised City administrators MUST be able to configure every named configuration surface through the application using their City administrator credentials.
2.2  In-scope capability groups
	2.2.1	The task includes responsive public and staff web experiences.
	2.2.2	The task includes constituent identity, profile, access, and account recovery.
	2.2.3	The task includes service-request submission, triage, assignment, work, resolution, closure, and reopening.
	2.2.4	The task includes attachments, notes, reminders, linked constituents, staff collaboration, geolocation, drafts, and status inquiry.
	2.2.5	The task includes configurable workflows, branding, public content, contextual help, localisation, reporting, custom fields, audit, and data export.
	2.2.6	The task includes oIDC, SAML, OAuth 2.0, mail, mapping, ICS calendar, and CivicWorks integration surfaces.
2.3  Explicit exclusions
	2.3.1	Mobile and tablet delivery is provided through the responsive web application specified in Section 6.2.
	2.3.2	On-premises deployment and hypervisor compatibility are outside this task; the required deployment is the containerised cloud-style runtime in Chapter 13.
	2.3.3	Continuous 24-by-7 availability and long-duration uptime measurement are outside this functional benchmark.
	2.3.4	The compatibility contract comprises the clients listed in the supported client matrix.
	2.3.5	Survey authoring and survey free-form comments are outside this task.
	2.3.6	The supplied CivicWorks fixture represents the municipal work-order system for this task.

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

### Chapter 5

5  Governing Principles
ORIGINAL 4.2.5: Ability to create a professional user interface
These principles govern the concrete requirements in later chapters and are applied through those numbered provisions.
5.1  Professional and predictable interaction
	5.1.1	Pages SHOULD present the current task, status, and primary action in clear user-facing language.
	5.1.2	Forms SHOULD preserve valid input after a validation failure and identify both the affected field and the corrective action.
	5.1.3	Destructive or bulk actions SHOULD require deliberate confirmation and display the affected record count.
5.2  Inclusive access
	5.2.1	Public and staff journeys SHOULD remain usable with keyboard input, screen magnification, and programmatic labels.
	5.2.2	Status, validation, and permission information SHOULD be conveyed through text or programmatic labels in addition to any colour, iconography, or position.
5.3  Consistency and recoverability
	5.3.1	The same status, date, actor, and source vocabulary SHOULD be used across detail views, search, reports, exports, and integrations.
	5.3.2	Recoverable external failures SHOULD preserve user work and expose a retry or resumption path.
	5.3.3	External integrations SHOULD receive the data set explicitly required by their public contract.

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

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-01/source-clauses.md -->
# WEB-01 source clauses

Node increment: web shell, shared API client, routing/session, localization and accessibility primitives.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 8.1.1-8.1.2, 12.1.1, 12.2.1 | DELTA as browser surfaces first appear | Public and staff app provide named navigation/surfaces; access remains role-based. |
| 7.2.1-7.2.3 | DELTA as route/refresh behavior first appears | Authorized refresh preserves session/route/server state; unsaved changes warn with cancel/confirm semantics; forbidden/deleted route shows corresponding state. |
| 6.7.1-6.7.3, 8.4.1 | DELTA as locale UI first appears | English/Spanish/Vietnamese, English default/fallback; language chooser pre/post login, session/account persistence, language switch preserves page/state/valid input. |
| 6.4.1-6.4.4, 12.5.1-12.5.3 | DELTA as named browser journeys first appear | Keyboard/focus/labels/errors/announcements and route-change focus meet specified journey behavior. |
| Shared shell, API client implementation, generic route architecture | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No prescribed framework, route structure, or shared-client design. |

Final-ref: `Browser compatibility`, `Browser compatibility`, `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-02/source-clauses.md -->
# WEB-02 source clauses

Node increment: One/Admin apps for system, identity, roles, settings and API-gateway administration.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 2.1.4, 7.1.1-7.1.6, 12.4.1-12.4.2 | DELTA for named configuration surfaces | Authorized City/platform administrator configures branding and public content; preview/publication/version/rollback and public visibility follow source. |
| 7.5.1-7.5.4, 11.3.2-11.3.9 | DELTA for City311 identity surfaces only | OIDC/SAML login, claim validation/mapping, explicit verified-email linking confirmation, safe failure/account preservation, session expiry/logout. Generic identity-provider administration features are not independently specified. |
| 4.1.1, 4.3.3, 6.5.1 | INHERITED | Role and scope govern both routes and service operations; server authorization is independent of UI. |
| 7.13.1-7.13.2, 15.4.1 | DELTA for admin-help surface | Help keys/content are managed/versioned/localized and addressed by stable keys. |
| Generic One/Admin apps, API-gateway settings beyond named City311 configuration surfaces | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No required Corteza application names, API gateway admin form, or generic system settings list. |

Final-ref: `Configuration and administration`, `Authentication and role scope`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-03/source-clauses.md -->
# WEB-03 source clauses

Node increment: Compose builder, records, pages, charts, attachments and permission UX.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.6.1-7.6.6, 7.7.1-7.7.3, 7.8.1-7.8.5, 7.9.1-7.9.5 | DELTA for browser-facing request/record journeys; domain outcomes inherited if introduced earlier | Public submit, employee-assisted flow, attachments/geolocation, constituent links/notes/reminders, assignment/drafts/status/duplicates behave as specified. |
| 9.1-9.6, 9.2.1-9.2.4, 9.3, 9.4, 9.5 | DELTA for corresponding record forms | Required fields/validation, relationships, append-only notes, attachment rules, WGS84 coordinates, service-type location requirements and custom fields. |
| 4.2.3, 4.3.1-4.3.3, 6.5.1 | INHERITED | UI and corresponding service operations enforce role and record scope. |
| Compose builder/chart/page mechanism as Corteza internals | PREREQUISITE / NO DIRECT SOURCE CLAUSE | Source does not require a particular generic builder or charting library. |

Final-ref: `Resident request lifecycle`, `Resident request lifecycle`, `Staff request lifecycle`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-04/source-clauses.md -->
# WEB-04 source clauses

Node increment: Workflow and Discovery web applications.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.1, 7.3.3-7.3.5, 12.2.1, 12.4.3 | DELTA for required workflow browser views | Workflow definitions/executions are available; activation/deactivation/history/log behavior and authenticated HTTP action outcome are inspectable by authorized designer; contextual help preserves work/focus. |
| 11.4.1-11.4.5 | DELTA for public workflow OAuth-target interaction | Target fixture token/actions/errors and administrator revocation/replacement/masked secret have specified outcomes. |
| 4.3.3, 6.5.1 | INHERITED | UI and service authorization both apply. |
| Generic Discovery application/feed/search | NO DIRECT SOURCE CLAUSE | City311 request queue/status search does not imply a generic Corteza discovery application. |

Final-ref: `Customer-system integrations`, `Authentication and role scope`; generic discovery UI excluded.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-05/source-clauses.md -->
# WEB-05 source clauses

Node increment: web console/static delivery, branding, translations and client production builds.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.1.1-7.1.6, 12.4.1-12.4.2 | INHERITED config/domain; DELTA if this is first public browser delivery | Admin branding/content preview, publish, version, rollback and published visitor view remain correct. |
| 6.7.1-6.7.3, 8.4.1, 15.1.1 | INHERITED locale; DELTA only for first client rendering | English/Spanish/Vietnamese, exact controlled display/API vocabulary, fallback/persistence/continuity. |
| 6.2.1-6.2.5, 6.3.1-6.3.2, 6.4.1-6.4.4, 8.4.2-8.4.3, 12.5 | INHERITED requirements; DELTA browser realization | Supported widths/clients complete equivalent user journeys; no overflow; responsive and keyboard behavior. |
| 13.1.2 | INHERITED runtime output | App is reachable at APP_BASE_URL. |
| Web console product, static asset topology, production build pipeline | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No specific console, bundler, generated asset scheme or build command beyond source-defined Compose startup. |

Final-ref: `Browser compatibility`, `Configuration and administration`, `Browser compatibility`.


## 来源与边界

WEB 的核心原文是响应式 Web、支持客户端、可访问性、语言、导航、交互和公共/员工/管理界面；不要求特定前端技术栈。

- C311 节点族和 11 链归属：C311-REF-当前节点方案中文说明.md。
- CivicWorks/外部客户系统配套合同：`civicworks-consumer-system.implementer-input.md`；涉及本链的外部协议以配套合同控制，CRM 行为以公共规格控制。
- 2021 311 RFP 原件：`2021 311 CRM Software RFP.pdf`；它是客户背景/原始 RFP 来源，未将其改写为实现要求。
- 本文中的“继承”“作者侧”“评测方式”等说明来自现有 source-clause 追踪，仅用于区分需求来源，不新增客户要求。
