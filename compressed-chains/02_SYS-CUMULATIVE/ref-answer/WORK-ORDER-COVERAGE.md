# Current SYS reference coverage

The current implementation is in `customer-system/`. Its clause-by-clause ledger
is `customer-system/REQUIREMENT-CHECKLIST.md`, including lettered MUST subclauses
and normative configuration, role, operation, vocabulary and district table rows.

Implemented modules cover foundation startup and lifecycle, directory accounts,
current authorization scopes, local sessions and credentials, signed federation
and linking, administrator publication/versioning, SMTP outbox, audit/CSV and
attachments. PostgreSQL stores independent product records and commits business
changes and audit entries before releasing a successful HTTP response. Older
JSON file and SYS JSONB state are imported rather than overwritten.

`customer-system/tests/VALIDATION.md` distinguishes executed unit, race and real
PostgreSQL/Docker lifecycle checks from pending observations. Tests that require
City services or PostgreSQL are explicitly skipped without their environment.
Real long-horizon expiry checks and final combined reference evaluation remain
separate acceptance evidence. Historical reference scores do not describe this
changed implementation, and this document does not claim every MUST is certified.

The latest legacy-boundary review removed unauthenticated management access and
prevented old permission grants from conferring staff power on residents or
workflow-designer-only accounts. Password audit records identify accounts without
password values. The current full Go suite has passed with actual PostgreSQL;
the final race run also passed against actual PostgreSQL. Full external acceptance
and real long-duration results remain separate.

Attachment receipt resolution is now a normal documented HTTP operation: anonymous
receipts act as bearer receipts, while account-bound receipts reauthorize the
current session and account. Tokens and file content are not returned by resolution,
and download authorization remains separate. The real one-hour acceptance evidence
is still tracked by evaluation rather than inferred from unit expiry fixtures.
