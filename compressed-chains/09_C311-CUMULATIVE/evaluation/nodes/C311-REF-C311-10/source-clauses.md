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
