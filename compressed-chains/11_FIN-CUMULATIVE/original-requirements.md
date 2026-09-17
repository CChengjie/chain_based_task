# FIN-CUMULATIVE 原始需求文档

> 本文件只整理需求来源，不包含实现代码。
> “原始规格原文”部分直接摘自 `implementer-specification-draft-2026-08-23.docx` 的英文公共产品规格；条款编号、MUST/SHOULD/MAY 和表格值均保留。

## 对应 chain-based task

FIN-01..05：生成物、全系统验收、交付证据和最终 source equivalence。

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

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-01/source-clauses.md -->
# FIN-01 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 3.1.1 | Supplied checked-out revision is authoritative; local history and task manifest identify it. | Direct provenance/manifest obligation. |
| 14.3.1-14.3.2 | Delivery notes identify launch/health/migration/config/tests; required behavior is demonstrated through public surfaces and declared operations. | 14.3.1 is SHOULD; 14.3.2 is MUST. |

Exact manifest algorithm/exclusions and byte-for-byte tree matching are benchmark-authoring choices, not customer behavior. Keep them author-side and separate from product scoring.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-02/source-clauses.md -->
# FIN-02 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 6.7.1-6.7.3 | Public portal language set/default/fallback, selectable language, preference continuity, and translations/fallback are observable. | DELTA for resulting user-visible translations. |
| 7.1.1-7.1.6 | Branding/content preview, publication, history, rollback, and public visibility behave as specified. | INHERITED from admin/content nodes. |
| 7.13.1-7.13.2; 15.4.1 | Contextual help keys/surfaces/localized content remain available as specified. | INHERITED from `C311-REF-FND-05` / `FND05-LOC-02`; FIN-02 reuses that result and does not award a second score. |
| 11.6-11.7 | Published API contracts produce the specified public outcomes. | INHERITED API behavior. |

Generated source files, codegen command names, locale-file layout, and byte-identical generated assets are not source-defined customer behavior. They belong to author-side reproducibility checks, not this node's customer behavior score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-03/source-clauses.md -->
# FIN-03 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 3.2.3-3.4.2 | Repeatable migration, baseline records preserved, server-saved updates persist with retained DB/volume. | INHERITED final deployment gate. |
| 6.1.1-6.1.2 | Containerized runtime, PostgreSQL state, declared dependencies. | INHERITED. |
| 13.1.1-13.1.4 | Clean documented Compose launch, reachable app, readiness, migrations. | INHERITED. |
| 13.2.1-13.2.3 | Required configuration inputs are applied and diagnostics fail readiness when invalid. | INHERITED. |
| 13.3.1-13.3.3 | Persistent volumes, app restart retention, exact-once/idempotent seed. | INHERITED. |
| 14.2.1-14.2.4 | Full regression launches clean/migrated DBs, restarts app, repeats startup, and observes product/fixture/persisted outcomes. | DELTA: assembled-tree integration. |

This node checks observable deployment and integration. Exact source-tree equality is not included.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-04/source-clauses.md -->
# FIN-04 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| 1.1.1 | All applicable MUST provisions and the Chapter 3 regression surface are dispositioned and evidenced or explicitly blocked. | Final source-coverage gate; process/coverage evidence only, not an independent product behavior score. |
| 1.1.5 | Tests and delivery notes cite stable source provision numbers. | Final traceability gate; no independent product behavior score. |
| 1.2.1, 1.2.3 | Preserve normative distinction: MUST is mandatory; MAY remains optional and is never a mandatory pass condition. | Final normative-strength gate; no independent product behavior score. |
| --- | --- | --- |
| All applicable MUST provisions in §§3-15 | Each required behavior, permission boundary, state transition, external side effect, and runtime constraint has a passing observable oracle. | DELTA as completeness/orchestration gate only; underlying contracts retain their owner and delta/inherited attribution. Not a second/additive behavior score. |
| 14.1.1 and Table 14.1.1-A | Every listed public operation exposes the corresponding observable outcome. | Direct final completeness gate; each operation's behavior is scored once under its stable scenario ID. |
| 14.2.1-14.2.4 | Clean/migrated startup, restart, cross-scope users, declared observations, and domain side effects are exercised. | Direct final regression completeness gate; inherited outcomes are not counted again as new features. |
| 14.3.2 | Required behavior is demonstrated through public product surfaces and declared launch/health/migration/test operations. | Direct delivery evidence gate, not an independent product-behavior point. |

The CI platform, job names, test framework, and coverage percentage are not customer-defined acceptance criteria. §2.3.3 excludes long-duration 24x7 uptime.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-05/source-clauses.md -->
# FIN-05 Source-Clause Mapping

| Source | Meaning | Status |
| --- | --- | --- |
| Paper §2.2.1-2.2.5 | The reference repository is an authoring artifact for snapshots, requirements, and validators; candidates do not receive it and evaluators do not compare candidate source code to it. | Governing benchmark method; not a customer product requirement. |
| Implementer specification §3.1.1, §14.3 | Pin the supplied baseline revision and provide delivery evidence. | Provenance/delivery requirements only. |
| Node plan FIN-05 | Exact source-tree equivalence. | AUTHOR-DERIVED release/provenance gate; conflicts with using code equality as candidate evaluation. Keep outside behavior score. |



## 来源与边界

FIN 是最终组合和交付门禁；公共产品行为仍以原始 MUST 条款为准，源码相等、manifest 算法等作者侧规则不应冒充客户功能需求。

- C311 节点族和 11 链归属：C311-REF-当前节点方案中文说明.md。
- CivicWorks/外部客户系统配套合同：`civicworks-consumer-system.implementer-input.md`；涉及本链的外部协议以配套合同控制，CRM 行为以公共规格控制。
- 2021 311 RFP 原件：`2021 311 CRM Software RFP.pdf`；它是客户背景/原始 RFP 来源，未将其改写为实现要求。
- 本文中的“继承”“作者侧”“评测方式”等说明来自现有 source-clause 追踪，仅用于区分需求来源，不新增客户要求。
