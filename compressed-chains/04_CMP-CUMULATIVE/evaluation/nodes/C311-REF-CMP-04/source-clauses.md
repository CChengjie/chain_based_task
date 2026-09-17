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
