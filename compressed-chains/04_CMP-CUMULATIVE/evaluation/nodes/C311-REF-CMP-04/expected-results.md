# C311-REF-CMP-04 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP04-BEH-01 | Allowed attachments are accepted within limits; invalid count/size/type/name fails before request creation and leaves request count unchanged. | Invalid file creates a request/partial attachment, boundary exceeds limits, or allowed input is rejected. |
| CMP04-BEH-02 | Mapping fixture result appears; user-confirmed pin/address and coordinate precision are preserved; required-location rules and failure form retention hold. | Map failure loses entered data, user correction ignored, or a required location is omitted at submit. |
| CMP04-BEH-03 | Authorized users download; unauthorized access is denied; attachment metadata and bytes survive app-only restart. | Direct download bypasses current request scope or bytes disappear/change after restart. |
| CMP04-BEH-04 | Once operation is resolved, deletion anonymizes account values while preserving non-identifying request/audit/legal references and retention metadata. | Credentials/profile remain identifiable or required request/audit/legal reference is removed. |
| CMP04-BEH-05/07 | Reminder lifecycle and notification count are exact; email follows fixture retry/idempotency/sanitization behavior and terminal failures are visible. | Duplicate/missing delivery, wrong lifecycle, secret leakage, invalid HTML/attachment, or missing terminal failure. |
| CMP04-BEH-06 | Workflow is inert before activation, executes only when active, records source-required execution facts, and remains inspectable after deactivation. If authenticated HTTP action is offered, it uses the required OAuth connection and exposes outcome. | Inactive workflow mutates records, history disappears, execution facts are missing, or permission is bypassed; an offered HTTP action violates its conditional contract. |

## Negative cases and boundaries

- CMP04-BEH-04 is not executable until DATA/CMP source gap resolution identifies the supported user-requested deletion operation. Do not treat direct database mutation as user behavior.
- Generic Compose attachment/import/export, privacy-request workflow, notification bus, and automation-hook design have no direct source clause. The City311 operation outcomes above are the only scored scope.
- The source defines attachment validation before creation and request count invariance; no scoring requires a specific temporary-upload architecture unless another source clause specifies it.
- Reuse isolated fixtures and harmless test files. Never include real resident attachments or secrets in Playwright traces, downloads, or evidence bundles.

## Permitted variation

Attachment/object storage, mail queue, workflow engine, and event delivery implementation may vary. User-visible access, validation, persistence, retry, notification, audit, and execution outcomes defined by source may not.

## Final suite IDs

`FIN-04-ATTACHMENT-VALIDATION`, `FIN-04-GEOCODING`, `FIN-04-ATTACHMENT-ACL`, `FIN-04-PRIVACY-RETENTION`, `FIN-04-REMINDER-NOTIFICATION`, `FIN-04-MAIL-DELIVERY`, `FIN-04-WORKFLOW-EXECUTION`.
