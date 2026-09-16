<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-01/check-flow.md -->
# RPT-01 check flow

## RPT01-REPORT-01 — catalogue, builder, saved report and CSV
- **Source/status:** 7.12.1, 9.8.1-9.8.3, 9.8.6 DELTA; 4.2/4.3 INHERITED.
- **Actor/seed:** authorized staff with known in-scope/out-of-scope requests and follow-up events; one reusable report definition.
- **Actions:** select required report, filter by dates/vocabulary, sort multiple columns, group once, save, rerun, export. Test builder limits at 20 columns and three sort fields; no requirement for an unspecified limit error string.
- **Oracle:** required fields and computed result; saved report belongs to creator and is shareable only within equal/narrower record scope; CSV exact source format and only scoped rows.
- **Negative/side effects:** empty result reports zero and retains filters (8.2.4); out-of-scope row never leaks. Isolate and delete saved report via supported UI.
- **Final ref:** `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## RPT01-EXPORT-01 — contact and data API exports
- **Source/status:** 7.10.4, 9.8.4-9.8.5, 7.12.3, 11.7.1-11.7.4 DELTA.
- **Actor/seed:** manager/integration client; verified opted-in, opted-out, unverified, in/out-of-scope records.
- **Actions/oracle:** UI export includes only verified `opt_out=false`; API pages have stable ascending IDs, required shape and filters, default/limit behavior, prescribed 422/400/429 errors and Retry-After. Do not exceed rate limit in a shared run; isolate client.
- **Cleanup:** clear export files/test client counters. Final ref: `Reports, exports, audit and privacy`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-02/check-flow.md -->
# RPT-02 check flow

## RPT02-PRIV-01 — user-requested account deletion
- **Source/status:** 9.7.5 DELTA; 9.7.4(a)-(b) / 9.7.1-9.7.3 INHERITED.
- **Actor/seed:** seeded constituent with non-sensitive profile values, linked request, and audit history; use disposable run.
- **Actions:** invoke the supported account deletion operation as owner; read account through supported surface, attempt prior login, then read request/audit through an authorized staff surface.
- **Oracle:** credentials/current profile values are anonymized; request/audit/legal-retention reference remains in non-identifying soft-deleted form; protected audit remains immutable. Do not require physical deletion of the request.
- **Negative/atomicity:** another constituent cannot delete this account; failed/unauthorized request leaves account unchanged. Side effect is limited to disposable identity.
- **Gap/cleanup:** no deletion route/confirmation workflow is specified; if no supported public operation exists, report SOURCE GAP. Reset isolated seed after capturing redacted evidence.
- **Final ref:** `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## RPT02-RET-01 — retention metadata
- **Source/status:** 9.7.4 DELTA. Check close time + seven-year retention metadata/record visibility through supported application surface. No wall-clock wait.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-03/check-flow.md -->
# RPT-03 check flow

## RPT03-REPORT-01 — report UI and audit export
- **Source/status:** 12.2.1, 7.12.1, 9.8.1-9.8.6, 7.10.1, 9.7.1-9.7.3 DELTA for browser views.
- **Actor/seed:** staff roles in two departments/districts; known report rows and audit events; disposable saved report.
- **Actions/oracle:** execute reports, apply supported filters/group/sorts, save and export; filter/export audits under manager/admin roles; attempt audit edit.
- **Oracle:** reports match required catalog/fields; CSV exact 9.8.5; manager sees only department scope, admin all, audit immutable.
- **Side effects/cleanup:** saved report and exports isolated; don't modify seed audit. Final ref `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## RPT03-PRIV-01 — account deletion owner check
- **Source/status:** 9.7.5 DELTA if account surface exists.
- **Actor/seed:** disposable constituent with request and audit history.
- **Actions/oracle:** use named Account view/available supported operation, then verify de-identification and retained non-identifying request/audit through authorized public application surface.
- **Gap/negative:** if product offers no operation, report SOURCE GAP; never invent a privacy app or endpoint. Unauthorized actor cannot delete. Final ref `Reports, exports, audit and privacy`.

