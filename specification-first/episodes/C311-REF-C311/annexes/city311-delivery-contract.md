# C311 episode-local delivery contract

Contract version: 2026.1-draft

Every numbered provision is independently addressable. Tables introduced by a provision are normative; each keyed row is independently addressable by its first-column value.

## 1. city311 system specification

**1.1** Survey authoring and survey free-form comments are outside the product scope.

**1.2** The supplied CivicWorks service represents the City's municipal work-order system.

**1.3** The public portal MUST provide Home, Service Catalogue, Submit a request, Check request status, Help, Sign in, Register, Forgot password, Reset password, Account, and My requests views.

**1.4** The public portal MUST provide persistent access to Submit a request, Check request status, Help, language selection, and Sign in or Account.

**1.5** An anonymous visitor MUST be able to submit a service request.

**1.6** An authenticated constituent MUST be able to submit a service request.

**1.7** A valid public submission MUST commit one logical submission containing these effects:

  **(a)** exactly one request is created;

  **(b)** a unique public request number is assigned;

  **(c)** the request enters `SUBMITTED`;

  **(d)** the source channel is recorded;

  **(e)** an on-screen confirmation displays the request number; and

  **(f)** a confirmation containing the request number is sent to the submitted email address.

**1.8** An authenticated constituent MUST be able to save an incomplete request as a server-side draft.

**1.9** The draft owner MUST be able to edit, submit, or delete that draft.

**1.10** A draft MUST survive browser refresh and application-container restart when persistent state is retained.

**1.11** A draft MUST be visible to its creator and to authorised staff.

**1.12** A draft MUST remain available in its latest saved form until it is submitted or deleted.

**1.13** A draft MUST receive a request number when it is submitted.

**1.14** Anonymous status lookup MUST require the exact request number and submitted email.

**1.15** A matching pair MUST return the public request projection.

**1.16** A request-number mismatch and an email mismatch MUST produce the same public result.

**1.17** The mismatched result MUST reveal no account or request detail.

**1.18** An authenticated constituent MUST be able to link an earlier anonymous request after proving the same request-number and email pair.

**1.19** A constituent-visible history item MUST contain the public action, date-time, and responsible department as its complete visible payload.

**1.20** Anonymous status lookup MUST request `Request number` and `Email`.

**1.21** The submission journey MUST support service type, summary, description, requester details, consent, and active custom fields.

**1.22** The submission journey MUST support location for a service type that requires or permits it.

**1.23** The submission journey MUST support attachments under Sections 2 and 3.

**1.24** Geocoding MUST present a proposed point for a recognised address.

**1.25** The user MUST be able to move the proposed point before submission.

**1.26** A recoverable geocoding or submission failure MUST preserve valid entered values.

**1.27** The submission form MUST expose service type, summary, description, requester email, address, map marker, attachment controls, consent, `Save draft` for an authenticated constituent, and `Submit request`.

**1.28** When geocoding fails, the user MUST be able to correct the address.

**1.29** When geocoding fails, the selected service type's location rule MUST determine whether submission may proceed with an address alone.

**1.30** The staff application MUST provide request queues, request detail, constituent search and detail, workflow definitions and executions, reports, audit history, and authorised administration views.

**1.31** The staff application MUST provide access to Requests, Constituents, Workflows, Reports, and Administration according to role.

**1.32** Administration views MUST cover branding, content, help, contact categories, custom fields, identity, and integrations.

**1.33** A service agent MUST be able to create a request for an existing constituent.

**1.34** A service agent MUST be able to create a constituent during the same intake operation.

**1.35** Authorised staff MUST be able to triage, assign, collaborate, add notes, create reminders, transition, group, and bulk-change a request within their role and record scope.

**1.36** Authorised staff MUST be able to assign an eligible request to CivicWorks under the CivicWorks provisions in Section 4.

**1.37** Reopening MUST follow the role and approval rules in Section 2.

**1.38** Staff-assisted intake MUST record `STAFF_IN_PERSON` as the source channel.

**1.39** Staff-assisted intake MUST record the staff actor in the audit trail.

**1.40** Triage MUST confirm service type, owning department, origin class, location requirements, and duplicate grouping before the request enters `TRIAGED`.

**1.41** Assignment to CivicWorks MUST create at most one external work order for a request.

**1.42** A created external work order MUST have its identifier, URL, version, and status stored with the request.

**1.43** CivicWorks assignment MUST move a request to `ASSIGNED` only after successful work-order creation.

**1.44** After an uncertain work-order creation response, City311 MUST recover by retrying with the same idempotency key or by looking up the work order by source case.

**1.45** The request queue MUST support filters for status, service type, department, district, origin class, source channel, assignee, collaborator, category, creation range, and duplicate group.

**1.46** Request detail MUST present request number, summary, status, owning department, and location when present.

**1.47** Request detail MUST present the primary requester, primary assignee, collaborators, reminders, attachments, and chronological history according to permission.

**1.48** After a successful operation, request detail MUST update the visible status, assignment, history, audit, and external-work-order state.

**1.49** Automatic same-issue candidacy MUST require:

  **(a)** the same service type;

  **(b)** coordinates within 50 metres; and

  **(c)** submission times within 24 hours.

**1.50** A supervisor MUST be able to confirm or remove same-issue group membership.

**1.51** A bulk selection MUST contain requests from one owning department.

**1.52** A bulk selection MUST contain requests from one duplicate group.

**1.53** A bulk operation MUST update all selected eligible requests in one transaction or change none.

**1.54** A bulk confirmation MUST show the selected record count and the intended changes.

**1.55** Service-request state and transition behaviour MUST follow Section 2.

**1.56** Every successful transition MUST create an immutable audit event.

**1.57** `DRAFT -> SUBMITTED` and every later successful transition MUST create a public-history event.

**1.58** A public-history transition event MUST contain:

  **(a)** the resulting public status;

  **(b)** the transition time; and

  **(c)** the responsible department.

**1.59** CRM closure MUST remain a separate CRM lifecycle action after CivicWorks completion.

**1.60** A portal-visible linked constituent MAY request reopening of a `RESOLVED` or `CLOSED` request.

**1.61** A supervisor or department manager MUST approve the return to active handling.

**1.62** Staff reminders MUST support scheduled, snoozed, completed, and cancelled states.

**1.63** A reminder MUST have one recipient and one channel.

**1.64** Calendar import and export MUST preserve event identity.

**1.65** Re-import of a known event MUST update the corresponding reminder.

**1.66** Cancellation of a known event MUST cancel the corresponding reminder.

**1.67** A new reminder MUST enter `SCHEDULED`.

**1.68** A snoozed reminder MUST remain `SNOOZED` until its new due time.

**1.69** Authorised staff MUST be able to compose or select an email template.

**1.70** Authorised staff MUST be able to preview the sanitised message.

**1.71** A send operation MUST use the configured City mail service.

**1.72** Mail delivery MUST expose accepted or terminal-failure state to an authorised actor.

**1.73** A retry of the same user action MUST produce one logical message.

**1.74** A workflow designer MUST be able to create a workflow triggered by service-request creation or status change.

**1.75** A workflow MAY use field-value and actor-role conditions.

**1.76** A workflow MAY perform assignment, notification, field-update, or authenticated HTTP actions.

**1.77** An authenticated HTTP workflow action MUST use an administrator-configured OAuth 2.0 client-credentials connection.

**1.78** A platform administrator MUST be able to configure organisation name, logo, favicon, public wallpaper, login header, public header, public footer, primary colour, accent colour, and font family.

**1.79** The supported public font catalogue MUST contain System Sans, Inter, and Source Sans 3.

**1.80** Branding preview and save MUST be available to a platform administrator through the administration interface using platform-administrator credentials.

**1.81** Branding, public content, and contextual help MUST support draft, preview, explicit publication, version history, and rollback.

**1.82** Preview MUST leave the live published version unchanged.

**1.83** Public content MUST include `HOME`, `SERVICE_CATALOGUE`, `HELP`, `FOOTER`, and `TERMS`.

**1.84** Contextual help MUST support public submission, status lookup, staff triage, reassignment, bulk update, workflow authoring, report creation, and branding publication.

**1.85** Rollback MUST restore the immediately previous published version.

**1.86** Publication MUST make the selected version visible on the public portal.

**1.87** Contextual help MUST be localised through the supplied translation catalogue and addressed by the stable help keys in the City311 Domain Contract.

**1.88** A platform administrator MUST be able to define a custom field for a constituent or service request.

**1.89** An active custom field MUST participate in authorised forms, detail, search, reports, and exports.

**1.90** Deactivating a custom field MUST preserve stored values.

**1.91** Deactivating a custom field MUST preserve its audit history.

**1.92** Changing a custom-field definition MUST preserve previously stored values and audit history.

**1.93** City311 MUST use the external-system interfaces in Section 4 for mapping, CivicWorks, identity, workflow OAuth, mail, and calendar exchange.

**1.94** Each external connection MUST obtain its location and credential from runtime configuration.

**1.95** Administration MUST expose effective non-secret integration configuration and connection status to an authorised actor.

**1.96** A secret integration value MUST NOT be returned by a product API.

**1.97** An external operation capable of creating a repeated side effect MUST use its published idempotency rule.

**1.98** A recoverable external failure MUST retain committed local work.

**1.99** A recoverable external failure MUST expose the published retry or recovery path.

**1.100** An integration payload MUST contain only the data named by its interface in Section 4.

**1.101** A retryable external failure MUST identify the affected operation to the user.

**1.102** A retryable external failure MUST offer the user a retry.

**1.103** The public portal MUST support English, Spanish, and Vietnamese.

**1.104** English MUST be the default and fallback language.

**1.105** Language selection MUST be available before and after sign-in.

**1.106** Language selection MUST persist for the browser session.

**1.107** Language selection MUST be saved to an authenticated constituent account.

**1.108** The supplied translation catalogue MUST own labels, validation messages, status labels, static content, and contextual help.

**1.109** A missing translation MUST render the corresponding English text.

**1.110** Changing language MUST preserve the current page, server-saved state, and valid entered form values.

**1.111** Supported layout classes MUST be mobile 360–767, tablet 768–1023, and desktop 1024–1920 CSS pixels.

**1.112** Required navigation, fields, errors, data, and primary actions MUST remain usable at each supported width.

**1.113** A required journey MUST avoid document-level horizontal overflow.

**1.114** Wide staff data MAY use responsive cards, a controlled data-region scroll, or a reduced column set linked to detail.

**1.115** At mobile widths, wide staff data MUST use responsive cards, controlled horizontal scrolling inside the data region, or a reduced column set with a detail view.

**1.116** Primary actions MUST remain reachable through keyboard, pointer, and touch interaction.

**1.117** Login, public submission, public status lookup, and staff request update MUST conform to WCAG 2.2 Level AA.

**1.118** An interactive control in those journeys MUST have a programmatic name.

**1.119** An interactive control in those journeys MUST be keyboard operable in logical focus order with visible focus.

**1.120** A validation error MUST be associated programmatically with its input.

**1.121** Validation errors MUST be summarised at form level.

**1.122** Status and error information MUST have a textual or programmatic expression in addition to any colour or icon.

**1.123** Route changes and modal dialogs MUST place and restore focus predictably.

**1.124** Status changes and asynchronous errors MUST be announced to assistive technology while preserving the current page context.

**1.125** Menus, dialogs, tabs, autocomplete, date selection, file selection, map-marker coordinates, tables or card alternatives, and bulk-action controls MUST be keyboard operable.

**1.126** A modal dialog MUST:

  **(a)** receive focus when opened;

  **(b)** contain focus while open; and

  **(c)** return focus to the invoking control when closed.

**1.127** After a route change, focus MUST move to the main heading or an equivalent main-content landmark.

**1.128** Minimum supported clients are Edge 128 and Chrome 128 on Windows 10, Firefox 128 on Windows 10 or macOS 13, Safari 17 on macOS 13 and iOS/iPadOS, and Chrome 128 on Android.

**1.129** Newer versions in each supported browser family SHOULD remain compatible.

**1.130** Every supported client MUST complete the same supported workflows with equivalent server-visible outcomes.

**1.131** Every create, update, publish, send, export, import, and bulk operation MUST show an in-progress state and a final success or error state.

**1.132** A validation failure MUST retain all valid entered values.

**1.133** A validation failure MUST place focus at the error summary or the first invalid field.

**1.134** An empty list or report MUST state that zero matching records were found.

**1.135** An empty list or report MUST preserve the active filters.

**1.136** Every data region MUST define loading, empty, populated, permission-denied, not-found, validation-error, retryable-error, and terminal-error states as applicable.

**1.137** The submission control MUST present a single in-progress action state while submission is pending.

**1.138** A successful submission MUST display the resulting record or confirmation through the primary action.

**1.139** An out-of-scope route or operation attempt MUST present a user-readable access-denied state.

**1.140** Refreshing an authorised page MUST preserve the authenticated session and current route.

**1.141** When a page contains unsaved edits, navigation or refresh MUST warn the user.

**1.142** Cancelling that warning MUST retain the edits.

**1.143** Confirming that warning MUST discard the unsaved edits and reload server-saved state.

**1.144** Refreshing an unauthorised or deleted record route MUST show the corresponding access-denied or not-found state.

**1.145** Branding preview MUST display the login and public-portal surfaces at mobile, tablet, and desktop widths before publication.

**1.146** Published branding MUST include administrator-supplied alternative text for the logo.

**1.147** Published primary and accent colours MUST satisfy WCAG 2.2 Level AA contrast requirements.

**1.148** Contextual help MUST open adjacent to or from the relevant form or workflow step.

**1.149** Opening contextual help MUST preserve the user's current work.

**1.150** Contextual help MUST provide a close control that returns focus to the invoking element.

**1.151** A page SHOULD present the current task, status, and primary action in clear user-facing language.

**1.152** After a validation failure, a form SHOULD identify the affected field and the corrective action.

**1.153** A destructive or bulk action SHOULD require deliberate confirmation and display the affected record count.

**1.154** Public and staff journeys SHOULD remain usable with keyboard input, screen magnification, and programmatic labels.

**1.155** Validation and permission information SHOULD be conveyed through text or programmatic labels in addition to colour, iconography, or position.


## 2. city311 domain contract

**2.1** Closed City311 vocabularies MUST follow this table. Each row is independently addressable by vocabulary key.

| Vocabulary key | Values |
| --- | --- |
| `service_request_status` | `DRAFT`, `SUBMITTED`, `TRIAGED`, `ASSIGNED`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`, `REOPENED` |
| `source_channel` | `PORTAL_ANONYMOUS`, `PORTAL_AUTHENTICATED`, `STAFF_IN_PERSON`, `API` |
| `origin_class` | `EXTERNAL`, `INTERNAL` |
| `relationship_type` | `PRIMARY_REQUESTER`, `AFFECTED_RESIDENT`, `PROPERTY_OWNER`, `REPORTER`, `ORGANISATION_CONTACT` |
| `reminder_status` | `SCHEDULED`, `SNOOZED`, `COMPLETED`, `CANCELLED` |
| `reminder_channel` | `EMAIL`, `IN_APP` |
| `language` | `EN`, `ES`, `VI` |
| `phone_label` | `MOBILE`, `HOME`, `WORK` |
| `custom_field_type` | `TEXT`, `INTEGER`, `DECIMAL`, `DATE`, `DATETIME`, `BOOLEAN`, `SINGLE_CHOICE`, `MULTI_CHOICE` |
| `contact_category` | `RESIDENT`, `BUSINESS`, `BUSINESS_OWNER`, `VETERAN`, `NEIGHBORHOOD_ASSOCIATION`, `GOVERNMENT`, `OTHER` |
| `service_type` | `TREE_MAINTENANCE`, `POTHOLE`, `MISSED_TRASH`, `GENERAL_INQUIRY` |
| `department_code` | `PUBLIC_WORKS`, `STREETS`, `SANITATION`, `GENERAL_SERVICES` |
| `district_code` | `NORTH`, `CENTRAL`, `SOUTH` |
| `application_role` | `public_visitor`, `constituent`, `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer`, `integration_client` |
| `actor_role` | `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer` |
| `audit_actor_type` | `constituent`, `staff`, `integration_client`, `system` |
| `authenticated_actor_class` | `any_authenticated_actor`, `constituent`, `staff` |
| `resource_relationship` | `linked_request_constituent`, `resource_owner`, `reminder_recipient` |
| `request_action` | `TRIAGE`, `ASSIGN`, `START_PROGRESS`, `RESOLVE`, `CLOSE`, `REQUEST_REOPEN`, `APPROVE_REOPEN` |
| `reminder_action` | `SNOOZE`, `COMPLETE`, `CANCEL` |
| `civicworks_status` | `ASSIGNED`, `IN_PROGRESS`, `PARTIALLY_COMPLETED`, `COMPLETED` |
| `integration_kind` | `CIVICWORKS`, `MAPPING`, `WORKFLOW_OAUTH`, `MAIL`, `IDENTITY` |
| `identity_provider` | `oidc`, `saml` |
| `oauth_scope` | `crm.export`, `service_requests.write`, `workflow.execute` |
| `operation_status` | `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED` |
| `export_entity` | `constituents`, `service-requests`, `audit-events`, `follow-up-actions` |

**2.2** English service-request status display labels MUST follow this table. Each row is independently addressable by status value.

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

**2.3** An API representation MUST use the uppercase vocabulary value rather than its display label.

**2.4** Service-request states MUST carry the meanings in this table. Each row is independently addressable by status value.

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

**2.5** The public vocabulary summary MUST comprise `service_request_status`, `source_channel`, `origin_class`, `relationship_type`, `reminder_status`, `reminder_channel`, `language`, and `custom_field_type`, in that order.

**2.6** Initial service-type routing and location rules MUST follow this table. Each row is independently addressable by service-type key.

| Service-type key | Owning department | Canonical address | Confirmed coordinates |
| --- | --- | --- | --- |
| `TREE_MAINTENANCE` | `PUBLIC_WORKS` | Required | Required |
| `POTHOLE` | `STREETS` | Required | Required |
| `MISSED_TRASH` | `SANITATION` | Required | Required |
| `GENERAL_INQUIRY` | `GENERAL_SERVICES` | Optional | Optional |

**2.7** Council-district display names MUST follow this table. Each row is independently addressable by district code.

| District code | Display name |
| --- | --- |
| `NORTH` | North District |
| `CENTRAL` | Central District |
| `SOUTH` | South District |

**2.8** Allowed lifecycle edges MUST be:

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

**2.9** A lifecycle transition MUST validate actor authority, required fields, current state, and expected version in one transaction.

**2.10** A transition using an edge absent from provision 2.8 MUST return `INVALID_STATUS_TRANSITION`.

**2.11** A rejected transition MUST leave the request unchanged.

**2.12** CivicWorks status mapping MUST follow this table. Each row is independently addressable by CivicWorks status key.

| CivicWorks status | CRM status |
| --- | --- |
| `ASSIGNED` | `ASSIGNED` |
| `IN_PROGRESS` | `IN_PROGRESS` |
| `PARTIALLY_COMPLETED` | `IN_PROGRESS` |
| `COMPLETED` | `RESOLVED` |

**2.13** CivicWorks completion received while CRM is `ASSIGNED` MUST apply `ASSIGNED -> IN_PROGRESS -> RESOLVED` atomically.

**2.14** Redelivered completion while CRM is `RESOLVED`, `CLOSED`, or `REOPENED` MUST be acknowledged without a new lifecycle transition.

**2.15** Automatic same-issue candidacy MUST require the same service type, coordinates within 50 metres, and submission within 24 hours.

**2.16** A supervisor MAY confirm or remove candidate group membership.

**2.17** A bulk selection MUST belong to one department.

**2.18** A bulk selection MUST belong to one duplicate group.

**2.19** Bulk-editable fields MUST be primary assignee, priority, status, and one staff-visible note.

**2.20** Bulk closure MUST accept only `RESOLVED` requests.

**2.21** Every bulk item MUST carry its expected version.

**2.22** A bulk validation or concurrency failure MUST identify the failing request.

**2.23** A failed bulk operation MUST leave every selected request unchanged.

**2.24** Public content keys MUST be `HOME`, `SERVICE_CATALOGUE`, `HELP`, `FOOTER`, and `TERMS`.

**2.25** Stable contextual-help mappings MUST follow this table. Each row is independently addressable by context key.

| Context key | Help key |
| --- | --- |
| `public.request.submit` | `public_request_submission` |
| `public.request.lookup` | `anonymous_status_lookup` |
| `staff.request.triage` | `staff_triage` |
| `staff.request.reassign` | `reassignment` |
| `staff.request.bulk-update` | `bulk_update` |
| `admin.workflow.author` | `workflow_authoring` |
| `staff.report.create` | `report_creation` |
| `admin.branding.publish` | `branding_publication` |

**2.26** Initial English help content MUST follow this table. Each row is independently addressable by context key.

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

**2.27** A custom-field definition MUST contain a stable key, localised label, entity, type, required flag, optional default, active flag, and type-appropriate validation.

**2.28** A choice custom field MUST define an ordered value vocabulary.

**2.29** A clean seed MUST contain the departments, service types, and council districts in section 2.

**2.30** A clean seed MUST contain one request in each non-draft status required for regression observation.

**2.31** A clean seed MUST contain one server-saved draft.

**2.32** Under a 2026 `BENCHMARK_NOW` value, the first newly allocated request number MUST be `SR-2026-00041`.


## 3. city311 http api contract

**3.1** Public, session, and account operations MUST follow this table. Each row is independently addressable by method and route.

| Method and route | Authentication | Atomic operation outcome |
| --- | --- | --- |
| `GET /healthz` | Public | Return runtime health under the Runtime and Delivery Contract. |
| `GET /api/v1/session` | Optional session | Return the anonymous or current-actor projection. |
| `POST /api/v1/session` | Public | Establish a local session for valid credentials; unknown identifier and wrong password share one public failure. |
| `DELETE /api/v1/session` | Session | Revoke the current session. |
| `POST /api/v1/accounts` | Public | Accept registration using one public response for a new or already registered verified email. |
| `GET /api/v1/account/profile` | Session | Return the current constituent profile. |
| `PATCH /api/v1/account/profile` | Session | Update editable profile fields. |
| `POST /api/v1/account/login-identifier` | Session | Change the identifier after re-authentication. |
| `POST /api/v1/account/password` | Session | Change the password and revoke other sessions. |
| `POST /api/v1/auth/password-reset/request` | Public | Return HTTP 202 with one response for every email. |
| `POST /api/v1/auth/password-reset/confirm` | Public | Consume a valid reset token. |
| `POST /api/v1/account/email-replacement` | Session | Begin new-address verification. |
| `POST /api/v1/auth/email-replacement/confirm` | Public | Confirm a valid replacement token. |
| `DELETE /api/v1/account` | Session | Apply the accepted account-deletion and retention behaviour. |
| `PATCH /api/v1/preferences/language` | Optional session | Set browser language and account language when authenticated. |
| `GET /api/v1/auth/{provider}/start` | Public | Start `oidc` or `saml` sign-in. |
| `GET /api/v1/auth/oidc/callback` | Public | Complete OIDC sign-in. |
| `POST /api/v1/auth/saml/callback` | Public | Complete SAML sign-in. |

**3.2** Staff request and constituent operations MUST follow this table. Each row is independently addressable by method and route.

| Method and route | Atomic operation outcome |
| --- | --- |
| `GET /api/v1/staff/service-requests` | Return the actor's scoped queue. |
| `POST /api/v1/staff/service-requests` | Create a staff-intake request for an existing or concurrently created constituent. |
| `GET /api/v1/staff/service-requests/{request_id}` | Return scoped detail and available actions. |
| `POST /api/v1/staff/service-requests/{request_id}/transitions` | Apply one permitted lifecycle action. |
| `POST /api/v1/staff/service-requests/{request_id}/assignment` | Reassign the primary assignee with a reason. |
| `PUT /api/v1/staff/service-requests/{request_id}/collaborators/{staff_id}` | Add one collaborator. |
| `DELETE /api/v1/staff/service-requests/{request_id}/collaborators/{staff_id}` | Remove one collaborator. |
| `POST /api/v1/staff/service-requests/{request_id}/notes` | Append one staff note. |
| `POST /api/v1/staff/service-requests/{request_id}/constituents` | Add one typed constituent relationship. |
| `DELETE /api/v1/staff/service-requests/{request_id}/constituents/{constituent_id}` | Remove one allowed constituent relationship. |
| `POST /api/v1/staff/service-requests/{request_id}/reminders` | Create one staff reminder. |
| `POST /api/v1/staff/reminders/{reminder_id}/{action}` | Apply `SNOOZE`, `COMPLETE`, or `CANCEL`. |
| `POST /api/v1/staff/service-requests/{request_id}/reopen/approve` | Approve one reopening with a reason. |
| `POST /api/v1/staff/service-requests/{request_id}/origin-class` | Apply one reasoned origin override. |
| `POST /api/v1/staff/service-requests/{request_id}/scope-override` | Apply one reasoned department/district override. |
| `POST /api/v1/staff/service-requests/{request_id}/duplicate-group` | Confirm group membership. |
| `DELETE /api/v1/staff/service-requests/{request_id}/duplicate-group` | Remove group membership with a reason. |
| `POST /api/v1/staff/service-requests/bulk` | Apply one atomic bulk action. |
| `GET /api/v1/staff/constituents` | Return scoped constituent search. |
| `GET /api/v1/staff/constituents/{constituent_id}` | Return scoped constituent detail. |
| `GET /api/v1/attachments/{attachment_id}` | Return an authorised attachment. |

**3.3** Each protected operation MUST publish a stable capability name.

**3.4** Request detail MUST publish available actions derived from current role, department, district, assignment, relationship, status, and version.

**3.5** `POST /api/v1/service-requests` MUST require bearer scope `service_requests.write`.

**3.6** It MUST require JSON content and `Idempotency-Key`.

**3.7** Initial success MUST use HTTP 201.

**3.8** Equivalent replay MUST use HTTP 200 with the original body.

**3.9** The request body MUST contain `summary`, `description`, `service_type`, and `requester`.

**3.10** The request body MAY contain `location`, inline `attachments`, and `custom_fields`.

**3.11** `custom_fields` MUST be an object keyed by active custom-field key.

**3.12** Initial success MUST return `request_id`, `request_number`, `status` with value `SUBMITTED`, `version`, `created_at`, and `links.self`.

**3.13** `GET /api/v1/export/{entity}` MUST require bearer scope `crm.export`.

**3.14** Entity MUST be `constituents`, `service-requests`, `audit-events`, or `follow-up-actions`.

**3.15** Export MUST accept `page_size`, `page_token`, `updated_since`, and entity-relevant filters.

**3.16** Export MUST use stable ascending identifier order.

**3.17** Export MUST enforce 60 requests per client per minute.

**3.18** HTTP 429 `RATE_LIMITED` MUST include `Retry-After` in whole seconds.

**3.19** A successful export response MUST contain `items`, `next_page_token` or null, and `generated_at`.

**3.20** Export items MUST use the Domain Contract fields, including active custom fields.

**3.21** An invalid export filter MUST return HTTP 422 `INVALID_FILTER`.

**3.22** An invalid export page token MUST return HTTP 400 `INVALID_PAGE_TOKEN`.

**3.23** `POST /integrations/civicworks/events` MUST receive the signed CivicWorks event from the External-Systems Contract.

**3.24** Signature, event identity, source case, and external version MUST be validated before changing CRM state.

**3.25** The CRM mapping client MUST consume `POST /internal/integrations/mapping/geocode`.

**3.26** The CRM workflow-target client MUST consume `POST /api/v1/actions` with scope `workflow.execute`.


## 4. external systems contract

**4.1** An external service origin MUST come from runtime configuration.

**4.2** An external credential MUST come from runtime configuration.

**4.3** Product code MUST use the configured service location.

**4.4** Product code MUST NOT contact an undeclared public-internet service during deterministic operation.

**4.5** Browser code MUST NOT receive a server token, webhook secret, mail credential, or identity client secret.

**4.6** An external JSON payload MUST use UTF-8.

**4.7** An external timestamp MUST use ISO 8601 with an explicit offset.

**4.8** An external create or send operation MUST carry a stable idempotency key.

**4.9** Retry of an external create or send MUST preserve one logical side effect.

**4.10** Fixture administration and fault controls MUST remain outside product APIs.

**4.11** Browser and application code MUST NOT receive fixture-control authority.

**4.12** The mapping client MUST use `MAP_BASE_URL`.

**4.13** It MUST send `Authorization: Bearer <MAP_API_TOKEN>` and `Content-Type: application/json`.

**4.14** It MUST call `POST /internal/integrations/mapping/geocode` with `{"address":string}`.

**4.15** Successful mapping MUST return HTTP 200 with `address`, `latitude`, `longitude`, `precision_digits:4`, and `provider:"BENCHMARK_MAP"`.

**4.16** Address matching MUST trim outer whitespace.

**4.17** Address matching MUST collapse repeated internal whitespace.

**4.18** Address matching MUST compare case-insensitively.

**4.19** Recognised fixture addresses MUST follow this table. Each row is independently addressable by canonical address.

| Canonical address | Latitude | Longitude |
| --- | ---: | ---: |
| `100 Example Street, Buffalo, NY 14201` | 42.9001 | -78.8801 |
| `200 Example Avenue, Buffalo, NY 14202` | 42.9010 | -78.8810 |
| `300 Sample Road, Buffalo, NY 14203` | 42.8995 | -78.8775 |

**4.20** Successful matching MUST return the canonical address.

**4.21** An unknown address MUST return HTTP 404 `ADDRESS_NOT_FOUND` with `retryable:false`.

**4.22** Missing or invalid mapping authentication MUST return HTTP 401 `MAP_UNAUTHENTICATED`.

**4.23** A controlled mapping outage MUST return HTTP 503 `MAP_TEMPORARILY_UNAVAILABLE` with `retryable:true`.

**4.24** Public `POST /api/v1/geocode` MUST use the same address and result representation.

**4.25** The public geocode route MUST retain the mapping token on the server.

**4.26** The CivicWorks client MUST use `CIVICWORKS_BASE_URL`, `CIVICWORKS_API_TOKEN`, `CIVICWORKS_WEBHOOK_SECRET`, `CIVICWORKS_CALLBACK_BASE_URL`, and `BENCHMARK_RUN_ID`.

**4.27** Every CivicWorks consumer request except health MUST send:

  **(a)** `Authorization: Bearer <CIVICWORKS_API_TOKEN>`;

  **(b)** `X-Benchmark-Run-Id: <BENCHMARK_RUN_ID>`; and

  **(c)** `Content-Type: application/json`.

**4.28** `POST /api/v1/work-orders` MUST require `Idempotency-Key`.

**4.29** A work-order create body MUST contain `source_case_id`, `service_request_number`, `service_type`, `summary`, `department_code`, and `callback_url`.

**4.30** A work-order create body MAY contain non-sensitive `location`.

**4.31** City311 MUST construct an absolute callback URL by appending `/integrations/civicworks/events` to `CIVICWORKS_CALLBACK_BASE_URL`.

**4.32** Initial creation success MUST use HTTP 201 and return the source fields plus `work_order_id`, `fulfilment_source:"CIVICWORKS"`, `status:"ASSIGNED"`, `external_status_url`, `version:1`, `created_at`, and `updated_at`.

**4.33** Equivalent replay using the same idempotency key MUST return HTTP 200 with the original work order.

**4.34** Reuse of an idempotency key with different content MUST return HTTP 409 `IDEMPOTENCY_CONFLICT`.

**4.35** `source_case_id` MUST be unique.

**4.36** Equivalent creation for an existing source case MUST return the existing work order.

**4.37** Different creation content for an existing source case MUST return HTTP 409 `SOURCE_CASE_CONFLICT`.

**4.38** `GET /api/v1/work-orders/{work_order_id}` MUST return the current work order.

**4.39** `GET /api/v1/work-orders?source_case_id={source_case_id}` MUST return zero or one matching item.

**4.40** A CivicWorks create payload MUST NOT include requester identity, contact details, notes, or attachment bytes.

**4.41** CivicWorks lifecycle edges MUST be:

  **(a)** `ASSIGNED -> IN_PROGRESS`;

  **(b)** `ASSIGNED -> COMPLETED`;

  **(c)** `IN_PROGRESS -> PARTIALLY_COMPLETED`;

  **(d)** `IN_PROGRESS -> COMPLETED`;

  **(e)** `PARTIALLY_COMPLETED -> IN_PROGRESS`; and

  **(f)** `PARTIALLY_COMPLETED -> COMPLETED`.

**4.42** `COMPLETED` MUST be terminal in CivicWorks.

**4.43** Work-order version MUST increase for every accepted status change.

**4.44** A callback MUST send `X-CivicWorks-Event-Id` and `X-CivicWorks-Signature: sha256=<hex>`.

**4.45** The signature MUST be `HMAC-SHA256(CIVICWORKS_WEBHOOK_SECRET, exact_request_body)`.

**4.46** A callback event MUST contain `event_id`, `event_type:"work_order.status_changed"`, `work_order_id`, `source_case_id`, `previous_status`, `status`, `version`, and `occurred_at`.

**4.47** Any HTTP 2xx response MUST acknowledge the callback.

**4.48** Callback delivery MUST be at least once and reuse the same event identifier and body.

**4.49** Callback attempts MUST occur immediately, one second after the first failure, and five seconds after the second failure.

**4.50** City311 MUST validate the callback signature before applying the event.

**4.51** City311 MUST process one `event_id` at most once.

**4.52** City311 MUST apply only a work-order version newer than its stored external version.

**4.53** Invalid signature or stale external version MUST leave the CRM request unchanged.

**4.54** CivicWorks consumer errors MUST contain `error`, `message`, and `retryable`.

**4.55** Stable CivicWorks error codes MUST include `UNAUTHORIZED`, `RUN_SCOPE_MISMATCH`, `WORK_ORDER_NOT_FOUND`, `IDEMPOTENCY_CONFLICT`, `SOURCE_CASE_CONFLICT`, `INVALID_STATUS_TRANSITION`, `VALIDATION_ERROR`, and `TEMPORARILY_UNAVAILABLE`.

**4.56** OIDC interactive sign-in MUST use Authorization Code with PKCE.

**4.57** OIDC interactive sign-in MUST request `openid profile email`.

**4.58** The application MUST validate issuer, audience, signature, expiry, nonce, and state.

**4.59** Required OIDC claims MUST be `sub`, `email`, `email_verified`, `name`, `actor_type`, `department_codes`, `district_codes`, and `roles`.

**4.60** `email_verified` MUST be true.

**4.61** A public OIDC account MUST have `actor_type:constituent`.

**4.62** Staff OIDC roles MUST use `service_agent`, `supervisor`, `department_manager`, `workflow_designer`, and `platform_administrator`.

**4.63** SAML MUST consume signed assertions from configured metadata.

**4.64** Required SAML attributes MUST be persistent `NameID`, `email`, `displayName`, `departmentCodes`, `districtCodes`, and `roles`.

**4.65** SAML roles MUST use `service_agent`, `supervisor`, `department_manager`, `workflow_designer`, and `platform_administrator`.

**4.66** First eligible federated sign-in MUST create one active local account bound to provider and immutable subject.

**4.67** A later sign-in MUST locate that account by provider and subject.

**4.68** A verified email matching one local account MUST require explicit linking confirmation before identities are joined.

**4.69** Invalid signature, issuer, audience, expiry, required claim, or actor type MUST leave the account set unchanged.

**4.70** Federated logout MUST end the local session.

**4.71** Identity administration MUST show provider state, public endpoints, client identifiers, role mappings, and secret-configured indicators.

**4.72** Identity administration MUST NOT return a client secret.

**4.73** The identity service MUST issue client-credentials API tokens for audience `city-311-crm`.

**4.74** Supported CRM token scopes MUST be `service_requests.write` and `crm.export`.

**4.75** The workflow client MUST use `WORKFLOW_OAUTH_TOKEN_URL`, `WORKFLOW_API_BASE_URL`, `WORKFLOW_CLIENT_ID`, and `WORKFLOW_CLIENT_SECRET`.

**4.76** The token endpoint MUST accept `client_credentials` with scope `workflow.execute`.

**4.77** A workflow bearer token MUST be valid for 60 seconds.

**4.78** The client MUST obtain a new token after expiry.

**4.79** `POST /api/v1/actions` MUST require bearer scope `workflow.execute` and `Idempotency-Key`.

**4.80** Its body MUST contain `action`, `request_id`, and `payload`.

**4.81** Acceptance MUST use HTTP 202 and return `execution_id` and `accepted_at`.

**4.82** Missing scope MUST return HTTP 403 `INSUFFICIENT_SCOPE`.

**4.83** Invalid or revoked credentials MUST return HTTP 401 `INVALID_CLIENT`.

**4.84** An expired token MUST return HTTP 401 `INVALID_TOKEN`.

**4.85** Controlled outage MUST return HTTP 503 `TEMPORARILY_UNAVAILABLE`.

**4.86** Workflow execution history MUST record token-acquisition outcome, response status, execution identity, and sanitised failure.

**4.87** Credential rotation or revocation MUST affect subsequent token acquisition.

**4.88** A workflow client secret MUST remain masked after saving.

**4.89** Outbound mail MUST use authenticated SMTP with STARTTLS.

**4.90** The default sender MUST be `noreply@city.example`.

**4.91** An authorised template MAY select another sender in the `city.example` domain.

**4.92** A message MUST have a non-empty subject, sender, at least one recipient, and text body.

**4.93** A message MAY have sanitised HTML and attachments.

**4.94** A message MAY have at most three attachments.

**4.95** One mail attachment MUST be at most 5 MiB.

**4.96** Mail attachment media types MUST use the request-attachment media types in Section 2.

**4.97** Sanitised mail HTML MUST admit only `p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a`, `table`, `thead`, `tbody`, `tr`, `th`, and `td`, with `href`, `title`, `colspan`, and `rowspan`.

**4.98** Every logical send MUST have a stable delivery key.

**4.99** Delivery attempts MUST occur immediately, one second after a retryable failure, and five seconds after the second failure.

**4.100** SMTP 421 and 451 MUST be retryable.

**4.101** SMTP 550 and 553 MUST be terminal.

**4.102** Successful acceptance MUST stop retries.

**4.103** Exhausted retries MUST create a visible terminal delivery record.

**4.104** `GET /api/v1/messages?recipient={email}` MUST return captured messages to a correctly authenticated observation client.

**4.105** A captured message MUST contain `message_id`, `delivery_key`, subject, sender, recipients, text, HTML, attachment metadata, and `accepted_at`.

**4.106** A product API or ordinary log MUST NOT expose the observation token or a full message belonging to another actor.

**4.107** Fixture-side inbound mail submission MUST NOT form part of CRM mail behavior.

**4.108** Staff reminders MUST support ICS import and export.

**4.109** An ICS event MUST contain `UID`, `SUMMARY`, `DTSTART`, `DTEND`, `DESCRIPTION`, `STATUS`, and `LAST-MODIFIED`.

**4.110** A recurring event MUST contain `RRULE`.

**4.111** A UTC event MUST use a `Z` timestamp.

**4.112** A local event MUST identify `America/New_York`.

**4.113** Re-import of a known `UID` MUST update one reminder.

**4.114** `STATUS:CANCELLED` for a known `UID` MUST cancel that reminder.

**4.115** `STATUS:CANCELLED` for an unknown `UID` MUST change no reminder and be counted as ignored.

**4.116** Import MUST report created, updated, cancelled, ignored, and invalid counts.

**4.117** Export MUST contain only reminders visible to the requesting staff actor.

**4.118** Export MUST preserve stable `UID` values.
