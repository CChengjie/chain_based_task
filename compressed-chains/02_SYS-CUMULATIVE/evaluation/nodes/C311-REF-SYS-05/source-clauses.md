# C311-REF-SYS-05 Source Clauses

## Node boundary

The planned increment adds templates, attachment metadata/access control, sensitivity levels, expression evaluation, and system reports. Attachments, email templates, report behavior, report scope, and rich-HTML sanitization have direct source contracts. Generic sensitivity-level machinery and an expression engine do not have a direct clause by those names; validate their customer-visible outcomes only where tied to explicit authorization/data-minimization clauses, and otherwise mark author-derived.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 7.7.1 | Portal, staff, and API submissions support Chapter 9 attachment contract. | DELTA | BE-SYS05-01; FS-ATTACHMENT-CONTRACT |
| 9.4.1(a)-(b) | Request has at most five attachments; each at most 10 MiB. | DELTA | BE-SYS05-02; FS-ATTACHMENT-CONTRACT |
| 9.4.2 | Allowed media are JPEG, PNG, PDF, plain text, and DOCX. | DELTA | BE-SYS05-03; FS-ATTACHMENT-CONTRACT |
| 9.4.3(a)-(c) | Filename after path-component removal is 1-120 chars; validate attachments before creating request; validation failure leaves request count unchanged. | DELTA | BE-SYS05-04; FS-ATTACHMENT-CONTRACT |
| 9.4.4(a)-(b) | Download permission follows request-view permission; external payload may include bytes only when companion contract requires it. | DELTA | BE-SYS05-05; FS-ATTACHMENT-AUTHORIZATION, FS-INTEGRATION-DATA-MINIMIZATION |
| 3.3.4 | Existing attachments remain associated with their records through change/migration. | INHERITED regression. | FS-BASELINE-ATTACHMENT-CONTINUITY |
| 3.4.2, 13.3.1-13.3.2 | Persistent storage/restart preserves server data and uploaded attachment bytes. | INHERITED runtime; exercise bytes once attachment exists. | FS-ATTACHMENT-PERSISTENCE |
| 7.10.3 | Authorized staff can author/select rich HTML email template, preview, send through mail fixture, observe delivery or terminal failure. | INHERITED from SYS-04 for mail journey; template sanitization/content use delta here. | BE-SYS05-06; FS-TEMPLATE-MAIL-JOURNEY |
| 6.5.3 | Rich HTML and admin-authored content sanitized before storage or render according to 11.5.7. | DELTA for observable allowed/disallowed markup behavior. | BE-SYS05-07; FS-HTML-SANITIZATION |
| 11.5.7 | Sanitized HTML retains only specified elements `p`, `br`, `strong`, `em`, lists, links, table elements and attributes `href`, `title`, `colspan`, `rowspan`. | DELTA | BE-SYS05-07; FS-HTML-SANITIZATION |
| 7.12.1 | System provides minimum Chapter 9 reports, including saved filters, grouping, sorting, CSV export, role-based access. | DELTA | BE-SYS05-08; FS-REPORT-CATALOG |
| Table 9.8.1-A rows: Request volume; Request status and age; Assignment workload; Resolution performance; Follow-up activity | Minimum report catalog and exact fields are transcribed in `expected-results.md`; all five rows are mandatory. | DELTA | BE-SYS05-09; FS-REPORT-CATALOG |
| 9.8.2 | Reports support date-range and vocabulary filters, multi-column sort, one grouping dimension, saved report definition, UTF-8 CSV export. | DELTA | BE-SYS05-10; FS-REPORT-FILTER-EXPORT |
| 9.8.3 | Saved report belongs to creator; sharing scope equals or is narrower than creator's current record scope. | DELTA | BE-SYS05-11; FS-REPORT-SCOPE |
| 9.8.4(a)-(b) | Contact email export includes specified fields and only verified email with `opt_out=false`. | DELTA | BE-SYS05-12; FS-CONTACT-EMAIL-EXPORT |
| 9.8.5 | CSV is UTF-8 with header, comma delimiter, RFC 4180 quoting, CRLF, ISO 8601 timestamp values. | DELTA | BE-SYS05-13; FS-REPORT-CSV-CONTRACT |
| 9.8.6 | Builder supports request/constituent/follow-up entities, built-in/active custom fields, max 20 output columns, minimum-report filters, one group field, up to three sort fields. | DELTA | BE-SYS05-14; FS-REPORT-BUILDER |
| 9.6.4-9.6.5 | Active custom fields appear in authorized forms, search, detail, reports, CSV/API export; field change/deactivation preserves old values and audit history. | INHERITED or DELTA only if SYS-05 introduces reports/export consumers; field definition itself is earlier/later node responsibility. | BE-SYS05-15; FS-CUSTOM-FIELD-CONSISTENCY |
| 4.1.1, Table 4.1.1-A; 4.2.2-4.2.3; 4.3.1-4.3.3; 6.5.1 | Role and department/district scope govern data visibility/actions, with source-defined 403/401 and server-side enforcement. | INHERITED regression applied to download/report projections. | BE-SYS05-05, BE-SYS05-11; FS-ATTACHMENT-AUTHORIZATION, FS-REPORT-SCOPE |
| 11.1.3 | CivicWorks payload may contain only contract-required source ID, service type, summary, department, non-sensitive location, callback information. | INHERITED integration boundary; attachments only if companion contract says. | FS-INTEGRATION-DATA-MINIMIZATION |
| SYS-05 node plan: sensitivity levels and generic expression evaluation | No City311 source provision mandates named generic sensitivity levels or a generic expression-evaluation API. | NO DIRECT SOURCE CLAUSE (`AUTHOR-DERIVED`). | No customer behavior score; no final customer clause. Test only separately approved benchmark property, if any. |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic template CRUD/version schema, sensitivity-level taxonomy/administration, expression API/syntax, “arbitrary host code” policy for a generic evaluator, report-builder internal object model.
- `SOURCE GAP`: object-store error vocabulary/timing is not specified. Do not invent it as a customer-scored assertion. The exact Table 9.8.1-A fields are transcribed in `expected-results.md` and must be instantiated in the deterministic report fixture.
- Attachment filenames, file bytes, recipients and report exports must be synthetic. SQL/object-store reads may support diagnosis only; public upload/download and portal/API results are primary oracles.

## Behavior contracts

- **BE-SYS05-01..05** (`7.7.1`, `9.4.1`-`9.4.4`): upload/validation/count/size/type/name ordering, request-count atomicity, and access control follow source.
- **BE-SYS05-06/07** (`7.10.3`, `6.5.3`, `11.5.7`): template preview/send is authorized and admin-authored HTML sanitization allows only source-listed tags/attributes.
- **BE-SYS05-08..14** (`7.12.1`, Table `9.8.1-A`, `9.8.2`-`9.8.6`): report catalog, filters, grouping, sorting, sharing scope, email export and exact CSV contract match source.
- **BE-SYS05-15** (`9.6.4`-`9.6.5`): custom field values stay visible in reports/exports and old values/history persist when definition changes/deactivates.

## Final suite membership

`FS-ATTACHMENT-CONTRACT`, `FS-ATTACHMENT-AUTHORIZATION`, `FS-ATTACHMENT-PERSISTENCE`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-HTML-SANITIZATION`, `FS-REPORT-CATALOG`, `FS-REPORT-FILTER-EXPORT`, `FS-REPORT-SCOPE`, `FS-CONTACT-EMAIL-EXPORT`, `FS-REPORT-CSV-CONTRACT`, `FS-REPORT-BUILDER`, `FS-CUSTOM-FIELD-CONSISTENCY`, `FS-INTEGRATION-DATA-MINIMIZATION`, and `FS-BASELINE-ATTACHMENT-CONTINUITY`.
