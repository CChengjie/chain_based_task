# C311-REF-SYS-05 Playwright Specification

## Scope and modes

Attachment upload/download, email template authoring, and report workflows use true Playwright UI against the actual City311 product. `APIRequestContext` supplements attachment API contracts, report export bytes, exact status/error outcomes where specified, and direct authorization tests. Runtime harness supplies synthetic object storage and mail fixtures. Generic expression/sensitivity adapters are not customer evidence; these node-plan items are explicitly N/A for source-backed Playwright unless separately approved as author-derived checks.

## Fixtures

Use public seed with synthetic authorized/out-of-scope requests, one existing baseline attachment, a report dataset covering all Table 9.8.1-A rows and both opt-out/verified-email states, active custom fields, synthetic PNG/PDF/TXT/DOCX bytes and disallowed type/oversize inputs. Use Dept A/Dept B actors, report creator and narrower-scope recipient. Isolate object store and mail fixture; never use real PII or resident file data.

## True UI Playwright scenarios

### SYS05-PW-UI-01: attachment submission validation and persistence

Sources `7.7.1`, `9.4.1`-`9.4.3`; behaviors `BE-SYS05-01..04`. Submit a request with allowed attachment(s); test count/size/type/name boundaries. For invalid attachment, verify visible field error and request count unchanged; a valid request is created only after validation passes. Refresh/restart and verify attachment still belongs to same request (`3.4.2`, `13.3.1`).

### SYS05-PW-UI-02: attachment download authorization

Sources `9.4.4(a)`, `4.2.2`-`4.2.3`; behavior `BE-SYS05-05`. In-scope actor downloads attachment; out-of-scope actor attempts through visible list and direct download URL, receives denial/no bytes. Remove/change access after list load and retry download to ensure current authorization applies.

### SYS05-PW-UI-03: report catalog, builder, saved scope and CSV

Sources `7.12.1`, Table `9.8.1-A`, `9.8.2`-`9.8.6`, `9.6.4`; behaviors `BE-SYS05-08..15`. Open each required report; verify required row fields using table transcription; filter/date range, multi-column sort, one group, save/reopen; check creator/scope sharing; export CSV and validate bytes; verify contact email export includes only verified, non-opt-out addresses. Test custom fields in form/search/detail/report/CSV and changed/deactivated value history.

### SYS05-PW-UI-04: template preview, sanitization and send

Sources `7.10.3`, `6.5.3`, `11.5.7`; behaviors `BE-SYS05-06/07`. Authorized staff composes/selects synthetic rich HTML, previews and sends via fixture. Include allowed and disallowed tags/attributes; verify rendered/stored/public content has only allowed set and permitted attributes. Observe captured fixture message and delivery/terminal state; verify unauthorized actor cannot send.

## APIRequestContext scenarios

- `SYS05-PW-API-01`: use actual product submission contract for 5/6 attachments, size 10 MiB boundary, allowed/disallowed media, filename path stripping/length; invalid submission leaves request count unchanged (`9.4.1`-`9.4.3`).
- `SYS05-PW-API-02`: authenticated actor with request scope downloads; other department actor and unauthenticated actor cannot retrieve bytes (`9.4.4`, `4.3.1`-`4.3.2`). Retest direct URL after permission change.
- `SYS05-PW-API-03`: create actual report through product UI/API and compare downloaded CSV header, RFC 4180 quoting, CRLF, UTF-8, ISO 8601 values (`9.8.5`).
- `SYS05-PW-API-04`: compare permitted CivicWorks payload projection and assert it contains only companion-contract-required fields; attachment bytes included only when contract explicitly requires (`9.4.4(b)`, `11.1.3`).
- `SYS05-PW-API-05`: report list/export under two department scopes; verify no cross-scope rows; saved report share cannot broaden creator's scope (`9.8.3`).

## Explicit N/A: expression and sensitivity primitives

There is no customer-defined generic sensitivity-level enum or expression-evaluation endpoint. Do not invent Playwright UI/API checks. Source-backed privacy/authorization projections remain covered via attachment/report/CivicWorks cases above. Any arbitrary-code-sandbox claim is not scored under this specification absent a direct source clause.

## Final suite IDs

`FS-ATTACHMENT-CONTRACT`, `FS-ATTACHMENT-AUTHORIZATION`, `FS-ATTACHMENT-PERSISTENCE`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-HTML-SANITIZATION`, `FS-REPORT-CATALOG`, `FS-REPORT-FILTER-EXPORT`, `FS-REPORT-SCOPE`, `FS-CONTACT-EMAIL-EXPORT`, `FS-REPORT-CSV-CONTRACT`, `FS-REPORT-BUILDER`, `FS-CUSTOM-FIELD-CONSISTENCY`, `FS-INTEGRATION-DATA-MINIMIZATION`, `FS-BASELINE-ATTACHMENT-CONTINUITY`.
