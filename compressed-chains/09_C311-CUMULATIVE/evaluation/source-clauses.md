<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-01/source-clauses.md -->
# C311-01 source clauses

Node increment: API contract projection, DTO/vocabulary and deterministic mocks.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 15.1.1 and Table 15.1.1-A | DELTA | Controlled status, source-channel, origin-class, relationship, reminder, language and custom-field vocabularies use exact listed values. |
| 9.2.1-9.2.4, 9.1.1, 9.3.1-9.3.7 | DELTA as public fields are exposed | Public record/profile field rules, request number format, source/origin defaults and relationship/note/reminder contracts. |
| 6.6.3(a)-(b) | DELTA for public API timestamps | API/event/export timestamps use ISO 8601 with an explicit UTC offset; the `Z` suffix is SHOULD, not MUST. |
| 7.10.2 | DELTA across request creation/projection | Every service request carries source channel and origin class; defaults and permitted overrides are governed by Chapter 9. |
| 11.6.1-11.6.6 | DELTA | `POST /api/v1/service-requests` exact auth/header/body/success/replay/error contract. |
| 11.7.1-11.7.4 | DELTA if export projection introduced here | Authorized export entities, pagination/order/shape/errors/rate limit. |
| OpenAPI generation, DTOs, mock implementation | AUTHOR-DERIVED / PREREQUISITE | The spec requires external API outcomes, not an OpenAPI artifact, generator, DTO type names, or mocks. |

No route other than one explicitly named in §§11.6-11.7 is an oracle. Final-ref: `Resident request lifecycle`, `Seed and vocabulary`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-02/source-clauses.md -->
# C311-02 source clauses

Node increment: anonymous/public request creation, request numbers, drafts, lookup and privacy-safe projection.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.6.1-7.6.3, 8.3.2 | DELTA | Anonymous/authenticated portal submission; success creates request number/status/channel and confirmation; later identity can link prior anonymous requests after number+email confirmation. |
| 7.9.2-7.9.4, 12.1.3(a)-(b) | DELTA | Server-saved draft lifecycle; linked request history; anonymous status query uses number+email, reveals public status/history on match and identical generic not-found/empty detail on either mismatch. |
| 9.2.1-9.2.3, 9.2.2, 13.4.2-13.4.3, 15.2.3 | DELTA | Request record shape, unique stable number, defaults and transactional sequence; 2026 next number fixed. |
| 7.10.2 | DELTA | Every successful request has the correct source channel and EXTERNAL/INTERNAL origin class, including Chapter 9 default/override rules. |
| 11.6.1-11.6.6 | DELTA API | Public API submit and idempotency/error outcomes. |
| 12.1.1-12.1.2 | DELTA UI | Named public views/form controls. |
| API DTO/privacy projection internals | AUTHOR-DERIVED | Only public match/mismatch outcome is scored; no internal projection format beyond source response contract. |

Final-ref: `Resident request lifecycle`, `Resident request lifecycle`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-03/source-clauses.md -->
# C311-03 source clauses

Node increment: staged attachment receipts, atomic submit, object-store cleanup and authorized download.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.7.1, 9.4.1-9.4.4 | DELTA | Public/staff/API submit supports max five attachments, ≤10 MiB each, allowed MIME set, filename length after path stripping; validate before request creation; failed validation leaves count unchanged; downloads follow request-view permission. |
| 11.6.2, 11.6.5(c), 14.1.1 upload row | DELTA API/acceptance | API attachment uses filename/media_type/content_base64; invalid validation precedes request creation, successful authorized download. |
| 13.3.1-13.3.2 | INHERITED once attachment feature exists | Uploaded bytes and metadata persist through app-only restart with volumes retained. |
| Staged receipt protocol, expiry, cleanup policy | AUTHOR-DERIVED / SOURCE GAP | Source specifies no receipt endpoint, receipt lifetime, orphan cleanup timing, object-key scheme or garbage-collection rule. |

Final-ref: `Resident request lifecycle`, `Runtime and preservation`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-04/source-clauses.md -->
# C311-04 source clauses

Node increment: local/federated account lifecycle, account linking, sessions and language preference.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.5.1-7.5.4, 11.3.2-11.3.9 | DELTA | Staff OIDC/SAML and constituent OIDC sign-in; validate claims, provision/map account, require explicit matching-email link confirmation, preserve account set on invalid identity, enforce session expiry/logout and API client scopes. |
| 7.6.3, 9.1.1-9.1.2 | DELTA | Verified email/account association and profile/login identifier constraints; email replacement requires new-address verification. |
| 6.7.2(b)-(c), 8.4.1 | DELTA | Language persists in browser session and authenticated constituent account; language change preserves current page/server state/valid input. |
| 10.5.1-10.5.6 | DELTA if password/account lifecycle delivered here | Password change/forgot/reset, public-response uniformity, one-time/15-minute token, policy/session revocation/security mail and identifier collision behavior. |
| 7.11.1-7.11.3 | DELTA | Constituent can change login identifier after re-authentication; password change/forgot/reset are separate Chapter 10 flows; constituent can maintain Chapter 9 profile fields and multiplicity. |
| Generic SCIM surfaces | NO DIRECT SOURCE CLAUSE | No SCIM capability is specified by City311 spec. |

Final-ref: `Authentication and role scope`, `Browser compatibility`, `Authentication and role scope`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-05/source-clauses.md -->
# C311-05 source clauses

Node increment: staff queues/details, assignment, collaborators, notes, transitions, reopening, duplicates and bulk operations.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 4.1.1/Table 4.1.1-A, 4.2.1-4.2.6, 4.3.1-4.3.3 | DELTA | Role/scope actions, single primary assignee/multiple collaborators, reassignment permissions/notifications/audit, cross-scope omission and denial. |
| 7.8.2-7.8.4, 7.9.1, 7.9.5, 9.3.5-9.3.7 | DELTA | Assignment, append-only constituent notes, reminder lifecycle/history, duplicate identification/group operations. |
| 10.1.1-10.1.5, Table 10.1.1-A, 10.2.6, 10.3.1-10.3.5 | DELTA | Service requests use the exact specified state vocabulary and permitted transitions; updates are atomic/audited, reopening approval applies, reassignment preserves state, and duplicate/bulk outcomes follow source. `C31105-STATE-01` checks every permitted edge. |
| 12.2.1-12.2.3, 12.2.2 | DELTA UI | Queue/detail surfaces, exact filters, actions based on role/scope, updated visible status/assignment/history/audit/external order. |
| 8.2.1-8.2.4 | INHERITED/DELTA UX | Operation progress/final state, valid-input retention, retry behavior, empty filter state. |

Final-ref: `Staff request lifecycle`, `Staff request lifecycle`, `Customer-system integrations`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-06/source-clauses.md -->
# C311-06 source clauses

Node increment: department/district/customer scope, constituents, origin classes and scope-override audit.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 4.1.1/Table 4.1.1-A, 4.2.1-4.2.4, 4.3.1-4.3.3 | DELTA | Staff role and membership determine record access; submitted request has owning department/optional district; cross-scope omitted and direct access denied; admin override requires reason and audit. |
| 3.3.6 | INHERITED | New feature preserves baseline department/district boundaries. |
| 7.8.1, 9.1.1-9.1.3, 9.2.1-9.2.4, 9.3.1-9.3.4 | DELTA | Constituent/profile and relationship fields, historical address/phone snapshots, origin class defaults/override audit, relationships/view grants/notifications. |
| 9.7.1-9.7.3 | DELTA | Events are immutable, actor/time/source/changed values captured; access/export is role-scoped. |
| Internal permission data model | PREREQUISITE | Do not score table/schema/layout; assert public list/detail/API outcome. |

Final-ref: `Authentication and role scope`, `Staff request lifecycle`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-07/source-clauses.md -->
# C311-07 source clauses

Node increment: mapping, CivicWorks, mail, calendar and integration-configuration boundaries.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.4.1-7.4.4, 11.5.1-11.5.8, 11.2.1-11.2.4, 15.3.1-15.3.2 and Table 15.3.1-A | DELTA | ICS exchange and fixed UID/time behavior; outbound mail fixture authentication/capture/sanitization/retry; geocode fixed coordinates, canonical addresses, normalization, and errors from the normative fixture table. |
| 7.3.5, 11.4.1-11.4.5 | DELTA | Workflow HTTP uses configured OAuth 2.0 client credentials; public target response/errors; admin can revoke/replace and saved secret is masked. |
| 11.1.1-11.1.3, 10.2.1-10.2.5 | SOURCE GAP for external CivicWorks protocol details | CRM behavior is required, but 11.1.1 names an authoritative companion contract not included in the two source docs here. Do not invent endpoint/signature/body/retry values; verify only non-conflicting CRM outcomes and defer protocol-specific oracle. |
| 13.2.1-13.2.3, 6.5.4 | DELTA | Runtime config applies fixture hosts/tokens/secrets; missing/malformed required inputs fail readiness diagnostically; secrets remain server-side. |
| Generic integration settings UI fields beyond named connections | NO DIRECT SOURCE CLAUSE | UI details only scored where clause states them. |

Final-ref: `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-08/source-clauses.md -->
# C311-08 source clauses

Node increment: CivicWorks callbacks, signature verification, idempotency, recovery and credential rotation.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 10.2.2-10.2.5 | DELTA | At most one CivicWorks order; store its public ID/URL/version/status; request becomes ASSIGNED only after successful creation; event mapping; signed-event idempotency and monotonic versions; invalid signature preserves request state; uncertain create recovers with same key or source-case lookup. |
| 10.2.3-10.2.4 | DELTA | CivicWorks ASSIGNED -> CRM ASSIGNED; IN_PROGRESS/PARTIALLY_COMPLETED -> IN_PROGRESS; COMPLETED -> RESOLVED; invalid signature leaves current state. |
| 11.1.1-11.1.3 | SOURCE GAP | Authoritative companion contract for service discovery/auth/work order/create/idempotency/lookup/signed events/retries/errors is not among audited docs. Runtime variable names are specified; protocol details are not. |
| Credential rotation UI beyond runtime vars | NO DIRECT SOURCE CLAUSE | Spec defines runtime inputs, but no CivicWorks credential rotation UI behavior. |

Final-ref: `Customer-system integrations` is pending companion contract; only non-conflicting CRM outcomes may be asserted meanwhile.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-09/source-clauses.md -->
# C311-09 source clauses

Node increment: branding, content, categories, custom fields, contextual help and versioned publication/rollback.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.1.1-7.1.6, 12.4.1-12.4.2 | DELTA | Admin branding settings/font set; preview vs publication; versions/rollback; named content objects support draft/preview/publish/history/rollback and published visibility. |
| 7.8.5, 9.1.1, 9.6.1 | DELTA | Contact has exactly one active primary category; admin adds/renames; in-use category remains active until contacts reassigned; initial vocabulary fixed. |
| 7.12.2, 9.6.2-9.6.5 | DELTA | Admin defines custom fields with stable key/label/entity/type/required/default/active/type validation/choice list; active fields appear in forms/search/details/reports/CSV/API; changes/deactivation retain old values/audit. |
| 7.13.1-7.13.2, 12.4.3, 15.4.1 / Table 15.4.1-A | DELTA | Eight stable contextual-help keys/surfaces/initial English text; admin manages/version/localizes; contextual open preserves work and close returns focus. |
| 15.1.1 | INHERITED | Custom-field type vocabulary fixed. |

Final-ref: `Configuration and administration`, `Configuration and administration`, `Configuration and administration`, `Browser compatibility`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-10/source-clauses.md -->
# C311-10 source clauses

Node increment: City311 reports, staff exports, audit exports, mail delivery and reminders.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.10.1, 9.7.1-9.7.3 | DELTA | Required audit events/fields, immutable app/API log, role-scoped view/export. |
| 7.10.3, 10.6.1-10.6.3, 11.5.1-11.5.8 | DELTA | Rich HTML email template preview/send, fixture delivery capture, sanitization, retry codes/timing/idempotency and visible terminal failure. |
| 7.8.4, 9.3.6-9.3.7, 10.4.1-10.4.3 | DELTA | Staff reminders, lifecycle, immutable follow-up record, exactly-once due effects. |
| 7.10.4, 7.12.1, 9.8.1-9.8.6, 11.7.1-11.7.4 | DELTA | Scoped email/report/audit/data exports, exact CSV/API contracts. |
| Report/mail/audit internal implementation | PREREQUISITE | Only specified visible/exported data and fixture side effects are scored. |

Final-ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Customer-system integrations`, `Staff request lifecycle`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-11/source-clauses.md -->
# C311-11 source clauses

Node increment: final City311 browser delivery across resident, staff and admin journeys.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 2.1.1-2.1.3 | DELTA at final composed outcome; detailed behavior owned by feature nodes | Constituent submits/tracks public requests; staff triages/assigns/collaborates/fulfils/reports/audits; product exchanges CivicWorks work orders and delivers fixture-backed communications. Completeness check only, not duplicate score. |
| 6.2.1-6.2.5, 6.3.1-6.3.2, 6.4.1-6.4.4, 8.4.2-8.4.3 | DELTA as full browser realization; API/domain rules inherited | Viewport ranges/behavior, equivalent supported clients, four WCAG journeys, responsive staff views and supported input methods. |
| 6.6.2(a)-(b) | DELTA for final browser-visible date/time presentation | User-visible instants use exact `MM/DD/YYYY h:mm a ET` form; the wall time is converted using the EST/EDT offset applicable to the instant. The source does not require spelling out `EST` or `EDT` in the displayed label. |
| 6.6.3(a)-(b) | INHERITED public API/event/export timestamp contract | Machine timestamps use ISO 8601 with explicit UTC offset; `Z` suffix is SHOULD. |
| 7.6-7.9, 8.1-8.4, 12.1-12.5 | UI DELTA; domain contract inherited from C311-02..10 | Complete submit/status/account/staff/report/admin journeys; visible states, exact labels, focus, contextual help, role-driven actions. |
| 14.1.1/Table 14.1.1-A, 14.2.2-14.2.4 | INHERITED/final composition | Every public operation exposes corresponding outcome; cross-role results and domain state/side effects are observable. |
| 6.3.3, 5.1-5.3 | SHOULD | New browser versions, general UX principles are recommendations and not hard MUST score. |
| Separate mobile application, arbitrary design/animation/route architecture | NO DIRECT SOURCE CLAUSE | Source explicitly requires responsive web, not native apps or a particular frontend stack. |

Final-ref: complete deduplicated union `Browser compatibility`, `Full final-reference union`, `Full final-reference union`.

