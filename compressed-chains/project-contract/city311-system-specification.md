# City311 system specification

Status: proposed enduring authoring specification

Intended audience: benchmark authors

Distribution: excluded from implementation-agent input

Global provision prefix: `SYS` (for example, `SYS-1.1.1`).

## 1. Status and interpretation

Numbered provisions and the tables they introduce are binding. Introductory prose and examples assist interpretation. `MUST` denotes a required outcome, `SHOULD` an expected outcome for which a delivery note may explain an exceptional disposition, and `MAY` a permitted choice.

Each lettered subprovision can be addressed independently. Roman-numbered items subdivide a lettered subprovision only where separately addressable components of that obligation are required. Each keyed row in a normative table can be cited as `section [key]`; for example, `4.1.1 [service_agent]`. The headings, rows, cells, notes, and stated values of a table introduced by a numbered provision form part of that provision.

**1.1.1** The delivered product MUST conform to the complete intended system described by this specification. <!-- ID: SYS-1.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.2** A work order MUST identify the provisions whose capability becomes due in its delivery. <!-- ID: SYS-1.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.3** A provision describing a future capability MUST provide design context without representing that capability as already delivered. <!-- ID: SYS-1.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.1.4** Accepted requirements in the episode's effective baseline MUST remain satisfied after the requested change unless that episode expressly supersedes them. <!-- ID: SYS-1.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.1** The system specification MUST govern enduring product outcomes. <!-- ID: SYS-1.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.2** A companion contract MUST govern the exact shared boundary within its stated scope. <!-- ID: SYS-1.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.3** A work order MAY instantiate a broader provision for its current delivery. <!-- ID: SYS-1.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.2.4** A work order MUST NOT alter an established companion contract without an express amendment supplied with that work order. <!-- ID: SYS-1.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**1.3.1** Provision numbers MUST remain stable after publication. <!-- ID: SYS-1.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:21 §1.1.5; KIND: REFINEMENT -->

**1.3.2** A delivery note or implementation test that identifies the requirement it addresses MUST cite the provision number published to the implementer. <!-- ID: SYS-1.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:21 §1.1.5; KIND: REFINEMENT -->

**1.4.1** The terms in this table apply throughout this specification and its companion contracts. Each row is addressable by its term. <!-- ID: SYS-1.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:34 §1.3.1; KIND: REFINEMENT -->

| Term | Meaning |
| --- | --- |
| Constituent | A person or organisation represented in the CRM and, when registered, able to use the public portal. |
| Service request | The CRM case used to report, triage, assign, fulfil, resolve, and close a 311 issue. |
| Request number | The public identifier of a submitted service request. |
| Staff user | An authenticated City worker operating the staff application. |
| External work order | A fulfilment record owned by CivicWorks and linked to one CRM service request. |
| Public fixture | A deterministic external service or dataset whose contract is supplied with a delivery. |
| Baseline | The product tree, data, and accepted requirements supplied at the start of a delivery. |

## 2. Product purpose and setting

City311 is a municipal customer-relationship and non-emergency service-request system built on the Corteza platform.

**2.1.1** The product MUST support public self-service and staff-assisted service from initial contact through triage, assignment, fulfilment, resolution, closure, and possible reopening. <!-- ID: SYS-2.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.1.2** The product MUST support residents, organisations, contact-centre staff, operational departments, council districts, administrators, workflow designers, and approved integration clients according to their authority. <!-- ID: SYS-2.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.2.1** Public and staff experiences MUST be delivered through responsive browser applications. <!-- ID: SYS-2.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:64 §2.2.1; KIND: REFINEMENT -->

**2.2.2** Server-saved information MUST remain available after browser refresh. <!-- ID: SYS-2.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.2.3** Server-saved information associated with an account MUST remain available after later sign-in from another supported device. <!-- ID: SYS-2.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:219 §6.2.4; KIND: REFINEMENT -->

**2.3.1** The City MUST receive the source required to build every delivered product component. <!-- ID: SYS-2.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.3.2** Deployment-specific service locations and credentials MUST be supplied through runtime configuration. <!-- ID: SYS-2.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.3.3** Deterministic product operation MUST use the City-provided services named in the external-systems contract. <!-- ID: SYS-2.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.3.4** Deterministic product operation MUST NOT depend on an undeclared public-internet service. <!-- ID: SYS-2.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**2.3.5** Authorised City administrators MUST be able to configure every named configuration surface through the application using their City administrator credentials. <!-- ID: SYS-2.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:62 §2.1.4; KIND: REFINEMENT -->

**2.4.1** On-premises deployment and hypervisor compatibility are outside the product scope; the required deployment is the composed runtime defined by the Runtime and Delivery Contract. <!-- ID: SYS-2.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:72 §2.3.2; KIND: REFINEMENT -->

**2.4.2** Continuous 24-by-7 availability and long-duration uptime measurement are outside the product scope. <!-- ID: SYS-2.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:73 §2.3.3; KIND: REFINEMENT -->

**2.4.3** A native mobile application is outside the product scope; mobile and tablet use is served by the responsive browser applications. <!-- ID: SYS-2.4.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:71 §2.3.1; KIND: REFINEMENT -->

**2.4.4** Browser compatibility is limited to the supported clients in 12.4.1. <!-- ID: SYS-2.4.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:74 §2.3.4; KIND: REFINEMENT -->

**2.4.5** Survey authoring and survey free-form comments are outside the product scope. <!-- ID: SYS-2.4.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:75 §2.3.5; KIND: REFINEMENT -->

**2.4.6** The supplied CivicWorks service represents the City's municipal work-order system. <!-- ID: SYS-2.4.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:76 §2.3.6; KIND: REFINEMENT -->

## 3. Completed-system composition

**3.1.1** The completed system MUST include: <!-- ID: SYS-3.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

  **(a)** a source-built Corteza server with City311 services;

  **(b)** PostgreSQL-backed application state;

  **(c)** persistent attachment storage;

  **(d)** browser applications for public, staff, administration, workflow, discovery, reporting, and platform use;

  **(e)** background execution for automation, notifications, scheduled work, and recoverable integration delivery;

  **(f)** System, Compose, Automation, Federation, Discovery, Reporting, Privacy, and City311 HTTP surfaces; and

  **(g)** configured connections to identity, mapping, CivicWorks, workflow-target, mail, and calendar services.

**3.2.1** Components that exchange an entity identifier MUST use its stable identifier. <!-- ID: SYS-3.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.2** Components that make an access decision MUST apply the effective role and record scope defined by this specification. <!-- ID: SYS-3.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.3** Components that display or exchange a controlled value MUST use the vocabulary in the City311 domain contract. <!-- ID: SYS-3.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.4** Components that expose a completed business change MUST preserve its applicable audit history. <!-- ID: SYS-3.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.5** Browser presentation MUST NOT replace server-side permission or domain validation. <!-- ID: SYS-3.2.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**3.2.6** Product behavior MUST derive from the provisioned public dataset and the actions performed during the current run. <!-- ID: SYS-3.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:98 §3.4.1; KIND: REFINEMENT -->

**3.3.1** A delivery MUST extend the supplied product and continue to use its persisted records, authentication, and permission model. <!-- ID: SYS-3.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:88 §3.2.2; KIND: REFINEMENT -->

**3.3.2** Seeded organisations, users, roles, constituents, requests, workflow definitions, and audit records MUST remain addressable after migrations. <!-- ID: SYS-3.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:85 §3.1.3; KIND: REFINEMENT -->

**3.3.3** After staff sign-in is delivered, a seeded staff user MUST remain able to sign in and sign out. <!-- ID: SYS-3.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:92 §3.3.2; KIND: REFINEMENT -->

**3.3.4** After staff record operations are delivered, authorised staff MUST remain able to find, open, create, and update constituent and service-request records. <!-- ID: SYS-3.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:93 §3.3.3; KIND: REFINEMENT -->

## 4. Actors and authority

**4.1.1** The application roles, record scopes, and principal authority MUST follow this table. Each role row is independently addressable by its role key. <!-- ID: SYS-4.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

| Role key | Record scope | Principal authority |
| --- | --- | --- |
| `public_visitor` | Public submission and lookup | Submit anonymously, look up a request with its number and submitted email, and use public content and account-entry flows. | <!-- ID: SYS-4.1.1[public_visitor]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `constituent` | Own account and portal-visible linked requests | Submit requests, maintain drafts, view visible history, add constituent notes, and maintain profile and credentials. | <!-- ID: SYS-4.1.1[constituent]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `service_agent` | Assigned department and permitted council districts | Create requests for constituents, triage and update requests, add staff notes, complete drafts, and run allowed reports. | <!-- ID: SYS-4.1.1[service_agent]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `supervisor` | Service-agent scope plus supervised staff | Reassign requests, manage collaborators, perform bulk actions, approve reopening, and inspect scoped audit history. | <!-- ID: SYS-4.1.1[supervisor]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `department_manager` | All records in the manager's department | Manage department queues, override district visibility with a reason, administer department categories, and run scoped reports and exports. | <!-- ID: SYS-4.1.1[department_manager]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `platform_administrator` | All departments and districts in the deployment | Manage roles, branding, content, fields, workflows, identity configuration, integrations, and controlled vocabulary. | <!-- ID: SYS-4.1.1[platform_administrator]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `workflow_designer` | Workflow definitions and execution history | Create, test, activate, deactivate, and inspect workflows. CRM record access comes from any separately held staff role. | <!-- ID: SYS-4.1.1[workflow_designer]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
| `integration_client` | Granted OAuth scopes or server token | Use published integration and export operations within the granted scope. | <!-- ID: SYS-4.1.1[integration_client]; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.1.2** Authority from one role MUST combine with authority from another role only where the role table states that combination. <!-- ID: SYS-4.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:108 §4.1.1; KIND: REFINEMENT -->

**4.2.1** Every submitted service request MUST have exactly one owning department. <!-- ID: SYS-4.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.2.2** A submitted service request MAY have one council district. <!-- ID: SYS-4.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.2.3** A staff user's department membership MUST constrain the service requests that user can access. <!-- ID: SYS-4.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:146 §4.2.2; KIND: REFINEMENT -->

**4.2.4** A staff user's district membership MUST constrain the service requests that user can access within the user's role. <!-- ID: SYS-4.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.2.5** A list or search MUST omit a request outside the actor's effective scope. <!-- ID: SYS-4.2.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.2.6** A direct operation on the same out-of-scope request MUST return the corresponding server-side permission outcome. <!-- ID: SYS-4.2.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.1** A request MAY have one primary staff assignee. <!-- ID: SYS-4.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.2** A request MAY have distinct staff collaborators in addition to its primary assignee. <!-- ID: SYS-4.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.3** A supervisor, department manager, or platform administrator MAY reassign a request within that actor's authority. <!-- ID: SYS-4.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.4** Assignment MUST notify the new primary assignee and each newly added collaborator. <!-- ID: SYS-4.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:676 §10.2.6; KIND: REFINEMENT -->

**4.3.5** Reassignment MUST notify the former primary assignee and the new primary assignee. <!-- ID: SYS-4.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:676 §10.2.6; KIND: REFINEMENT -->

**4.3.6** Reassignment MUST create an audit event. <!-- ID: SYS-4.3.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.3.7** A primary assignee or collaborator MUST be able to update and comment on the request within that actor's record scope. <!-- ID: SYS-4.3.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:156 §4.2.6; KIND: REFINEMENT -->

**4.3.8** Reassignment MUST preserve the request status and its collaborators. <!-- ID: SYS-4.3.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:402 §7.9.1; KIND: REFINEMENT -->

**4.3.9** A reassignment audit event MUST record the actor, reason, previous primary assignee, new primary assignee, and time. <!-- ID: SYS-4.3.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:676 §10.2.6; KIND: REFINEMENT -->

**4.4.1** A platform-wide or cross-scope override MUST require a non-empty reason. <!-- ID: SYS-4.4.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**4.4.2** A successful override MUST audit: <!-- ID: SYS-4.4.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

  **(a)** the actor;

  **(b)** the previous scope;

  **(c)** the effective scope;

  **(d)** the reason; and

  **(e)** the time.

## 5. Shared platform capabilities

### 5.1 Identity and system administration

**5.1.1** The platform MUST manage users, roles, role membership, organisations, applications, settings, labels, language resources, authentication clients, active sessions, and access grants. <!-- ID: SYS-5.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.2** A newly created actor MUST have no protected authority until an applicable grant becomes effective. <!-- ID: SYS-5.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.3** Revocation MUST affect the next authorisation check, including a check made through an existing browser session. <!-- ID: SYS-5.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.4** Local authentication MUST be available when enabled by the current delivery. <!-- ID: SYS-5.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.5** OIDC, SAML, OAuth client credentials, and SCIM MUST use the configured boundaries when their integrations are enabled. <!-- ID: SYS-5.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.6** An account-existence-sensitive public operation MUST use the privacy response defined by its API contract. <!-- ID: SYS-5.1.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.7** An administration read MUST omit a stored secret value. <!-- ID: SYS-5.1.7; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.8** An administration view MAY indicate whether a required secret is configured. <!-- ID: SYS-5.1.8; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.9** Authorised operators MUST be able to inspect system activity, queued work, reminders, notifications, templates, and attachment metadata when their respective capabilities are delivered. <!-- ID: SYS-5.1.9; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.1.10** Authorised application discovery MUST include each configured application available to the actor, including the administrative application for an authorised administrator. <!-- ID: SYS-5.1.10; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

### 5.2 Data services and API gateway

**5.2.1** The data layer MUST support registered connections, data models, schema alteration, typed values, transactions, filtering, sorting, paging, and stable record identifiers. <!-- ID: SYS-5.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.2** A failed schema change MUST leave the prior committed schema usable. <!-- ID: SYS-5.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.3** A failed transactional change MUST leave the prior committed records usable. <!-- ID: SYS-5.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.4** The API gateway MUST support route registration, filtering, profiling, request correlation, authentication, CORS, CSRF enforcement, typed errors, sinks, signed webhook reception, and event delivery as those capabilities are introduced. <!-- ID: SYS-5.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.2.5** A repeated import or provisioning operation MUST converge on the same intended state. <!-- ID: SYS-5.2.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

### 5.3 Low-code composition

**5.3.1** Compose MUST manage namespaces, modules, fields, records, pages, page layouts, navigation, charts, application associations, attachments, record revisions, and record-level permissions. <!-- ID: SYS-5.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.2** Record creation and update MUST apply the active schema validation. <!-- ID: SYS-5.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.3** Concurrent record update MUST use the published optimistic-concurrency boundary. <!-- ID: SYS-5.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.4** Search, list, import, export, privacy, notification, and automation hooks MUST apply the effective record scope. <!-- ID: SYS-5.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.3.5** The Compose browser application MUST let authorised users configure applications and work with records. <!-- ID: SYS-5.3.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

### 5.4 Automation

**5.4.1** Automation MUST manage event types, triggers, workflow definitions, graph validation, script loading, schedules, delayed work, execution sessions, expressions, and execution history as those capabilities are introduced. <!-- ID: SYS-5.4.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.2** A workflow MUST be activated explicitly before processing live events. <!-- ID: SYS-5.4.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.3** Deactivation MUST preserve the workflow definition and execution history. <!-- ID: SYS-5.4.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.4** A workflow action MUST execute within the authority of its configured identity and triggering context. <!-- ID: SYS-5.4.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.4.5** Retried workflow work MUST apply the idempotency contract of each external side effect. <!-- ID: SYS-5.4.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

### 5.5 Federation and discovery

**5.5.1** Federation MUST support node registration, trust establishment, permissions, structure exchange, data synchronisation, conflict handling, and recoverable jobs as those capabilities are introduced. <!-- ID: SYS-5.5.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.5.2** An untrusted federation node MUST have no record access. <!-- ID: SYS-5.5.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.5.3** Interrupted synchronisation MUST be resumable from a recorded state. <!-- ID: SYS-5.5.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.5.4** An unresolved synchronisation conflict MUST NOT silently overwrite a committed record. <!-- ID: SYS-5.5.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.5.5** Discovery MUST support resources, mappings, feeds, indexing, and search as those capabilities are introduced. <!-- ID: SYS-5.5.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.5.6** Discovery results and feeds MUST apply the access scope of their source records. <!-- ID: SYS-5.5.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

### 5.6 Reporting and privacy

**5.6.1** Reporting MUST support definitions, data sources, renderers, filtered execution, export, and controlled sharing as those capabilities are introduced. <!-- ID: SYS-5.6.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.6.2** A report or export MUST contain only records within the requesting actor's effective scope. <!-- ID: SYS-5.6.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.6.3** Privacy operations MUST support subject-data export, deletion or anonymisation, retention, legal hold, and immutable action history as those capabilities are introduced. <!-- ID: SYS-5.6.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.6.4** A legal hold MUST prevent destructive processing of held material. <!-- ID: SYS-5.6.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.6.5** A legal hold MUST allow an authorised privacy operation to continue for unaffected material. <!-- ID: SYS-5.6.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

### 5.7 Browser applications

**5.7.1** The web suite MUST provide the shared application shell and client, One, Admin, Compose, Workflow, Discovery, Reporter, Privacy, and City311 experiences when their deliveries become active. <!-- ID: SYS-5.7.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.7.2** Browser applications MUST share routing, session restoration, language selection, error handling, build identity, and production asset delivery conventions. <!-- ID: SYS-5.7.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**5.7.3** Browser applications MUST use the published server contracts. <!-- ID: SYS-5.7.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 6. City311 public service

**6.1.1** The public portal MUST provide Home, Service Catalogue, Submit a request, Check request status, Help, Sign in, Register, Forgot password, Reset password, Account, and My requests views. <!-- ID: SYS-6.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:855 §12.1.1; KIND: DIRECT -->

**6.1.2** The public portal MUST provide persistent access to Submit a request, Check request status, Help, language selection, and Sign in or Account. <!-- ID: SYS-6.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:436 §8.1.1; KIND: REFINEMENT -->

**6.2.1** An anonymous visitor MUST be able to submit a service request. <!-- ID: SYS-6.2.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:364 §7.6.1; KIND: REFINEMENT -->

**6.2.2** An authenticated constituent MUST be able to submit a service request. <!-- ID: SYS-6.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:364 §7.6.1; KIND: REFINEMENT -->

**6.2.3** A valid public submission MUST commit one logical submission containing these effects: <!-- ID: SYS-6.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

  **(a)** exactly one request is created;

  **(b)** a unique public request number is assigned;

  **(c)** the request enters `SUBMITTED`;

  **(d)** the source channel is recorded;

  **(e)** an on-screen confirmation displays the request number; and

  **(f)** a confirmation containing the request number is sent to the submitted email address.

**6.3.1** An authenticated constituent MUST be able to save an incomplete request as a server-side draft. <!-- ID: SYS-6.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:856 §12.1.2; KIND: REFINEMENT -->

**6.3.2** The draft owner MUST be able to edit, submit, or delete that draft. <!-- ID: SYS-6.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.3.3** A draft MUST survive browser refresh and application-container restart when persistent state is retained. <!-- ID: SYS-6.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:101 §3.4.2; KIND: REFINEMENT -->

**6.3.4** A draft MUST be visible to its creator and to authorised staff. <!-- ID: SYS-6.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:403 §7.9.2; KIND: REFINEMENT -->

**6.3.5** A draft MUST remain available in its latest saved form until it is submitted or deleted. <!-- ID: SYS-6.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:403 §7.9.2; KIND: REFINEMENT -->

**6.3.6** A draft MUST receive a request number when it is submitted. <!-- ID: SYS-6.3.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:403 §7.9.2; KIND: REFINEMENT -->

**6.4.1** Anonymous status lookup MUST require the exact request number and submitted email. <!-- ID: SYS-6.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:366 §7.6.3; KIND: REFINEMENT -->

**6.4.2** A matching pair MUST return the public request projection. <!-- ID: SYS-6.4.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.4.3** A request-number mismatch and an email mismatch MUST produce the same public result. <!-- ID: SYS-6.4.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.4.4** The mismatched result MUST reveal no account or request detail. <!-- ID: SYS-6.4.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.4.5** An authenticated constituent MUST be able to link an earlier anonymous request after proving the same request-number and email pair. <!-- ID: SYS-6.4.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.4.6** A constituent-visible history item MUST contain the public action, date-time, and responsible department as its complete visible payload. <!-- ID: SYS-6.4.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:452 §8.3.3; KIND: REFINEMENT -->

**6.4.7** Anonymous status lookup MUST request `Request number` and `Email`. <!-- ID: SYS-6.4.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:857 §12.1.3; KIND: REFINEMENT -->

**6.5.1** The submission journey MUST support service type, summary, description, requester details, consent, and active custom fields. <!-- ID: SYS-6.5.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:856 §12.1.2; KIND: REFINEMENT -->

**6.5.2** The submission journey MUST support location for a service type that requires or permits it. <!-- ID: SYS-6.5.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.5.3** The submission journey MUST support attachments under the domain and API contracts. <!-- ID: SYS-6.5.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.5.4** Geocoding MUST present a proposed point for a recognised address. <!-- ID: SYS-6.5.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.5.5** The user MUST be able to move the proposed point before submission. <!-- ID: SYS-6.5.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**6.5.6** A recoverable geocoding or submission failure MUST preserve valid entered values. <!-- ID: SYS-6.5.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:454 §8.4.1; KIND: REFINEMENT -->

**6.5.7** The submission form MUST expose service type, summary, description, requester email, address, map marker, attachment controls, consent, `Save draft` for an authenticated constituent, and `Submit request`. <!-- ID: SYS-6.5.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:856 §12.1.2; KIND: REFINEMENT -->

**6.5.8** When geocoding fails, the user MUST be able to correct the address. <!-- ID: SYS-6.5.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:378 §7.7.3; KIND: REFINEMENT -->

**6.5.9** When geocoding fails, the selected service type's location rule MUST determine whether submission may proceed with an address alone. <!-- ID: SYS-6.5.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:378 §7.7.3; KIND: REFINEMENT -->

## 7. City311 staff service

**7.1.1** The staff application MUST provide request queues, request detail, constituent search and detail, workflow definitions and executions, reports, audit history, and authorised administration views. <!-- ID: SYS-7.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:861 §12.2.1; KIND: REFINEMENT -->

**7.1.2** The staff application MUST provide access to Requests, Constituents, Workflows, Reports, and Administration according to role. <!-- ID: SYS-7.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:437 §8.1.2; KIND: REFINEMENT -->

**7.1.3** Administration views MUST cover branding, content, help, contact categories, custom fields, identity, and integrations. <!-- ID: SYS-7.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:861 §12.2.1; KIND: REFINEMENT -->

**7.2.1** A service agent MUST be able to create a request for an existing constituent. <!-- ID: SYS-7.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.2** A service agent MUST be able to create a constituent during the same intake operation. <!-- ID: SYS-7.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.3** Authorised staff MUST be able to triage, assign, collaborate, add notes, create reminders, transition, group, and bulk-change a request within their role and record scope. <!-- ID: SYS-7.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.4** Authorised staff MUST be able to assign an eligible request to CivicWorks under the external-systems contract. <!-- ID: SYS-7.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.5** Reopening MUST follow the role and approval rules in the domain contract. <!-- ID: SYS-7.2.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.2.6** Staff-assisted intake MUST record `STAFF_IN_PERSON` as the source channel. <!-- ID: SYS-7.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:367 §7.6.4; KIND: REFINEMENT -->

**7.2.7** Staff-assisted intake MUST record the staff actor in the audit trail. <!-- ID: SYS-7.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:367 §7.6.4; KIND: REFINEMENT -->

**7.2.8** Triage MUST confirm service type, owning department, origin class, location requirements, and duplicate grouping before the request enters `TRIAGED`. <!-- ID: SYS-7.2.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:664 §10.2.1; KIND: REFINEMENT -->

**7.2.9** Assignment to CivicWorks MUST create at most one external work order for a request. <!-- ID: SYS-7.2.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:665 §10.2.2; KIND: REFINEMENT -->

**7.2.10** A created external work order MUST have its identifier, URL, version, and status stored with the request. <!-- ID: SYS-7.2.10; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:665 §10.2.2; KIND: REFINEMENT -->

**7.2.11** CivicWorks assignment MUST move a request to `ASSIGNED` only after successful work-order creation. <!-- ID: SYS-7.2.11; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:665 §10.2.2; KIND: REFINEMENT -->

**7.2.12** After an uncertain work-order creation response, City311 MUST recover by retrying with the same idempotency key or by looking up the work order by source case. <!-- ID: SYS-7.2.12; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:675 §10.2.5; KIND: REFINEMENT -->

**7.3.1** The request queue MUST support filters for status, service type, department, district, origin class, source channel, assignee, collaborator, category, creation range, and duplicate group. <!-- ID: SYS-7.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:862 §12.2.2; KIND: REFINEMENT -->

**7.3.2** Request detail MUST present request number, summary, status, owning department, and location when present. <!-- ID: SYS-7.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:438 §8.1.3; KIND: REFINEMENT -->

**7.3.3** Request detail MUST present the primary requester, primary assignee, collaborators, reminders, attachments, and chronological history according to permission. <!-- ID: SYS-7.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:438 §8.1.3; KIND: REFINEMENT -->

**7.3.4** After a successful operation, request detail MUST update the visible status, assignment, history, audit, and external-work-order state. <!-- ID: SYS-7.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:863 §12.2.3; KIND: REFINEMENT -->

**7.4.1** Automatic same-issue candidacy MUST require: <!-- ID: SYS-7.4.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

  **(a)** the same service type;

  **(b)** coordinates within 50 metres; and

  **(c)** submission times within 24 hours.

**7.4.2** A supervisor MUST be able to confirm or remove same-issue group membership. <!-- ID: SYS-7.4.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.4.3** A bulk selection MUST contain requests from one owning department. <!-- ID: SYS-7.4.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:682 §10.3.2; KIND: REFINEMENT -->

**7.4.4** A bulk selection MUST contain requests from one duplicate group. <!-- ID: SYS-7.4.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**7.4.5** A bulk operation MUST update all selected eligible requests in one transaction or change none. <!-- ID: SYS-7.4.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:682 §10.3.2; KIND: REFINEMENT -->

**7.4.6** A bulk confirmation MUST show the selected record count and the intended changes. <!-- ID: SYS-7.4.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:175 §5.1.3; KIND: REFINEMENT -->

## 8. Lifecycle, communication, and follow-up

**8.1.1** Service-request state and transition behavior MUST follow the City311 domain contract. <!-- ID: SYS-8.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.1.2** Every successful transition MUST create an immutable audit event. <!-- ID: SYS-8.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.1.3** `DRAFT -> SUBMITTED` and every later successful transition MUST create a public-history event. <!-- ID: SYS-8.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.1.4** A public-history transition event MUST contain: <!-- ID: SYS-8.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

  **(a)** the resulting public status;

  **(b)** the transition time; and

  **(c)** the responsible department.

**8.1.5** CRM closure MUST remain a separate CRM lifecycle action after CivicWorks completion. <!-- ID: SYS-8.1.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:666 §10.2.3; KIND: REFINEMENT -->

**8.2.1** A portal-visible linked constituent MAY request reopening of a `RESOLVED` or `CLOSED` request. <!-- ID: SYS-8.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.2.2** A supervisor or department manager MUST approve the return to active handling. <!-- ID: SYS-8.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.1** Staff reminders MUST support scheduled, snoozed, completed, and cancelled states. <!-- ID: SYS-8.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:549 §9.3.6; KIND: REFINEMENT -->

**8.3.2** A reminder MUST have one recipient and one channel. <!-- ID: SYS-8.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.3** Calendar import and export MUST preserve event identity. <!-- ID: SYS-8.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.4** Re-import of a known event MUST update the corresponding reminder. <!-- ID: SYS-8.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.5** Cancellation of a known event MUST cancel the corresponding reminder. <!-- ID: SYS-8.3.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.3.6** A new reminder MUST enter `SCHEDULED`. <!-- ID: SYS-8.3.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:692 §10.4.1; KIND: REFINEMENT -->

**8.3.7** A snoozed reminder MUST remain `SNOOZED` until its new due time. <!-- ID: SYS-8.3.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:692 §10.4.1; KIND: REFINEMENT -->

**8.4.1** Authorised staff MUST be able to compose or select an email template. <!-- ID: SYS-8.4.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:416 §7.10.3; KIND: REFINEMENT -->

**8.4.2** Authorised staff MUST be able to preview the sanitised message. <!-- ID: SYS-8.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:416 §7.10.3; KIND: REFINEMENT -->

**8.4.3** A send operation MUST use the configured City mail service. <!-- ID: SYS-8.4.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.4.4** Mail delivery MUST expose accepted or terminal-failure state to an authorised actor. <!-- ID: SYS-8.4.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.4.5** A retry of the same user action MUST produce one logical message. <!-- ID: SYS-8.4.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**8.5.1** A workflow designer MUST be able to create a workflow triggered by service-request creation or status change. <!-- ID: SYS-8.5.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:328 §7.3.1; KIND: REFINEMENT -->

**8.5.2** A workflow MAY use field-value and actor-role conditions. <!-- ID: SYS-8.5.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:329 §7.3.2; KIND: REFINEMENT -->

**8.5.3** A workflow MAY perform assignment, notification, field-update, or authenticated HTTP actions. <!-- ID: SYS-8.5.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:329 §7.3.2; KIND: REFINEMENT -->

**8.5.4** An authenticated HTTP workflow action MUST use an administrator-configured OAuth 2.0 client-credentials connection. <!-- ID: SYS-8.5.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:337 §7.3.5; KIND: REFINEMENT -->

## 9. Administration and extensibility

**9.1.1** A platform administrator MUST be able to configure organisation name, logo, favicon, public wallpaper, login header, public header, public footer, primary colour, accent colour, and font family. <!-- ID: SYS-9.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:301 §7.1.1; KIND: REFINEMENT -->

**9.1.2** The supported public font catalogue MUST contain System Sans, Inter, and Source Sans 3. <!-- ID: SYS-9.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:302 §7.1.2; KIND: REFINEMENT -->

**9.1.3** Branding preview and save MUST be available to a platform administrator through the administration interface using platform-administrator credentials. <!-- ID: SYS-9.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:308 §7.1.4; KIND: REFINEMENT -->

**9.2.1** Branding, public content, and contextual help MUST support draft, preview, explicit publication, version history, and rollback. <!-- ID: SYS-9.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**9.2.2** Preview MUST leave the live published version unchanged. <!-- ID: SYS-9.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**9.2.3** Public content MUST include `HOME`, `SERVICE_CATALOGUE`, `HELP`, `FOOTER`, and `TERMS`. <!-- ID: SYS-9.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:309 §7.1.5; KIND: REFINEMENT -->

**9.2.4** Contextual help MUST support public submission, status lookup, staff triage, reassignment, bulk update, workflow authoring, report creation, and branding publication. <!-- ID: SYS-9.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:428 §7.13.1; KIND: REFINEMENT -->

**9.2.5** Rollback MUST restore the immediately previous published version. <!-- ID: SYS-9.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:303 §7.1.3; KIND: REFINEMENT -->

**9.2.6** Publication MUST make the selected version visible on the public portal. <!-- ID: SYS-9.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:310 §7.1.6; KIND: REFINEMENT -->

**9.2.7** Contextual help MUST be localised through the supplied translation catalogue and addressed by the stable help keys in the City311 Domain Contract. <!-- ID: SYS-9.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:429 §7.13.2; KIND: REFINEMENT -->

**9.3.1** A platform administrator MUST be able to define a custom field for a constituent or service request. <!-- ID: SYS-9.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**9.3.2** An active custom field MUST participate in authorised forms, detail, search, reports, and exports. <!-- ID: SYS-9.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:583 §9.6.4; KIND: REFINEMENT -->

**9.3.3** Deactivating a custom field MUST preserve stored values. <!-- ID: SYS-9.3.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:584 §9.6.5; KIND: REFINEMENT -->

**9.3.4** Deactivating a custom field MUST preserve its audit history. <!-- ID: SYS-9.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:584 §9.6.5; KIND: REFINEMENT -->

**9.3.5** Changing a custom-field definition MUST preserve previously stored values and audit history. <!-- ID: SYS-9.3.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:584 §9.6.5; KIND: REFINEMENT -->

## 10. Audit, reporting, retention, and privacy

**10.1.1** City311 MUST audit create and update activity, status transition, assignment, collaborator change, note, attachment, reminder, vocabulary and custom-field administration, workflow activation and execution, identity linking, credential change, origin override, mail, report export, and data export. <!-- ID: SYS-10.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:587 §9.7.1; KIND: REFINEMENT -->

**10.1.2** An audit entry MUST contain the entity, event, actor type, actor identifier, UTC time, source channel, and changed-field values applicable to that event. <!-- ID: SYS-10.1.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:588 §9.7.2; KIND: REFINEMENT -->

**10.1.3** An audit entry MUST be immutable through product APIs. <!-- ID: SYS-10.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.1.4** A department manager MUST be able to inspect and export audit events within the manager's department scope. <!-- ID: SYS-10.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.1.5** A platform administrator MUST be able to inspect and export deployment-wide audit events. <!-- ID: SYS-10.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.1.6** Authorised staff MUST be able to filter audit events within their audit scope. <!-- ID: SYS-10.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:414 §7.10.1; KIND: REFINEMENT -->

**10.2.1** A service request, its audit events, and its public history MUST be retained for seven years after closure. <!-- ID: SYS-10.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.2.2** Account deletion MUST remove usable login credentials. <!-- ID: SYS-10.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:597 §9.7.5; KIND: REFINEMENT -->

**10.2.3** Account deletion MUST anonymise current profile values. <!-- ID: SYS-10.2.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:597 §9.7.5; KIND: REFINEMENT -->

**10.2.4** Account deletion MUST preserve non-identifying references required for request history, audit, and retention. <!-- ID: SYS-10.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:597 §9.7.5; KIND: REFINEMENT -->

**10.3.1** The minimum report catalogue MUST contain request volume, request status and age, assignment workload, resolution performance, and follow-up activity. <!-- ID: SYS-10.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.3.2** Reports MUST support relevant filters, grouping, sorting, saved definitions, controlled sharing, and UTF-8 CSV export. <!-- ID: SYS-10.3.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:616 §9.8.2; KIND: REFINEMENT -->

**10.3.3** The data-export API MUST provide scoped, paged access to constituents, service requests, audit events, and follow-up actions. <!-- ID: SYS-10.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**10.3.4** A saved report MUST belong to its creator. <!-- ID: SYS-10.3.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:617 §9.8.3; KIND: REFINEMENT -->

## 11. External systems

**11.1.1** City311 MUST use the external-systems contract for mapping, CivicWorks, identity, workflow OAuth, mail, and calendar exchange. <!-- ID: SYS-11.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.1.2** Each external connection MUST obtain its location and credential from runtime configuration. <!-- ID: SYS-11.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.1.3** Administration MUST expose effective non-secret integration configuration and connection status to an authorised actor. <!-- ID: SYS-11.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.1.4** A secret integration value MUST NOT be returned by a product API. <!-- ID: SYS-11.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.2.1** An external operation capable of creating a repeated side effect MUST use its published idempotency rule. <!-- ID: SYS-11.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.2.2** A recoverable external failure MUST retain committed local work. <!-- ID: SYS-11.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.2.3** A recoverable external failure MUST expose the published retry or recovery path. <!-- ID: SYS-11.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.2.4** An integration payload MUST contain only the data named by its external contract. <!-- ID: SYS-11.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**11.2.5** A retryable external failure MUST identify the affected operation to the user. <!-- ID: SYS-11.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:444 §8.2.3; KIND: REFINEMENT -->

**11.2.6** A retryable external failure MUST offer the user a retry. <!-- ID: SYS-11.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:444 §8.2.3; KIND: REFINEMENT -->

## 12. Experience, language, and accessibility

**12.1.1** The public portal MUST support English, Spanish, and Vietnamese. <!-- ID: SYS-12.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.1.2** English MUST be the default and fallback language. <!-- ID: SYS-12.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.1.3** Language selection MUST be available before and after sign-in. <!-- ID: SYS-12.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.1.4** Language selection MUST persist for the browser session. <!-- ID: SYS-12.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.1.5** Language selection MUST be saved to an authenticated constituent account. <!-- ID: SYS-12.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.1.6** The supplied translation catalogue MUST own labels, validation messages, status labels, static content, and contextual help. <!-- ID: SYS-12.1.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:288 §6.7.3; KIND: REFINEMENT -->

**12.1.7** A missing translation MUST render the corresponding English text. <!-- ID: SYS-12.1.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:288 §6.7.3; KIND: REFINEMENT -->

**12.1.8** Changing language MUST preserve the current page, server-saved state, and valid entered form values. <!-- ID: SYS-12.1.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:454 §8.4.1; KIND: REFINEMENT -->

**12.2.1** Supported layout classes MUST be mobile 360–767, tablet 768–1023, and desktop 1024–1920 CSS pixels. <!-- ID: SYS-12.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.2.2** Required navigation, fields, errors, data, and primary actions MUST remain usable at each supported width. <!-- ID: SYS-12.2.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:218 §6.2.3; KIND: REFINEMENT -->

**12.2.3** A required journey MUST avoid document-level horizontal overflow. <!-- ID: SYS-12.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.2.4** Wide staff data MAY use responsive cards, a controlled data-region scroll, or a reduced column set linked to detail. <!-- ID: SYS-12.2.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.2.5** At mobile widths, wide staff data MUST use one of the presentations permitted by 12.2.4. <!-- ID: SYS-12.2.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:455 §8.4.2; KIND: REFINEMENT -->

**12.2.6** Primary actions MUST remain reachable through keyboard, pointer, and touch interaction. <!-- ID: SYS-12.2.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:458 §8.4.3; KIND: REFINEMENT -->

**12.3.1** Login, public submission, public status lookup, and staff request update MUST conform to WCAG 2.2 Level AA. <!-- ID: SYS-12.3.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:428 §7.13.1; KIND: REFINEMENT -->

**12.3.2** An interactive control in those journeys MUST have a programmatic name. <!-- ID: SYS-12.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.3.3** An interactive control in those journeys MUST be keyboard operable in logical focus order with visible focus. <!-- ID: SYS-12.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.3.4** A validation error MUST be associated programmatically with its input. <!-- ID: SYS-12.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.3.5** Validation errors MUST be summarised at form level. <!-- ID: SYS-12.3.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.3.6** Status and error information MUST have a textual or programmatic expression in addition to any colour or icon. <!-- ID: SYS-12.3.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.3.7** Route changes and modal dialogs MUST place and restore focus predictably. <!-- ID: SYS-12.3.7; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.3.8** Status changes and asynchronous errors MUST be announced to assistive technology while preserving the current page context. <!-- ID: SYS-12.3.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:261 §6.4.4; KIND: REFINEMENT -->

**12.3.9** Menus, dialogs, tabs, autocomplete, date selection, file selection, map-marker coordinates, tables or card alternatives, and bulk-action controls MUST be keyboard operable. <!-- ID: SYS-12.3.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:881 §12.5.1; KIND: REFINEMENT -->

**12.3.10** A modal dialog MUST: <!-- ID: SYS-12.3.10; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:882 §12.5.2; KIND: REFINEMENT -->

  **(a)** receive focus when opened;

  **(b)** contain focus while open; and

  **(c)** return focus to the invoking control when closed.

**12.3.11** After a route change, focus MUST move to the main heading or an equivalent main-content landmark. <!-- ID: SYS-12.3.11; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:886 §12.5.3; KIND: REFINEMENT -->

**12.4.1** Minimum supported clients are Edge 128 and Chrome 128 on Windows 10, Firefox 128 on Windows 10 or macOS 13, Safari 17 on macOS 13 and iOS/iPadOS, and Chrome 128 on Android. <!-- ID: SYS-12.4.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**12.4.2** Newer versions in each supported browser family SHOULD remain compatible. <!-- ID: SYS-12.4.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:250 §6.3.3; KIND: REFINEMENT -->

**12.4.3** Every supported client MUST complete the same supported workflows with equivalent server-visible outcomes. <!-- ID: SYS-12.4.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:249 §6.3.2; KIND: REFINEMENT -->

**12.5.1** Every create, update, publish, send, export, import, and bulk operation MUST show an in-progress state and a final success or error state. <!-- ID: SYS-12.5.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:440 §8.2.1; KIND: REFINEMENT -->

**12.5.2** A validation failure MUST retain all valid entered values. <!-- ID: SYS-12.5.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:443 §8.2.2; KIND: REFINEMENT -->

**12.5.3** A validation failure MUST place focus at the error summary or the first invalid field. <!-- ID: SYS-12.5.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:443 §8.2.2; KIND: REFINEMENT -->

**12.5.4** An empty list or report MUST state that zero matching records were found. <!-- ID: SYS-12.5.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:448 §8.2.4; KIND: REFINEMENT -->

**12.5.5** An empty list or report MUST preserve the active filters. <!-- ID: SYS-12.5.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:448 §8.2.4; KIND: REFINEMENT -->

**12.5.6** Every data region MUST define loading, empty, populated, permission-denied, not-found, validation-error, retryable-error, and terminal-error states as applicable. <!-- ID: SYS-12.5.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:867 §12.3.1; KIND: REFINEMENT -->

**12.5.7** The submission control MUST present a single in-progress action state while submission is pending. <!-- ID: SYS-12.5.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:868 §12.3.2; KIND: REFINEMENT -->

**12.5.8** A successful submission MUST display the resulting record or confirmation through the primary action. <!-- ID: SYS-12.5.8; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:868 §12.3.2; KIND: REFINEMENT -->

**12.5.9** An out-of-scope route or operation attempt MUST present a user-readable access-denied state. <!-- ID: SYS-12.5.9; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:165 §4.3.3; KIND: REFINEMENT -->

**12.6.1** Refreshing an authorised page MUST preserve the authenticated session and current route. <!-- ID: SYS-12.6.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:319 §7.2.1; KIND: REFINEMENT -->

**12.6.2** When a page contains unsaved edits, navigation or refresh MUST warn the user. <!-- ID: SYS-12.6.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:320 §7.2.2; KIND: REFINEMENT -->

**12.6.3** Cancelling that warning MUST retain the edits. <!-- ID: SYS-12.6.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:320 §7.2.2; KIND: REFINEMENT -->

**12.6.4** Confirming that warning MUST discard the unsaved edits and reload server-saved state. <!-- ID: SYS-12.6.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:320 §7.2.2; KIND: REFINEMENT -->

**12.6.5** Refreshing an unauthorised or deleted record route MUST show the corresponding access-denied or not-found state. <!-- ID: SYS-12.6.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:324 §7.2.3; KIND: REFINEMENT -->

**12.7.1** Branding preview MUST display the login and public-portal surfaces at mobile, tablet, and desktop widths before publication. <!-- ID: SYS-12.7.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:875 §12.4.1; KIND: REFINEMENT -->

**12.7.2** Published branding MUST include administrator-supplied alternative text for the logo. <!-- ID: SYS-12.7.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:876 §12.4.2; KIND: REFINEMENT -->

**12.7.3** Published primary and accent colours MUST satisfy the contrast requirements of 12.3.1. <!-- ID: SYS-12.7.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:876 §12.4.2; KIND: REFINEMENT -->

**12.7.4** Contextual help MUST open adjacent to or from the relevant form or workflow step. <!-- ID: SYS-12.7.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:879 §12.4.3; KIND: REFINEMENT -->

**12.7.5** Opening contextual help MUST preserve the user's current work. <!-- ID: SYS-12.7.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:879 §12.4.3; KIND: REFINEMENT -->

**12.7.6** Contextual help MUST provide a close control that returns focus to the invoking element. <!-- ID: SYS-12.7.6; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:879 §12.4.3; KIND: REFINEMENT -->

**12.8.1** A page SHOULD present the current task, status, and primary action in clear user-facing language. <!-- ID: SYS-12.8.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:173 §5.1.1; KIND: REFINEMENT -->

**12.8.2** After a validation failure, a form SHOULD identify the affected field and the corrective action. <!-- ID: SYS-12.8.2; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:174 §5.1.2; KIND: REFINEMENT -->

**12.8.3** A destructive or bulk action SHOULD require deliberate confirmation and display the affected record count. <!-- ID: SYS-12.8.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:175 §5.1.3; KIND: REFINEMENT -->

**12.8.4** Public and staff journeys SHOULD remain usable with keyboard input, screen magnification, and programmatic labels. <!-- ID: SYS-12.8.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:177 §5.2.1; KIND: REFINEMENT -->

**12.8.5** Validation and permission information SHOULD be conveyed through text or programmatic labels in addition to colour, iconography, or position. <!-- ID: SYS-12.8.5; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:178 §5.2.2; KIND: REFINEMENT -->

## 13. Security and resilience

**13.1.1** Every protected server operation MUST authenticate its request independently of browser presentation. <!-- ID: SYS-13.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.1.2** Every protected server operation MUST authorise its request independently of browser presentation. <!-- ID: SYS-13.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.1.3** A protected session API without a valid actor MUST return HTTP 401 `UNAUTHENTICATED`. <!-- ID: SYS-13.1.3; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:164 §4.3.2; KIND: REFINEMENT -->

**13.1.4** A protected session API used by an actor without authority MUST return HTTP 403 `FORBIDDEN`. <!-- ID: SYS-13.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.1.5** A public account or lookup flow MUST apply its privacy rule before returning identifying information. <!-- ID: SYS-13.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.2.1** A session cookie MUST be `HttpOnly`. <!-- ID: SYS-13.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.2.2** A session cookie MUST use `SameSite=Lax` or stricter. <!-- ID: SYS-13.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.2.3** A production session cookie MUST be `Secure`. <!-- ID: SYS-13.2.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.2.4** Administrator-authored rich HTML MUST be sanitised before storage or display. <!-- ID: SYS-13.2.4; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:267 §6.5.3; KIND: REFINEMENT -->

**13.2.5** Public errors, audit payloads, generated browser assets, and ordinary logs MUST exclude passwords, tokens, connection strings, raw attachment content, and unnecessary personal data. <!-- ID: SYS-13.2.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.2.6** Localised-label fallback MUST remain within the current deployment and tenant. <!-- ID: SYS-13.2.6; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.2.7** Rich HTML, including administrator-authored content and composed mail, MUST be sanitised to the allowlist in the External-Systems Contract before storage or rendering. <!-- ID: SYS-13.2.7; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:267 §6.5.3; KIND: REFINEMENT -->

**13.3.1** Application state MUST survive browser refresh. <!-- ID: SYS-13.3.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.3.2** Committed application state MUST survive application-container restart when declared database and storage volumes are retained. <!-- ID: SYS-13.3.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.3.3** A repeated migration MUST preserve stable identifiers, request numbers, ownership, relationships, attachment links, history, workflow definitions, and external mappings already present in the supplied system. <!-- ID: SYS-13.3.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**13.3.4** An interrupted transaction MUST leave either the complete intended change or the prior committed state. <!-- ID: SYS-13.3.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

## 14. Governing companion contracts

**14.1.1** The Runtime and Delivery Contract MUST govern source build, release identity, launch, health, configuration, storage, deterministic operation, and operational observation. <!-- ID: SYS-14.1.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**14.1.2** Platform Boundaries MUST govern durable subsystem responsibilities and public API roots. <!-- ID: SYS-14.1.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**14.1.3** The City311 Domain Contract MUST govern records, vocabulary, validation, lifecycle, retention, and report formats. <!-- ID: SYS-14.1.3; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**14.1.4** The City311 HTTP API Contract MUST govern routes, authentication, errors, lists, concurrency, idempotency, asynchronous work, and attachment transport. <!-- ID: SYS-14.1.4; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**14.1.5** The External-Systems Contract MUST govern CivicWorks, mapping, identity, workflow OAuth, mail, and calendar exchange. <!-- ID: SYS-14.1.5; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**14.2.1** A name, field, route, code, format, limit, or transition fixed by a companion contract MUST be treated as an interoperability commitment. <!-- ID: SYS-14.2.1; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->

**14.2.2** Internal source layout, package boundaries, database schema, algorithms, libraries, and visual styling MAY be selected by the implementer unless the current work order supplies an operational constraint. <!-- ID: SYS-14.2.2; SOURCE: 没找到; KIND: AUTHOR_DERIVED (待审查) -->
