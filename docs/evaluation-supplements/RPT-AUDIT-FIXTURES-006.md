# RPT-AUDIT-FIXTURES-006 — Real causal audit fixtures

Unique supplement ID: **RPT-AUDIT-FIXTURES-006**. Source file: `specification-first/episodes/C311-REF-RPT/R/work-order.md`, provisions **3.1–3.7**, **2.5**, **2.10**. This supplement documents fixture construction, exact existing event vocabulary and observation limits. It does not introduce an endpoint that writes evaluator-supplied audit events.

Implementation: `compressed-chains/07_RPT-CUMULATIVE/evaluation/runtime/late_rpt_audit_bindings.py`, exported function `provision_rpt_audit`. The enclosing evaluator supplies an actual authenticated admin session and resolved seed credential. The helper logs into the actual `publicworks.manager` and `sanitation.agent` accounts through `/api/v1/session`. Passwords and sessions remain private binding inputs; public preparation observations retain only response hashes, status, role and path, with `coverage_credit: false`.

| Source | Case / DAG node | Fixture and expected observation |
| --- | --- | --- |
| 3.2 | `late-rpt-audit-shape` / `LATE-LATE-RPT-AUDIT-SHAPE` | Actual profile PATCH creates `account.profile.updated`; entity ID is read from the actual acting account profile's email key. `before_values` and `after_values` must be present and different, alongside nonempty typed identity/channel fields and RFC 3339 time. Explicit fixture vocabulary maps a legal implementation to the unchanged semantic requirements. |
| 3.3, 3.4 | `late-rpt-audit-manager`, `late-rpt-audit-admin` / corresponding `LATE-LATE-RPT-AUDIT-MANAGER`, `LATE-LATE-RPT-AUDIT-ADMIN` | Two actual account mutations produce different event IDs/actors. Manager sees its own event and omits the unrelated sanitation account event; administrator sees both. A real audit report definition shared to `department_manager` supplies a downloadable CSV governed by current scope. Event IDs must agree in list and CSV. |
| 3.5 | `late-rpt-audit-filter-{entity,event,actor,utc_range}` / corresponding `LATE-LATE-RPT-AUDIT-FILTER-*` | Actual namespace creation and distinct account updates produce positive/negative partitions. UTC updates are separated by a real wall-clock second, with at most 1.1 seconds of preparation wait. Filters must include the matching event and exclude the other event. |
| 3.6, 2.10 | `late-rpt-audit-immutable` / `LATE-LATE-RPT-AUDIT-IMMUTABLE` | Read actual event, attempt authenticated PATCH and DELETE with actual CSRF, then reread and compare the whole JSON. Missing CSRF does not substitute for immutability. |
| 3.7 | `late-rpt-audit-family-*` / corresponding `LATE-LATE-RPT-AUDIT-FAMILY-*` | Native probe observes IDs before the operation, invokes an actual public causing operation, then requires a new event ID with the explicitly bound existing event type. Mapping list follows. |

| Audit family case suffix | Real public causing operation | Existing exact event type |
| --- | --- | --- |
| create | POST `/api/compose/namespaces` | `namespace.created` |
| update | PATCH `/api/v1/account/profile` | `account.profile.updated` |
| note | POST real Compose record `/comments` | `comment.created` |
| attachment | POST `/api/v1/system/attachments` with actual admin ownership | `attachment.created` |
| reminder | POST `/api/v1/system/reminders` | `created` |
| category_change | PATCH `/api/v1/admin/contact-categories/OTHER` | `contact_category.updated` |
| custom_field_definition | POST `/api/v1/admin/custom-fields` using a real created module | `custom_field.created` |
| workflow_activation | POST actual workflow `/activate`, matching its actual version | `workflow.updated` |
| identifier_change | POST `/api/v1/account/login-identifier` with current credential | `login_identifier.changed` |
| email_send | POST `/api/v1/staff/mail` with actual idempotency key | `mail.created` |
| report_export | GET actual audit report `/csv` | `report_export` |
| data_export | POST `/api/v1/staff/contact-email-export` | `export.completed` |

The workflow activation case invokes actual activation and observes the existing audit type `workflow.updated`; it does not relabel an unrelated workflow write. The email case proves an accepted outbound-mail queue event, not successful SMTP delivery. The manager partition proves the current self-attributed-vs-foreign audit slice; it does not prove every other person's event in each department because these profile events have no injected department metadata.

The source-channel filter remains explicitly `BLOCKED_BY_FIXTURE`: current HTTP-created observed events all have the actual source channel `api`. A distinct real `cli` event would require an owned CLI import with access to the same deployed product storage; inventing a source channel or injecting an audit row is not valid. Status transition, assignment, collaborator change, workflow execution, identity link, password reset and origin-class override remain separately unbound with causal-fixture reasons. Provision 3.7 is conditional on the corresponding supplied event existing; these conditions must be examined rather than declaring all missing families implemented.

Preparation uses up to 20 pages, 2,000 rows, 60 seconds per full audit snapshot, a 75-second total preparation budget and a 4 MiB response limit. A cycle, truncation or nonterminal last page blocks preparation. Binding `audit.full_pagination: true` requires the native observation layer to honor full terminal-page collection for list, filter and family comparisons; preparation scans alone are not final assertions.

Validation on 2026-10-04: an isolated Go HTTP server registered the actual product features, session/CSRF middleware and persisted state. The helper used real public HTTP; the native Probe executed **20 cases, all PASS** (2.94 seconds), with **14 HTTP preparation observations**. The safe regression result is retained at `compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/repair-regressions/rpt-audit-006/real-public-boundary-check.json`. This is bounded integration regression evidence, not the cumulative evaluator score or PostgreSQL/SMTP assurance.
