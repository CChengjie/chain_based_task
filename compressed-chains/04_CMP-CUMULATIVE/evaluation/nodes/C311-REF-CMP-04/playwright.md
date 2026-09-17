# C311-REF-CMP-04 Playwright plan

## UI Playwright

Use Playwright against the public request-submission form for attachment and location flows and the staff request detail for authorized download, reminders, and mail actions. Use actual file upload controls with generated harmless fixture bytes. The source names the user-facing controls but does not fix page URLs or internal component names.

For workflows, use the required staff workflow-definition/execution surfaces (12.2.1) to create/test/activate a workflow and inspect its execution as an authorized designer. Generic Compose hooks not surfaced by the source are not tested.

## Playwright APIRequestContext

Use the exact POST service-request API operation for attachment body tests where the browser cannot efficiently cover the full MIME/size matrix (11.6.1-11.6.6). Use APIRequestContext only for specified public operations; use the provided mail/workflow fixtures for external outcomes. No source-defined delete-account route exists, so privacy deletion remains blocked until the operation surface is specified/discovered without inventing a contract.

## Scenarios

- `CMP04-BEH-01`: browser uploads allowed attachment(s); API matrix tests five/six count boundary, 10 MiB size, allowed/disallowed MIME and filename rules.
- `CMP04-BEH-02`: geocode an allowed seeded address, move pin, confirm coordinates/address; induce controlled map failure and verify form data retained.
- `CMP04-BEH-03`: attempt download as authorized and unauthorized actors; restart app with volume retained and verify same bytes remain available to authorized actor.
- `CMP04-BEH-04`: privacy/deletion outcome is a black-box test intent, but currently blocked by the unspecified source operation; only verify observable consequences once the supported operation is identified.
- `CMP04-BEH-05/07`: create a reminder or send rich email, induce retryable/permanent fixture outcomes, inspect capture/notification and terminal delivery state.
- `CMP04-BEH-06`: workflow designer creates inactive request-trigger workflow, confirms no effect before activation, activates, triggers, deactivates, and inspects retained execution history.

## Limits

Do not use SQL/object-store internals as the primary oracle. Do not guess the privacy deletion endpoint, generic Compose import/export flow, automation hook names, or unsupported mail retry behavior. Sanitize browser traces and attachments.
