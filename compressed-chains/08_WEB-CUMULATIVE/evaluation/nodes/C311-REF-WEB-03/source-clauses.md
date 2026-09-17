# WEB-03 source clauses

Node increment: Compose builder, records, pages, charts, attachments and permission UX.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.6.1-7.6.6, 7.7.1-7.7.3, 7.8.1-7.8.5, 7.9.1-7.9.5 | DELTA for browser-facing request/record journeys; domain outcomes inherited if introduced earlier | Public submit, employee-assisted flow, attachments/geolocation, constituent links/notes/reminders, assignment/drafts/status/duplicates behave as specified. |
| 9.1-9.6, 9.2.1-9.2.4, 9.3, 9.4, 9.5 | DELTA for corresponding record forms | Required fields/validation, relationships, append-only notes, attachment rules, WGS84 coordinates, service-type location requirements and custom fields. |
| 4.2.3, 4.3.1-4.3.3, 6.5.1 | INHERITED | UI and corresponding service operations enforce role and record scope. |
| Compose builder/chart/page mechanism as Corteza internals | PREREQUISITE / NO DIRECT SOURCE CLAUSE | Source does not require a particular generic builder or charting library. |

Final-ref: `Resident request lifecycle`, `Resident request lifecycle`, `Staff request lifecycle`, `Authentication and role scope`.
